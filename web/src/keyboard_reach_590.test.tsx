import { cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it } from 'vitest'

import { KEYBOARD_REACH_IDS, createKeyboardReachHarness } from './keyboard_reach_590.fixture'
import { router } from './router'
import './console/ConsoleShell' // before the first test: /console loads it on demand

const originalFetch = window.fetch

afterEach(() => {
  cleanup()
  window.fetch = originalFetch
})

async function renderAt(initialPath: string, harness: ReturnType<typeof createKeyboardReachHarness>) {
  window.fetch = harness.fetch
  router.update({ history: createMemoryHistory({ initialEntries: [initialPath] }) })
  await router.load()
  return render(<RouterProvider router={router} />)
}

function nextTabbableAfter(root: ParentNode, anchor: Element): HTMLElement | null {
  const selector = 'a[href], button, input:not([type="hidden"]), select, textarea, summary, [tabindex]'
  const candidates = Array.from(root.querySelectorAll<HTMLElement>(selector))
    .filter((el) => el.tabIndex >= 0 && !el.matches(':disabled'))
  for (const el of candidates) {
    const rel = anchor.compareDocumentPosition(el)
    if ((rel & Node.DOCUMENT_POSITION_FOLLOWING) !== 0 || (rel & Node.DOCUMENT_POSITION_CONTAINED_BY) !== 0) {
      return el
    }
  }
  return null
}

