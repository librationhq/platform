/// <reference types="vite/client" />
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { RouterContextProvider } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import served from '../index.html?raw'
import { admitted, at, deferred, norm, REPORT, response, staticDocument, submit } from './FrontDoor.fixture'
import { router } from './router'
import { StandingHelpEnhancement } from './SafetyLine'

const safetyCall = 'Emergency? Call 911 now, or Campus Safety at 555-0199 (demo).'
const safetyNoWait = 'This page never waits on AI for an emergency.'
const safetyLink = 'Is this an emergency?'
const helpHeading = 'If someone may be in danger'
const draft = 'DRAFT — not seated'
const received = 'Received. Your report is on the record.'
const keepReceipt = 'Keep this link to see what happens to your report. We cannot give it to you again.'
const contestLabel = 'What is wrong with how this was handled?'
const contestButton = 'Say this is wrong'
const deflectionHeading = 'If someone may be in danger, call 911 now'
const continues = 'Your report was not discarded — it continues on the normal path too, and the campus team will see it.'
const sealFailure = 'We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.'
const retryLabel = 'Try recording this guidance again'

function element(root: ParentNode, selector: string) {
  const match = root.querySelector<HTMLElement>(selector)
  if (!match) throw new Error(`Missing browser text placement ${selector}`)
  return match
}

function words(node: HTMLElement, omit?: string) {
  if (!omit) return norm(node.textContent?.normalize('NFC'))
  const copy = node.cloneNode(true) as HTMLElement
  for (const part of copy.querySelectorAll(omit)) part.remove()
  return norm(copy.textContent?.normalize('NFC'))
}

function standing(line: HTMLElement) {
  expect(line.getAttribute('aria-label')).toBe('Emergency guidance') // T-002
  const speech = `${safetyCall} ${safetyNoWait}`
  expect(words(line, 'a[href="/emergency-help"]')).toBe(speech) // T-003
  expect(words(line)).toBe(`${speech} ${safetyLink}`) // T-191
  expect(words(element(line, 'a[href="/emergency-help"]'))).toBe(safetyLink) // T-004
}

function receipt(paragraph: HTMLElement) {
  expect(words(paragraph, 'small, a')).toBe(keepReceipt) // T-032
  expect(words(element(paragraph, 'small'))).toBe(draft) // T-009
}

type Reply = Record<string, unknown> | Promise<Response> | Error
const capability = { receipt: 'fictional-text-pin-receipt', render_token: 'fictional-text-pin-render' }
const queued = { disposition: 'queued', card_id: null, report_id: null, receipt: null }

function fictionalReplies({ posture = false, reports = [], seals = [] }: {
  posture?: boolean | Promise<Response>; reports?: Reply[]; seals?: Reply[]
} = {}) {
  const unexpected: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const method = init?.method ?? 'GET'
    const path = String(input)
    if (method === 'GET' && path === '/api/intake/safety-posture') {
      return posture instanceof Promise ? posture : Promise.resolve(response({ elevate_safety_line: posture }))
    }
    const script = method === 'POST' && path === '/api/reports' ? reports
      : method === 'POST' && path === `/api/reports/${REPORT}/deflection-rendered` ? seals
      : undefined
    const next = script?.shift()
    if (next instanceof Error) return Promise.reject(next)
    if (next instanceof Promise) return next
    if (next) return Promise.resolve(response(next))
    unexpected.push(`${method} ${path}`)
    return Promise.reject(new Error('Browser text fixture has no reply for this request'))
  })
  return {
    checked() {
      expect(unexpected).toEqual([])
      expect(reports).toEqual([])
      expect(seals).toEqual([])
    },
  }
}

async function reportWith(replies: Parameters<typeof fictionalReplies>[0]) {
  const scripted = fictionalReplies(replies)
  const { container } = await at('/')
  await submit(container)
  return { container, ...scripted }
}

function submitContest(container: HTMLElement) {
  const field = within(container).getByRole('textbox', { name: contestLabel })
  fireEvent.change(field, { target: { value: 'The fictional ramp is still blocked.' } })
  fireEvent.click(within(container).getByRole('button', { name: contestButton }))
}

