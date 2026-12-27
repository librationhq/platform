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
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest'

import { FREEZE_HOLD_MS, SessionRead } from './ConsoleShell'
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

function signInPanel() {
  return within(screen.getByLabelText(/\S/, { selector: 'section.signin' }))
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
const CALM_SERIOUS_EVENT = {
  active: false, campus_wide_active: false, automation_suspended: false,
  episodes: [],
  this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
}

function mockConsole({
  posture,
  seriousEvent = CALM_SERIOUS_EVENT,
  session = OPERATOR as Record<string, unknown> | null,
}: {
  posture: unknown
  seriousEvent?: unknown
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
    // makes unconditionally, so this suite must route it too. These tests are
    // about the shell's strips/masthead/rail, not the escalations surface
    // (`Escalations.test.tsx` owns that), so it answers the calm best-state
    // (§7.1, no one unreached) — a clean empty rather than a wrong-shape body.
    if (url.includes('/escalations')) {
      return Promise.resolve(jsonResponse({ escalations: [] }))
    }
    // the quarantine read (C5-8) — the second SEAT-scoped read the shell
    // makes unconditionally, routed for the same reason as the last inch:
    // these tests are about the shell's strips/masthead/rail, not that
    // surface (`Quarantine.test.tsx` owns it), so it answers the calm
    // best-state — a clean empty, never a wrong-shape body.
    if (url.includes('/quarantine')) {
      return Promise.resolve(jsonResponse({ quarantined: [] }))
    }
    if (url.includes('/beat-alarm')) {
      return Promise.resolve(jsonResponse({
        page_id: null, raised_at: null, delivery: null, seat_ref: null,
        hold_scope: null, acknowledged_by: null, acknowledged_at: null,
        observer_looked_at: null,
      }))
    }
    if (url.includes('/console/queue')) {
      // Screen 2 · STORM (R-4): the third unconditional read, routed per
      // this suite's own rule — the calm best-state in the FULL contract
      // shape (rows AND total AND backlog), never a wrong-shape body.
      return Promise.resolve(jsonResponse({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0,
                   oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(jsonResponse(seriousEvent))
    }
    // the send-posture read (the rail); login is driven directly in its own test
    return Promise.resolve(jsonResponse(posture))
  })
}

async function mount(opts: {
  posture: unknown
  seriousEvent?: unknown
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
    expect(screen.getByLabelText(/\S/, { selector: 'section.signin' })).toBeTruthy()
    expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy()
    expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' })).toBeTruthy()
  })

  it('announces a refused sign-in and a failed request inside the named form', async () => {
    const replies = [401, 503]
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) =>
      Promise.resolve(jsonResponse({}, String(input).endsWith('/session/login') ? replies.shift() : 401)))
    await at('/console')
    const field = await screen.findByLabelText(/\S/, { selector: 'input[autocomplete=username]' })
    fireEvent.change(field, { target: { value: 'fictional-operator' } })
    fireEvent.change(signInPanel().getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }),
      { target: { value: 'fictional-example' } })
    const submit = signInPanel().getByRole('button', { name: /\S/ })
    fireEvent.click(submit)
    const first = (await signInPanel().findByRole('status')).textContent?.trim()
    expect(first).toMatch(/\S/)
    fireEvent.click(submit)
    await waitFor(() => {
      const next = signInPanel().getByRole('status').textContent?.trim()
      expect(next).toMatch(/\S/)
      expect(next).not.toBe(first)
    })
    expect(replies).toEqual([])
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
        // Screen 2 · STORM (R-4): the third unconditional read, routed per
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
      expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' }),
                     { target: { value: 'dean-rivera' } })
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }),
                     { target: { value: 'meridian-sandbox' } })
    fireEvent.click(signInPanel().getByRole('button', { name: /\S/ }))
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
    expect(container.querySelector(
      '.signin input[autocomplete="current-password"], .signin input[type="password"]',
    )).toBeNull()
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
    expect(screen.queryByLabelText(/\S/, { selector: 'section.signin' })).toBeNull()
  })
})

