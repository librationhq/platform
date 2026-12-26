// G-15 piece 4 — AC-7's AUTOMATABLE layer, and an honest account of
// where it stops.
//
// AC-7, verbatim: "Accessibility floor on both surfaces: axe + E15.3
// budgets AND named critical tasks completed keyboard-only and by screen
// reader (focus-order/recovery · async announcements · zoom/reflow)."
// Its negative test: "An axe-clean page that drops focus on route change
// or never announces an async approval result is red — **automation is
// the necessary layer, never the sufficient one**."
//
// **THIS FILE DOES NOT CLAIM AC-7 IS MET, AND CANNOT.** Three reasons,
// each recorded rather than implied:
//
//   1. AC-7 says "on BOTH surfaces". ~~"There is no OPERATOR surface —
//      pieces 1–3 built the console's data and one endpoint, never a
//      screen. Half of the criterion has nothing to test."~~ — RETIRED
//      2026-08-30. True the day it was written (2026-08-03); false since
//      `/console` landed on 2026-08-12, and it stayed in this header for
//      eighteen days while the axe loop below iterated a two-element
//      literal list. **A comment that outlives its fact is the small end
//      of the class this campaign keeps finding at the large end** — and
//      here it was the JUSTIFICATION for the census that missed the
//      surface. The scan is derived from the router now; what remains
//      genuinely untestable is legs 2 and 3 below.
//   2. "16/16 successful completions using keyboard-only plus
//      VoiceOver/Safari and NVDA/Chrome" names a HUMAN act. No harness
//      discharges it. `test_the_SCREEN_READER_half_is_a_HUMAN_duty`
//      below is its tripwire, not its substitute.
//   3. jsdom has no layout engine, so zoom/reflow and the degraded
//      network profile are unreachable here — proved below rather than
//      asserted in prose.
//
// **AND THIS SUITE IS NOT GATED.** `web/` sits outside every gate: CI
// runs `python evals/run_evals.py`, whose GATES are three python
// commands. `npm test` is a command a human must remember. Wiring it is
// anchor-branch and belongs to the founder (Q-15); saying so here is the
// alternative to letting a green run be quoted as a floor.
/// <reference types="vite/client" />
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterContextProvider, RouterProvider, createMemoryHistory,
         createRootRoute, createRoute, createRouter } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import served from '../index.html?raw'
import { router } from './router'
import './console/ConsoleShell' // before the first test: /console loads it on demand

const CAMPUS_SAFETY = '555-0199'

/** Mount the PRODUCTION router at one path. Never a rebuilt copy. */
async function at(path: string) {
  const r = router
  r.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  // The router is a module singleton: update() moves its location but keeps
  // the last test's matches, and a new provider's first render shows them
  // (measured: FD-I mounted the previous test's /console, which fired three
  // console reads). Load the new location first, so no render is stale.
  await r.load()
  const view = render(<RouterProvider router={r} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

/** THE READS THE OPERATOR CONSOLE MAKES, ANSWERED — so that axe scans the
 *  SURFACE and not the failure page.
 *
 *  **`/console` WAS BEING SCANNED AS AN ERROR PAGE FOR AS LONG AS IT HAS
 *  BEEN IN THIS LOOP.** `at()` mocks no `fetch`, jsdom has no network, and
 *  every panel's read rejects — so each one rendered its own admission
 *  (*"the last inch could not be read from this seat"*) and the axe run saw
 *  **0 buttons, 0 inputs, 0 images**, with axe's own `inapplicable` list
 *  naming `label`, `image-alt`, `button-name` and every other rule that has
 *  nothing to judge. The ROUTE was scanned; the SURFACE never was, and a
 *  green tick on it meant *"the error page is accessible"*.
 *
 *  MEASURED at this tip, `/console`, before and after:
 *
 *      no mock   buttons 0  inputs 0  admissions 5   label INAPPLICABLE
 *      mocked    buttons 2  inputs 3  admissions 0   label APPLICABLE
 *
 *  Nothing here claims the whole console is now scanned — the case-room and
 *  the ledger mount behind a selected card and this harness selects none.
 *  What changed is that the shell renders as a SURFACE instead of five
 *  admissions, so axe has something to judge and the rules that matter for
 *  a form are applicable rather than inapplicable.
 *
 *  Every body below is the panel's own declared TypeScript shape with EMPTY
 *  collections — the calm state, which is a real render of the real
 *  components and invents no content. `whoami` answers a seat, because the
 *  signed-OUT branch renders the sign-in card alone and half the surface
 *  never mounts. `test_console_route_guard.py` is what keeps this list
 *  honest about which reads exist; here the witness is structural, and it
 *  is asserted rather than assumed: `expectsARealSurface` below fails if a
 *  panel fell back to its admission. */
const CONSOLE_READS: Record<string, unknown> = {
  '/api/console/session/whoami': {
    operator_id: 'op-1', handle: 'dean-rivera', display_name: 'Dean Rivera',
    tenant_id: 't-1', seat: 'dean',
  },
  '/api/console/send-posture/serious-event': {
    active: false, campus_wide_active: false, automation_suspended: false,
    episodes: [],
    this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
  },
  '/api/console/send-posture': {
    sends_open: true, frozen_for_campus: false, thrown_by: null,
    reason: null, at: null, last_beat_at: null,
  },
  '/api/console/beat-alarm': {
    page_id: null, raised_at: null, delivery: null, seat_ref: null,
    hold_scope: null, acknowledged_by: null, acknowledged_at: null,
    observer_looked_at: null,
  },
  '/api/console/queue': {
    rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
               waiting_deferred: 0 },
  },
  '/api/console/escalations': { escalations: [] },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': { pages: [], assignments: [], follow_ups: [] },
  // issue 528: the shield seats' record requests (an empty list)
  '/api/console/record-requests': {
    requests: [], floods: [], second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  },
  // issue 652: open appeals on this campus (an empty list)
  '/api/console/appeals': { appeals: [] },
  // Wave N (#3748 Group 2): PG-1 on-call roster & live manual-required pages
  '/api/console/oncall/roster': { revision: null, primary: null, backup: null },
  '/api/console/pages/manual-required': { pages: [], prompt: 'No manual path needed.' },
  // issue 3743: retention schedules, legal holds, and report clocks (empty)
  '/api/console/retention': {
    active_policy: null, policy_history: [], pending_proposals: [],
    legal_holds: [], clocks: [], can_manage_policy: true, can_manage_holds: true,
    can_manage_person_holds: true,
  },
}

function mockConsoleReads(over: Record<string, unknown> = {}) {
  const reads = { ...CONSOLE_READS, ...over }
  const keys = Object.keys(reads).sort((a, b) => b.length - a.length)
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
    const url = typeof input === 'string' ? input
      : input instanceof URL ? input.toString() : (input as Request).url
    const key = keys.find((k) => url.startsWith(k))
    return new Response(JSON.stringify(key ? reads[key] : {}),
                        { status: 200,
                          headers: { 'Content-Type': 'application/json' } })
  })
}