function deflection(main: HTMLElement) {
  expect(words(element(main, 'h1'))).toBe(deflectionHeading) // T-034
  expect(words(element(main, ':scope > p:nth-of-type(1)'))).toBe( // T-035
    'Your words suggest this could be an emergency. Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately.',
  )
  expect(words(element(main, ':scope > p.dim'))).toBe( // T-042
    'This screen is shown by a fixed rule, before any AI reads your report. It errs toward showing you this — a false alarm here is cheap; a missed emergency is not.',
  )
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('founder browser text placements at the #444 inventory pin', () => {
  it('pins the served shell and script-free emergency help', () => {
    const page = new DOMParser().parseFromString(served, 'text/html')
    standing(element(page, '#standing-safety .safety-line'))
    expect(words(element(page, '#standing-safety > small'))).toBe('DRAFT, not locked') // T-005
    const main = element(page, '#root > main')
    expect(words(element(main, 'h1'))).toBe(helpHeading) // T-006
    expect(words(element(main, 'p:nth-of-type(1)'))).toBe( // T-007
      'Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers.',
    )
    expect(words(element(main, 'p:nth-of-type(2)'))).toBe( // T-008
      'This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo).',
    )
    expect(words(element(main, ':scope > small'))).toBe(draft) // T-009
  })

  it('pins the React standing frame, routed safety link and fictional session', async () => {
    // T-020, retired. Preserve the #444 canonical template and use the original fictional fixture member.
    const fixtureMember = 'member-demo@example.edu'
    const retiredTemplate = "Reporting as {DEV_MEMBER} (local dev session — fictional)."
    const approvedTemplate = norm(retiredTemplate.normalize('NFC').replace(/\\n/g, '\n'))
    const { webcrypto } = await vi.importActual<{ webcrypto: Crypto }>('node:crypto')
    const digest = await webcrypto.subtle.digest('SHA-256', new TextEncoder().encode(approvedTemplate))
    const approvedDigest = Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, '0')).join('')
    expect(approvedDigest).toBe(
      '09dc2158270fa5e6c8b7ba87ee8b134decdcf1badf29923d8242e827202ec2c5',
    )
    const retiredRendering = approvedTemplate.replace('{DEV_MEMBER}', fixtureMember)
    const expectRetiredAttributionAbsent = (root: HTMLElement) => {
      const rendered = words(root)
      const finding = 'T-020 retired reporter attribution rendered'
      expect(rendered, finding).not.toContain(approvedTemplate)
      expect(rendered, finding).not.toContain(retiredRendering)
    }
    const posture = deferred()
    const replies = fictionalReplies({ posture: posture.promise })
    const { container } = await at('/')
    standing(element(container, 'header .safety-line'))
    expect(words(element(container, 'header > small'))).toBe('DRAFT, not locked') // T-005
    expectRetiredAttributionAbsent(container)
    await act(async () => { posture.resolve(response({ elevate_safety_line: true })) })
    await waitFor(() => {
      const guidance = element(container, '.intake-emergency-guidance')
      expect(words(element(guidance, 'h2'))).toBe(helpHeading) // T-006
      standing(element(guidance, '.safety-line'))
    })
    expectRetiredAttributionAbsent(container)
    replies.checked()
  })

  it('pins live guidance while opening and after navigation is unconfirmed', async () => {
    const reset = staticDocument()
    try {
      const replies = fictionalReplies()
      const { container } = await at('/')
      element(document, '#root').replaceChildren(container)
      render(<StandingHelpEnhancement router={router} />)
      let rejectNavigation!: (error: Error) => void
      const navigation = new Promise<void>((_, reject) => { rejectNavigation = reject })
      const navigate = vi.spyOn(router, 'navigate').mockReturnValue(navigation)
      const link = element(document, '#standing-safety a[href="/emergency-help"]')
      const status = element(document, '[data-standing-help-status]')
      fireEvent.click(link)
      expect(navigate).toHaveBeenCalledOnce()
      expect(words(status)).toBe( // T-010
        'Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.',
      )
      await act(async () => { rejectNavigation(new Error('Fictional route navigation failed')) })
      expect(words(status)).toBe( // T-011
        'Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.',
      )
      replies.checked()
    } finally {
      cleanup()
      reset()
    }
  })

  it('pins the emergency-help route', async () => {
    const { container } = await at('/emergency-help')
    const main = element(container, 'main[data-emergency-help]')
    expect(words(element(main, 'h1'))).toBe(helpHeading) // T-006
    expect(words(element(main, 'p:nth-of-type(1)'))).toBe( // T-012
      'Call 911 now. Then, if you can, tell Campus Safety: 555-0199 (demo) — they coordinate with emergency services on campus.',
    )
    expect(words(element(main, 'p:nth-of-type(2)'))).toBe( // T-013
      'A person answers those numbers. Nothing on this page — and no AI — stands between you and them.',
    )
    expect(words(element(main, 'p > a[href="/"]'))).toBe('Back to reporting a non-emergency campus issue') // T-014
  })

  it('pins the distinct not-found and route-error fallback copy', async () => {
    const { container } = await at('/fictional-missing-text-pin-route')
    const ErrorPage = router.options.defaultErrorComponent!
    const failed = render(<RouterContextProvider router={router}>
      <ErrorPage error={new Error('Fictional render error')} reset={() => {}} />
    </RouterContextProvider>)
    expect(words(element(container, 'main[data-standing-safety-fallback] > h1'))).toBe('That page does not exist')
    expect(words(element(container, 'main[data-standing-safety-fallback] > p'))).toBe( // T-017
      'The page you asked for is not here — but the numbers above are, and a person answers them.',
    )
    expect(words(element(container, 'main[data-standing-safety-fallback] > a[href="/"]'))).toBe('Go to the report form')
    expect(words(element(failed.container, 'main[data-standing-safety-fallback] > h1'))).toBe('Something went wrong here')
    expect(failed.container.querySelector('main[data-standing-safety-fallback] > p')).toBeNull()
    expect(words(element(failed.container, 'main[data-standing-safety-fallback] > a[href="/"]'))).toBe('Go to the report form')
  })

  it('pins the pending and unconfirmed report banners independently', async () => {
    const pending = deferred()
    const report = await reportWith({ reports: [pending.promise] })
    const banner = () => element(report.container, '#report-status .banner--pending')
    expect(words(banner())).toBe( // T-024
      'Not yet received. If this page closes before confirmation, your report is NOT saved. Call Campus Facilities 555-0100 (demo), or use the manual path.',
    )
    await act(async () => { pending.reject(new TypeError('Fictional connection lost')) })
    expect(words(banner(), 'small')).toBe( // T-025
      'We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now.',
    )
    expect(words(element(banner(), 'small'))).toBe(draft) // T-009
    report.checked()
  })

  it.each([false, true])('pins admitted receipt and contest placements when receipt is %s', async (hasReceipt) => {
    const report = await reportWith({ reports: [admitted(hasReceipt ? capability : {})] })
    const banner = await waitFor(() => element(report.container, '#report-status .banner--ok'))
    expect(words(banner, ':scope > p')).toBe(received) // T-026
    if (hasReceipt) {
      receipt(element(banner, ':scope > p'))
      const form = element(report.container, 'form:has(#contest-why)')
      expect(words(element(form, 'label[for="contest-why"]'))).toBe(contestLabel) // T-030
      expect(words(element(form, 'button[type="submit"]'))).toBe(contestButton) // T-031
      expect(words(element(form, 'p > small'))).toBe(draft) // T-009
    } else {
      expect(banner.querySelector('p')).toBeNull()
      expect(report.container.querySelector('#contest-why')).toBeNull()
    }
    report.checked()
  })

  it('pins the queued report banner, including urgency and the two ways to call', async () => {
    const report = await reportWith({ reports: [queued] })
    const banner = await waitFor(() => element(report.container, '#report-status .banner:not(.banner--pending)'))
    expect(words(banner)).toBe( // T-027
      'Received, and waiting in line. Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. If this is urgent, do not wait for us. Call Campus Facilities 555-0100 (demo), or 911 if anyone is in danger.',
    )
    report.checked()
  })

  it('pins the request-failure appeal banner', async () => {
    const report = await reportWith({ reports: [admitted(capability), new TypeError('Fictional connection lost')] })
    await waitFor(() => element(report.container, '#contest-why'))
    submitContest(report.container)
    const failure = await waitFor(() => element(report.container, '#report-status > .banner--pending'))
    expect(words(failure)).toBe( // T-028
      'We could not confirm that we received your request for review. Please try again.',
    )
    report.checked()
  })

  it.each([
    'You said this was wrong.',
    'You said this was wrong. A named human holds that.',
    null,
  ])(
    'pins the browser appeal reply slot and draft mark with server words %s', async (replyWords) => {
      const report = await reportWith({ reports: [
        admitted(capability), { disposition: 'appealed', words: replyWords, emergency_redirect: false },
      ] })
      await waitFor(() => element(report.container, '#contest-why'))
      submitContest(report.container)
      const reply = await waitFor(() => element(report.container, '#report-status > .banner--ok'))
      expect(words(reply, 'small')).toBe(replyWords ?? '') // T-029, {contest.words}
      expect(words(element(reply, 'small'))).toBe(draft) // T-009
      report.checked()
    },
  )

  it('pins the queued emergency deflection', async () => {
    const report = await reportWith({ reports: [{ ...queued, emergency_redirect: true }] })
    const main = await waitFor(() => element(report.container, 'main.deflection'))
    deflection(main)
    expect(words(element(main, ':scope > p:nth-of-type(2)'))).toBe( // T-036
      'Your report is saved but still waiting in line — campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number. Do not wait for it. Call the numbers above.',
    )
    expect(main.querySelector('[role="status"]')).toBeNull()
    report.checked()
  })

  it('pins pending, failed, retrying and confirmed emergency seal copy', async () => {
    const initial = deferred()
    const retry = deferred()
    // Pending copy can render before the effect starts the request.
    const waitForSealRequest = (reply: Promise<Response>) => waitFor(() => {
      expect(vi.mocked(globalThis.fetch).mock.results.some(result =>
        result.type === 'return' && result.value === reply,
      )).toBe(true)
    })
    const report = await reportWith({
      reports: [admitted({ ...capability, emergency_redirect: true })],
      seals: [initial.promise, retry.promise],
    })
    const main = await waitFor(() => element(report.container, 'main.deflection'))
    await waitForSealRequest(initial.promise)
    deflection(main)
    const normal = element(main, ':scope > p:nth-of-type(2)')
    const status = element(main, ':scope > [role="status"]')
    receipt(element(main, ':scope > p:has(a[href^="/r/"])'))
    expect(words(normal)).toBe(continues) // T-037 pending
    expect(words(status)).toBe('')

    await act(async () => { initial.reject(new TypeError('Fictional seal response lost')) })
    expect(words(normal)).toBe(continues) // T-037 failed
    expect(words(element(status, ':scope > p'))).toBe(sealFailure) // T-040
    expect(status.querySelector('small')).toBeNull()
    const button = within(status).getByRole('button', { name: retryLabel }) as HTMLButtonElement
    expect(words(button)).toBe(retryLabel) // T-041
    expect(button.disabled).toBe(false)
    fireEvent.click(button)
    await waitForSealRequest(retry.promise)

    expect(words(normal)).toBe(continues) // T-037 retrying
    expect(words(element(status, ':scope > p'))).toBe(sealFailure) // T-040 retry
    expect(status.querySelector('small')).toBeNull()
    const retrying = within(status).getByRole('button', { name: retryLabel }) as HTMLButtonElement
    expect(words(retrying)).toBe(retryLabel) // T-041 retry
    expect(retrying.disabled).toBe(true)

    await act(async () => { retry.resolve(response({ sealed: true, already_sealed: false })) })
    expect(words(normal)).toBe(`${continues} Redirecting you to people is a step we record, not an exit.`) // T-037/T-038
    expect(words(element(status, ':scope > p'))).toBe('This guidance was recorded.') // T-039
    expect(status.querySelector('small')).toBeNull()
    expect(status.querySelector('button')).toBeNull()
    report.checked()
  })

  it('pins the unsealed non-queued deflection without a receipt', async () => {
    const report = await reportWith({ reports: [admitted({ emergency_redirect: true })] })
    const main = await waitFor(() => element(report.container, 'main.deflection'))
    deflection(main)
    expect(words(element(main, ':scope > p:nth-of-type(2)'))).toBe(continues) // T-037
    expect(main.querySelector('[role="status"]')).toBeNull()
    report.checked()
  })

  it('pins the appeal-driven emergency deflection through the same report', async () => {
    const report = await reportWith({
      reports: [admitted(capability), { disposition: 'appealed', report_id: REPORT, words: null, emergency_redirect: true }],
      seals: [{ sealed: true, already_sealed: false }],
    })
    await waitFor(() => element(report.container, '#contest-why'))
    submitContest(report.container)
    const main = await waitFor(() => element(report.container, 'main.deflection'))
    deflection(main)
    const recorded = await waitFor(() => element(main, '[role="status"] > p'))
    expect(words(recorded)).toBe('This guidance was recorded.')
    expect(words(element(main, ':scope > p:nth-of-type(2)'))).toBe(
      `${continues} Redirecting you to people is a step we record, not an exit.`,
    )
    report.checked()
  })

})