describe("§5.5 — the rail's `This seat` reads the send posture live", () => {
  it('paints the card and materializes NOTHING while the read is in '
     + 'flight', async () => {
    // §7.2 / §11-A5b: "render the shell immediately and materialize content
    // when it lands — never a full-page spinner, never a skeleton that
    // mimics content that may not exist." DON'T 10: no spinner exists.
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    await at('/console')
    expect(screen.getByText('This seat')).toBeTruthy()
    expect(screen.queryByText('Sends')).toBeNull()
    expect(document.querySelector('[role="progressbar"]')).toBeNull()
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
    // A SEAT STANDS and every READ fails: the rail is read only while a seat
    // stands (ruling 213, issue 534), so the seat answers and the posture fails.
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) =>
      Promise.resolve(String(input).endsWith('/session/whoami')
        ? jsonResponse(OPERATOR)
        : new Response('nope', { status: 500 })))
    await at('/console')
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('could not read')
    expect(v.className).toContain('warn')
    expect(document.body.textContent).not.toContain('open')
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

  it('keeps Chain absent even when a renewed serious-event episode is active inside ThisSeat', async () => {
    await mount({
      posture: { sends_open: true, thrown_by: null, reason: null },
      seriousEvent: {
        active: true,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [
          {
            mode_id: '11111111-2222-4333-8444-555555555531',
            activated_by: 'dean-rivera',
            reason: 'Steam line isolation near Cadwell Commons',
            scope_zone: 'cadwell-commons',
            activated_at: '2026-12-14T10:00:00.000Z',
            ttl_minutes: 60,
            expires_at: '2026-12-14T11:00:00.000Z',
            supersedes_mode_id: '11111111-2222-4333-8444-555555555530',
          },
        ],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      },
    })
    await waitFor(() => expect(sendsValue()).toBeTruthy())
    expect(await screen.findByText('Supersedes')).toBeTruthy()
    expect(screen.queryByText('Chain')).toBeNull()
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
  thrown_by: null, reason: null, at: null, campus_episode: null,
}
const FROZEN_POSTURE = {
  sends_open: false, frozen_for_campus: true,
  thrown_by: 'dean-rivera',
  reason: 'the west quad is flooding',
  at: new Date(Date.now() - 3 * 3600 * 1000).toISOString(),
  campus_episode: '11111111-0000-4000-8000-000000000001',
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
  campus_episode: null,
}

type Call = { url: string; init?: RequestInit }

/** Mount `/console` with a posture, RECORDING every call, and answer the
 *  freeze POST with `answer`. The default answer is the frozen posture — the
 *  route really does return `read_send_posture`, so the mock returning a
 *  posture is the wire's own shape and not a convenience. */
async function withFreeze({
  posture = OPEN_POSTURE as Record<string, unknown>,
  session = OPERATOR as Record<string, unknown> | null,
  answer = [FROZEN_POSTURE, 200] as [unknown, number],
  onFreeze,
}: {
  posture?: Record<string, unknown>
  session?: Record<string, unknown> | null
  answer?: [unknown, number]
  onFreeze?: (init?: RequestInit) => [unknown, number] | Promise<[unknown, number]>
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
      // Screen 2 · STORM (R-4): the third unconditional read, routed per
      // this suite's own rule — the calm best-state in the FULL contract
      // shape (rows AND total AND backlog), never a wrong-shape body.
      return Promise.resolve(jsonResponse({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0,
                   oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(jsonResponse(CALM_SERIOUS_EVENT))
    }
    if (url.includes('/send-posture/freeze')) {
      return Promise.resolve(onFreeze ? onFreeze(init) : answer)
        .then((reply) => jsonResponse(reply[0], reply[1]))
    }
    return Promise.resolve(jsonResponse(posture))
  })
  const view = await at('/console')
  await waitFor(() =>
    expect(view.container.querySelector('.freezebox')).toBeTruthy())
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

  it.each([
    ['emptying the reason ends the stop', OPEN_POSTURE, ''],
    ['emptying the reason ends the lift', FROZEN_POSTURE, ''],
    ['rewording the reason ends the stop', OPEN_POSTURE, 'the words she means'],
    ['rewording the reason ends the lift', FROZEN_POSTURE, 'the words she means'],
  ])('mid-hold, %s, and the words she took back are never posted',
     async (_name, posture, retyped) => {
    const { container, calls } = await withFreeze({ posture })
    const btn = uncover(container)
    const field = container.querySelector('.reasonin')!
    fireEvent.change(field, { target: { value: 'the words she takes back' } })
    vi.useFakeTimers()
    try {
      fireEvent.pointerDown(btn, { pointerType: 'touch' })
      await act(async () => { await vi.advanceTimersByTimeAsync(FREEZE_HOLD_MS - 100) })
      expect(btn.classList.contains('holding')).toBe(true)
      fireEvent.change(field, { target: { value: retyped } })
      const stillHolding = btn.classList.contains('holding')
      await act(async () => { await vi.advanceTimersByTimeAsync(FREEZE_HOLD_MS + 200) })
      expect(throws(calls)).toHaveLength(0)
      expect(stillHolding).toBe(false)
      if (!retyped) return
      // The switch is not disarmed: a fresh hold signs the new words.
      fireEvent.pointerUp(btn)
      fireEvent.pointerDown(btn, { pointerType: 'touch' })
      await act(async () => { await vi.advanceTimersByTimeAsync(FREEZE_HOLD_MS + 200) })
      expect(throws(calls).map((c) => JSON.parse(String(c.init!.body)).reason))
        .toEqual([retyped])
    } finally {
      vi.useRealTimers()
    }
  })

  // The rail reads again while she holds, because the answer to an act she sent
  // from a mount she left arrives now, and the campus's switch has gone there
  // and back meanwhile: the same position, a new episode, an empty box.
  const pointer = (btn: Element) => fireEvent.pointerDown(btn, { pointerType: 'touch' })
  const space = (btn: Element) => fireEvent.keyDown(btn, { key: ' ' })
  it.each([
    ['stop', 'held to the end, is sent once with the words she held on', pointer, null, 1],
    ['stop', 'by Space, held to the end, is sent once with the words she held on', space, null, 1],
    // in Safari the disabled button's loss of focus reaches React, in Chromium not
    ['stop', 'by Space, its focus lost with it, held to the end, is sent once', space, (btn) => fireEvent.blur(btn), 1],
    ['stop', 'let go early, by pointer, is not sent', pointer, (btn) => fireEvent.pointerUp(btn), 0],
    // the browser sends a key's release to the body once the button is disabled
    ['stop', 'by Space, let go early, is not sent', space, () => fireEvent.keyUp(document.body, { key: ' ' }), 0],
    ['lift', 'by Space, let go early, is not sent', space, () => fireEvent.keyUp(document.body, { key: ' ' }), 0],
    ['lift', 'by Space, Command down and no release, is not sent', space, () => fireEvent.keyDown(document.body, { key: 'Meta' }), 0],
    ['stop', 'its button gone, let go early, is not sent', pointer, () => fireEvent.pointerUp(document.body), 0, 'frozen meanwhile'],
    ['stop', 'its button gone, the touch cancelled, is not sent', pointer, () => fireEvent.pointerCancel(document.body), 0, 'frozen meanwhile'],
    ['stop', 'its button gone, by Space, let go early, is not sent', space, () => fireEvent.keyUp(document.body, { key: ' ' }), 0, 'frozen meanwhile'],
    ['stop', 'its button gone, by Space, Command down and no release, is not sent', space, () => fireEvent.keyDown(document.body, { key: 'Meta' }), 0, 'frozen meanwhile'],
  ] as [string, string, (btn: Element) => void, ((btn: Element) => void) | null, number, string?][],
  )('a re-read that empties the box mid-hold: a %s, %s',
     async (kind, _name, press, letGo, sent, gone) => {
    const [was, now] = kind === 'stop'
      ? [FROZEN_POSTURE, OPEN_POSTURE] : [OPEN_POSTURE, FROZEN_POSTURE]
    const episode = (n: number) => `11111111-0000-4000-8000-00000000000${n}`
    const posture: Record<string, unknown> = { ...was, campus_episode: episode(2) }
    let answer!: (reply: [unknown, number]) => void
    const answered = new Promise<[unknown, number]>((r) => { answer = r })
    const { container, calls } = await withFreeze({ posture, onFreeze: () => answered })
    const armed = (words: string) => {
      const btn = uncover(container)
      fireEvent.change(container.querySelector('.reasonin')!, { target: { value: words } })
      return btn
    }
    const pass = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms) })
    try {
      const earlier = armed('her earlier act')
      vi.useFakeTimers()
      pointer(earlier)
      await pass(FREEZE_HOLD_MS)
      expect(throws(calls)).toHaveLength(1)
      vi.useRealTimers()
      Object.assign(posture, now, { campus_episode: episode(3) })
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      await waitFor(() => expect(container.querySelector('.freezebox')).toBeNull())
      await act(async () => { router.history.back() })
      await waitFor(() => expect(container.querySelector('.freezecover')).toBeTruthy())

      const btn = armed('the words she holds on')
      vi.useFakeTimers()
      press(btn)
      await pass(1000)
      const reply = { ...posture }
      Object.assign(posture, gone ? FROZEN_POSTURE : {}, { campus_episode: episode(5) })
      await act(async () => { answer([reply, 200]) })
      await pass(500)
      if (gone) {
        expect(btn.isConnected).toBe(false)
      } else {
        expect((container.querySelector('.reasonin') as HTMLInputElement).value).toBe('')
        expect(btn.disabled).toBe(true)
        expect(btn.classList.contains('holding')).toBe(true)
      }
      if (letGo) letGo(btn)
      if (!gone) expect(btn.classList.contains('holding')).toBe(sent > 0)
      await pass(FREEZE_HOLD_MS)
      expect(throws(calls).slice(1).map((c) => JSON.parse(String(c.init!.body)).reason))
        .toEqual(Array(sent).fill('the words she holds on'))
    } finally {
      vi.useRealTimers()
    }
  })

  it.each([
    ['key', (btn: Element) => fireEvent.keyDown(btn, { key: ' ' }),
      (btn: Element) => fireEvent.keyUp(btn, { key: 'Shift' })],
    ['key, the Space that ended her reason, under a finger\'s hold,',
      (btn: Element) => fireEvent.pointerDown(btn, { pointerType: 'touch' }),
      () => fireEvent.keyUp(document.querySelector('.reasonin')!, { key: ' ' })],
    ['finger', (btn: Element) => fireEvent.pointerDown(btn, { pointerType: 'touch' }),
      () => fireEvent.pointerUp(document.body, { pointerType: 'touch' })],
  ] as const)('another %s let go mid-hold does not end the stop', async (_name, press, other) => {
    const { container, calls } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!, { target: { value: 'a burst main' } })
    vi.useFakeTimers()
    try {
      press(btn)
      other(btn)
      await act(async () => { await vi.advanceTimersByTimeAsync(FREEZE_HOLD_MS) })
      expect(throws(calls)).toHaveLength(1)
    } finally {
      vi.useRealTimers()
    }
  })

  it.each([
    ['she moves the focus off the button: a hold by Space ends', space,
      (btn: Element) => fireEvent.blur(btn), 0],
    ['the window loses focus: a hold by Space ends', space,
      () => fireEvent.blur(window), 0],
    ['the window loses focus: a finger\'s hold goes on', pointer,
      () => fireEvent.blur(window), 1],
    ['Space comes down twice and is let go: the hold ends', space,
      (btn: Element) => { space(btn); fireEvent.keyUp(btn, { key: ' ' }) }, 0],
    // macOS then sends no release for Space
    ['Command goes down: a hold by Space ends', space,
      (btn: Element) => fireEvent.keyDown(btn, { key: 'Meta' }), 0],
    ['Command goes down: a finger\'s hold goes on', pointer,
      (btn: Element) => fireEvent.keyDown(btn, { key: 'Meta' }), 1],
    ['Shift, Control and Option go down: a hold by Space goes on', space,
      (btn: Element) => { for (const key of ['Shift', 'Control', 'Alt']) fireEvent.keyDown(btn, { key }) }, 1],
    ['Command is already down when Space is pressed: no hold starts',
      (btn: Element) => fireEvent.keyDown(btn, { key: ' ', metaKey: true }), () => {}, 0],
    ['Command then comes up and Space, still down, repeats: no hold starts',
      (btn: Element) => fireEvent.keyDown(btn, { key: ' ', metaKey: true }),
      (btn: Element) => { fireEvent.keyUp(btn, { key: 'Meta' }); fireEvent.keyDown(btn, { key: ' ', repeat: true }) }, 0],
    ['a plain space is pressed with Shift, Control and Option down: the hold starts',
      (btn: Element) => fireEvent.keyDown(btn, { key: ' ', shiftKey: true, ctrlKey: true, altKey: true }), () => {}, 1],
    ['Space refused under Command and let go under a finger\'s hold: that hold goes on',
      (btn: Element) => { fireEvent.keyDown(btn, { key: ' ', metaKey: true }); pointer(btn) },
      (btn: Element) => fireEvent.keyUp(btn, { key: ' ' }), 1],
    // macOS then gives the release a no-break space for its character
    ['Space is let go with Option down: the hold ends', space,
      (btn: Element) => fireEvent.keyUp(btn, { key: '\u00a0', code: 'Space', altKey: true }), 0],
    ['a Space tapped before it: a finger\'s hold outlives a Space let go in the reason box',
      (btn: Element) => { space(btn); fireEvent.keyUp(btn, { key: ' ' }); pointer(btn) },
      () => fireEvent.keyUp(document.querySelector('.reasonin')!, { key: ' ', code: 'Space' }), 1],
  ] as const)('mid-hold, %s', async (_name, press, then, sent) => {
    const { container, calls } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!, { target: { value: 'a burst main' } })
    vi.useFakeTimers()
    try {
      press(btn)
      then(btn)
      await act(async () => { await vi.advanceTimersByTimeAsync(FREEZE_HOLD_MS) })
      expect(throws(calls)).toHaveLength(sent)
    } finally {
      vi.useRealTimers()
    }
  })

  it('mid-hold the window is listened to, and no longer once the hold ends', async () => {
    const { container } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!, { target: { value: 'a burst main' } })
    const live: unknown[][] = []
    const { addEventListener: add, removeEventListener: remove } = window
    vi.spyOn(window, 'addEventListener').mockImplementation((...a: unknown[]) => {
      live.push([a[0], a[1], Boolean(a[2])])
      Reflect.apply(add, window, a)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((...a: unknown[]) => {
      const at = live.findIndex((l) => l[0] === a[0] && l[1] === a[1] && l[2] === Boolean(a[2]))
      if (at >= 0) live.splice(at, 1)
      Reflect.apply(remove, window, a)
    })
    space(btn)
    expect(live.map((l) => l[0])).toContain('blur')
    fireEvent.keyUp(btn, { key: ' ' })
    expect(live.map((l) => l[0])).toEqual([])
  })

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
    expect(body).toEqual({
      reason: 'a burst main in Cadwell Commons',
      seen_episode: null,
    })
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
    // DON'T 11 / §5.9 — "asking is free; acting signs your name". Never a
    // disabled button teasing the gravest control.
    // ~~A calm sentence in the rail (`.freezebox .unsigned`)~~ — ruling 213
    // (2026-10-01, issue 534): signed out the rail is not READ, so neither the
    // switch nor the sentence beside it is on the screen; the room offers
    // the sign-in, which is how a name arrives.
    mockConsole({ posture: OPEN_POSTURE, session: null })
    const { container } = await at('/console')
    await waitFor(() =>
      expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
    expect(container.querySelector('.freezebox')).toBeNull()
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
      .toEqual({
        reason: 'the main is capped',
        freeze_episode: FROZEN_POSTURE.campus_episode,
      })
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

  it('on a 409 stale lift, refreshes the rail to show the newer freeze and its reason',
     async () => {
    const newer = {
      ...FROZEN_POSTURE,
      thrown_by: 'ops-lead',
      reason: 'smoke in the west stairwell',
      campus_episode: '11111111-0000-4000-8000-000000000002',
    }
    const detail = "another freeze now stands — 'ops-lead' stopped this campus "
      + "for the recorded reason 'smoke in the west stairwell'"
    const { container } = await withFreeze({
      posture: FROZEN_POSTURE,
      answer: [{ detail, posture: newer }, 409],
    })
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the flood cleared' } })
    fireEvent.pointerDown(btn)
    await waitFor(() =>
      expect(container.querySelector('.freezebox .refused')?.textContent)
        .toContain('smoke in the west stairwell'),
                  { timeout: FREEZE_HOLD_MS * 3 })
    expect(sendsValue()!.textContent).toBe('frozen')
    expect(container.textContent).toContain('ops-lead')
    expect(container.textContent).toContain('smoke in the west stairwell')
    expect(container.querySelector('.signhold')).toBeNull()
  }, 20000)

  it('D3: hides the confirm/replace prompt from any seat other than the thrower', async () => {
    const staleByColleague = {
      ...FROZEN_POSTURE,
      thrown_by: 'ops-lead',
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; '
        + 'sending is stopped. Confirm your reason or replace it.',
    }
    const { container } = await withFreeze({
      posture: staleByColleague,
      session: OPERATOR, // dean-rivera !== ops-lead
    })
    expect(sendsValue()!.textContent).toBe('frozen')
    expect(container.querySelector('.freezereview')).toBeNull()
    expect(screen.queryByRole('button', { name: 'Confirm reason' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Replace reason' })).toBeNull()
  })

  it('when a stop lands with situation_changed, asks to confirm or replace without unfreezing',
     async () => {
    const staleFrozen = {
      ...FROZEN_POSTURE,
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; '
        + 'sending is stopped. Confirm your reason or replace it.',
    }
    const confirmed = {
      ...staleFrozen,
      reason_confirmation_pending: false,
      situation_notice: null,
    }
    const { container, calls } = await withFreeze({
      posture: staleFrozen,
      answer: [confirmed, 200],
    })
    expect(container.querySelector('.freezereview')!.textContent)
      .toContain('situation changed')
    const confirmBtn = screen.getByRole('button', { name: 'Confirm reason' })
    fireEvent.click(confirmBtn)
    await waitFor(() =>
      expect(container.querySelector('.freezereview')).toBeNull())
    const reviewCall = calls.find((c) => c.url.includes('/send-posture/freeze/reason'))
    expect(reviewCall).toBeTruthy()
    expect(JSON.parse(String(reviewCall!.init!.body))).toEqual({
      freeze_episode: staleFrozen.campus_episode,
      decision: 'confirmed',
    })
    expect(sendsValue()!.textContent).toBe('frozen')
  }, 20000)

  it('R3 P1-1: under active platform freeze, shows confirm/replace to campus thrower (dean-rivera) and hides it from platform thrower (ops-lead)',
     async () => {
    const OPS_LEAD = {
      operator_id: '00000000-0000-4000-8000-0000000000bb',
      handle: 'ops-lead',
      display_name: 'Ops Lead',
      tenant_id: OPERATOR.tenant_id,
      seat: 'Meridian Ridge University (synthetic) · Ops Lead',
    }
    const staleUnderPlatformFreeze = {
      sends_open: false,
      frozen_globally: true,
      frozen_for_campus: true,
      scope: 'global',
      thrown_by: 'ops-lead',
      campus_thrown_by: 'dean-rivera',
      reason: 'a platform-wide send pause',
      campus_reason: 'campus fire alarm in West Hall',
      at: new Date(Date.now() - 20 * 60 * 1000).toISOString(),
      last_beat_at: null,
      campus_episode: '11111111-0000-4000-8000-000000000099',
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; '
        + 'sending is stopped. Confirm your reason or replace it.',
    }
    const clearedReview = {
      ...staleUnderPlatformFreeze,
      reason_confirmation_pending: false,
      situation_notice: null,
    }

    // 1. Platform thrower (ops-lead) must NOT see .freezereview
    const opsView = await withFreeze({
      posture: staleUnderPlatformFreeze,
      session: OPS_LEAD,
    })
    expect(sendsValue()!.textContent).toBe('frozen')
    expect(opsView.container.querySelector('.freezereview')).toBeNull()
    expect(screen.queryByRole('button', { name: 'Confirm reason' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Replace reason' })).toBeNull()
    cleanup()
    vi.restoreAllMocks()

    // 2. Campus thrower (dean-rivera) sees BOTH the effective platform reason
    // on the rail AND her own campus reason inside .freezereview on a fresh
    // visit with no earlier draft, then can Confirm cleanly.
    const confirmView = await withFreeze({
      posture: staleUnderPlatformFreeze,
      session: OPERATOR,
      answer: [clearedReview, 200],
    })
    expect(confirmView.container.textContent).toContain('a platform-wide send pause')
    const reviewBox = confirmView.container.querySelector('.freezereview')
    expect(reviewBox).toBeTruthy()
    expect(reviewBox!.querySelector('.freezecampusreason')?.textContent)
      .toContain('Campus reason')
    expect(reviewBox!.querySelector('.freezecampusreason')?.textContent)
      .toContain('campus fire alarm in West Hall')
    const confirmBtn = screen.getByRole('button', { name: 'Confirm reason' }) as HTMLButtonElement
    expect(confirmBtn.disabled).toBe(false)
    expect(confirmBtn.getAttribute('aria-describedby')).toBe('freeze-review-campus-reason')
    expect(screen.getByRole('button', { name: 'Replace reason' })).toBeTruthy()
    fireEvent.click(confirmBtn)
    await waitFor(() =>
      expect(confirmView.container.querySelector('.freezereview')).toBeNull())
    const confirmCall = confirmView.calls.find(
      (c) => c.url.includes('/send-posture/freeze/reason'))
    expect(confirmCall).toBeTruthy()
    expect(JSON.parse(String(confirmCall!.init!.body))).toEqual({
      freeze_episode: staleUnderPlatformFreeze.campus_episode,
      decision: 'confirmed',
    })
    cleanup()
    vi.restoreAllMocks()

    // 3. Campus thrower (dean-rivera) can Replace cleanly under active platform freeze
    const replaceView = await withFreeze({
      posture: staleUnderPlatformFreeze,
      session: OPERATOR,
      answer: [clearedReview, 200],
    })
    expect(replaceView.container.querySelector('.freezereview')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Replace reason' }))
    const input = replaceView.container.querySelector('#freeze-replace-reason')!
    fireEvent.change(input, {
      target: { value: 'confirmed local outage during platform freeze' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Replace reason' }))
    await waitFor(() =>
      expect(replaceView.container.querySelector('.freezereview')).toBeNull())
    const replaceCall = replaceView.calls.find(
      (c) => c.url.includes('/send-posture/freeze/reason'))
    expect(replaceCall).toBeTruthy()
    expect(JSON.parse(String(replaceCall!.init!.body))).toEqual({
      freeze_episode: staleUnderPlatformFreeze.campus_episode,
      decision: 'replaced',
      reason: 'confirmed local outage during platform freeze',
    })
    cleanup()
    vi.restoreAllMocks()

    // 4. Fail-closed under overlapping platform freeze when campus_reason is
    // absent: Confirm reason is disabled (never blindly confirm an unreadable
    // campus reason) while Replace reason stays available.
    const missingCampusReason = {
      ...staleUnderPlatformFreeze,
      campus_reason: null,
    }
    const missingView = await withFreeze({
      posture: missingCampusReason,
      session: OPERATOR,
    })
    expect(missingView.container.querySelector('.freezereview')).toBeTruthy()
    expect(missingView.container.querySelector('.freezecampusreason')).toBeNull()
    expect((screen.getByRole('button', { name: 'Confirm reason' }) as HTMLButtonElement).disabled)
      .toBe(true)
    expect((screen.getByRole('button', { name: 'Replace reason' }) as HTMLButtonElement).disabled)
      .toBe(false)
  }, 20000)

  it('R3 P1-1: unattributed campus freeze (campus_thrown_by: null) under active platform freeze never shows .freezereview to ops-lead',
     async () => {
    const OPS_LEAD = {
      operator_id: '00000000-0000-4000-8000-0000000000bb',
      handle: 'ops-lead',
      display_name: 'Ops Lead',
      tenant_id: OPERATOR.tenant_id,
      seat: 'Meridian Ridge University (synthetic) · Ops Lead',
    }
    const unattributedUnderPlatform = {
      sends_open: false,
      frozen_globally: true,
      frozen_for_campus: true,
      scope: 'global',
      thrown_by: 'ops-lead',
      campus_thrown_by: null,
      reason: 'a platform-wide send pause',
      at: new Date(Date.now() - 20 * 60 * 1000).toISOString(),
      last_beat_at: null,
      campus_episode: null,
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; '
        + 'sending is stopped. Confirm your reason or replace it.',
    }
    const { container } = await withFreeze({
      posture: unattributedUnderPlatform,
      session: OPS_LEAD,
    })
    expect(sendsValue()!.textContent).toBe('frozen')
    expect(container.querySelector('.freezereview')).toBeNull()
    expect(screen.queryByRole('button', { name: 'Confirm reason' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Replace reason' })).toBeNull()
  })

  it('R4 stale-target guard: 409 switching review from episode A to episode B '
     + 'disarms Confirm reason and blocks a rapid second click from confirming B',
     async () => {
    const EP_A = '11111111-0000-4000-8000-0000000000aa'
    const EP_B = '22222222-0000-4000-8000-0000000000bb'
    const NOTICE = 'The situation changed since your reason was typed; '
      + 'sending is stopped. Confirm your reason or replace it.'
    const postureA = {
      sends_open: false,
      frozen_globally: false,
      frozen_for_campus: true,
      scope: 'tenant' as const,
      thrown_by: 'dean-rivera',
      campus_thrown_by: 'dean-rivera',
      reason: 'campus stop episode A',
      campus_reason: 'campus stop episode A',
      at: new Date(Date.now() - 10 * 60 * 1000).toISOString(),
      last_beat_at: null,
      campus_episode: EP_A,
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: NOTICE,
    }
    const postureB = {
      ...postureA,
      reason: 'campus stop episode B',
      campus_reason: 'campus stop episode B',
      campus_episode: EP_B,
    }
    const confirmedB = {
      ...postureB,
      reason_confirmation_pending: false,
      situation_notice: null,
    }

    let reviewPosts = 0
    const view = await withFreeze({
      posture: postureA,
      session: OPERATOR,
      onFreeze: () => {
        reviewPosts += 1
        if (reviewPosts === 1) {
          return [{
            detail: 'Another freeze now stands; review the standing freeze.',
            posture: postureB,
          }, 409]
        }
        return [confirmedB, 200]
      },
    })
    const reasonCalls = () => view.calls
      .filter((c) => c.url.endsWith('/api/console/send-posture/freeze/reason'))
      .map((c) => JSON.parse(String(c.init?.body || '{}')))

    const btnA = screen.getByRole('button', { name: 'Confirm reason' }) as HTMLButtonElement
    expect(btnA.getAttribute('aria-describedby')).toBe('freeze-effective-reason')
    expect(btnA.disabled).toBe(false)

    // Click 1: tries to confirm episode A -> server returns 409 with episode B.
    fireEvent.click(btnA)
    await waitFor(() =>
      expect(view.container.textContent).toContain('campus stop episode B'))

    // Immediately after 409 switches A -> B, Confirm reason MUST be disabled
    // and focus moved to the review notice so a rapid second click/tap sends
    // nothing for episode B.
    const btnB = screen.getByRole('button', { name: 'Confirm reason' }) as HTMLButtonElement
    expect(btnB.disabled).toBe(true)
    expect(document.activeElement).toBe(
      view.container.querySelector('.freezereview p.refused[role="status"]'))
    fireEvent.click(btnB)
    await new Promise((r) => setTimeout(r, Math.floor(FREEZE_HOLD_MS / 10)))
    fireEvent.click(btnB)
    expect(reasonCalls()).toEqual([{ freeze_episode: EP_A, decision: 'confirmed' }])

    // After the deliberate pause (FREEZE_HOLD_MS), Confirm re-arms for episode B.
    await waitFor(() => expect(btnB.disabled).toBe(false), { timeout: FREEZE_HOLD_MS + 1500 })
    fireEvent.click(btnB)
    await waitFor(() =>
      expect(view.container.querySelector('.freezereview')).toBeNull())
    expect(reasonCalls()).toEqual([
      { freeze_episode: EP_A, decision: 'confirmed' },
      { freeze_episode: EP_B, decision: 'confirmed' },
    ])
  }, 20000)
})

describe('axe — the freeze switch', () => {
  it('finds no violation on the throw face', async () => {
    const { container } = await withFreeze()
    uncover(container)
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('finds no violation on the situation-changed confirm-or-replace review', async () => {
    const { container } = await withFreeze({
      posture: {
        ...FROZEN_POSTURE,
        situation_changed: true,
        reason_confirmation_pending: true,
        situation_notice: 'The situation changed since your reason was typed; '
          + 'sending is stopped. Confirm your reason or replace it.',
      },
    })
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
  if (name === 'dispatch') return { pages: [], assignments: [], follow_ups: [] }
  if (name === 'holds') return { card_id: READ_CARD, overlay: 'none',
    live_overlays: [], unserved: [], in_flight: [], open_tasks: [],
    correction_holds: [], rest_holds: [] }
  return { card_id: READ_CARD, entries: [], chain: { entries: 0, breaks: 0,
    first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
    unchecked: ['merkle', 'timestamp', 'coverage'] } }
}

function openReadBody(url: string) {
  if (url.endsWith('/queue')) return { rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }
  if (url.endsWith('/notices')) return { card_id: READ_CARD, notices: [] }
  if (url.endsWith('/send-posture/serious-event')) return CALM_SERIOUS_EVENT
  if (url.endsWith('/beat-alarm')) return { page_id: null, raised_at: null, delivery: null,
    seat_ref: null, hold_scope: null, acknowledged_by: null, acknowledged_at: null,
    observer_looked_at: null }
  if (url.endsWith('/oncall/roster')) return { revision: null, primary: null, backup: null }
  if (url.endsWith('/pages/manual-required')) return { pages: [], prompt: 'No manual path needed.' }
  return OPEN_POSTURE
}

describe('PR-34 existing gated reads follow ordinary sign-in', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))
  // ~~'%s refreshes after the actual form resolves a seat'~~ held the T0
  // posture: signed out, each gated sibling showed its own refusal while the
  // queue, notices and send-posture were READ and stood on screen. Ruling 213
  // (2026-10-01, issue 534) gates every console read, so signed out the shell reads
  // nothing at all, and every read is made once the actual form resolves a
  // seat.
  it.each(siblingReads)('%s is read only after the actual form resolves a seat', async (name, refused, current) => {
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
      return Promise.resolve(jsonResponse(openReadBody(url)))
    })
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
    expect(calls.filter(url => !url.endsWith('/session/whoami'))).toEqual([])
    expect(['.storm', '.caseroom', '.rail'].map(selector => view.container.querySelector(selector)))
      .toEqual([null, null, null])
    expect(screen.queryByText(refused)).toBeNull()
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' }), { target: { value: OPERATOR.handle } })
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }), { target: { value: 'fictional-test-password' } })
    fireEvent.click(signInPanel().getByRole('button', { name: /\S/ }))
    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
    await waitFor(() => expect(view.container.textContent).toContain(current))
    await waitFor(() => expect(calls.filter(url => /\/(queue|notices|send-posture)$/.test(url)).length).toBe(3))
    expect(calls.filter(url => url.endsWith('/' + name)).length).toBe(1)
    expect(screen.queryByText(refused)).toBeNull()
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
      if (state === 'out') {
        expectedReads++
        await waitFor(() => expect(view.container.textContent).toContain(name === 'ledger' ? '✕ no ledger' : 'no operator is signed in'))
      }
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
    expect(fetcher).toHaveBeenCalledTimes(state === 'out' ? 3 : 2)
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
    fetcher.mockReturnValueOnce(new Promise(() => {}))
    view.rerender(siblingView(name, READ_SEAT, nextCard))
    expect(view.container.textContent).toBe('')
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

  // ~~'keeps open reads available while the shell seat is unresolved'~~ —
  // that was the T0 posture: queue, notices and send-posture were read before
  // the seat was known. Ruling 213 (2026-10-01, issue 534): nothing is read until
  // the session seam has answered with a seat; the rail's card is PAINTED
  // (§7.2, the shell renders at once) and holds no read.
  it('reads nothing while the shell seat is unresolved', async () => {
    const seat = deferredRead()
    const calls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(input => {
      const url = String(input)
      calls.push(url)
      if (url.endsWith('/session/whoami')) return seat.promise
      return Promise.resolve(jsonResponse(openReadBody(url)))
    })
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const view = await at('/console')
    await act(async () => {})
    expect(view.container.querySelector('.rail')).toBeTruthy()
    expect(calls).toEqual(['/api/console/session/whoami'])
    expect(view.container.querySelector('.storm')).toBeNull()
    expect(view.container.querySelector('.caseroom')).toBeNull()
    await act(async () => seat.resolve(jsonResponse({}, 401)))
    await waitFor(() => expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
    expect(calls).toEqual(['/api/console/session/whoami'])
    view.unmount()
    window.history.replaceState({}, '', '/')
  })
})


// ============================================================================
// RULING 213 (2026-10-01; issue 534) — "Every console route requires a witnessed
// operator session." The console signs in before it reads, and a session that
// ends while she works is SAID, never shown as a calm or a blank.
// ============================================================================
/** The session seam's one refusal, as the server words it
 *  (`session.py::_UNWITNESSED`) — what every refused read and the whoami
 *  re-check answer in these witnesses. */
const SEAM = 'this seat has no witnessed session — an operator must sign in. '
  + 'This refusal does not say whether a session was absent, expired, or '
  + 'forged, deliberately.'

/** Every calm a read could show — none may stand once the session ended. */
const CALMS = ['no cards waiting', 'No notice has been drafted on this card yet.',
  ...siblingReads.map(([, , current]) => current)]

function calmAnswer(url: string) {
  const sibling = siblingReads.find(([leaf]) => url.endsWith('/' + leaf))
  if (sibling) return jsonResponse(siblingBody(sibling[0]))
  if (url.endsWith('/late-disposition')) return jsonResponse({ detail: 'no such card' }, 404)
  return jsonResponse(openReadBody(url))
}

/** A console whose reads answer their calm, whose session the test can END
 *  (the seam then answers whoami with its 401), and any one answer of which
 *  the test can replace. Every call is recorded, in order. */
function consoleWorld({ answer, seamConfirms = true }: {
  answer?: (url: string, nth: number) => Promise<Response> | null
  seamConfirms?: boolean
} = {}) {
  const calls: string[] = []
  const state = { ended: false }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    calls.push(url)
    const nth = calls.filter((u) => u === url).length
    if (url.endsWith('/session/login')) {
      state.ended = false
      return Promise.resolve(jsonResponse(OPERATOR))
    }
    if (url.endsWith('/session/whoami')) {
      return Promise.resolve(state.ended && seamConfirms
        ? jsonResponse({ detail: SEAM }, 401) : jsonResponse(OPERATOR))
    }
    return answer?.(url, nth) ?? Promise.resolve(calmAnswer(url))
  })
  return { calls, end: () => { state.ended = true } }
}

/** What the person at the seat must meet when her session ended: an alert
 *  that has focus and says nobody is signed in (the masthead's own label; a
 *  sentence naming the session's end is owed to the founder's word sheet),
 *  the sign-in, the masthead saying the same — and nothing a read painted. */
async function expectSessionEnded(container: HTMLElement) {
  const alert = await screen.findByRole('alert')
  expect(alert.textContent!.trim()).toBe('no operator signed in')
  await waitFor(() => expect(document.activeElement).toBe(alert))
  expect(screen.getByLabelText(/\S/, { selector: 'section.signin' }).contains(alert))
    .toBe(true)
  expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy()
  expect(container.querySelector('.console .mast .meta')!.textContent)
    .toBe('no operator signed in')
  for (const surface of ['.storm', '.caseroom', '.rail', '.holds'])
    expect(container.querySelector(surface)).toBeNull()
  for (const calm of CALMS) expect(container.textContent).not.toContain(calm)
}

describe('ruling 213 — the console signs in before it reads', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  it('signed out, it reads NOTHING and offers the sign-in, never a calm', async () => {
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const world = consoleWorld()
    world.end()
    const view = await at('/console')
    await waitFor(() => expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
    await act(async () => {})
    expect(world.calls).toEqual(['/api/console/session/whoami'])
    for (const calm of CALMS) expect(view.container.textContent).not.toContain(calm)
    expect(view.container.querySelector('.storm')).toBeNull()
    expect(view.container.querySelector('.caseroom')).toBeNull()
  })

  it('EVERY read the shell makes, answering 401, ends the session into the '
     + 'sign-in: said, announced, focused', async () => {
    // THE SUBJECT IS DERIVED, NOT TYPED: first the console is opened signed
    // in on a card and every read it actually makes is recorded; then each of
    // those reads, in its own run, is the one the server refuses. A read
    // added to the shell later is in this set the day it lands.
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const discovery = consoleWorld()
    const opened = await at('/console')
    await waitFor(() => expect(opened.container.textContent).toContain('no cards waiting'))
    await waitFor(() => expect(sendsValue()).toBeTruthy())
    for (const [, , current] of siblingReads)
      await waitFor(() => expect(opened.container.textContent).toContain(current))
    const reads = [...new Set(discovery.calls.filter((u) => !u.includes('/session/')))].sort()
    // The control: the three reads ruling 213 closed that this console makes
    // (it makes no evidence read) and every gated sibling are in the set, so
    // the loop below cannot pass over nothing.
    for (const leaf of ['/queue', '/notices', '/send-posture', '/escalations', '/quarantine',
                        '/dispatch', '/holds', '/ledger', '/late-disposition'])
      expect(reads.filter((u) => u.endsWith(leaf))).toHaveLength(1)
    cleanup()
    vi.restoreAllMocks()

    for (const refused of reads) {
      const world = consoleWorld({
        answer: (url, nth) => {
          if (url !== refused || nth !== 1) return null
          world.end()
          return Promise.resolve(jsonResponse({ detail: SEAM }, 401))
        },
      })
      const view = await at('/console')
      try {
        await expectSessionEnded(view.container)
      } catch (e) {
        throw new Error(`a 401 from ${refused} did not end the session: ${(e as Error).message}`)
      }
      cleanup()
      vi.restoreAllMocks()
    }
  })

  it('a session that ends while a card is open is told, and signing in again '
     + 'brings her back to that card', async () => {
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const late = deferredRead()
    const world = consoleWorld({
      answer: (url, nth) => (url.endsWith('/holds') && nth === 1 ? late.promise : null),
    })
    const view = await at('/console')
    await waitFor(() => expect(view.container.textContent)
      .toContain('No notice has been drafted on this card yet.'))
    // The session ends on the server while she reads; the next read to land
    // is refused. The card she was reading must not silently blank.
    world.end()
    await act(async () => late.resolve(jsonResponse({ detail: SEAM }, 401)))
    await expectSessionEnded(view.container)
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' }), { target: { value: OPERATOR.handle } })
    fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }), { target: { value: 'fictional-test-password' } })
    fireEvent.click(signInPanel().getByRole('button', { name: /\S/ }))
    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
    await waitFor(() => expect(view.container.textContent)
      .toContain('No notice has been drafted on this card yet.'))
    expect(world.calls.filter((u) => u === `/api/console/cards/${READ_CARD}/notices`))
      .toHaveLength(2)
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('a lone 401 the session seam does not confirm leaves her signed in', async () => {
    // The seam is the authority on the session, not one read: a refused read
    // makes the shell ASK, and a seat that still stands is kept.
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const world = consoleWorld({
      seamConfirms: false,
      answer: (url, nth) => (url.endsWith('/quarantine') && nth === 1
        ? Promise.resolve(jsonResponse({ detail: SEAM }, 401)) : null),
    })
    const view = await at('/console')
    await waitFor(() => expect(view.container.textContent).toContain('no cards waiting'))
    await waitFor(() => expect(world.calls.filter((u) => u.endsWith('/session/whoami')))
      .toHaveLength(2))
    await act(async () => {})
    expect(view.container.querySelector('.console .mast .meta')!.textContent).toBe(OPERATOR.seat)
    expect(screen.queryByRole('alert')).toBeNull()
    expect(screen.queryByLabelText(/\S/, { selector: 'section.signin' })).toBeNull()
  })
})

// Round two (issue 534): the reviewer's break W2 (the queue panel showing a
// refused read as its empty state) survived every test above, because each
// one let the seam confirm the end and unmount the panel first. Here the
// seam's answer is HELD, so every panel stands with its own refusal in
// view, and none may show its calm.
describe('a refused read is never shown as its panel\'s empty state', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  it.each([
    ['refused for want of a session, while the seam is still being asked', 401],
    ['refused by a fault', 500],
  ] as const)('every read the shell makes, %s', async (_how, status) => {
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    // the subject, derived: every read the shell makes on a card
    const discovery = consoleWorld()
    const opened = await at('/console')
    await waitFor(() => expect(opened.container.textContent).toContain('no cards waiting'))
    for (const [, , current] of siblingReads)
      await waitFor(() => expect(opened.container.textContent).toContain(current))
    const reads = [...new Set(discovery.calls.filter((u) => !u.includes('/session/')))].sort()
    expect(reads.length).toBeGreaterThanOrEqual(9)
    cleanup()
    vi.restoreAllMocks()

    for (const refused of reads) {
      let whoami = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
        const url = String(input)
        if (url.endsWith('/session/whoami')) {
          whoami += 1
          // the first load seats her; any re-check is never answered here
          return whoami === 1 ? Promise.resolve(jsonResponse(OPERATOR))
            : new Promise<Response>(() => {})
        }
        if (url === refused) return Promise.resolve(jsonResponse({ detail: SEAM }, status))
        return Promise.resolve(calmAnswer(url))
      })
      const view = await at('/console')
      // every OTHER panel has painted its answer, so this one has answered too
      await waitFor(() => expect(view.container.querySelector('.caseroom, .storm')).toBeTruthy())
      await act(async () => {})
      await act(async () => {})
      const leaf = refused.split('?')[0].split('/').pop()!
      const calmOf: Record<string, string[]> = {
        queue: ['no cards waiting'],
        notices: ['No notice has been drafted on this card yet.'],
        ...Object.fromEntries(siblingReads.map(([name, , current]) => [name, [current]])),
      }
      for (const calm of calmOf[leaf] ?? []) {
        expect(view.container.textContent, `${refused} answered ${status} and its panel `
          + 'showed its empty state').not.toContain(calm)
      }
      if (leaf === 'send-posture') {
        await waitFor(() => expect(sendsValue()?.textContent).toBe('could not read'))
      }
      if (leaf === 'serious-event') {
        await waitFor(() => {
          const seRow = screen.getByText('Serious-event mode').closest('.kv')
          expect(seRow?.querySelector('.v')?.textContent).toBe('could not read')
        })
      }
      cleanup()
      vi.restoreAllMocks()
    }
  }, 30000)
})


// ============================================================================
// ISSUE 1111 — THE SIGN-IN SAYS WHAT THE SERVER SAID. Under the latch
// (`SPINE_OIDC_REQUIRED` with a partial provider) the server refuses every
// password sign-in with a 503 and one plain sentence; the sign-in used to throw
// that sentence away, say "could not be sent. Please try again." and leave the
// closed door open. Every answer the login door can give, driven through the
// production router, and each row asserted whole.
// ============================================================================
/** The latch's refusal, as the server words it (`session.py::
 *  _OIDC_MISCONFIGURED`). ONE whole literal: `test_session_oidc.py` holds the
 *  server's constant EQUAL to it, so a server that rewords it fails there. */
const LATCH_REFUSAL = 'this deployment requires campus single sign-on, but its identity provider is not fully configured — sign-in is unavailable until an administrator completes it. No password fallback is offered while single sign-on is required, deliberately.'
/** The retirement, as the server words it (`session.py::_PASSWORD_RETIRED`),
 *  held to the server the same way. */
const RETIREMENT = 'the sandbox password retired when this campus crossed to its identity provider (T1, founder ruling C3-1c, 2026-08-13). Sign in at /api/console/session/oidc/start — the seat is the same; only the proof of who you are moved.'
/** The console's own routine status branches (issue 447 released S09/S10 wording):
 *  symbolic expectations keep the tests proving which branch rendered without
 *  pinning released routine copy. */
const CONSOLE_REFUSAL = Symbol('console-refusal')
const CONSOLE_ERROR = Symbol('console-error')
type ExpectedText = string | typeof CONSOLE_REFUSAL | typeof CONSOLE_ERROR
type ExpectedRefusal = readonly [string, ExpectedText, number]
const RETIRED_FALLBACK = 'This campus signs in through its identity provider.'
/** A fictional sentence carrying markup: it must reach her as text. */
const MARKUP = 'the fictional drill closed this door <b>on purpose</b> <img src=x onerror=alert(1)>'
/** A fictional rate refusal: a sentence on a status the console has no words for. */
const SLOWED = 'too many sign-ins from this fictional desk in one minute — wait, then try again'
/** A validation 422's LIST, the shape `app.py`'s handler gives. */
const LIST_DETAIL = [{ type: 'string_too_long', loc: ['body', 'handle'],
  msg: 'String should have at most 64 characters', input: 'x', ctx: { max_length: 64 } }]

/** The interactive things in the sign-in card, in order: what a mouse, Enter
 *  or Tab could still reach. A paragraph that takes focus only from script
 *  (`tabIndex={-1}`) is not one of them. */
const FORM = ['form', 'input#op-handle', 'input#op-password', 'button[type=submit]']
const CROSSING = ['a:Sign in with your campus account->/api/console/session/oidc/start']
function signInControls(): string[] {
  const card = document.querySelector('.signin')
  if (!card) return []
  return [...card.querySelectorAll(
    'form, input, button, a, select, textarea, [tabindex]:not([tabindex="-1"])',
  )].map((el) => el.tagName === 'INPUT' ? `input#${el.id}`
    : el.tagName === 'BUTTON' ? `button[type=${el.getAttribute('type') ?? ''}]`
    : el.tagName === 'A' ? `a:${el.textContent}->${el.getAttribute('href')}`
    : el.tagName.toLowerCase())
}

/** Every paragraph of the card's `.refused` class, as `[role, text, children]`:
 *  the children count is 0 for a sentence rendered as text. */
function refusals(): [string | null, string | null, number][] {
  return [...document.querySelectorAll('.signin .refused')].map(
    (p) => [p.getAttribute('role'), p.textContent, p.children.length])
}

/** Captured live S09 (401 refusal) and S10 (rejected-fetch generic failure)
 *  strings, read once from the rendered component so every issue 1111 test
 *  asserts exact string equality without hardcoding released prose. */
let consoleStatus: { refusal: string; error: string } | null = null
const VISIBLE_LETTER = /(?!\p{Default_Ignorable_Code_Point})\p{L}/u

async function ensureConsoleStatus(): Promise<{ refusal: string; error: string }> {
  if (consoleStatus) return consoleStatus
  const world = signInWorld([
    () => Promise.resolve(jsonResponse({ detail: 'sign-in refused' }, 401)),
    () => Promise.reject(new TypeError('Failed to fetch')),
  ])
  const view = await at('/console')
  try {
    await signIn()
    await answered(world, 1)
    const first = refusals()
    expect(first).toHaveLength(1)
    expect(first[0][0]).toBe('status')
    expect(first[0][2]).toBe(0)
    const refusal = first[0][1] ?? ''
    await signIn()
    await answered(world, 2)
    const second = refusals()
    expect(second).toHaveLength(1)
    expect(second[0][0]).toBe('status')
    expect(second[0][2]).toBe(0)
    const error = second[0][1] ?? ''
    for (const spoken of [refusal, error]) {
      expect(spoken).toMatch(VISIBLE_LETTER)
      expect(spoken).not.toMatch(/^\s*$/)
      expect(spoken).not.toBe('sign-in refused')
      expect(spoken).not.toContain('Failed to fetch')
      expect(spoken).not.toContain('[object Object]')
    }
    expect(refusal).not.toBe(error)
    consoleStatus = { refusal, error }
    return consoleStatus
  } finally {
    view.unmount()
    cleanup()
    vi.restoreAllMocks()
    window.history.replaceState({}, '', '/')
  }
}

/** Assert rendered refusal rows against exact server sentences or captured
 *  live S09/S10 strings without pinning released prose. */
function expectRefusals(
  actual: [string | null, string | null, number][],
  expected: readonly ExpectedRefusal[],
) {
  expect(actual).toHaveLength(expected.length)
  for (let i = 0; i < expected.length; i++) {
    const [role, text, children] = actual[i]
    const [wantRole, wantText, wantChildren] = expected[i]
    expect(role).toBe(wantRole)
    expect(children).toBe(wantChildren)
    if (typeof wantText === 'string') {
      expect(text).toBe(wantText)
    } else {
      if (!consoleStatus) {
        throw new Error('ensureConsoleStatus() must run before asserting CONSOLE_REFUSAL / CONSOLE_ERROR')
      }
      const want = wantText === CONSOLE_REFUSAL ? consoleStatus.refusal : consoleStatus.error
      expect(text).toBe(want)
    }
  }
}

/** Where her focus is, named. */
function focusIs(): string {
  const at = document.activeElement
  if (!at || at === document.body) return 'nowhere'
  if (at.matches('.signin button')) return 'the button'
  if (at.matches('.signin #op-handle')) return 'the handle field'
  if (at.matches('.signin [role="status"]')) return `the sentence: ${at.textContent}`
  if (at.matches('.signin [role="alert"]')) return 'the ended alert'
  if (at.matches('.signin a.fill')) return 'the campus link'
  if (at.matches('a[href^="tel:"]')) return `the telephone link ${at.getAttribute('href')}`
  return at.outerHTML.slice(0, 80)
}

/** A console signed out whose login door gives the answers the test hands
 *  it, in order. `ends`: she was seated, and her session ends (the first
 *  read is refused and the seam confirms), so the sign-in says so first. */
function signInWorld(answers: (() => Promise<Response>)[], { ends = false } = {}) {
  const world = { calls: [] as string[], seated: ends, ending: ends }
  let n = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    world.calls.push(url)
    if (url.endsWith('/session/login')) {
      return answers[n++]().then((r) => {
        if (r.ok) world.seated = true
        return r
      })
    }
    if (url.endsWith('/session/whoami')) {
      return Promise.resolve(world.seated
        ? jsonResponse(OPERATOR) : jsonResponse({ detail: SEAM }, 401))
    }
    if (world.ending && url.endsWith('/escalations')) {
      world.ending = false
      world.seated = false
      return Promise.resolve(jsonResponse({ detail: SEAM }, 401))
    }
    return Promise.resolve(calmAnswer(url))
  })
  return world
}

/** She types a fictional seat, puts focus on the submit button and presses it. */
async function signIn() {
  await waitFor(() =>
    expect(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' })).toBeTruthy())
  fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' }),
                   { target: { value: OPERATOR.handle } })
  fireEvent.change(screen.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }),
                   { target: { value: 'fictional-test-password' } })
  const button = signInPanel().getByRole('button', { name: /\S/ }) as HTMLButtonElement
  const idleLabel = button.textContent
  button.focus()
  fireEvent.click(button)
  expect(button.disabled).toBe(true)
  expect(button.textContent?.trim()).toBeTruthy()
  expect(button.textContent).not.toBe(idleLabel)
}

async function answered(world: { calls: string[] }, logins: number) {
  await waitFor(() => expect(world.calls.filter((u) => u.endsWith('/session/login')))
    .toHaveLength(logins))
  await waitFor(() => {
    const button = document.querySelector<HTMLButtonElement>('.signin button[type="submit"]')
    expect(button?.disabled ?? false).toBe(false)
  })
  await act(async () => {})
  await act(async () => {})
}

const whoamis = (world: { calls: string[] }) =>
  world.calls.filter((u) => u.endsWith('/session/whoami')).length

type Door = {
  answer: () => Promise<Response>
  said: ExpectedText[]
  controls: string[]
  focus: string
  seated?: true
}
const sentence = (s: string) => `the sentence: ${s}`
const LOGIN_DOOR: [string, Door][] = [
  ['200 signs her in, and the whoami refresh follows',
   { answer: () => Promise.resolve(jsonResponse(OPERATOR)),
     said: [], controls: [], focus: 'nowhere', seated: true }],
  ['401: the console\'s own anti-oracle sentence, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: 'sign-in refused' }, 401)),
     said: [CONSOLE_REFUSAL], controls: FORM, focus: 'the button' }],
  ['410 with the server\'s sentence: that sentence, the crossing, no form',
   { answer: () => Promise.resolve(jsonResponse({ detail: RETIREMENT }, 410)),
     said: [RETIREMENT], controls: CROSSING, focus: 'the campus link' }],
  ['410 with a body that is not JSON: its fallback, the crossing, no form',
   { answer: () => Promise.resolve(new Response('<html>gone</html>',
       { status: 410, headers: { 'Content-Type': 'text/html' } })),
     said: [RETIRED_FALLBACK], controls: CROSSING, focus: 'the campus link' }],
  ['503 with the server\'s sentence: that sentence, no form, no crossing, focus on it',
   { answer: () => Promise.resolve(jsonResponse({ detail: LATCH_REFUSAL }, 503)),
     said: [LATCH_REFUSAL], controls: [], focus: sentence(LATCH_REFUSAL) }],
  ['503 with a sentence holding markup: rendered as text',
   { answer: () => Promise.resolve(jsonResponse({ detail: MARKUP }, 503)),
     said: [MARKUP], controls: [], focus: sentence(MARKUP) }],
  ['503 with an HTML body: the generic failure, the form stays',
   { answer: () => Promise.resolve(new Response('<html><b>Service Unavailable</b></html>',
       { status: 503, headers: { 'Content-Type': 'text/html' } })),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with a list detail: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: LIST_DETAIL }, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with an empty detail: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: '' }, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with a spaces-only detail: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: '   ' }, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with an invisible-only detail: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: '​  ' }, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with JSON null: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse(null, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['503 with a bare JSON string: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse(LATCH_REFUSAL, 503)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['422 with a list detail: the generic failure, the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: LIST_DETAIL }, 422)),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['429 with a string detail: that sentence, and the form stays',
   { answer: () => Promise.resolve(jsonResponse({ detail: SLOWED }, 429)),
     said: [SLOWED], controls: FORM, focus: 'the button' }],
  ['500 with a text body: the generic failure, the form stays',
   { answer: () => Promise.resolve(new Response('Internal Server Error', { status: 500 })),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
  ['a fetch that rejects: the generic failure, the form stays',
   { answer: () => Promise.reject(new TypeError('Failed to fetch')),
     said: [CONSOLE_ERROR], controls: FORM, focus: 'the button' }],
]

describe('issue 1111 — the sign-in says what the server said', () => {
  beforeAll(ensureConsoleStatus)
  afterEach(() => window.history.replaceState({}, '', '/'))

  it('expectRefusals distinguishes CONSOLE_REFUSAL from CONSOLE_ERROR and rejects invisible-only or raw details', () => {
    const status = consoleStatus!
    expect('\u3164').not.toMatch(VISIBLE_LETTER)
    expect('\u115f').not.toMatch(VISIBLE_LETTER)
    expect('\uffa0').not.toMatch(VISIBLE_LETTER)
    expect('a').toMatch(VISIBLE_LETTER)
    expect(() => expectRefusals([['status', '\u3164', 0]], [['status', CONSOLE_ERROR, 0]])).toThrow()
    expect(() => expectRefusals([['status', '\u200b', 0]], [['status', CONSOLE_ERROR, 0]])).toThrow()
    expect(() => expectRefusals([['status', 'Failed to fetch', 0]], [['status', CONSOLE_ERROR, 0]])).toThrow()
    expect(() => expectRefusals([['status', status.refusal, 0]], [['status', CONSOLE_ERROR, 0]])).toThrow()
    expect(() => expectRefusals([['status', status.error, 0]], [['status', CONSOLE_REFUSAL, 0]])).toThrow()
  })

  it.each(LOGIN_DOOR)('%s', async (_row, door) => {
    const world = signInWorld([door.answer])
    const view = await at('/console')
    await signIn()
    await answered(world, 1)
    if (door.seated) {
      await waitFor(() => expect(view.container.querySelector('.console .mast .meta')!
        .textContent).toBe(OPERATOR.seat))
    }
    expectRefusals(refusals(), door.said.map((s) => ['status', s, 0] as const))
    expect({
      controls: signInControls(),
      focus: focusIs(),
      whoami: whoamis(world),
      card: document.querySelector('.signin') !== null,
    }).toEqual({
      controls: door.controls,
      focus: door.focus,
      // the refresh that follows a sign-in is the ONLY second whoami: no
      // refusal calls `onSignedIn`
      whoami: door.seated ? 2 : 1,
      card: !door.seated,
    })
  })

  it('no earlier answer\'s words stand beside the next, or while it is sent', async () => {
    const held = [deferredRead(), deferredRead(), deferredRead(), deferredRead()]
    const world = signInWorld(held.map((d) => () => d.promise))
    const view = await at('/console')
    const steps: [() => void, ExpectedRefusal[]][] = [
      [() => held[0].resolve(jsonResponse({ detail: SLOWED }, 429)), [['status', SLOWED, 0]]],
      [() => held[1].resolve(jsonResponse({ detail: 'sign-in refused' }, 401)),
       [['status', CONSOLE_REFUSAL, 0]]],
      [() => held[2].reject(new TypeError('Failed to fetch')), [['status', CONSOLE_ERROR, 0]]],
      [() => held[3].resolve(jsonResponse(OPERATOR)), []],
    ]
    const seen: (string | null)[] = []
    for (const [i, [land, said]] of steps.entries()) {
      await signIn()
      expect(refusals()).toEqual([])
      await act(async () => land())
      await answered(world, i + 1)
      const now = refusals()
      expectRefusals(now, said)
      seen.push(now[0]?.[1] ?? null)
    }
    expect(seen[1]).not.toBe(seen[2])
    await waitFor(() => expect(view.container.querySelector('.console .mast .meta')!
      .textContent).toBe(OPERATOR.seat))
    expect(whoamis(world)).toBe(2)
  })

  it('non-sentence 503 answers use the exact same generic failure as a rejected fetch, distinct from 401',
     async () => {
    const world = signInWorld([
      () => Promise.reject(new TypeError('Failed to fetch')),
      () => Promise.resolve(jsonResponse({ detail: '' }, 503)),
      () => Promise.resolve(jsonResponse({ detail: LIST_DETAIL }, 503)),
      () => Promise.resolve(jsonResponse({ detail: 'sign-in refused' }, 401)),
    ])
    await at('/console')
    const shown: string[] = []
    for (let i = 1; i <= 4; i++) {
      await signIn()
      await answered(world, i)
      const now = refusals()
      expect(now).toHaveLength(1)
      expect(now[0][0]).toBe('status')
      shown.push(now[0][1] ?? '')
    }
    expect(shown[1]).toBe(shown[0])
    expect(shown[2]).toBe(shown[0])
    expect(shown[3]).not.toBe(shown[0])
  })

  it('she went to the safety line\'s telephone link while it was sent: her focus stays there',
     async () => {
    const held = deferredRead()
    const world = signInWorld([() => held.promise])
    await at('/console')
    await signIn()
    const phone = screen.getByRole('note', { name: 'Emergency guidance' })
      .querySelector<HTMLAnchorElement>('a[href="tel:555-0199"]')!
    phone.focus()
    expect(focusIs()).toBe('the telephone link tel:555-0199')
    await act(async () => held.resolve(jsonResponse({ detail: LATCH_REFUSAL }, 503)))
    await answered(world, 1)
    expect(refusals()).toEqual([['status', LATCH_REFUSAL, 0]])
    expect(signInControls()).toEqual([])
    expect(focusIs()).toBe('the telephone link tel:555-0199')
  })

  it('focus she left INSIDE the card (on the ended alert) moves to the latch\'s sentence',
     async () => {
    const held = deferredRead()
    const world = signInWorld([() => held.promise], { ends: true })
    const view = await at('/console')
    await expectSessionEnded(view.container)
    await signIn()
    screen.getByRole('alert').focus()
    expect(focusIs()).toBe('the ended alert')
    await act(async () => held.resolve(jsonResponse({ detail: LATCH_REFUSAL }, 503)))
    await answered(world, 1)
    expect(refusals()).toEqual([
      ['alert', 'no operator signed in', 0], ['status', LATCH_REFUSAL, 0]])
    expect(signInControls()).toEqual([])
    expect(focusIs()).toBe(sentence(LATCH_REFUSAL))
  })

  it.each([
    ['the latch\'s 503', LATCH_REFUSAL, 503, [], sentence(LATCH_REFUSAL)],
    ['a 429', SLOWED, 429, FORM, 'the button'],
  ] as const)('%s lands after her session ended: both are said, the ended alert first',
              async (_how, detail, status, controls, focus) => {
    const world = signInWorld(
      [() => Promise.resolve(jsonResponse({ detail }, status))], { ends: true })
    const view = await at('/console')
    await expectSessionEnded(view.container)
    await signIn()
    await answered(world, 1)
    expect(refusals()).toEqual([
      ['alert', 'no operator signed in', 0], ['status', detail, 0]])
    expect(signInControls()).toEqual(controls)
    expect(focusIs()).toBe(focus)
    expect(whoamis(world)).toBe(2)
  })
})


// ============================================================================
// ATTACK ON ISSUE 1111, round one (head 9149b9b8). A BLOCKING defect fails
// plainly here; the witnesses at the end pass on the head and hold a rule the
// change claims that its own tests would let go.
// ============================================================================
/** Details made only of characters Unicode names DEFAULT-IGNORABLE, which a
 *  page renders as nothing. HANGUL FILLER (U+3164) is a letter by category,
 *  and the variation selector (U+FE0F) and the grapheme joiner (U+034F) are
 *  marks, so `hasVisibleCharacter` counts each as visible. */
const IGNORABLE_ONLY: [string, string][] = [
  ['HANGUL FILLER', 'ㅤ'],
  ['a variation selector and a grapheme joiner', '️͏'],
  ['HANGUL FILLER between spaces', ' ㅤ '],
]

describe('attack on issue 1111: an answer with no words never stands as a sentence', () => {
  beforeAll(ensureConsoleStatus)
  afterEach(() => window.history.replaceState({}, '', '/'))

  // The change claims: an empty or invisible-only detail keeps main's generic
  // failure, and the form stays. A detail she cannot see, on a 503, left her a
  // card with a blank sentence, focus on it, and no form and no link.
  it.each([
    ...IGNORABLE_ONLY.map(([name, detail]) => [`503, ${name}`, 503, detail] as const),
    ['429, HANGUL FILLER', 429, 'ㅤ'] as const,
  ])('%s: the generic failure, the form stays', async (_row, status, detail) => {
    const world = signInWorld([() => Promise.resolve(jsonResponse({ detail }, status))])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expectRefusals(refusals(), [['status', CONSOLE_ERROR, 0]])
    expect({ controls: signInControls(), focus: focusIs() }).toEqual({
      controls: FORM, focus: 'the button' })
  })
})

describe('attack on issue 1111: the latch opened while her console stayed open', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  // The latch's own sentence says sign-in is unavailable UNTIL an administrator
  // completes the configuration. She calls the administrator, the
  // administrator completes it (the door's next answer signs her in), and she
  // comes back to this tab. The card must still offer her some way to reach
  // the door: on the head it offers nothing, and keeps saying sign-in is
  // unavailable, until a browser reload nobody tells her about.
  it('the administrator completed it and she came back to the tab: the sign-in offers her a way in',
     async () => {
    const world = signInWorld([
      () => Promise.resolve(jsonResponse({ detail: LATCH_REFUSAL }, 503)),
      () => Promise.resolve(jsonResponse(OPERATOR)),
    ])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect(refusals()).toEqual([['status', LATCH_REFUSAL, 0]])
    await act(async () => {
      window.dispatchEvent(new Event('focus'))
      document.dispatchEvent(new Event('visibilitychange'))
    })
    await act(async () => {})
    expect(signInControls(), 'the configuration is complete and the door would '
      + 'sign her in, but nothing in the sign-in card can reach it').not.toEqual([])
  })
})

/** A fictional sentence from something in front of the door. */
const GATEWAY = 'the fictional gateway in front of this desk is restarting — wait a minute, then try again'

describe('attack on issue 1111: witnesses that pass on the head', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  // The change claims: on any status other than the 503 that carries a
  // sentence, the form stays. Its table holds that for the 429 alone, so a
  // build that withdrew the form on every 5xx, or on every status but the 429,
  // still passed every one of them.
  it.each([[500], [502], [504], [400], [403]])(
    '%s with a string detail: that sentence, and the form stays', async (status) => {
    const world = signInWorld([() => Promise.resolve(jsonResponse({ detail: GATEWAY }, status))])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect({ said: refusals(), controls: signInControls(), focus: focusIs() }).toEqual({
      said: [['status', GATEWAY, 0]], controls: FORM, focus: 'the button' })
  })
})