/** **THE WITNESS THAT THE MOCK WORKED.** A shape that has drifted makes the
 *  panel render its admission again, and this suite would go straight back
 *  to scanning a failure page while reporting a clean surface. */
async function expectsARealSurface(container: HTMLElement) {
  await waitFor(() => expect(
    container.querySelectorAll('button, input, textarea, select').length,
  ).toBeGreaterThan(0))
  const admissions = Array.from(container.querySelectorAll('*'))
    .filter((el) => /could not be read|the read failed|the read answered with no record/i
      .test(el.textContent ?? '') && el.children.length === 0)
  expect(admissions.map((el) => el.textContent)).toEqual([])
}

afterEach(() => {
  // Unmount (including flushing render effects) while this test's fetch
  // still answers. Restoring it first can expose effects to native fetch.
  cleanup()
  vi.restoreAllMocks()
})

describe('§5.1a leg (i) — the standing safety line', () => {
  it('renders inside the BANNER landmark on a matched route', async () => {
    // THE CLAIM `151bbc8` MADE AND COULD NOT CHECK. Moving the line to a
    // page-level <header> was justified as making it MORE reachable by
    // landmark navigation than it was as ordinary content inside <main>.
    // That was an assertion about assistive technology with nothing
    // behind it. This is the check it owed.
    await at('/')
    const banner = screen.getByRole('banner')
    expect(banner.textContent).toContain('911')
    expect(banner.textContent).toContain(CAMPUS_SAFETY)
    // **AND IT IS ACTUALLY A LANDMARK.** A door measured that
    // `getByRole('banner')` maps every `<header>` unconditionally —
    // aria-query carries the "scoped to the body element" constraint but
    // testing-library implements only attribute-level constraints. So
    // wrapping this header in a `<section>`, which per HTML-AAM demotes
    // it to `generic` and removes it from landmark navigation — the
    // exact regression this test exists for — SURVIVED 0/2. The role
    // query alone asserts "an element named header exists".
    expect(banner.closest('section,article,aside,nav,main')).toBeNull()
  })

  it('reaches a MATCHED route, not only the failure paths', async () => {
    // The defect `151bbc8` cured: the root rendered `() => <Outlet />`,
    // so only 404/error carried the line and every matched route
    // inherited nothing.
    await at('/emergency-help')
    expect(screen.getByRole('banner').textContent).toContain('911')
    // **PROVE THE ROUTE MATCHED.** A door renamed the path to
    // `/emergency-help-TYPO` and this SURVIVED 0/2: `at()` waits for a
    // `<main>`, and `Stranded` renders one, while the root header still
    // wraps the notFound Outlet. The test could not tell a matched route
    // from a 404 — the one thing its name claims.
    expect(screen.getByRole('heading', { level: 1 }).textContent)
      .toContain('danger')
  })
})

describe("AC-7's two NAMED failures", () => {
  it('moves FOCUS to the status region when the async result lands',
     async () => {
    // "An axe-clean page that DROPS FOCUS on route change … is red."
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) =>
      new Response(JSON.stringify(input === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : { disposition: 'admitted', card_id: 'c', report_id: 'r',
            emergency_redirect: false }),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const { container } = await at('/')
    const form = container.querySelector('form')!
    const status = container.querySelector('#report-status')!
    expect(document.activeElement).not.toBe(status)
    form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }))
    await waitFor(() => expect(document.activeElement).toBe(status))
  })

  it('ANNOUNCES the async result in a live region whose text CHANGES',
     async () => {
    // "…or NEVER ANNOUNCES an async approval result is red." Both halves
    // are asserted: the region carries live semantics, AND its content
    // actually changes — a permanently-empty `aria-live` announces
    // nothing and would satisfy a semantics-only check.
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) =>
      new Response(JSON.stringify(input === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : { disposition: 'admitted', card_id: 'c', report_id: 'r',
            emergency_redirect: false }),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const { container } = await at('/')
    const status = container.querySelector('#report-status')!
    expect(status.getAttribute('role')).toBe('status')
    expect(status.getAttribute('aria-live')).toBe('polite')
    const before = status.textContent ?? ''
    container.querySelector('form')!
      .dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }))
    await waitFor(() => expect(status.textContent).not.toBe(before))
    // **AND IT ANNOUNCES THE RESULT, not merely the transition.** A door
    // killed only the `admitted` banner, leaving the intermediate "Not
    // yet received", and this SURVIVED 0/2 — the text changed, so the
    // assertion above held while AC-7's own named failure ("never
    // announces an async approval result") went undiscriminated.
    await waitFor(() => expect(status.textContent).toContain('Received'))
  })
})

/** THE ROUTES THE PRODUCTION ROUTER DECLARES — derived, never listed.
 *
 * ~~`['/', '/emergency-help']`~~ — RETIRED 2026-08-30. That literal was
 * complete on 2026-08-03 and stopped being complete on 2026-08-12, when
 * `/console` was added as a third child of the same root. For 18 days the
 * operator surface — the one AC-7's "on BOTH surfaces" is half about — had
 * never been axe-scanned, and nothing could say so, because the census was
 * two strings in a `for` loop rather than a question asked of the router.
 *
 * **DRIVEN, with a control.** A planted `/notice` child carrying an
 * unlabeled input, an alt-less image and an empty button: declared census →
 * `Tests 10 passed`; derived census → RED, naming the route.
 *
 * ~~"4 violations"~~ — CORRECTED 2026-08-30. Re-measured at this tip by
 * rendering that exact markup and running axe over it: **3** —
 * `button-name`, `image-alt`, `label`, **one rule per defect, nothing
 * folded**. The retired sentence's *"axe folded the input"* gloss was a
 * rationalisation for a prediction one too high, which is the same species
 * of error as everything else this file has had to retire: a number written
 * from expectation and then explained, rather than measured and then
 * written.
 *
 * This reads the SAME `router` object `at()` mounts. A second copy that
 * happened to agree is what §IX.10 forbids and what `router.tsx`'s own
 * header says this file exists to avoid.
 */
