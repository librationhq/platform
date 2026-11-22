import { act, cleanup, fireEvent, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response } from './FrontDoor.fixture'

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
  let reports = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (input === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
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
  return { nextReport, firstAppeal, secondAppeal, appeals, otherRequests }
}

it.each(['success', 'failure', 'emergency'])('keeps a late %s for A away from B and its focus', async outcome => {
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
    else firstAppeal.resolve(response({ words: accepted, emergency_redirect: outcome === 'emergency' }))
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
  expect(screen.queryByRole('link', { name: statusLink })).toBeNull()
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