// ============================================================================
// ISSUE 1111, ROUND TWO — the cure of the two findings above.
// ============================================================================
/** Every code point of one Unicode class, read from the engine's own property
 *  tables: all of them in the Basic Multilingual Plane, and the first and last
 *  of each supplementary plane that has any (the supplementary planes hold
 *  hundreds of thousands of unassigned and private-use points). `within`
 *  narrows to one block's range. */
function membersOf(property: RegExp, within: [number, number] = [0, 0x10ffff]): number[] {
  const out: number[] = []
  for (let plane = 0; plane <= 16; plane++) {
    const lo = Math.max(plane * 0x10000, within[0])
    const hi = Math.min(plane * 0x10000 + 0xffff, within[1])
    const found: number[] = []
    for (let cp = lo; cp <= hi; cp++) {
      if (property.test(String.fromCodePoint(cp))) found.push(cp)
    }
    if (plane === 0) out.push(...found)
    else if (found.length) out.push(found[0], found[found.length - 1])
  }
  return out
}
/** One string of code points. Surrogates are placed LOW first, so no high one
 *  is ever followed by a low one and every surrogate stays alone. */
function stringOf(points: number[]): string {
  const lone = (cp: number) => cp >= 0xd800 && cp <= 0xdfff
  const lows = points.filter((cp) => cp >= 0xdc00 && cp <= 0xdfff)
  const highs = points.filter((cp) => cp >= 0xd800 && cp <= 0xdbff)
  return [...lows, ...highs].map((cp) => String.fromCharCode(cp)).join('')
    + points.filter((cp) => !lone(cp)).map((cp) => String.fromCodePoint(cp)).join('')
}
const DI = /\p{Default_Ignorable_Code_Point}/u
/** The kinds of "no words", each read from Unicode's own properties: one row
 *  per general category that puts nothing on the page by itself, the
 *  default-ignorables block by block, every default-ignorable, and mixtures. */
