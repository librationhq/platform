// THE SWEEP OF MAIN 4fd1705d — the member returns, finds her decision,
// appeals it and reads the human's answer: the report page's own half, by
// keyboard alone, through the accessibility tree jsdom builds. Its server
// half is `packages/spine/tests/test_sweep_member_returns_and_appeals.py`.
//
// It drives the PRODUCTION router, with `fetch` answered by hand in the
// server's own reply shapes. jsdom has no layout and no assistive
// technology: "by keyboard" here means every control she uses is reached by
// focus (a native control, enabled, in the tab order) and activated as a
// native button is (Enter or Space fires its click); "the accessibility
// tree" means roles and accessible names as testing-library computes them.
// Neither is a screen reader, and neither proves what one would say.
//
// A kept promise is a plain `it`. A broken one is `it.fails` (vitest's own
// expected-failure form: it passes only while its assertion fails), with
// the tree's two mark lines in the comment above it. Fictional data only.
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

const RECEIPT = 'fictional-receipt-for-the-sweep-only-xxxxxx'
const HELD = 'You said this was wrong. A named human holds that.'

afterEach(() => vi.restoreAllMocks())

/** The server, in its own reply shapes: a calm posture, an admitted report
 *  with her receipt, and a contest held by a named human. */
function serve() {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    const body = init?.body ? JSON.parse(String(init.body)) : null
    const reply = url === '/api/intake/safety-posture'
      ? { elevate_safety_line: false }
      : body?.appeal
        ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
            appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
            emergency_redirect: false }
        : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
            receipt: RECEIPT, render_token: 'fictional-render-capability',
            emergency_redirect: false }
    return new Response(JSON.stringify(reply), {
      status: 200, headers: { 'Content-Type': 'application/json' } })
  })
  router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
  return render(<RouterProvider router={router} />)
}

/** Reach a control by focus, as Tab would, and press it, as Enter would. */
function press(control: HTMLElement) {
  expect(control.tabIndex).toBeGreaterThanOrEqual(0)
  expect((control as HTMLButtonElement).disabled ?? false).toBe(false)
  control.focus()
  expect(document.activeElement).toBe(control)
  fireEvent.click(control)
}

/** Type into a named field she reached by focus. */
function type(field: HTMLElement, words: string) {
  field.focus()
  expect(document.activeElement).toBe(field)
  fireEvent.change(field, { target: { value: words } })
}

describe('the sweep: her report and her receipt, by keyboard', () => {
  it('she reports, lands on the answer, and reaches her receipt link by name', async () => {
    serve()
    type(await screen.findByRole('textbox', { name: 'What is happening, and where?' }),
         'The fictional Loop Hall lounge lights are out.')
    press(screen.getByRole('button', { name: 'Send report' }))
    const status = screen.getByRole('status')
    await waitFor(() => expect(status.textContent).toContain('Received'))
    // focus follows the answer (AC-7), so a keyboard is where the news is
    expect(document.activeElement).toBe(status)
    const link = screen.getByRole('link', { name: "Your report's status" })
    expect(link.getAttribute('href')).toBe(`/r/${RECEIPT}`)
    expect(link.tabIndex).toBe(0)
    expect(status.textContent).toContain('Keep this link')
    // the contest she may file next is named for the accessibility tree
    expect(screen.getByRole('textbox', {
      name: 'What is wrong with how this was handled?' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Say this is wrong' })).toBeTruthy()
  })

  // The report's own answer moves focus to the status region; the contest's
  // answer does not. Her button is removed while the contest is sent, so a
  // keyboard is left on the document's body, before the safety line and the
  // form, with the answer announced politely somewhere below.
  // EXPECTED_FAILURE: #1047, the report page moves focus to the status region when the contest's answer lands, as it does for the report's (AC-7's focus recovery; keyboard reach is #590's, under floor #454, by `test_completion_walk`'s header, which does not name this defect); today the pressed button unmounts and focus falls to the body
  // EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx
  it.fails('she says "this is wrong" by keyboard and focus lands on the answer', async () => {
    serve()
    type(await screen.findByRole('textbox', { name: 'What is happening, and where?' }),
         'The fictional Loop Hall lounge lights are out.')
    press(screen.getByRole('button', { name: 'Send report' }))
    const status = screen.getByRole('status')
    await waitFor(() => expect(status.textContent).toContain('Received'))
    type(screen.getByRole('textbox', { name: 'What is wrong with how this was handled?' }),
         'Nobody has come to look at the lounge.')
    press(screen.getByRole('button', { name: 'Say this is wrong' }))
    await waitFor(() => expect(status.textContent).toContain(HELD))
    expect(document.activeElement).toBe(status)
  })
})