describe('keyboard reach #590 fixture and #961 keyboard-only journeys', () => {
  it('completes Journey 1 (report -> receipt -> contest -> urgent deflection -> 1-Tab 911) with zero focus drops', async () => {
    const harness = createKeyboardReachHarness()
    await renderAt('/', harness)

    await waitFor(() => {
      expect(document.querySelector('#content')).not.toBeNull()
      expect(document.querySelector('#intake-emergency-heading')).toBeNull()
    })

    const content = document.querySelector<HTMLTextAreaElement>('#content')!
    const submit = document.querySelector<HTMLButtonElement>('button[data-action-key="report-submit"]')!
    expect(submit.disabled).toBe(true)

    content.focus()
    fireEvent.change(content, {
      target: { value: 'Fictional north ramp light out near hall@example.edu call 555-0100.' },
    })
    await waitFor(() => expect(submit.disabled).toBe(false))

    submit.focus()
    fireEvent.submit(content.form!)

    await waitFor(() => {
      expect(document.querySelector(`a[href="/r/${KEYBOARD_REACH_IDS.receipt}"]`)).not.toBeNull()
      expect(document.querySelector('#contest-why')).not.toBeNull()
      expect(document.activeElement).not.toBe(document.body)
      expect(document.activeElement?.id).toBe('report-status')
    })

    const contest = document.querySelector<HTMLTextAreaElement>('#contest-why')!
    const contestSubmit = document.querySelector<HTMLButtonElement>(
      `button[data-action-key="appeal-submit:${KEYBOARD_REACH_IDS.receipt}"]`,
    )!
    contest.focus()
    fireEvent.change(contest, {
      target: { value: 'Fictional urgent follow-up for east stair at example.edu 555-0199.' },
    })
    await waitFor(() => expect(contestSubmit.disabled).toBe(false))

    contestSubmit.focus()
    fireEvent.submit(contest.form!)

    await waitFor(() => {
      const heading = document.querySelector<HTMLElement>('main.deflection h1')
      expect(heading).not.toBeNull()
      expect(document.activeElement).toBe(heading)
      expect(harness.getSummary().deflectionSeals).toBe(1)
    })

    const heading = document.querySelector<HTMLElement>('main.deflection h1')!
    const firstTabAfterHeading = nextTabbableAfter(document, heading)
    expect(firstTabAfterHeading?.tagName).toBe('A')
    expect(firstTabAfterHeading?.getAttribute('href')).toBe('tel:911')
    expect(firstTabAfterHeading?.closest('main.deflection')).not.toBeNull()
    expect(harness.getReadErrors()).toEqual([])
    expect(harness.getSummary().reportSubmissions).toBe(2)
  })

  it('completes Journey 2 (sign-in -> #961 Enter/.confirmstep/Escape/Cancel/Confirm on Appeals, RecordRequests, SeriousEvent)', async () => {
    const harness = createKeyboardReachHarness()
    await renderAt('/console', harness)

    await waitFor(() => {
      expect(document.querySelector('#op-handle')).not.toBeNull()
    })

    const handle = document.querySelector<HTMLInputElement>('#op-handle')!
    const password = document.querySelector<HTMLInputElement>('#op-password')!
    fireEvent.change(handle, { target: { value: KEYBOARD_REACH_IDS.operatorHandle } })
    fireEvent.change(password, { target: { value: KEYBOARD_REACH_IDS.operatorPassword } })
    const signInButton = handle.form!.querySelector<HTMLButtonElement>('button[type="submit"]')!
    await waitFor(() => expect(signInButton.disabled).toBe(false))
    fireEvent.submit(handle.form!)

    await waitFor(() => {
      expect(document.querySelector('.signin form')).toBeNull()
      expect(document.querySelector('section[aria-label="Open appeals"] select')).not.toBeNull()
      expect(document.querySelector('section[aria-label="Record requests"] select')).not.toBeNull()
      expect(
        Array.from(document.querySelectorAll<HTMLButtonElement>('.sebox button'))
          .some((btn) => btn.textContent?.includes('Activate serious-event mode')),
      ).toBe(true)
    })

    // 2A. Appeals #961 keyboard-only route (Enter -> .confirmstep -> Escape -> Cancel -> Confirm).
    const appealOutcome = document.querySelector<HTMLSelectElement>(
      `#appeal-outcome-${KEYBOARD_REACH_IDS.appealId}`,
    )!
    const appealReason = document.querySelector<HTMLInputElement>(
      `#appeal-answer-reason-${KEYBOARD_REACH_IDS.appealId}`,
    )!
    const appealHold = document.querySelector<HTMLButtonElement>(
      `#appeal-answer-act-${KEYBOARD_REACH_IDS.appealId}`,
    )!
    fireEvent.change(appealOutcome, { target: { value: 'covered' } })
    fireEvent.change(appealReason, { target: { value: 'Fictional keyboard verification reason.' } })
    await waitFor(() => expect(appealHold.disabled).toBe(false))

    appealHold.focus()
    fireEvent.keyDown(appealHold, { key: 'Enter' })
    await waitFor(() => {
      const step = document.querySelector<HTMLElement>('section[aria-label="Open appeals"] .confirmstep')
      expect(step).not.toBeNull()
      expect(document.activeElement).toBe(step)
    })
    expect(harness.getSummary().appealAnswered).toBe(false)

    // Escape dismisses .confirmstep and returns focus to the hold button.
    const appealsStep1 = document.querySelector<HTMLElement>('section[aria-label="Open appeals"] .confirmstep')!
    fireEvent.keyDown(appealsStep1, { key: 'Escape' })
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Open appeals"] .confirmstep')).toBeNull()
      expect(document.activeElement).toBe(appealHold)
    })
    expect(harness.getSummary().appealAnswered).toBe(false)

    // Re-open with Enter -> Cancel button dismisses and returns focus.
    fireEvent.keyDown(appealHold, { key: 'Enter' })
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Open appeals"] .confirmstep')).not.toBeNull()
    })
    const appealsCancel = Array.from(
      document.querySelectorAll<HTMLButtonElement>('section[aria-label="Open appeals"] .confirmstep button'),
    ).find((btn) => btn.textContent === 'Cancel')!
    fireEvent.click(appealsCancel)
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Open appeals"] .confirmstep')).toBeNull()
      expect(document.activeElement).toBe(appealHold)
    })

    // Re-open with Enter -> Confirm commits POST and keeps focus off document.body.
    fireEvent.keyDown(appealHold, { key: 'Enter' })
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Open appeals"] .confirmstep')).not.toBeNull()
    })
    const appealsConfirm = document.querySelector<HTMLButtonElement>(
      `#appeal-answer-act-${KEYBOARD_REACH_IDS.appealId}-confirm`,
    )!
    appealsConfirm.focus()
    fireEvent.click(appealsConfirm)
    await waitFor(() => {
      expect(harness.getSummary().appealAnswered).toBe(true)
      expect(document.querySelector('section[aria-label="Open appeals"] .esccalm')).not.toBeNull()
      expect(document.activeElement).not.toBe(document.body)
    })

    // 2B. RecordRequests #961 keyboard-only route.
    const recordSelect = document.querySelector<HTMLSelectElement>('section[aria-label="Record requests"] select')!
    const recordHold = document.querySelector<HTMLButtonElement>(`#answer-${KEYBOARD_REACH_IDS.recordRequestId}`)!
    fireEvent.change(recordSelect, { target: { value: 'proofing_needed' } })
    await waitFor(() => expect(recordHold.disabled).toBe(false))

    recordHold.focus()
    fireEvent.keyDown(recordHold, { key: 'Enter' })
    await waitFor(() => {
      const step = document.querySelector<HTMLElement>('section[aria-label="Record requests"] .confirmstep')
      expect(step).not.toBeNull()
      expect(document.activeElement).toBe(step)
    })
    expect(harness.getSummary().recordRequestAnswered).toBe(false)

    fireEvent.keyDown(
      document.querySelector<HTMLElement>('section[aria-label="Record requests"] .confirmstep')!,
      { key: 'Escape' },
    )
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Record requests"] .confirmstep')).toBeNull()
      expect(document.activeElement).toBe(recordHold)
    })

    fireEvent.keyDown(recordHold, { key: 'Enter' })
    await waitFor(() => {
      expect(document.querySelector('section[aria-label="Record requests"] .confirmstep')).not.toBeNull()
    })
    const recordConfirm = document.querySelector<HTMLButtonElement>(
      `#answer-${KEYBOARD_REACH_IDS.recordRequestId}-confirm`,
    )!
    recordConfirm.focus()
    fireEvent.click(recordConfirm)
    await waitFor(() => {
      expect(harness.getSummary().recordRequestAnswered).toBe(true)
      expect(document.querySelector('section[aria-label="Record requests"]')?.textContent).toContain('No record requests.')
      expect(document.activeElement).not.toBe(document.body)
    })

    // 2C. SeriousEvent #961 keyboard-only route.
    const activateToggle = Array.from(document.querySelectorAll<HTMLButtonElement>('.sebox button'))
      .find((btn) => btn.textContent?.includes('Activate serious-event mode'))!
    activateToggle.focus()
    fireEvent.click(activateToggle)
    await waitFor(() => {
      expect(document.querySelector('.sebox .seform textarea')).not.toBeNull()
    })
    const seReason = document.querySelector<HTMLTextAreaElement>('.sebox .seform textarea')!
    const seHold = document.querySelector<HTMLButtonElement>('.sebox .seform button.signhold')!
    fireEvent.change(seReason, { target: { value: 'Fictional severe weather drill for keyboard check.' } })
    await waitFor(() => expect(seHold.disabled).toBe(false))

    seHold.focus()
    fireEvent.keyDown(seHold, { key: 'Enter' })
    await waitFor(() => {
      const step = document.querySelector<HTMLElement>('.sebox .seform .confirmstep')
      expect(step).not.toBeNull()
      expect(document.activeElement).toBe(step)
    })
    expect(harness.getSummary().seriousEventActive).toBe(false)

    fireEvent.keyDown(document.querySelector<HTMLElement>('.sebox .seform .confirmstep')!, { key: 'Escape' })
    await waitFor(() => {
      expect(document.querySelector('.sebox .seform .confirmstep')).toBeNull()
      expect(document.activeElement).toBe(seHold)
    })

    fireEvent.keyDown(seHold, { key: 'Enter' })
    await waitFor(() => {
      expect(document.querySelector('.sebox .seform .confirmstep')).not.toBeNull()
    })
    const seConfirm = Array.from(
      document.querySelectorAll<HTMLButtonElement>('.sebox .seform .confirmstep button'),
    ).find((btn) => btn.textContent?.startsWith('Confirm:'))!
    seConfirm.focus()
    fireEvent.click(seConfirm)

    await waitFor(() => {
      expect(harness.getSummary().seriousEventActive).toBe(true)
      expect(document.querySelector('.sebox')?.textContent).toContain('Serious-event mode activated campus-wide.')
      expect(document.querySelector('.sebox .seform')).toBeNull()
      expect(document.activeElement).not.toBe(document.body)
    })

    expect(harness.getReadErrors()).toEqual([])
  })

  it('refuses invalid credentials and unauthenticated console reads cleanly', async () => {
    const harness = createKeyboardReachHarness()
    const unauth = await harness.fetch('/api/console/appeals')
    expect(unauth.status).toBe(401)
    const badLogin = await harness.fetch('/api/console/session/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ handle: KEYBOARD_REACH_IDS.operatorHandle, password: 'wrong-fictional-password' }),
    })
    expect(badLogin.status).toBe(401)
    expect(harness.isSignedIn()).toBe(false)
  })
})
