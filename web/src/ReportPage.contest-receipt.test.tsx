import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response } from './FrontDoor.fixture'
import { router } from './router'

const first = 'fictional-ramp-receipt'
const second = 'fictional-sink-receipt'
const question = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const accepted = 'The fictional ramp appeal was recorded.'
const secondAccepted = 'The fictional sink appeal was recorded.'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

function appeal(words: string) {
  fireEvent.change(screen.getByLabelText(question), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}

function returned(receipt: string) {
  const identity = receipt === first ? {} : {
    report_id: '10000000-0000-4000-8000-000000000033',
    card_id: '10000000-0000-4000-8000-000000000034',
  }
  return admitted({ ...identity, receipt, render_token: receipt + '-render' })
}

async function openFirst() {
  const nextReport = deferred()
  const firstAppeal = deferred()
  const secondAppeal = deferred()
  const appeals: { receipt: string; words: string }[] = []
  const otherRequests: string[] = []
  const seals: { path: string; token: string; visibleReceipts: (string | null)[] }[] = []
  let reports = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (input === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (String(input).endsWith('/deflection-rendered') && init?.method === 'POST') {
      seals.push({ path: String(input), token: JSON.parse(String(init.body)).render_token,
        visibleReceipts: [...document.querySelectorAll('.deflection a[href^="/r/"]')].map(a => a.getAttribute('href')) })
      return response({ sealed: true, already_sealed: false })
    }
    if (input !== '/api/reports' || init?.method !== 'POST') {
      otherRequests.push(String(input))
      return new Response(null, {status: 404})
    }
    const body = JSON.parse(String(init.body))
    if (body.appeal) {
      appeals.push({ receipt: body.appeal.receipt, words: body.content_text })
      if (body.appeal.receipt === first) return firstAppeal.promise
      if (appeals.filter(call => call.receipt === second).length === 1) return secondAppeal.promise
      return response({ words: secondAccepted })
    }
    return ++reports === 1 ? response(returned(first)) : nextReport.promise
  })
  await at('/')
  sendReport('The fictional ramp needs repair.')
  expect((await screen.findByRole('link', { name: statusLink })).getAttribute('href')).toBe('/r/' + first)
  return { nextReport, firstAppeal, secondAppeal, appeals, otherRequests, seals }
}

it.each(['success', 'failure'])('keeps a late %s for A away from B and its focus', async outcome => {
  const { nextReport, firstAppeal, appeals, otherRequests } = await openFirst()
  appeal('The fictional ramp is still closed.')
  sendReport('The fictional sink needs repair.')
  await act(async () => nextReport.resolve(response(returned(second))))
  const link = screen.getByRole('link', { name: statusLink })
  expect(link.getAttribute('href')).toBe('/r/' + second)
  link.focus()
  const before = screen.getByRole('status').textContent
  await act(async () => {
    if (outcome === 'failure') firstAppeal.reject(Error('fictional connection ended'))
    else firstAppeal.resolve(response({ words: accepted, emergency_redirect: false }))
  })
  expect(screen.getByRole('status').textContent).toBe(before)
  expect(document.activeElement).toBe(link)
  expect(screen.getByLabelText<HTMLTextAreaElement>(question).value).toBe('')
  expect(appeals).toEqual([{ receipt: first, words: 'The fictional ramp is still closed.' }])
  expect(otherRequests).toEqual([])
})

it('opens B with a fresh form after A has a confirmed appeal', async () => {
  const { nextReport, firstAppeal } = await openFirst()
  appeal('The fictional ramp is still closed.')
  await act(async () => firstAppeal.resolve(response({ words: accepted })))
  expect(screen.getByRole('status').textContent).toContain(accepted)
  sendReport('The fictional sink needs repair.')
  expect(screen.getByRole('status').textContent).not.toContain(accepted)
  await act(async () => nextReport.resolve(response(returned(second))))
  expect(screen.getByRole('status').textContent).not.toContain(accepted)
  expect(screen.getByLabelText<HTMLTextAreaElement>(question).value).toBe('')
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + second)
})

it('keeps A’s delayed appeal out of a pending or failed new report', async () => {
  const { firstAppeal, nextReport } = await openFirst()
  appeal('The fictional ramp is still closed.')
  sendReport('The fictional sink needs repair.')
  const pending = screen.getByRole('status').textContent
  await act(async () => firstAppeal.resolve(response({ words: accepted })))
  expect(screen.getByRole('status').textContent).toBe(pending)
  await act(async () => nextReport.reject(Error('fictional report reply lost')))
  expect(screen.getByRole('status').textContent).toContain('We could not confirm')
  expect(screen.getByRole('status').textContent).not.toContain(accepted)
  expect(screen.getAllByRole('link', { name: statusLink }).map(a => a.getAttribute('href'))).toEqual(['/r/' + first])
})