function declaredRoutes(r: {
  routesById: Record<string, { fullPath?: string }>
} = router): string[] {
  // ~~`router.routeTree.children`~~ — RETIRED 2026-08-30, ONE LEVEL DEEP.
  // A door added a `/console/notice` GRANDCHILD carrying five real
  // violations and this loop passed 12/12: `children` is the root's
  // immediate children only, so a nested route is outside the census the
  // day it is nested — and nesting is the ordinary way this router grows.
  // `routesById` is the router's OWN flat index of every route it can
  // match, at any depth. The root (`__root__`) and the pathless entries
  // are dropped because they are not paths a person can visit.
  const byId = r.routesById as Record<string, { fullPath?: string }>
  return [...new Set(Object.values(byId)
    .map((r) => r.fullPath)
    .filter((p): p is string => typeof p === 'string' && p.startsWith('/')))]
    .sort()
}

describe('axe — the necessary layer, never the sufficient one', () => {
  const paths = declaredRoutes()

  it('scans EVERY route the router declares — the census, not a list',
     () => {
    // **THE EMPTY WITNESS, REFUSED.** A `children` shape that changed under
    // a router upgrade would return `[]`, and a `for` loop over nothing
    // passes exactly like a loop over everything. The floor catches
    // collapse; `/console` is named because it is the route the typed list
    // missed, and re-typing it HERE is not the census — the loop below
    // takes whatever `declaredRoutes()` returns, and this only proves the
    // reader still reaches the tree.
    expect(paths.length).toBeGreaterThanOrEqual(3)
    expect(paths).toContain('/console')
  })

  it('reaches a GRANDCHILD route, which the retired census could not',
     () => {
    // **THE ONE-LEVEL-DEEP HOLE, PINNED — driven against a router built
    // here rather than against the production one, because nesting a live
    // route to prove a test would be planting in the product.** Measured
    // at this tip: for a root → `/console` → `/console/notice` tree,
    // `routeTree.children` returns `["/console"]` and the grandchild is
    // outside the census; `routesById` returns
    // `["__root__", "/console", "/console/notice"]`. Today's production
    // tree is flat, so both censuses agree on the same three paths — which
    // is exactly why nothing could say the reader was one level deep, and
    // exactly why this asserts the PROPERTY rather than today's count.
    const root = createRootRoute({ component: () => null })
    const parent = createRoute({ getParentRoute: () => root,
                                 path: '/console', component: () => null })
    const kid = createRoute({ getParentRoute: () => parent,
                              path: '/notice', component: () => null })
    const nested = createRouter({
      routeTree: root.addChildren([parent.addChildren([kid])]),
      history: createMemoryHistory({ initialEntries: ['/'] }),
    })
    const shallow = ((nested.routeTree.children ?? []) as
      { fullPath: string }[]).map((x) => x.fullPath)
    expect(shallow).not.toContain('/console/notice')
    expect(declaredRoutes(nested)).toContain('/console/notice')
  })

  for (const path of paths) {
    it(`finds no violation on ${path}, and REPORTS what it could not judge`,
       async () => {
      // THE OPERATOR SURFACE ONLY EXISTS IF ITS READS ANSWER. Mocked for
      // every path. The member posture read receives an unknown shape,
      // exercising its conservative guidance in this axe scan too.
      mockConsoleReads()
      const { container } = await at(path)
      if (path.startsWith('/console')) await expectsARealSurface(container)
      const result = await axe.run(container, {
        resultTypes: ['violations', 'incomplete'],
      })
      // INCOMPLETE IS NOT A PASS. Under jsdom, colour-contrast and every
      // layout-dependent rule return `incomplete` because there is
      // nothing to measure. Printing them keeps a green run from being
      // quoted as more than it is.
      if (result.incomplete.length) {
        console.log(`axe ${path}: ${result.incomplete.length} rule(s) `
          + `INCOMPLETE (not passes): `
          + result.incomplete.map((r) => r.id).join(', '))
      }
      expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    })
  }

  it('scans the console DEGRADED state too, which is what it used to scan',
     async () => {
    // **NOTHING THE RETIRED HARNESS COVERED IS GIVEN UP.** Mocking the
    // reads moved the scan onto the real surface — and would have moved it
    // OFF the state it had been scanning all along, the one where every
    // panel's read has failed and each renders its admission. That state is
    // real: it is what an operator sees when the server is down or their
    // session has gone, and DON'T 6 makes the admission itself a designed
    // surface. So it is scanned on purpose here rather than lost by
    // accident, with no mock at all — the harness exactly as it stood.
    const { container } = await at('/console')
    await waitFor(() => expect(
      /could not be read|the read failed/i.test(container.textContent ?? ''),
    ).toBe(true))
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('finds no violation on /console with an active renewed serious-event episode', async () => {
    mockConsoleReads({
      '/api/console/send-posture/serious-event': {
        active: true,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [
          {
            mode_id: '11111111-2222-4333-8444-555555555511',
            activated_by: 'dean-rivera',
            reason: 'Steam line isolation near Cadwell Commons',
            scope_zone: 'cadwell-commons',
            activated_at: '2026-12-14T10:00:00.000Z',
            ttl_minutes: 60,
            expires_at: '2026-12-14T11:00:00.000Z',
            supersedes_mode_id: '11111111-2222-4333-8444-555555555510',
          },
        ],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      },
    })
    const { container } = await at('/console')
    await expectsARealSurface(container)
    await waitFor(() => expect(container.querySelector('.sebox .seep')).toBeTruthy())
    expect(within(container).getByText('Supersedes')).toBeTruthy()
    expect(within(container).queryByText('Chain')).toBeNull()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

/** THE DISPATCH LANE WITH ITS FOLLOW-UPS (issue 1041, the lane's half):
 *  the console scanned with a follow-up held by the signed-in seat, one
 *  nobody holds now, and none. Each row's kicker and line are text a screen
 *  reader hears (not colour or position alone), in the read's order. */
describe('axe — the dispatch lane with a follow-up held, unheld and none',
  () => {
    const followUp = (n: number, held_by: string | null) => ({
      task_id: `aaaaaaaa-0000-4000-8000-00000000a11${n}`,
      notice_id: 'ffffffff-0000-4000-8000-00000000a110',
      card_id: 'eeeeeeee-0000-4000-8000-00000000a110',
      holding_id: `bbbbbbbb-0000-4000-8000-00000000a11${n}`,
      held_by, held_since: new Date(Date.now() - 600000).toISOString(),
      ack_due: new Date(Date.now() - 300000).toISOString(),
    })
    const cases: [string, ReturnType<typeof followUp>[], string[]][] = [
      ['held', [followUp(1, 'dean-rivera')], ['follow-up · held by you']],
      ['unheld', [followUp(2, null)], ['follow-up · nobody holds it now']],
      ['none', [], []],
    ]
    for (const [name, follow_ups, kickers] of cases) {
      it(`finds no violation on /console with a follow-up ${name}`,
         async () => {
        mockConsoleReads({ '/api/console/dispatch':
          { pages: [], assignments: [], follow_ups } })
        const { container } = await at('/console')
        await expectsARealSurface(container)
        const lane = await waitFor(() => {
          const found = container.querySelector('section.dispatch')
          expect(found).toBeTruthy()
          return found as HTMLElement
        })
        const rows = [...lane.querySelectorAll('.esc')].filter((r) =>
          (r.querySelector('.esckick')?.textContent ?? '')
            .startsWith('follow-up'))
        expect(rows.map((r) => r.querySelector('.esckick')?.textContent))
          .toEqual(kickers)
        expect(rows.map((r) => r.querySelectorAll('.escmeta .mono')[1]
          ?.textContent)).toEqual(follow_ups.map((f) => f.task_id))
        for (const row of rows) {
          // nothing on the row is hidden from the accessibility tree
          expect(row.querySelectorAll('[aria-hidden="true"], [hidden]'))
            .toHaveLength(0)
          expect(within(row as HTMLElement).getByText(
            row.querySelector('.esckick')?.textContent ?? '\u0000'))
            .toBeTruthy()
        }
        expect(lane.querySelector('.esccalm') !== null)
          .toBe(follow_ups.length === 0)
        const result = await axe.run(lane, { resultTypes: ['violations'] })
        expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
      })
    }
  })

describe('the FAILURE paths — never rendered by any test until now', () => {
  it('FD-I: not-found and standalone root-error each retain one standing banner', async () => {
    // Instrument replacement: distinguish nested not-found from the actual
    // standalone default error component, whose root frame is unavailable.
    // Actual production root-render failure is separately witnessed in FD-PE.
    const { banners, closedFetch, dispose, lineContract } = await import('./FrontDoor.fixture')
    const fixture = closedFetch()
    try {
      const view = await at('/no-such-page-at-all')
      expect(view.getByRole('heading', { level: 1 }).textContent).toBe('That page does not exist')
      expect.soft(banners()).toHaveLength(1)
      lineContract(banners()[0]?.querySelector('.safety-line') ?? null, true)
      view.unmount()
      const ErrorPage = router.options.defaultErrorComponent!
      expect(() => render(<ErrorPage error={new Error('FD1 standalone error witness')} reset={() => {}} />)).not.toThrow()
      expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Something went wrong here')
      expect(banners()).toHaveLength(1)
      lineContract(banners()[0].querySelector('.safety-line'))
    } finally { await dispose(fixture) }
  })
})

describe('§5.1a leg (ii) — the affirmative emergency control', () => {
  it('is a real LINK, reachable by keyboard', async () => {
    // The law: "an always-present affirmative control that routes to the
    // safety-desk handoff regardless of keywords or model state." A door
    // turned it into `<span onClick>` — not focusable, not in the tab
    // order, no role — and EVERYTHING survived 0/2, axe included. The
    // human keyboard duty is booked below, but "the control is a
    // focusable link" is one assertion, and this file bills itself as
    // the AUTOMATABLE layer.
    await at('/')
    const control = within(screen.getByRole('banner'))
      .getByRole('link', { name: /emergency/i })
    expect(control.tagName).toBe('A')
    expect(control.getAttribute('href')).toBeTruthy()
  })
})

describe('what this harness CANNOT do', () => {
  it('proves jsdom cannot measure layout, so REFLOW is owed', () => {
    // **A TRIPWIRE, NOT A COMPLAINT.** AC-7 wants 320 CSS px with no
    // horizontal scroll. Under jsdom every box is 0×0, so a reflow
    // assertion here would pass forever and mean nothing. This asserts
    // the LIMIT itself: the day the environment can measure a box, this
    // fails, and the reflow + degraded-profile legs become buildable and
    // owed rather than impossible.
    const el = document.createElement('div')
    el.style.width = '640px'
    document.body.appendChild(el)
    expect(el.getBoundingClientRect().width).toBe(0)
    document.body.removeChild(el)
  })

  it('records the SCREEN-READER half as a HUMAN duty', () => {
    // AC-7: "8 critical task scripts × 2 assistive-technology pairs =
    // 16/16 successful completions using keyboard-only plus
    // VoiceOver/Safari and NVDA/Chrome." **That names a person operating
    // assistive technology.** A harness can assert a live region exists
    // and receives text; it cannot establish that someone heard
    // something intelligible, in a useful order, at a moment that helped
    // them. Recorded here so the debt is collectible rather than a
    // paragraph — and so no green run of this file can be read as
    // AC-7 met.
    const owed = [
      'report', 'emergency redirect', 'own-record/appeal', 'triage',
      'route/assign', 'compose/approve', 'delivery inspection',
      'correction',
    ]
    expect(owed).toHaveLength(8)
    // ~~"…and half of them have no surface to be performed on at all."~~ —
    // RETIRED 2026-08-30 with the header claim it repeated. The operator
    // surfaces exist (`/console` since 2026-08-12, nine panels under
    // `web/src/console/`); what is still owed is the HUMAN runs, which is
    // this test's actual subject and was never the missing screen.
    const operatorTasks = ['triage', 'route/assign', 'compose/approve',
                           'delivery inspection', 'correction']
    expect(operatorTasks.every((t) => owed.includes(t))).toBe(true)
  })
})


// G-A14-f failure modes, named before implementation: no on-load read;
// uncertainty hides guidance; true suppresses guidance; false cannot return
// to the permanent strip; the read blocks reporting/help or steals focus;
// a response arriving after departure changes the next page. DOM witnesses
// use the production router; they do not claim real-browser/AT completion.
describe('§5.1a leg (iv) — intake guidance on load', () => {
  const posturePath = '/api/intake/safety-posture'
  const guidanceName = 'If someone may be in danger'
  const body = (value: unknown, status = 200) =>
    new Response(JSON.stringify(value), { status })
  const guidance = () => screen.getByRole('region', { name: guidanceName })
  function hasImmediateHelp() {
    const section = guidance()
    expect(section.hidden).toBe(false)
    expect(section.textContent).toContain('911')
    expect(section.textContent).toContain(CAMPUS_SAFETY)
    expect(section.textContent).toContain('never waits on AI')
    const control = within(section).getByRole('link', { name: /emergency/i })
    expect(control.getAttribute('href')).toBe('/emergency-help')
    expect(control.tabIndex).toBe(0)
    expect(section.textContent).not.toMatch(/outage|provider|breaker/i)
    return control
  }
  function deferred() {
    let resolve!: (response: Response) => void
    const promise = new Promise<Response>((done) => { resolve = done })
    return { promise, resolve }
  }

  it('reads posture before typing and keeps true guidance above a usable form', async () => {
    const read = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValue(body({ elevate_safety_line: true }))
    const { container } = await at('/')
    await waitFor(() => expect(read).toHaveBeenCalledTimes(1))
    expect(read.mock.calls[0][0]).toBe(posturePath)
    const field = screen.getByRole('textbox') as HTMLTextAreaElement
    expect(field.value).toBe('')
    expect(field.disabled).toBe(false)
    hasImmediateHelp()
    expect(guidance().compareDocumentPosition(container.querySelector('form')!)
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    fireEvent.change(field, { target: { value: 'The fictional north ramp is blocked.' } })
    expect((screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement)
      .disabled).toBe(false)
    expect(screen.getByRole('banner').textContent).toContain(CAMPUS_SAFETY)
  })

  it('reduces only an explicit false to the original permanent strip', async () => {
    const read = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValue(body({ elevate_safety_line: false }))
    await at('/')
    await waitFor(() => expect(read).toHaveBeenCalledTimes(1))
    await waitFor(() => expect(screen.queryByRole('region', { name: guidanceName }))
      .toBeNull())
    const strip = screen.getByRole('banner')
    expect(strip.textContent).toContain('911')
    expect(strip.textContent).toContain(CAMPUS_SAFETY)
    expect(within(strip).getByRole('link', { name: /emergency/i })
      .getAttribute('href')).toBe('/emergency-help')
    expect(screen.getAllByRole('note', { name: 'Emergency guidance' })).toHaveLength(1)
  })

  it.each([
    ['network rejection', () => Promise.reject(new Error('offline'))],
    ['non-OK with false', () => Promise.resolve(body({ elevate_safety_line: false }, 503))],
    ['invalid JSON', () => Promise.resolve(new Response('{'))],
    ['null', () => Promise.resolve(body(null))],
    ['missing field', () => Promise.resolve(body({}))],
    ['string false', () => Promise.resolve(body({ elevate_safety_line: 'false' }))],
    ['number zero', () => Promise.resolve(body({ elevate_safety_line: 0 }))],
    ['array', () => Promise.resolve(body([false]))],
  ])('keeps immediate guidance after %s', async (_name, response) => {
    const read = vi.spyOn(globalThis, 'fetch').mockImplementation(response)
    await at('/')
    await waitFor(() => expect(read).toHaveBeenCalledTimes(1))
    // Flush both fetch and body-read continuations, including rejection.
    await act(async () => { await Promise.resolve() })
    hasImmediateHelp()
    expect((screen.getByRole('textbox') as HTMLTextAreaElement).disabled).toBe(false)
  })

  it('allows a report to finish while posture remains pending', async () => {
    const pending = deferred()
    const read = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) =>
      input === posturePath ? pending.promise
        : body({ disposition: 'admitted', card_id: 'c', report_id: 'r',
                 emergency_redirect: false }))
    await at('/')
    hasImmediateHelp()
    fireEvent.change(screen.getByRole('textbox'),
      { target: { value: 'The fictional north ramp is blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Received'))
    expect(read.mock.calls.map(([input]) => input)).toEqual([posturePath, '/api/reports'])
    hasImmediateHelp()
  })

  it.each([true, false])('keeps keyboard focus in the form when posture resolves %s', async (value) => {
    const pending = deferred()
    vi.spyOn(globalThis, 'fetch').mockReturnValue(pending.promise)
    await at('/')
    const field = screen.getByRole('textbox')
    field.focus()
    hasImmediateHelp()
    await act(async () => { pending.resolve(body({ elevate_safety_line: value })) })
    expect(document.activeElement).toBe(field)
    if (value) hasImmediateHelp()
    else expect(screen.queryByRole('region', { name: guidanceName })).toBeNull()
  })

  it('keeps a focused emergency control until focus leaves after explicit false', async () => {
    const pending = deferred()
    vi.spyOn(globalThis, 'fetch').mockReturnValue(pending.promise)
    await at('/')
    const control = hasImmediateHelp()
    await act(async () => { control.focus() })
    expect(document.activeElement).toBe(control)
    await act(async () => { pending.resolve(body({ elevate_safety_line: false })) })
    expect(document.activeElement).toBe(control)
    hasImmediateHelp()
    const field = screen.getByRole('textbox')
    await act(async () => { field.focus() })
    expect(document.activeElement).toBe(field)
    expect(screen.queryByRole('region', { name: guidanceName })).toBeNull()
  })

  it('opens emergency help during the pending read and ignores its late reply', async () => {
    const pending = deferred()
    const read = vi.spyOn(globalThis, 'fetch').mockReturnValue(pending.promise)
    await at('/')
    const control = hasImmediateHelp()
    const signal = read.mock.calls[0]?.[1]?.signal
    expect(signal).toBeInstanceOf(AbortSignal)
    fireEvent.click(control)
    await waitFor(() => expect(screen.queryByRole('textbox')).toBeNull())
    expect(screen.getByRole('main').textContent).toContain('Call 911 now')
    expect(signal?.aborted).toBe(true)
    const before = screen.getByRole('main').innerHTML
    await act(async () => { pending.resolve(body({ elevate_safety_line: false })) })
    expect(screen.getByRole('main').innerHTML).toBe(before)
    expect(screen.getByRole('banner').textContent).toContain(CAMPUS_SAFETY)
  })
})

// MB-1 · THE WEB RECEIPT OPENS HER REPORT'S STATUS (the founder's ruling 144:
// a receipt opens that one report's status and nothing else). Written before
// the build (maker 4766; PLAN-V2 §5's W1 and W1b). Failure modes: the receipt
// the server minted never reaches her as a link she can name (2.4.4) in the
// region that announces the result (4.1.3); its draft sentence is unmarked
// (ruling 69) or the page mark is missing or doubled (ruling 147); a card or
// report id is shown, or "you can ask about this report with that reference",
// which no route ever honoured; a report with no receipt shows a link that
// opens nothing. W1b: the deflection, which takes only `reportId` and
// `queued`, gains the prop `receipt` (door 4740's A7) and carries the same
// link at its foot.
// FD-1 re-cut, round 2: the standing header now carries the page's one mark,
// so the receipt link draws none. Each of the four tests counts exactly one
// mark on the page, in its banner (the header), and none inside <main>,
// which holds #report-status and the deflection.
describe("MB-1 — the web receipt opens her report's status", () => {
  const CARD = 'card-5e1f-fictional'
  const REPORT = 'report-7a2b-fictional'
  const STATUS = "Your report's status"
  const count = (el: Element | null) =>
    (el?.textContent ?? '').split('DRAFT, not locked').length - 1
  const marks = () => count(document.body)
  // One page mark, the header's: in the banner, never inside <main>.
  function markIsTheHeaders() {
    expect(marks()).toBe(1)
    expect(count(screen.getByRole('banner'))).toBe(1)
    expect(count(screen.getByRole('main'))).toBe(0)
  }

  async function send(result: Record<string, unknown>) {
    const read = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) =>
      new Response(JSON.stringify(input === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : String(input).endsWith('/deflection-rendered')
          ? { sealed: true, already_sealed: false } : result),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const view = await at('/')
    fireEvent.change(screen.getByRole('textbox'),
      { target: { value: 'The fictional north ramp light is out.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    return { ...view, read }
  }

  function showsNoId() {
    expect(document.body.innerHTML).not.toContain(CARD.slice(0, 8))
    expect(document.body.innerHTML).not.toContain(REPORT)
  }

  it('W1: the admitted banner links /r/{receipt}, marked, with no id', async () => {
    const { container } = await send({ disposition: 'admitted', card_id: CARD,
      report_id: REPORT, emergency_redirect: false, receipt: 'RCPT' })
    const status = container.querySelector('#report-status')!
    await waitFor(() => expect(status.textContent).toContain('Received'))
    const link = screen.queryByRole('link', { name: STATUS })
    expect(link).not.toBeNull()
    expect(link!.getAttribute('href')).toBe('/r/RCPT')
    expect(status.contains(link)).toBe(true)
    expect(status.textContent).toContain('DRAFT — not seated')
    markIsTheHeaders()
    expect(count(status)).toBe(0)
    expect(status.textContent).not.toContain('you can ask about this report')
    showsNoId()
  })

  it('W1: a report with no receipt gets no link, and the page keeps its one mark', async () => {
    const { container } = await send({ disposition: 'admitted', card_id: CARD,
      report_id: REPORT, emergency_redirect: false, receipt: null })
    const status = container.querySelector('#report-status')!
    await waitFor(() => expect(status.textContent).toContain('Received'))
    expect(status.textContent).not.toContain('you can ask about this report')
    expect(screen.queryByRole('link', { name: STATUS })).toBeNull()
    markIsTheHeaders()
    expect(count(status)).toBe(0)
    showsNoId()
  })

  it('W1b: the deflection carries the same link at its foot', async () => {
    const { read } = await send({ disposition: 'admitted', card_id: CARD, report_id: REPORT,
      emergency_redirect: true, receipt: 'RCPT', render_token: 'fictional-render-capability' })
    await waitFor(() => expect(screen.getByRole('heading', { level: 1 })
      .textContent).toContain('call 911'))
    const link = screen.queryByRole('link', { name: STATUS })
    expect(link).not.toBeNull()
    expect(link!.getAttribute('href')).toBe('/r/RCPT')
    markIsTheHeaders()
    showsNoId()
    // The heading alone does not witness the passive render effect.
    await waitFor(() => expect(read.mock.calls.filter(([input]) =>
      input === `/api/reports/${REPORT}/deflection-rendered`)).toHaveLength(1))
  })

  it('W1b: a queued deflection has no receipt, so no link, and the page keeps its one mark', async () => {
    const { read } = await send({ disposition: 'queued', card_id: null, report_id: null,
      emergency_redirect: true, receipt: null })
    await waitFor(() => expect(screen.getByRole('heading', { level: 1 })
      .textContent).toContain('call 911'))
    expect(screen.queryByRole('link', { name: STATUS })).toBeNull()
    markIsTheHeaders()
    await act(async () => { await Promise.resolve() })
    expect(read.mock.calls.filter(([input]) =>
      String(input).endsWith('/deflection-rendered'))).toHaveLength(0)
  })
})

// W-TEL · every emergency number a member can read on a surface web/ serves is a
// tap-to-call link (FD-1 re-cut, its spec's item (a)). Written before the
// anchors and run red on the web cure's base first. Failure modes: a 911 or
// 555-01xx number shown as plain text (the doored front-door head, 92198a659,
// left eight such rows bare: EmergencyHelp, and the report page's sending,
// queued and deflection words); an anchor whose tel: number is not the number
// it shows; a number deleted instead of linked. It walks the DOM, never a
// source grep: the served index.html parsed as a document, the routes
// /emergency-help and an unknown path, the router's error component, and the
// fourteen report-page states listed in SURFACES, each driven at /.
// The server's own pages are not web/'s, and /console and web/src/console/** are the operator's,
// not a member surface; neither is walked. The replies below are the shapes
// the base server produces: ReportOut (packages/spine/api/app.py, the
// admitted return near :816, the queued return near :794, the appeal's near
// :885), DeflectionSealOut (near :563) and SafetyPostureOut (near :1726). A
// failed send is a network failure, which needs no server shape.
// ponytail: jsdom has no layout, so a number hidden or covered on screen is
// not seen here; the browser run of the served page is the upgrade.
const TEL = /911|555-01\d\d/g
const RCPT = 'fictional-receipt-wtel'
const W_CARD = '20000000-0000-4000-8000-000000000041'
const W_REPORT = '20000000-0000-4000-8000-000000000042'
const reportOut = (extra: Record<string, unknown> = {}) => ({
  disposition: 'admitted', card_id: W_CARD, report_id: W_REPORT, appeal_id: null,
  words: null, mark: null, emergency_redirect: false, safety_line_elevated: false,
  receipt: RCPT, render_token: 'fictional-render-capability', ...extra })
const QUEUED = { disposition: 'queued', card_id: null, report_id: null, receipt: null }
const APPEALED = { disposition: 'appealed', appeal_id: '20000000-0000-4000-8000-000000000043',
  words: 'You said this was wrong.', mark: 'DRAFT, not locked', receipt: null }
type Step = 'ok' | 'held' | 'down' | Record<string, unknown>
const reply = (step: Step) => step === 'held' ? new Promise<Response>(() => {})
  : step === 'down' ? Promise.reject(new TypeError('Failed to fetch'))
  : Promise.resolve(new Response(JSON.stringify(step === 'ok'
    ? { sealed: true, already_sealed: false } : step),
  { status: 200, headers: { 'Content-Type': 'application/json' } }))
function wtelFetch(posture: boolean, reports: Step[] = [], seals: Step[] = []) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return reply({ elevate_safety_line: posture })
    if (url === '/api/reports') return reply(reports.shift() ?? 'held')
    if (url === `/api/reports/${W_REPORT}/deflection-rendered`) return reply(seals.shift() ?? 'held')
    return Promise.reject(new Error(`W-TEL: no reply is scripted for ${url}`))
  })
}
async function wtelSend() {
  fireEvent.change(await screen.findByRole('textbox'),
    { target: { value: 'The fictional north ramp light is out.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}
async function wtelContest() {
  await waitFor(() => expect(screen.getByLabelText(/what is wrong/i)).toBeTruthy())
  fireEvent.change(screen.getByLabelText(/what is wrong/i),
    { target: { value: 'Nobody came to clear the ramp.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}
const statusSays = (words: string) => waitFor(() =>
  expect(document.querySelector('#report-status')?.textContent).toContain(words))
const deflected = () => waitFor(() =>
  expect(screen.getByRole('heading', { level: 1 }).textContent).toContain('call 911 now'))
const retry = () => screen.findByRole('button', { name: 'Try recording this guidance again' })

// Each surface, driven to its state; it returns the root to walk.
const SURFACES: Record<string, () => Promise<ParentNode>> = {
  'served index.html': async () => new DOMParser().parseFromString(served, 'text/html'),
  'route /emergency-help': async () => { wtelFetch(false); await at('/emergency-help'); return document.body },
  'route unknown path': async () => { wtelFetch(false); await at('/no-such-wtel-page'); return document.body },
  'route error component': async () => {
    const ErrorPage = router.options.defaultErrorComponent!
    render(<RouterContextProvider router={router}>
      <ErrorPage error={new Error('W-TEL fictional crash')} reset={() => {}} />
    </RouterContextProvider>)
    return document.body
  },
  'report idle, guidance shown': async () => {
    wtelFetch(true); await at('/')
    await waitFor(() => expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy())
    return document.body
  },
  'report sending': async () => {
    wtelFetch(false, ['held']); await at('/'); await wtelSend()
    await screen.findByRole('button', { name: 'Sending…' }); return document.body
  },
  'report failed': async () => {
    wtelFetch(false, ['down']); await at('/'); await wtelSend()
    await waitFor(() => expect(document.querySelector('#report-status .banner')).toBeTruthy())
    await screen.findByRole('button', { name: 'Send report' }); return document.body
  },
  'report admitted with receipt': async () => {
    wtelFetch(false, [reportOut()]); await at('/'); await wtelSend()
    await statusSays('Received.'); return document.body
  },
  'report queued': async () => {
    wtelFetch(false, [reportOut(QUEUED)]); await at('/'); await wtelSend()
    await statusSays('waiting in line'); return document.body
  },
  'contest sending': async () => {
    wtelFetch(false, [reportOut(), 'held']); await at('/'); await wtelSend(); await wtelContest()
    await waitFor(() => expect(screen.queryByLabelText(/what is wrong/i)).toBeNull())
    return document.body
  },
  'contest failed': async () => {
    wtelFetch(false, [reportOut(), 'down']); await at('/'); await wtelSend(); await wtelContest()
    await statusSays('Please try again.'); return document.body
  },
  'contest replied': async () => {
    wtelFetch(false, [reportOut(), reportOut(APPEALED)]); await at('/'); await wtelSend()
    await wtelContest(); await statusSays('You said this was wrong.'); return document.body
  },
  'deflection admitted, seal pending': async () => {
    const f = wtelFetch(false, [reportOut({ emergency_redirect: true })], ['held'])
    await at('/'); await wtelSend(); await deflected()
    await waitFor(() => expect(f.mock.calls.some(([u]) => String(u).endsWith('/deflection-rendered'))).toBe(true))
    return document.body
  },
  'deflection admitted, seal confirmed': async () => {
    wtelFetch(false, [reportOut({ emergency_redirect: true })], ['ok'])
    await at('/'); await wtelSend(); await deflected()
    await screen.findByText('This guidance was recorded.'); return document.body
  },
  'deflection admitted, seal failed': async () => {
    wtelFetch(false, [reportOut({ emergency_redirect: true })], ['down'])
    await at('/'); await wtelSend(); await deflected(); await retry(); return document.body
  },
  'deflection admitted, seal retrying': async () => {
    wtelFetch(false, [reportOut({ emergency_redirect: true })], ['down', 'held'])
    await at('/'); await wtelSend(); await deflected()
    fireEvent.click(await retry())
    await waitFor(async () => expect((await retry()).hasAttribute('disabled')).toBe(true))
    return document.body
  },
  'deflection queued': async () => {
    wtelFetch(false, [reportOut({ ...QUEUED, emergency_redirect: true })])
    await at('/'); await wtelSend(); await deflected(); return document.body
  },
  'contest-driven deflection': async () => {
    wtelFetch(false, [reportOut(), reportOut({ ...APPEALED, emergency_redirect: true })], ['ok'])
    await at('/'); await wtelSend(); await wtelContest(); await deflected()
    return document.body
  },
}

// How often each number shows on each surface, as this walk measured it at
// the web cure's base (9088116b4), with two exceptions: the served page's
// counts are this change's own (the base serves no number), and the unknown
// path shows each number once where the base showed it twice (the root's
// line and Stranded's own), because FD-I above keeps one standing banner.
// A surface showing a number fewer times than this fails: a deletion.
const SHOWN: Record<string, Record<string, number>> = {
  'served index.html': { '911': 2, '555-0199': 2, '555-0100': 1 },
  'route /emergency-help': { '911': 2, '555-0199': 2 },
  'route unknown path': { '911': 1, '555-0199': 1 },
  'route error component': { '911': 1, '555-0199': 1 },
  'report idle, guidance shown': { '911': 2, '555-0199': 2 },
  'report sending': { '911': 1, '555-0199': 1, '555-0100': 1 },
  'report failed': { '911': 1, '555-0199': 1, '555-0100': 1 },
  'report admitted with receipt': { '911': 1, '555-0199': 1 },
  'report queued': { '911': 2, '555-0199': 1, '555-0100': 1 },
  'contest sending': { '911': 1, '555-0199': 1 },
  'contest failed': { '911': 1, '555-0199': 1 },
  'contest replied': { '911': 1, '555-0199': 1 },
  'deflection admitted, seal pending': { '911': 3, '555-0199': 2 },
  'deflection admitted, seal confirmed': { '911': 3, '555-0199': 2 },
  'deflection admitted, seal failed': { '911': 3, '555-0199': 2 },
  'deflection admitted, seal retrying': { '911': 3, '555-0199': 2 },
  'deflection queued': { '911': 3, '555-0199': 2 },
  'contest-driven deflection': { '911': 3, '555-0199': 2 },
}

function wtelRows(surface: string, root: ParentNode) {
  const rows: string[] = []
  const seen: Record<string, number> = {}
  const doc = root instanceof Document ? root : document
  const walk = doc.createTreeWalker(root instanceof Document ? root.body : root as Node, NodeFilter.SHOW_TEXT)
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    if (n.parentElement?.closest('script,style')) continue
    for (const [number] of (n.nodeValue ?? '').matchAll(TEL)) {
      seen[number] = (seen[number] ?? 0) + 1
      if (n.parentElement?.closest('a')?.getAttribute('href') !== `tel:${number}`) {
        rows.push(`${surface}: bare ${number} in "${(n.parentElement?.textContent ?? '').replace(/\s+/g, ' ').trim().slice(0, 48)}"`)
      }
    }
  }
  const body = root instanceof Document ? root.body : root as Element
  for (const a of body.querySelectorAll('a[href^="tel:"]')) {
    const shown = [...(a.textContent ?? '').matchAll(TEL)].map(([n]) => n)
    const href = a.getAttribute('href')!
    if (shown.length === 0 || shown.some((n) => `tel:${n}` !== href)) {
      rows.push(`${surface}: ${href} shows "${(a.textContent ?? '').trim()}"`)
    }
  }
  for (const [number, count] of Object.entries(SHOWN[surface] ?? {})) {
    if ((seen[number] ?? 0) < count) rows.push(`${surface}: ${number} shown ${seen[number] ?? 0} times, expected at least ${count}`)
  }
  return rows
}

describe('W-TEL — every emergency number on a web member surface is a tel: link', () => {
  for (const [surface, drive] of Object.entries(SURFACES)) {
    it(`W-TEL ${surface}`, async () => {
      expect(wtelRows(surface, await drive())).toEqual([])
    })
  }
})

// W-MARK · every surface W-TEL walks carries ruling 147's page mark exactly
// once: the standing header's (FD-1 re-cut, round 2).
// Run red on round 1's head first, where every surface showing her receipt
// link counted two.
// Failure modes: a second page mark beside the header's (the receipt link's,
// or any other); the header's mark deleted or moved out of the header. It
// counts the mark in the surface's text nodes outside script and style, as
// W-TEL reads numbers, and how many of those sit inside a <header>.
// ponytail: jsdom has no layout, so a mark hidden on screen still counts
// here; the browser count of the served page is the upgrade.
function pageMarks(root: ParentNode) {
  const doc = root instanceof Document ? root : document
  const walk = doc.createTreeWalker(root instanceof Document ? root.body : root as Node, NodeFilter.SHOW_TEXT)
  const marks = { total: 0, inHeader: 0 }
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    if (n.parentElement?.closest('script,style')) continue
    const found = (n.nodeValue ?? '').split('DRAFT, not locked').length - 1
    marks.total += found
    if (n.parentElement?.closest('header')) marks.inHeader += found
  }
  return marks
}

describe('W-MARK — every web member surface carries its page mark once', () => {
  for (const [surface, drive] of Object.entries(SURFACES)) {
    it(`W-MARK ${surface}`, async () => {
      expect(pageMarks(await drive())).toEqual({ total: 1, inHeader: 1 })
    })
  }
})