const NO_WORDS: [string, number[]][] = [
  ['every control (Cc)', membersOf(/\p{Cc}/u)],
  ['every format character (Cf)', membersOf(/\p{Cf}/u)],
  ['every unassigned code point (Cn)', membersOf(/\p{Cn}/u)],
  ['every private-use code point (Co)', membersOf(/\p{Co}/u)],
  ['every surrogate, each alone (Cs)', membersOf(/\p{Cs}/u)],
  ['every space separator (Zs)', membersOf(/\p{Zs}/u)],
  ['every line separator (Zl)', membersOf(/\p{Zl}/u)],
  ['every paragraph separator (Zp)', membersOf(/\p{Zp}/u)],
  ['every nonspacing mark, alone (Mn)', membersOf(/\p{Mn}/u)],
  ['every spacing mark, alone (Mc)', membersOf(/\p{Mc}/u)],
  ['every enclosing mark, alone (Me)', membersOf(/\p{Me}/u)],
  ['default-ignorables of Combining Diacritical Marks', membersOf(DI, [0x0300, 0x036f])],
  ['default-ignorables of Hangul Jamo', membersOf(DI, [0x1100, 0x11ff])],
  ['default-ignorables of Khmer', membersOf(DI, [0x1780, 0x17ff])],
  ['default-ignorables of Mongolian', membersOf(DI, [0x1800, 0x18af])],
  ['default-ignorables of General Punctuation', membersOf(DI, [0x2000, 0x206f])],
  ['default-ignorables of Hangul Compatibility Jamo', membersOf(DI, [0x3130, 0x318f])],
  ['default-ignorables of Variation Selectors', membersOf(DI, [0xfe00, 0xfe0f])],
  ['default-ignorables of Arabic Presentation Forms-B', membersOf(DI, [0xfe70, 0xfeff])],
  ['default-ignorables of Halfwidth and Fullwidth Forms', membersOf(DI, [0xff00, 0xffef])],
  ['default-ignorables of Tags', membersOf(DI, [0xe0000, 0xe007f])],
  ['default-ignorables of Variation Selectors Supplement', membersOf(DI, [0xe0100, 0xe01ef])],
  ['every default-ignorable', membersOf(DI)],
  ['a mark on a Hangul filler', [0x3164, 0x0301]],
  ['one of each kind, mixed', [0x0007, 0x200b, 0x0378, 0xe000, 0xdc00, 0x3000, 0x2028,
    0x2029, 0x0301, 0x0903, 0x20dd, 0x3164, 0xfe0f, 0x115f, 0xffa0, 0x034f]],
  ['spaces, fillers and selectors, as a server might pad them',
   [0x20, 0x3164, 0x20, 0xfe0f, 0x034f, 0xa0, 0x2060, 0x3000]],
]