it('allows B’s independent appeal and retry while A has an outstanding submission', async () => {
  const { firstAppeal, nextReport, secondAppeal, appeals } = await openFirst()
  appeal('Ramp decision needs review.')
  sendReport('The fictional sink needs repair.')
  await act(async () => nextReport.resolve(response(returned(second))))
  appeal('Sink decision needs review.')
  await act(async () => firstAppeal.resolve(response({ words: accepted })))
  expect(screen.getByRole('status').textContent).not.toContain(accepted)
  expect(screen.queryByLabelText(question)).toBeNull()
  await act(async () => secondAppeal.reject(Error('fictional reply lost')))
  expect(screen.getByLabelText<HTMLTextAreaElement>(question).value).toBe('Sink decision needs review.')
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await screen.findByText(secondAccepted)
  expect(appeals).toEqual([
    { receipt: first, words: 'Ramp decision needs review.' },
    { receipt: second, words: 'Sink decision needs review.' },
    { receipt: second, words: 'Sink decision needs review.' },
  ])
})

it('preserves the existing appeal when the server returns the same receipt again', async () => {
  const { firstAppeal, nextReport, appeals } = await openFirst()
  appeal('Ramp decision needs review.')
  sendReport('The fictional ramp needs repair.')
  await act(async () => firstAppeal.resolve(response({ words: accepted })))
  await act(async () => nextReport.resolve(response(returned(first))))
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + first)
  expect(screen.getByRole('status').textContent).toContain(accepted)
  expect(screen.queryByLabelText(question)).toBeNull()
  expect(appeals).toHaveLength(1)
})

const heading = 'If someone may be in danger, call 911 now'
const firstId = '10000000-0000-4000-8000-000000000031'
const secondId = '10000000-0000-4000-8000-000000000033'
function emergencyAppeal(queued: boolean) {
  return response({ disposition: queued ? 'queued' : 'appealed', report_id: queued ? null : firstId,
    receipt: null, words: queued ? null : accepted, emergency_redirect: true })
}

