// Issue 1063, second change (DD-009): an emergency typed into the report
// page's own "this is wrong" form, on a report whose card is closed. The
// server births the emergency on a new card and its reply names that card's
// report and a render capability for it (`emergency_report`). The page
// confirms the deflection it showed her on THAT report, through the existing
// door, and never on her closed report (which the server refuses, 409). A
// reply that names no born pair is confirmed on her own report, as before.
// Fictional ids, words and tokens only.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response } from './FrontDoor.fixture'

const HERS = '10000000-0000-4000-8000-000000000031'
const HER_CARD = '10000000-0000-4000-8000-000000000032'
const BORN = '10000000-0000-4000-8000-000000001063'
const HER_RECEIPT = 'fictional-closed-ramp-receipt'
const HER_RENDER = 'fictional-closed-ramp-render'
const BORN_RENDER = 'fictional-born-emergency-render-capability'
const question = 'What is wrong with how this was handled?'
const heading = 'If someone may be in danger, call 911 now'
const ALARM = 'The fictional ramp wall just collapsed and someone is trapped, call 911.'
// the confirmed state's existing sentences, and the failure's
const RECORDED = 'This guidance was recorded.'
const A_STEP = 'Redirecting you to people is a step we record, not an exit.'
const NOT_CONFIRMED = 'We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.'
const RETRY = 'Try recording this guidance again'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// The JSON door's reply to her emergency contest of her closed report, as
// `_appeal` writes it: her contested report's ids at the top.
function contested(extra: Record<string, unknown>) {
  return { disposition: 'appealed', card_id: HER_CARD, report_id: HERS,
    appeal_id: '10000000-0000-4000-8000-000000000041',
    words: 'You said this was wrong. A named human holds that.', mark: 'DRAFT, not locked',
    emergency_redirect: true, safety_line_elevated: false, receipt: null, render_token: null,
    ...extra }
}

// Her report, then her contest; the render door answers as the server does:
// her closed report has no live deflection (409), the born one seals.
async function contestWith(reply: Record<string, unknown>) {
  const seals: { path: string; token: string }[] = []
  const other: string[] = []
  const appealReply = deferred()
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    if (path === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (path.endsWith('/deflection-rendered') && init?.method === 'POST') {
      seals.push({ path, token: JSON.parse(String(init.body)).render_token })
      if (path === `/api/reports/${HERS}/deflection-rendered`) {
        return new Response(JSON.stringify({ detail: 'no live deflection on this card' }), { status: 409 })
      }
      return response({ sealed: true, already_sealed: false })
    }
    if (path === '/api/reports' && init?.method === 'POST') {
      const body = JSON.parse(String(init.body))
      if (body.appeal) return appealReply.promise
      return response(admitted({ receipt: HER_RECEIPT, render_token: HER_RENDER }))
    }
    other.push(path)
    return new Response(null, { status: 404 })
  })
  await at('/')
  fireEvent.change(screen.getByLabelText('What is happening, and where?'),
    { target: { value: 'The fictional ramp needs repair.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('link', { name: "Your report's status" })
  fireEvent.change(screen.getByLabelText(question), { target: { value: ALARM } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await act(async () => appealReply.resolve(response(contested(reply))))
  // the confirmation's own reply
  await act(async () => { await Promise.resolve() })
  const warning = screen.getByRole('main')
  expect(within(warning).getByRole('heading', { name: heading })).toBeTruthy()
  return { seals, other, warning }
}

describe('her emergency contest of a closed report', () => {
  it('confirms the render on the born emergency, never on her closed report', async () => {
    const { seals, other, warning } = await contestWith(
      { emergency_report: { report_id: BORN, render_token: BORN_RENDER } })
    expect(seals).toEqual([{ path: `/api/reports/${BORN}/deflection-rendered`, token: BORN_RENDER }])
    expect(other).toEqual([])
    // the confirmed state's existing sentences, whole; no failure, no retry
    const told = warning.textContent ?? ''
    expect(told).toContain(RECORDED)
    expect(told).toContain(A_STEP)
    expect(told).not.toContain(NOT_CONFIRMED)
    expect(within(warning).queryByRole('button', { name: RETRY })).toBeNull()
    // her status link stays her own receipt's; the born capability is
    // nowhere on her page, whole or in part
    expect(within(warning).getByRole('link', { name: "Your report's status" })
      .getAttribute('href')).toBe('/r/' + HER_RECEIPT)
    const page = document.documentElement.outerHTML
    expect(page).not.toContain(BORN_RENDER)
    expect(page).not.toContain(BORN_RENDER.slice(0, 16))
    expect(page).not.toContain(BORN_RENDER.slice(-16))
  })

  // Every reply that names no born pair: her own report's render, as on main.
  it.each([
    ['absent', {}],
    ['null', { emergency_report: null }],
  ])('confirms on her own report when the born pair is %s', async (_, reply) => {
    const { seals } = await contestWith(reply)
    expect(seals).toEqual([{ path: `/api/reports/${HERS}/deflection-rendered`, token: HER_RENDER }])
  })

  // A born report the server could mint no capability for (or one it named
  // badly): nothing is confirmed, and never her closed report; the 911
  // direction still leads.
  it.each([
    ['null', { report_id: BORN, render_token: null }],
    ['empty', { report_id: BORN, render_token: '' }],
    ['missing', { report_id: BORN }],
    ['on a reply that is not her own contest', { report_id: BORN, render_token: BORN_RENDER },
      '10000000-0000-4000-8000-000000000099'],
  ])('confirms nothing when the born capability is %s', async (_, born, top = HERS) => {
    const { seals, warning } = await contestWith({ emergency_report: born, report_id: top })
    expect(seals).toEqual([])
    const told = warning.textContent ?? ''
    expect(told).toContain('Your words suggest this could be an emergency.')
    expect(told).not.toContain(RECORDED)
    expect(told).not.toContain(NOT_CONFIRMED)
  })
})