describe('issue 1111, round two — a detail of nothing that shows is no sentence', () => {
  beforeAll(ensureConsoleStatus)
  afterEach(() => window.history.replaceState({}, '', '/'))

  it('every kind of "no words" is read from the properties, and none is empty', () => {
    expect(NO_WORDS.filter(([, points]) => points.length === 0).map(([kind]) => kind))
      .toEqual([])
    expect(new Set(NO_WORDS.map(([kind]) => kind)).size).toBe(NO_WORDS.length)
  })

  it.each(NO_WORDS.flatMap(([kind, points]) =>
    [503, 429].map((status) => [`${status}, ${kind}`, status, stringOf(points)] as const)))(
    '%s: the generic failure, and the form stays', async (_row, status, detail) => {
      const world = signInWorld([() => Promise.resolve(jsonResponse({ detail }, status))])
      await at('/console')
      await signIn()
      await answered(world, 1)
      expectRefusals(refusals(), [['status', CONSOLE_ERROR, 0]])
      expect({ controls: signInControls(), focus: focusIs() }).toEqual({
        controls: FORM, focus: 'the button' })
    })

  // The other side of the line: words among the invisibles are still said.
  const WORDED = 'the fictional door is closed​ — café ㅤstaff, see the administrator️'
  it.each([
    [503, [], sentence(WORDED)],
    [429, FORM, 'the button'],
  ] as const)('%s with words among marks and ignorables: those words are said', async (status, controls, focus) => {
    const world = signInWorld([() => Promise.resolve(jsonResponse({ detail: WORDED }, status))])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect({ said: refusals(), controls: signInControls(), focus: focusIs() }).toEqual({
      said: [['status', WORDED, 0]], controls, focus })
  })
})

