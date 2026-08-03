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
//   1. AC-7 says "on BOTH surfaces". There is no OPERATOR surface —
//      pieces 1–3 built the console's data and one endpoint, never a
//      screen. Half of the criterion has nothing to test.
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
import { render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

const CAMPUS_SAFETY = '555-0199'

/** Mount the PRODUCTION router at one path. Never a rebuilt copy. */
async function at(path: string) {
  const r = router
  r.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={r} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

afterEach(() => {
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
  })

  it('reaches a MATCHED route, not only the failure paths', async () => {
    // The defect `151bbc8` cured: the root rendered `() => <Outlet />`,
    // so only 404/error carried the line and every matched route
    // inherited nothing.
    await at('/emergency-help')
    expect(screen.getByRole('banner').textContent).toContain('911')
  })
})

describe("AC-7's two NAMED failures", () => {
  it('moves FOCUS to the status region when the async result lands',
     async () => {
    // "An axe-clean page that DROPS FOCUS on route change … is red."
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify({ disposition: 'admitted', card_id: 'c', report_id: 'r',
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
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify({ disposition: 'admitted', card_id: 'c', report_id: 'r',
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
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  for (const path of ['/', '/emergency-help']) {
    it(`finds no violation on ${path}, and REPORTS what it could not judge`,
       async () => {
      const { container } = await at(path)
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
    // …and half of them have no surface to be performed on at all.
    const operatorTasks = ['triage', 'route/assign', 'compose/approve',
                           'delivery inspection', 'correction']
    expect(operatorTasks.every((t) => owed.includes(t))).toBe(true)
  })
})
