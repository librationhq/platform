// Journey A / Seam #1: non-emergency queued JSON appeals and
// `safety_line_elevated` latching on appeal replies in ReportPage.
// Drives the real production router via `at('/')` with fictional ids/data only.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response } from './FrontDoor.fixture'

const RECEIPT_A = 'fictional-queued-ramp-receipt'
const RECEIPT_B = 'fictional-queued-sink-receipt'
const QUEUED_COPY = 'We saved what you said, but it is still waiting in line. Do not wait for it.'
const HELD = 'You said this was wrong. A named human holds that.'
const QUESTION = 'What is wrong with how this was handled?'
const STATUS_LINK = "Your report's status"

afterEach(() => { cleanup(); vi.restoreAllMocks() })

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

function sendContest(words: string) {
  fireEvent.change(screen.getByLabelText(QUESTION), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}

describe('queued non-emergency JSON appeal and safety_line_elevated latch', () => {
  it('renders honest queued-appeal copy with urgent phone fallback instead of a blank green OK banner', async () => {
    const appealReply = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) return appealReply.promise
        return response(admitted({ receipt: RECEIPT_A, render_token: `${RECEIPT_A}-render` }))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional north ramp light is out.')
    await screen.findByRole('link', { name: STATUS_LINK })
    sendContest('The ramp light was marked fixed but is still dark.')

    await act(async () => {
      appealReply.resolve(response({
        disposition: 'queued',
        card_id: null,
        report_id: null,
        appeal_id: null,
        words: null,
        mark: null,
        emergency_redirect: false,
        safety_line_elevated: false,
      }))
    })

    const status = document.getElementById('report-status')!
    const banners = [...status.querySelectorAll('.banner')]
    // Report's admitted banner is banner--ok; the queued appeal banner must NOT be banner--ok.
    const appealBanner = banners.find(el => el.textContent?.includes(QUEUED_COPY)) as HTMLElement | undefined
    expect(appealBanner, 'queued appeal banner missing').toBeDefined()
    expect(appealBanner!.classList.contains('banner--ok')).toBe(false)
    expect(appealBanner!.textContent).toContain('DRAFT — not seated')
    const facilities = within(appealBanner!).getByRole('link', { name: '555-0100 (demo)' })
    expect(facilities.getAttribute('href')).toBe('tel:555-0100')
    const emergency = within(appealBanner!).getByRole('link', { name: '911' })
    expect(emergency.getAttribute('href')).toBe('tel:911')
    // No blank green OK banner carrying only the DRAFT mark.
    expect(banners.some(el => el.classList.contains('banner--ok')
      && el.textContent?.trim() === 'DRAFT — not seated')).toBe(false)
    // Contest form hides once the appeal is saved in the queue.
    expect(screen.queryByLabelText(QUESTION)).toBeNull()
    // Ruling 147 page mark stays once in the document.
    expect((document.body.textContent ?? '').split('DRAFT, not locked').length - 1).toBe(1)
  })

  it('renders queued-appeal copy and urgent phone fallback in AppealOutcomeNotice for an earlier receipt', async () => {
    const appealA = deferred()
    let reports = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) return appealA.promise
        return response(admitted(++reports === 1
          ? { receipt: RECEIPT_A, render_token: `${RECEIPT_A}-render` }
          : {
              report_id: '10000000-0000-4000-8000-000000000033',
              card_id: '10000000-0000-4000-8000-000000000034',
              receipt: RECEIPT_B,
              render_token: `${RECEIPT_B}-render`,
            }))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional north ramp light is out.')
    await screen.findByRole('link', { name: STATUS_LINK })
    sendContest('The ramp light is still dark.')
    sendReport('The fictional east sink leaks.')
    await screen.findByRole('link', { name: STATUS_LINK })
    expect(screen.getByRole('link', { name: STATUS_LINK }).getAttribute('href')).toBe('/r/' + RECEIPT_B)

    await act(async () => {
      appealA.resolve(response({
        disposition: 'queued',
        card_id: null,
        report_id: null,
        appeal_id: null,
        words: null,
        mark: null,
        emergency_redirect: false,
        safety_line_elevated: false,
      }))
    })

    const noticeA = [...document.querySelectorAll('main .banner')].find(
      el => !el.closest('#report-status') && el.querySelector(`a[href="/r/${RECEIPT_A}"]`),
    ) as HTMLElement | undefined
    expect(noticeA, 'notice for earlier receipt A missing').toBeDefined()
    expect(noticeA!.classList.contains('banner--ok')).toBe(false)
    expect(noticeA!.textContent).toContain(QUEUED_COPY)
    expect(noticeA!.textContent).toContain('DRAFT — not seated')
    expect(within(noticeA!).getByRole('link', { name: '555-0100 (demo)' }).getAttribute('href')).toBe('tel:555-0100')
    expect(within(noticeA!).getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')
    expect(document.getElementById('report-status')!.textContent).not.toContain(QUEUED_COPY)
  })

  it.each([
    ['queued appeal', {
      disposition: 'queued', card_id: null, report_id: null, appeal_id: null,
      words: null, mark: null, emergency_redirect: false, safety_line_elevated: true,
    }],
    ['admitted appeal', {
      disposition: 'appealed', card_id: 'c-1', report_id: 'r-1', appeal_id: 'a-1',
      words: HELD, mark: 'DRAFT, not locked', emergency_redirect: false, safety_line_elevated: true,
    }],
  ])('latches safety_line_elevated from %s even when posture is false', async (_label, appealBody) => {
    const posture = deferred()
    const appealReply = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) return appealReply.promise
        return response(admitted({
          receipt: RECEIPT_A, render_token: `${RECEIPT_A}-render`, safety_line_elevated: false,
        }))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    // Lower posture before appeal arrives.
    await act(async () => { posture.resolve(response({ elevate_safety_line: false })) })
    expect(screen.queryByRole('heading', { name: 'If someone may be in danger' })).toBeNull()

    sendReport('The fictional north ramp light is out.')
    await screen.findByRole('link', { name: STATUS_LINK })
    expect(screen.queryByRole('heading', { name: 'If someone may be in danger' })).toBeNull()

    sendContest('The ramp light was marked fixed wrongly.')
    await act(async () => { appealReply.resolve(response(appealBody)) })

    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    expect(guidance).toBeTruthy()
    expect(within(guidance).getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')
    expect(within(guidance).getByRole('link', { name: '555-0199 (demo)' }).getAttribute('href')).toBe('tel:555-0199')
  })

  it('prevents a late false safety-posture response from clearing an appeal safety_line_elevated latch', async () => {
    const posture = deferred()
    const appealReply = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) return appealReply.promise
        return response(admitted({
          receipt: RECEIPT_A, render_token: `${RECEIPT_A}-render`, safety_line_elevated: false,
        }))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional north ramp light is out.')
    await screen.findByRole('link', { name: STATUS_LINK })
    sendContest('The ramp light was marked fixed wrongly.')
    await act(async () => {
      appealReply.resolve(response({
        disposition: 'queued', card_id: null, report_id: null, appeal_id: null,
        words: null, mark: null, emergency_redirect: false, safety_line_elevated: true,
      }))
    })
    // Now the initial posture read resolves false AFTER the appeal already latched true.
    await act(async () => { posture.resolve(response({ elevate_safety_line: false })) })
    expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy()
  })

  it('latches safety_line_elevated from an earlier receipt’s late appeal reply', async () => {
    const appealA = deferred()
    let reports = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) return appealA.promise
        return response(admitted(++reports === 1
          ? { receipt: RECEIPT_A, render_token: `${RECEIPT_A}-render`, safety_line_elevated: false }
          : {
              report_id: '10000000-0000-4000-8000-000000000033',
              card_id: '10000000-0000-4000-8000-000000000034',
              receipt: RECEIPT_B,
              render_token: `${RECEIPT_B}-render`,
              safety_line_elevated: false,
            }))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional north ramp light is out.')
    await screen.findByRole('link', { name: STATUS_LINK })
    sendContest('The ramp light is still dark.')
    sendReport('The fictional east sink leaks.')
    await screen.findByRole('link', { name: STATUS_LINK })
    expect(screen.queryByRole('heading', { name: 'If someone may be in danger' })).toBeNull()

    await act(async () => {
      appealA.resolve(response({
        disposition: 'queued', card_id: null, report_id: null, appeal_id: null,
        words: null, mark: null, emergency_redirect: false, safety_line_elevated: true,
      }))
    })
    expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy()
  })
})