describe('issue 1111, round two — letters alone are words', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  // Every other worded detail in these tables also carries punctuation, which
  // shows by itself; this one is letters and spaces only, so a predicate that
  // stopped counting letters as showing is caught.
  const LETTERS = 'the fictional door is closed for now'
  it.each([
    [503, [], sentence(LETTERS)],
    [429, FORM, 'the button'],
  ] as const)('%s with letters and spaces only: those words are said', async (status, controls, focus) => {
    const world = signInWorld([() => Promise.resolve(jsonResponse({ detail: LETTERS }, status))])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect({ said: refusals(), controls: signInControls(), focus: focusIs() }).toEqual({
      said: [['status', LETTERS, 0]], controls, focus })
  })
})

/** She comes back to the tab: the window's focus, then the document visible. */
async function backToTheTab() {
  await act(async () => {
    window.dispatchEvent(new Event('focus'))
    document.dispatchEvent(new Event('visibilitychange'))
  })
  await act(async () => {})
}
const LATCH_503 = () => Promise.resolve(jsonResponse({ detail: LATCH_REFUSAL }, 503))

describe('issue 1111, round two — the closed door is asked again when she comes back', () => {
  beforeAll(ensureConsoleStatus)
  afterEach(() => window.history.replaceState({}, '', '/'))

  it('the door still closed: coming back sends nothing, her press is told again and closed again',
     async () => {
    const world = signInWorld([LATCH_503, LATCH_503])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect(focusIs()).toBe(sentence(LATCH_REFUSAL))
    const before = world.calls.length
    await backToTheTab()
    expect({ said: refusals(), controls: signInControls(), focus: focusIs(),
             sent: world.calls.length - before })
      .toEqual({ said: [], controls: FORM, focus: 'the handle field', sent: 0 })
    await backToTheTab()
    expect(world.calls.length - before).toBe(0)
    await signIn()
    await answered(world, 2)
    expect({ said: refusals(), controls: signInControls(), focus: focusIs() }).toEqual({
      said: [['status', LATCH_REFUSAL, 0]], controls: [], focus: sentence(LATCH_REFUSAL) })
    const again = world.calls.length
    await backToTheTab()
    expect(signInControls()).toEqual(FORM)
    expect(world.calls.length - again).toBe(0)
    expect(world.calls.filter((u) => u.endsWith('/session/login'))).toHaveLength(2)
    expect(whoamis(world)).toBe(1)
  })

  it('the door opened while she was away: her press signs her in', async () => {
    const world = signInWorld([LATCH_503, () => Promise.resolve(jsonResponse(OPERATOR))])
    const view = await at('/console')
    await signIn()
    await answered(world, 1)
    await backToTheTab()
    await signIn()
    await answered(world, 2)
    await waitFor(() => expect(view.container.querySelector('.console .mast .meta')!
      .textContent).toBe(OPERATOR.seat))
    expect(document.querySelector('.signin')).toBeNull()
    expect(whoamis(world)).toBe(2)
  })

  it.each([
    ['on the sentence, in the card', () => screen.getByRole('status').focus(), 'the handle field'],
    ['nowhere', () => (document.activeElement as HTMLElement | null)?.blur(), 'the handle field'],
    ['on the safety line\'s telephone link',
     () => screen.getByRole('note', { name: 'Emergency guidance' })
       .querySelector<HTMLAnchorElement>('a[href="tel:555-0199"]')!.focus(),
     'the telephone link tel:555-0199'],
  ] as const)('her focus %s when she comes back: it ends where the row says',
                async (_where, put, focus) => {
    const world = signInWorld([LATCH_503])
    await at('/console')
    await signIn()
    await answered(world, 1)
    put()
    await backToTheTab()
    expect({ controls: signInControls(), focus: focusIs() }).toEqual({ controls: FORM, focus })
  })

  it.each([
    ['the window\'s focus', () => window.dispatchEvent(new Event('focus'))],
    ['the document becoming visible', () => document.dispatchEvent(new Event('visibilitychange'))],
  ] as const)('%s alone brings the form back, and sends nothing', async (_event, fire) => {
    const world = signInWorld([LATCH_503])
    await at('/console')
    await signIn()
    await answered(world, 1)
    const before = world.calls.length
    await act(async () => { fire() })
    expect({ said: refusals(), controls: signInControls(), sent: world.calls.length - before })
      .toEqual({ said: [], controls: FORM, sent: 0 })
  })

  it('leaving the tab (the document hidden) reopens nothing', async () => {
    const world = signInWorld([LATCH_503])
    await at('/console')
    await signIn()
    await answered(world, 1)
    const was = Object.getOwnPropertyDescriptor(document, 'visibilityState')
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    try {
      await act(async () => { document.dispatchEvent(new Event('visibilitychange')) })
      expect({ said: refusals(), controls: signInControls() })
        .toEqual({ said: [['status', LATCH_REFUSAL, 0]], controls: [] })
    } finally {
      if (was) Object.defineProperty(document, 'visibilityState', was)
      else delete (document as unknown as Record<string, unknown>).visibilityState
    }
  })

  it.each([
    ['a 429 with a sentence', () => Promise.resolve(jsonResponse({ detail: SLOWED }, 429)),
     [['status', SLOWED, 0]] as ExpectedRefusal[], FORM],
    ['a 401', () => Promise.resolve(jsonResponse({ detail: 'sign-in refused' }, 401)),
     [['status', CONSOLE_REFUSAL, 0]] as ExpectedRefusal[], FORM],
    ['a 500 with a text body', () => Promise.resolve(new Response('Internal Server Error', { status: 500 })),
     [['status', CONSOLE_ERROR, 0]] as ExpectedRefusal[], FORM],
    ['a 410 with the server\'s sentence', () => Promise.resolve(jsonResponse({ detail: RETIREMENT }, 410)),
     [['status', RETIREMENT, 0]] as ExpectedRefusal[], CROSSING],
  ] as const)('%s: coming back to the tab changes nothing and sends nothing',
              async (_row, answer, said, controls) => {
    const world = signInWorld([answer])
    await at('/console')
    await signIn()
    await answered(world, 1)
    const beforeRefusals = refusals()
    expectRefusals(beforeRefusals, said)
    const focus = focusIs()
    const before = world.calls.length
    await backToTheTab()
    expect({ said: refusals(), controls: signInControls(), focus: focusIs(),
             sent: world.calls.length - before })
      .toEqual({ said: beforeRefusals, controls, focus, sent: 0 })
  })

  /** The `focus` and `visibilitychange` listeners standing on the window and
   *  the document: every add since this call, less the matching removes. */
  function listenerCount() {
    const targets = [window, document].map((on) =>
      [vi.spyOn(on, 'addEventListener'), vi.spyOn(on, 'removeEventListener')] as const)
    const standing = (type: string) => targets.reduce((n, [add, remove]) => {
      const removed = remove.mock.calls.filter(([t]) => t === type).map(([, fn]) => fn)
      return n + add.mock.calls.filter(([t]) => t === type).filter(([, fn]) => {
        const at = removed.indexOf(fn)
        if (at !== -1) removed.splice(at, 1)
        return at === -1
      }).length
    }, 0)
    return () => ({ focus: standing('focus'), visibilitychange: standing('visibilitychange') })
  }

  it('no listener outlives a closed card: removed on reopening, on unmount, and once she is in',
     async () => {
    const count = listenerCount()
    const world = signInWorld([LATCH_503, LATCH_503, () => Promise.resolve(jsonResponse(OPERATOR))])
    const view = await at('/console')
    const resting = count()
    await signIn()
    await answered(world, 1)
    const closedOnce = count()
    await backToTheTab()
    const reopened = count()
    await signIn()
    await answered(world, 2)
    const closedTwice = count()
    await backToTheTab()
    await signIn()
    await answered(world, 3)
    await waitFor(() => expect(view.container.querySelector('.console .mast .meta')!
      .textContent).toBe(OPERATOR.seat))
    const seated = count()
    view.unmount()
    const gone = count()
    expect({ resting, closedOnce, reopened, closedTwice, seated, gone }).toEqual({
      resting,
      closedOnce: { focus: resting.focus + 1, visibilitychange: resting.visibilitychange + 1 },
      reopened: resting,
      closedTwice: { focus: resting.focus + 1, visibilitychange: resting.visibilitychange + 1 },
      // the shell's own pair for a seated session, and nothing of the card's
      seated: { focus: resting.focus + 1, visibilitychange: resting.visibilitychange + 1 },
      gone: { focus: 0, visibilitychange: 0 },
    })
  })

  it('a card closed and then unmounted leaves no listener behind', async () => {
    const count = listenerCount()
    const world = signInWorld([LATCH_503])
    const view = await at('/console')
    const resting = count()
    await signIn()
    await answered(world, 1)
    expect(count()).toEqual(
      { focus: resting.focus + 1, visibilitychange: resting.visibilitychange + 1 })
    view.unmount()
    expect(count()).toEqual({ focus: 0, visibilitychange: 0 })
  })
})


