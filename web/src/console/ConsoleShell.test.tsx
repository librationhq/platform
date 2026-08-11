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
// colour literals outside the token sheet. Before phase 1B it scanned zero
// files; that guard now has something to hold.
import { render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'

// The seat the masthead renders, verbatim from the candidate (L284) — the
// one string DESIGN.md §6 draws for `campus · time · the named seat`.
const DRAWN_SEAT = 'Meridian Ridge · Tue 20:04 · desk R. Okafor'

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

/** Mount `/console` with one canned posture answer. */
async function withPosture(body: unknown) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return at('/console')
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

describe('§6 — the masthead keeps a name on screen', () => {
  it('renders the wordmark and the drawn seat, exactly', async () => {
    // DON'T 11: "the operator's name is in the masthead… a screen where an
    // act could be taken without a name on it is in violation." T0 has no
    // session, so the seat is the fixture the candidate draws — never a
    // blank, and never a string this build invented.
    const { container } = await withPosture({
      sends_open: true, thrown_by: null, reason: null,
    })
    const mast = container.querySelector('.console .mast')!
    expect(mast.querySelector('.wordmark')!.textContent).toBe('LIBRATION')
    expect(mast.querySelector('.meta')!.textContent).toBe(DRAWN_SEAT)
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
    vi.spyOn(globalThis, 'fetch')
      .mockResolvedValue(new Response('nope', { status: 500 }))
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