it.each([false, true])('renders A’s delayed emergency with its own receipt while B stays available (queued: %s)', async queued => {
  const { firstAppeal, nextReport, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  sendReport('The fictional sink needs repair.')
  await act(async () => nextReport.resolve(response(returned(second))))
  const linkB = screen.getByRole('link', { name: statusLink })
  linkB.focus()
  await act(async () => firstAppeal.resolve(emergencyAppeal(queued)))
  const warning = screen.getByRole('region', { name: heading })
  expect(within(warning).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + first)
  expect(within(warning).getAllByRole('link', {name: '911'}).map(a => a.getAttribute('href'))).toEqual(['tel:911', 'tel:911'])
  expect(linkB.getAttribute('href')).toBe('/r/' + second)
  expect(document.activeElement).toBe(within(warning).getByRole('heading', {name: heading}))
  expect(screen.getByLabelText<HTMLTextAreaElement>(question).value).toBe('')
  if (queued) {
    expect(warning.textContent).toContain('We saved what you said, but it is still waiting in line.')
    expect(seals).toEqual([])
  } else {
    expect(seals).toEqual([{ path: '/api/reports/' + firstId + '/deflection-rendered',
      token: first + '-render', visibleReceipts: ['/r/' + first] }])
  }
})

it('keeps A’s emergency visible while B is sending, and then presents B’s own emergency', async () => {
  const { firstAppeal, nextReport, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  sendReport('Someone needs help at the fictional sink.')
  await act(async () => firstAppeal.resolve(emergencyAppeal(false)))
  const warningA = screen.getByRole('region', {name: heading})
  within(warningA).getByRole('link', {name: '555-0199 (demo)'}).focus()
  expect(screen.getByRole('button', {name: 'Sending…'})).toBeTruthy()
  await act(async () => nextReport.resolve(response({ ...returned(second), emergency_redirect: true })))
  const main = screen.getByRole('main')
  expect(within(main).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + second)
  const previous = screen.getByRole('region', {name: heading})
  expect(within(previous).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + first)
  expect(document.activeElement).toBe(within(previous).getByRole('link', {name: '555-0199 (demo)'}))
  expect(seals.map(s => [s.path, s.token])).toEqual([
    ['/api/reports/' + firstId + '/deflection-rendered', first + '-render'],
    ['/api/reports/' + secondId + '/deflection-rendered', second + '-render'],
  ])
})

it('leaves another route alone when the member departs before the emergency appeal replies', async () => {
  const { firstAppeal, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  await act(async () => { await router.navigate({ to: '/emergency-help' }) })
  const main = screen.getByRole('main')
  const before = main.innerHTML
  const back = within(main).getByRole('link', {name: /back to reporting/i})
  back.focus()
  await act(async () => firstAppeal.resolve(emergencyAppeal(false)))
  expect(main.innerHTML).toBe(before)
  expect(document.activeElement).toBe(back)
  expect(seals).toEqual([])
})

it('keeps B’s own emergency focused when A’s appeal emergency arrives later', async () => {
  const { firstAppeal, nextReport, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  sendReport('Someone needs help at the fictional sink.')
  await act(async () => nextReport.resolve(response({ ...returned(second), emergency_redirect: true })))
  const primary = screen.getByRole('main')
  const bHeading = within(primary).getByRole('heading', {name: heading})
  expect(document.activeElement).toBe(bHeading)
  await act(async () => firstAppeal.resolve(emergencyAppeal(false)))
  expect(document.activeElement).toBe(bHeading)
  expect(within(primary).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + second)
  const previous = screen.getByRole('region', {name: heading})
  expect(within(previous).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + first)
  expect(seals.map(s => [s.path, s.token])).toEqual([
    ['/api/reports/' + secondId + '/deflection-rendered', second + '-render'],
    ['/api/reports/' + firstId + '/deflection-rendered', first + '-render'],
  ])
})

it('shows the existing queued-contest guidance for the current receipt without confirming a render on its card', async () => {
  const { firstAppeal, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  await act(async () => firstAppeal.resolve(emergencyAppeal(true)))
  const primary = screen.getByRole('main')
  expect(document.activeElement).toBe(within(primary).getByRole('heading', {name: heading}))
  expect(primary.textContent).toContain('We saved what you said, but it is still waiting in line. Do not wait for it.')
  expect(within(primary).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + first)
  expect(seals).toEqual([])
})

it('keeps A’s warning accessible and the report form usable after B’s report reply is lost', async () => {
  const { firstAppeal, nextReport, seals } = await openFirst()
  appeal('A person needs emergency help at the fictional ramp.')
  sendReport('The fictional sink needs repair.')
  await act(async () => nextReport.reject(Error('fictional connection ended')))
  const main = screen.getByRole('main')
  const report = within(main).getByLabelText('What is happening, and where?')
  report.focus()
  const failed = main.querySelector('#report-status')!.textContent
  await act(async () => firstAppeal.resolve(emergencyAppeal(false)))
  expect(main.querySelector('#report-status')!.textContent).toBe(failed)
  expect(document.activeElement).toBe(report)
  // For the unchanged failed draft, retry is the sole enabled send control; editing re-enables Send report.
  expect(within(main).getByRole('button', {name: 'Send report'})).toHaveProperty('disabled', true)
  expect(within(main).getByRole('button', {name: 'Send report again'})).toHaveProperty('disabled', false)
  fireEvent.change(report, { target: { value: 'The fictional sink still needs repair.' } })
  expect(within(main).getByRole('button', {name: 'Send report'})).toHaveProperty('disabled', false)
  expect(within(main).queryByRole('button', {name: 'Send report again'})).toBeNull()
  const warning = screen.getByRole('region', {name: heading})
  expect(within(warning).getByRole('link', {name: statusLink}).getAttribute('href')).toBe('/r/' + first)
  expect(seals).toEqual([{ path: '/api/reports/' + firstId + '/deflection-rendered',
    token: first + '-render', visibleReceipts: ['/r/' + first] }])
})

describe.each(['admitted', 'queued', 'failed'] as const)('when the newer ordinary report is %s', outcome => {
  it.each([false, true])('focuses its status unless the member is using the older warning (using warning: %s)', async usingWarning => {
    const { firstAppeal, nextReport } = await openFirst()
    appeal('Emergency help is needed at the fictional ramp.')
    sendReport('The fictional sink needs repair.')
    await act(async () => firstAppeal.resolve(emergencyAppeal(false)))
    const warning = screen.getByRole('region', {name: heading})
    const safetyPhone = within(warning).getByRole('link', {name: '555-0199 (demo)'})
    const status = screen.getByRole('main').querySelector<HTMLElement>('#report-status')!
    const pendingPhone = within(status).getByRole('link', {name: '555-0100 (demo)'})
    const selected = usingWarning ? safetyPhone : pendingPhone
    selected.focus()
    expect(document.activeElement).toBe(selected)
    await act(async () => {
      if (outcome === 'failed') nextReport.reject(Error('fictional report reply lost'))
      else if (outcome === 'queued') nextReport.resolve(response({ disposition: 'queued', receipt: null }))
      else nextReport.resolve(response(returned(second)))
    })
    const expectedStatus = { admitted: 'Received.', queued: 'Received, and waiting in line.', failed: 'We could not confirm' }
    expect(status.textContent).toContain(expectedStatus[outcome])
    expect(safetyPhone.isConnected).toBe(true)
    expect(document.activeElement).toBe(usingWarning ? safetyPhone
      : outcome === 'admitted' ? status : within(status).getByRole('link', {name: '555-0100 (demo)'}))
  })
})