// ============================================================================
// ATTACK ON ISSUE 1111, round two (head a1c44520): witnesses that pass on the
// head. The change says a detail SHOWS when it holds one character outside
// the C, Z and M classes and the default-ignorables. Every worded detail in
// its tables holds Latin letters, so a judgment that counted only ASCII
// letters, or no digits, or no symbols, still passed every one of them.
// ============================================================================
const SAID_IN_ANY_SCRIPT: [string, string][] = [
  ['Greek', 'η πόρτα είναι κλειστή'],
  ['Arabic', 'الباب مغلق الآن'],
  ['Devanagari', 'द्वार अभी बंद है'],
  ['Japanese', '扉は閉まっています'],
  ['digits alone', '503'],
  ['an emoji alone', '⚠️'],
]

describe('attack on issue 1111 round two: witnesses that pass on the head', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  it.each(SAID_IN_ANY_SCRIPT.flatMap(([how, detail]) => [
    [`503, ${how}`, 503, detail, [] as string[], sentence(detail)] as const,
    [`429, ${how}`, 429, detail, FORM, 'the button'] as const,
  ]))('%s: the detail is said', async (_row, status, detail, controls, focus) => {
    const world = signInWorld([() => Promise.resolve(jsonResponse({ detail }, status))])
    await at('/console')
    await signIn()
    await answered(world, 1)
    expect({ said: refusals(), controls: signInControls(), focus: focusIs() }).toEqual({
      said: [['status', detail, 0]], controls, focus })
  })
})

describe('PANEL-SITTING-1 — Storm card navigation stays in-shell and preserves SeatMemoryScope', () => {
  afterEach(() => {
    vi.useRealTimers()
    window.history.replaceState({}, '', '/')
  })

  it('opens and switches cards via pushState/popstate without remounting SeatMemoryScope or losing drafts and in-flight locks',
    async () => {
      const CARD_1 = '11111111-2222-4333-8444-555555555601'
      const CARD_2 = '11111111-2222-4333-8444-555555555602'
      const NOTICE_1 = 'aaaaaaaa-0000-4000-8000-000000000601'
      const NOTICE_2 = 'aaaaaaaa-0000-4000-8000-000000000602'
      const AT = '2026-12-15T10:00:00.000Z'

      let whoamiCalls = 0
      const freezePosts: string[] = []
      const neverSettleFreeze = new Promise<Response>(() => {})
      const noticeFor = (noticeId: string, body: string) => ({
        notice_id: noticeId,
        state: 'draft',
        owner_ref: 'ops-lead',
        urgency: 'urgent',
        harm_correction: false,
        expiry: '2026-12-16T10:00:00.000Z',
        approval: null,
        recipient_count: 12,
        deliveries: [],
        confession: null,
        words: { source: 'notice_columns', body, refusal: null, instruction: null },
      })
      const emptyHolds = (cardId: string) => ({
        card_id: cardId,
        overlay: 'none',
        live_overlays: [],
        unserved: [],
        in_flight: [],
        open_tasks: [],
        correction_holds: [],
        rest_holds: [],
        sms_only: false,
        attempt_open: false,
      })
      const emptyLedger = (cardId: string) => ({
        card_id: cardId,
        entries: [],
        chain: {
          entries: 0,
          breaks: 0,
          first_break: null,
          at: AT,
          checked: ['canonical', 'chain'],
          unchecked: ['merkle', 'timestamp', 'coverage'],
        },
      })

      vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
        const url = String(input)
        if (url.endsWith('/session/whoami')) {
          whoamiCalls += 1
          return Promise.resolve(jsonResponse(OPERATOR))
        }
        if (init?.method === 'POST' && url.endsWith('/send-posture/freeze')) {
          freezePosts.push(url)
          return neverSettleFreeze
        }
        if (url.endsWith('/send-posture/serious-event')) {
          return Promise.resolve(jsonResponse({
            active: false,
            campus_wide_active: false,
            automation_suspended: false,
            episodes: [],
            this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
          }))
        }
        if (url.endsWith('/beat-alarm')) {
          return Promise.resolve(jsonResponse({
            page_id: null,
            raised_at: null,
            delivery: null,
            seat_ref: null,
            hold_scope: null,
            acknowledged_by: null,
            acknowledged_at: null,
            observer_looked_at: null,
          }))
        }
        if (url.endsWith('/send-posture')) {
          return Promise.resolve(jsonResponse({
            sends_open: true,
            frozen_for_campus: false,
            thrown_by: null,
            reason: null,
            at: null,
            last_beat_at: null,
            campus_episode: null,
          }))
        }
        if (url.endsWith('/queue')) {
          return Promise.resolve(jsonResponse({
            rows: [
              {
                card_id: CARD_1, base: 'triage_review', resolve: 'none', protect: 'none', overlay: 'none',
                stale_pending: false, report_id: 'r-601', source_channel: 'member_web',
                verification_tier: 'unverified', intake_priority: 'normal', intake_rank: 3,
                received_at: AT, occurred_at: null, content_withheld: false,
                content_text: 'north walkway fixture flickering', assist_state: 'understood',
                floored: false, card_created_at: AT, content_shredded: false, report_count: 1,
              },
              {
                card_id: CARD_2, base: 'triage_review', resolve: 'none', protect: 'none', overlay: 'none',
                stale_pending: false, report_id: 'r-602', source_channel: 'member_web',
                verification_tier: 'unverified', intake_priority: 'normal', intake_rank: 3,
                received_at: AT, occurred_at: null, content_withheld: false,
                content_text: 'south ramp ice patch reported', assist_state: 'understood',
                floored: false, card_created_at: AT, content_shredded: false, report_count: 1,
              },
            ],
            total: 2,
            backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
            assist_banner: null,
          }))
        }
        if (url.endsWith('/escalations')) return Promise.resolve(jsonResponse({ escalations: [] }))
        if (url.endsWith('/quarantine')) return Promise.resolve(jsonResponse({ quarantined: [] }))
        if (url.endsWith('/dispatch')) {
          return Promise.resolve(jsonResponse({ pages: [], assignments: [], follow_ups: [] }))
        }
        if (url.endsWith('/record-requests')) {
          return Promise.resolve(jsonResponse({ detail: 'this seat holds no shield role' }, 403))
        }
        if (url.endsWith('/appeals')) return Promise.resolve(jsonResponse({ appeals: [] }))
        if (url.endsWith(`/cards/${CARD_1}/notices`)) {
          return Promise.resolve(jsonResponse({
            card_id: CARD_1,
            notices: [noticeFor(NOTICE_1, 'Card one advisory words.')],
          }))
        }
        if (url.endsWith(`/cards/${CARD_2}/notices`)) {
          return Promise.resolve(jsonResponse({
            card_id: CARD_2,
            notices: [noticeFor(NOTICE_2, 'Card two advisory words.')],
          }))
        }
        if (url.endsWith(`/cards/${CARD_1}/holds`)) return Promise.resolve(jsonResponse(emptyHolds(CARD_1)))
        if (url.endsWith(`/cards/${CARD_2}/holds`)) return Promise.resolve(jsonResponse(emptyHolds(CARD_2)))
        if (url.endsWith(`/cards/${CARD_1}/ledger`)) return Promise.resolve(jsonResponse(emptyLedger(CARD_1)))
        if (url.endsWith(`/cards/${CARD_2}/ledger`)) return Promise.resolve(jsonResponse(emptyLedger(CARD_2)))
        if (url.endsWith('/late-disposition')) return Promise.resolve(jsonResponse({ detail: 'not applicable' }, 404))
        return Promise.resolve(jsonResponse({ detail: `unhandled ${url}` }, 404))
      })

      window.history.replaceState({}, '', '/console')
      const { container } = await at('/console')

      const link1 = await screen.findByRole('link', { name: `Open card ${CARD_1}` })
      const link2 = screen.getByRole('link', { name: `Open card ${CARD_2}` })
      expect(container.querySelector('section.caseroom')).toBeNull()

      // 1. Seed an unsent draft in Dispatch's assign card field AND start an in-flight FreezeSwitch lock
      const assignCard = await screen.findByLabelText('The card to assign, by its id')
      fireEvent.change(assignCard, { target: { value: 'Unsent assign draft across card switch' } })

      const cover = await screen.findByRole('button', { name: 'Lift the cover' })
      fireEvent.click(cover)
      const freezeInput = screen.getByLabelText('Why this campus stops, in your words') as HTMLInputElement
      fireEvent.change(freezeInput, { target: { value: 'In-flight freeze reason' } })
      const freezeBtn = screen.getByRole('button', { name: /Hold to stop every send/ }) as HTMLButtonElement
      expect(freezeBtn.disabled).toBe(false)

      vi.useFakeTimers()
      fireEvent.pointerDown(freezeBtn)
      act(() => { vi.advanceTimersByTime(FREEZE_HOLD_MS) })
      vi.useRealTimers()
      await waitFor(() => expect(freezePosts).toHaveLength(1))
      expect(freezeBtn.disabled).toBe(true)

      const pushSpy = vi.spyOn(window.history, 'pushState')

      // 2. Unmodified primary click on CARD_1 opens CaseRoom in-shell via pushState
      const click1 = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      fireEvent(link1, click1)
      expect(click1.defaultPrevented).toBe(true)
      expect(pushSpy).toHaveBeenCalledWith(null, '', `/console?card=${encodeURIComponent(CARD_1)}`)
      expect(window.location.search).toBe(`?card=${CARD_1}`)

      await waitFor(() => {
        expect(container.querySelector('section.caseroom')?.textContent).toContain('Card one advisory words.')
      })
      expect((screen.getByLabelText('The card to assign, by its id') as HTMLInputElement).value)
        .toBe('Unsent assign draft across card switch')
      expect((screen.getByRole('button', { name: /Hold to stop every send/ }) as HTMLButtonElement).disabled)
        .toBe(true)
      expect(whoamiCalls).toBe(1)

      // 3. Clicking CARD_2 switches CaseRoom to CARD_2 without losing SeatMemoryScope drafts or locks
      const click2 = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      fireEvent(link2, click2)
      expect(click2.defaultPrevented).toBe(true)
      expect(window.location.search).toBe(`?card=${CARD_2}`)

      await waitFor(() => {
        expect(container.querySelector('section.caseroom')?.textContent).toContain('Card two advisory words.')
      })
      expect(container.querySelector('section.caseroom')?.textContent).not.toContain('Card one advisory words.')
      expect((screen.getByLabelText('The card to assign, by its id') as HTMLInputElement).value)
        .toBe('Unsent assign draft across card switch')
      expect((screen.getByRole('button', { name: /Hold to stop every send/ }) as HTMLButtonElement).disabled)
        .toBe(true)

      // 4. popstate back to CARD_1 restores CARD_1, and popstate back to /console closes CaseRoom
      window.history.replaceState(null, '', `/console?card=${CARD_1}`)
      act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      await waitFor(() => {
        expect(container.querySelector('section.caseroom')?.textContent).toContain('Card one advisory words.')
      })
      expect((screen.getByLabelText('The card to assign, by its id') as HTMLInputElement).value)
        .toBe('Unsent assign draft across card switch')
      expect((screen.getByRole('button', { name: /Hold to stop every send/ }) as HTMLButtonElement).disabled)
        .toBe(true)

      window.history.replaceState(null, '', '/console')
      act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      await waitFor(() => {
        expect(container.querySelector('section.caseroom')).toBeNull()
      })
      expect((screen.getByLabelText('The card to assign, by its id') as HTMLInputElement).value)
        .toBe('Unsent assign draft across card switch')
      expect((screen.getByRole('button', { name: /Hold to stop every send/ }) as HTMLButtonElement).disabled)
        .toBe(true)
      expect(whoamiCalls).toBe(1)
    })
})

describe('the stopped-beat alarm (0163) — a DRAFT sentence from the page row, '
         + 'never from an age', () => {
  const posture = {
    sends_open: true, thrown_by: null, reason: null,
    last_beat_at: new Date(Date.now() - 3 * 86400000).toISOString(),
  }
  async function withAlarm(alarm: unknown) {
    mockConsole({ posture })
    const spy = vi.mocked(globalThis.fetch)
    const base = spy.getMockImplementation()!
    spy.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      return url.includes('/beat-alarm')
        ? Promise.resolve(jsonResponse(alarm))
        : base(input, init)
    })
    return at('/console')
  }
  const alarm = (over: Record<string, unknown> = {}) => ({
    page_id: 'cccccccc-0000-4000-8000-000000000021',
    raised_at: new Date(Date.now() - 4 * 60000).toISOString(),
    delivery: 'handed_to_wire', seat_ref: 'alarm-oncall',
    acknowledged_by: null, acknowledged_at: null,
    observer_looked_at: new Date(Date.now() - 60000).toISOString(),
    ...over,
  })
  async function said(key: string) {
    return waitFor(() => {
      const el = screen.getByText(key).closest('.kv')
      expect(el).toBeTruthy()
      return el!.querySelector('.v')!
    })
  }

  it('says raised, handed to the wire for the seat, not yet acknowledged, '
     + 'and the observer\'s last look', async () => {
    await withAlarm(alarm())
    const v = await said('Beat alarm')
    expect(v.textContent).toBe('Stopped-beat page raised 4m ago; handed to '
      + 'the wire for seat alarm-oncall; not yet acknowledged.')
    expect(v.className).not.toContain('seal')
    expect((await said('Observer looked')).textContent).toBe('1m ago')
  })

  it('says HELD BY THE SEND FREEZE, and who acknowledged', async () => {
    const acknowledgedAt = new Date(Date.now() - 2 * 60000).toISOString()
    await withAlarm(alarm({
      delivery: 'held_by_send_freeze', seat_ref: null, hold_scope: 'campus',
      acknowledged_by: 'dean-rivera', acknowledged_at: acknowledgedAt,
    }))
    const value = await said('Beat alarm')
    expect(value.getAttribute('title')).toBe(acknowledgedAt)
    expect(value.textContent).toBe('Stopped-beat page '
      + 'raised 4m ago; held by the send freeze; acknowledged by dean-rivera.')
  })

  it('says NO SEAT IS SET when the roster is empty', async () => {
    await withAlarm(alarm({ delivery: 'no_seat_set', seat_ref: null }))
    expect((await said('Beat alarm')).textContent).toContain(
      'not sent: no on-call seat is set')
  })

  it('names the standing page\'s no-seam reason in its own words', async () => {
    await withAlarm(alarm({ delivery: 'not_yet_delivered', seat_ref: null }))
    expect((await said('Beat alarm')).textContent).toContain(
      'not sent yet: no delivery pass has reached it, or no seam is set')
  })

  it('says NO DELIVERY ATTEMPT RECORDED for an acknowledged page with no attempt '
     + '(and never "delivery not read", including defensive null delivery)', async () => {
    const acknowledgedAt = new Date(Date.now() - 2 * 60000).toISOString()
    await withAlarm(alarm({
      delivery: 'no_delivery_attempt', seat_ref: null,
      acknowledged_by: 'alex', acknowledged_at: acknowledgedAt,
    }))
    const explicit = await said('Beat alarm')
    expect(explicit.textContent).toBe('Stopped-beat page raised 4m ago; '
      + 'no delivery attempt recorded; acknowledged by alex.')
    expect(explicit.textContent).not.toContain('delivery not read')

    cleanup()
    vi.restoreAllMocks()

    await withAlarm(alarm({
      delivery: null, seat_ref: null,
      acknowledged_by: 'alex', acknowledged_at: acknowledgedAt,
    }))
    const defensive = await said('Beat alarm')
    expect(defensive.textContent).toBe('Stopped-beat page raised 4m ago; '
      + 'no delivery attempt recorded; acknowledged by alex.')
    expect(defensive.textContent).not.toContain('delivery not read')
  })

  it('re-reads /api/console/beat-alarm when FreezeSwitch moves and updates the sentence',
     async () => {
    let beatAlarmReads = 0
    const replies = [
      alarm({ delivery: 'held_by_send_freeze', seat_ref: null, hold_scope: 'campus' }),
      alarm({ delivery: 'not_yet_delivered', seat_ref: null, hold_scope: null }),
    ]
    mockConsole({ posture: FROZEN_POSTURE })
    const spy = vi.mocked(globalThis.fetch)
    const base = spy.getMockImplementation()!
    spy.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      if (url.includes('/beat-alarm')) {
        const next = replies[Math.min(beatAlarmReads, replies.length - 1)]
        beatAlarmReads += 1
        return Promise.resolve(jsonResponse(next))
      }
      if (url.includes('/send-posture/freeze/lift')) {
        return Promise.resolve(jsonResponse(OPEN_POSTURE, 200))
      }
      return base(input, init)
    })
    const { container } = await at('/console')
    expect((await said('Beat alarm')).textContent).toContain('held by the send freeze')
    expect(beatAlarmReads).toBe(1)

    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'campus line cleared' } })
    fireEvent.pointerDown(btn)
    await waitFor(() => {
      expect(beatAlarmReads).toBe(2)
      expect(screen.getByText('Beat alarm').closest('.kv')!.querySelector('.v')!.textContent)
        .toContain('not sent yet: no delivery pass has reached it, or no seam is set')
    }, { timeout: FREEZE_HOLD_MS * 3 })
  }, 20000)

  // D17: "no alarm row" must only ever mean the read answered. The sibling
  // `Sends` row's form, in the same two cases its own tests name.
  async function withFailedAlarm(answer: () => Response) {
    mockConsole({ posture })
    const spy = vi.mocked(globalThis.fetch)
    const base = spy.getMockImplementation()!
    spy.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      return url.includes('/beat-alarm')
        ? Promise.resolve(answer())
        : base(input, init)
    })
    return at('/console')
  }
  async function admits() {
    const v = await said('Beat alarm')
    expect(v.textContent).toBe('could not read')
    expect(v.className).toContain('warn')
  }

  it('ADMITS a failed alarm read in the warn voice, beside the fact row',
     async () => {
    await withFailedAlarm(() => new Response('nope', { status: 500 }))
    await admits()
    expect(screen.getByText('Last beat')).toBeTruthy()
  })

  it('ADMITS a 200 that parses to a falsy body', async () => {
    await withFailedAlarm(() => jsonResponse(null))
    await admits()
  })

  it('ADMITS it beside the Sends admission when both reads fail for a seated operator',
     async () => {
    mockConsole({ posture })
    const spy = vi.mocked(globalThis.fetch)
    const base = spy.getMockImplementation()!
    spy.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      return url.includes('/beat-alarm') || url.includes('/send-posture')
        ? Promise.resolve(new Response('nope', { status: 500 }))
        : base(input, init)
    })
    await at('/console')
    await admits()
    expect(sendsValue()!.textContent).toBe('could not read')
    expect(screen.queryByText('Last beat')).toBeNull()
  })

  it('never asks, and says nothing, for a signed-out console: ruling 213 gates every read',
     async () => {
    mockConsole({ posture, session: null })
    await at('/console')
    await waitFor(() => expect(screen.getByLabelText('Operator handle')).toBeTruthy())
    const asked = vi.mocked(globalThis.fetch).mock.calls.map(([input]) =>
      typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url)
    expect(asked.filter((u) => u.includes('/beat-alarm'))).toEqual([])
    expect(screen.queryByText('Beat alarm')).toBeNull()
  })

  it('raises NOTHING from an old beat alone: no page row, no alarm row',
     async () => {
    await withAlarm(alarm({ page_id: null, raised_at: null, delivery: null,
                            seat_ref: null }))
    await waitFor(() => expect(screen.getByText('Observer looked')).toBeTruthy())
    expect(screen.queryByText('Beat alarm')).toBeNull()
    expect(screen.getByText('Last beat')).toBeTruthy()
  })

  it('says MANUAL FOLLOW-UP REQUIRED when automated SMS delivery was suppressed',
     async () => {
    await withAlarm(alarm({ delivery: 'manual_required', seat_ref: null }))
    expect((await said('Beat alarm')).textContent).toBe(
      'Stopped-beat page raised 4m ago; manual follow-up required; not yet acknowledged.',
    )
  })

  it('ADMITS malformed truthy 200 payloads as could not read (never silent calm)',
     async () => {
    for (const badBody of [[], {}, 'ok', 42, { ...alarm(), page_id: 123 }]) {
      cleanup()
      vi.restoreAllMocks()
      await withFailedAlarm(() => jsonResponse(badBody))
      await admits()
    }
  })

  it('re-reads /api/console/beat-alarm when Dispatch acknowledges a stopped_beat page',
     async () => {
    const pageId = 'cccccccc-0000-4000-8000-000000000021'
    const raisedAt = new Date(Date.now() - 4 * 60000).toISOString()
    const ackDeadline = new Date(Date.now() + 26 * 60000).toISOString()
    let acked = false
    let beatAlarmReads = 0
    mockConsole({ posture })
    const spy = vi.mocked(globalThis.fetch)
    const base = spy.getMockImplementation()!
    spy.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      const method = (init?.method || 'GET').toUpperCase()
      if (url.includes('/beat-alarm')) {
        beatAlarmReads += 1
        return Promise.resolve(jsonResponse(alarm({
          page_id: pageId,
          raised_at: raisedAt,
          delivery: 'handed_to_wire',
          seat_ref: 'dean-rivera',
          acknowledged_by: acked ? 'dean-rivera' : null,
          acknowledged_at: acked ? new Date().toISOString() : null,
        })))
      }
      if (url.includes(`/api/console/pages/${pageId}/acknowledge`) && method === 'POST') {
        acked = true
        return Promise.resolve(jsonResponse({
          page_id: pageId,
          acknowledged_by: 'dean-rivera',
          acknowledged_at: new Date().toISOString(),
        }))
      }
      if (url.includes('/api/console/dispatch')) {
        return Promise.resolve(jsonResponse({
          pages: acked ? [] : [{
            page_id: pageId,
            subject_kind: 'stopped_beat',
            subject_id: 'eeeeeeee-0000-4000-8000-000000000021',
            card_id: null,
            contact_ref: 'dean-rivera',
            channel: 'seam',
            sent_at: raisedAt,
            ack_deadline: ackDeadline,
            stale_sealed_at: null,
            phase: null,
            escalated_at: null,
            backup_deadline: null,
            manual_required_at: null,
            manual_recorded: false,
            addressed_to_me: true,
          }],
          assignments: [],
          follow_ups: [],
        }))
      }
      return base(input, init)
    })
    await at('/console')
    await waitFor(() => {
      expect(screen.getByText('stopped_beat')).toBeTruthy()
      expect(screen.getByText('Beat alarm').closest('.kv')!.querySelector('.v')!.textContent)
        .toContain('not yet acknowledged.')
    })
    fireEvent.pointerDown(screen.getByRole('button', { name: /acknowledge/i }))
    await waitFor(() => {
      expect(acked).toBe(true)
      expect(beatAlarmReads).toBeGreaterThanOrEqual(2)
      expect(screen.getByText('Beat alarm').closest('.kv')!.querySelector('.v')!.textContent)
        .toContain('acknowledged by dean-rivera.')
    }, { timeout: 5000 })
  }, 15000)
})
