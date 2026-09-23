import { afterEach, beforeAll, expect, inject, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission } from './reportSubmission'

// This file is copied beside the frozen client only by the owned integration
// runner. Its API fixture marker is checked before any real intake request.
const wire = globalThis.fetch.bind(globalThis)
let origin: string
let runId: string

declare module 'vitest' {
  export interface ProvidedContext {
    r3HttpOrigin: string
    r3HttpRunId: string
  }
}

beforeAll(async () => {
  const configured = inject('r3HttpOrigin')
  const marker = inject('r3HttpRunId')
  if (!configured || !marker) throw new Error('Owned HTTP fixture is required')
  const url = new URL(configured)
  if (url.protocol !== 'http:' || url.hostname !== '127.0.0.1' || !url.port
      || url.username || url.password || url.search || url.hash || url.pathname !== '/') {
    throw new Error('Only the owned loopback fixture is permitted')
  }
  origin = url.origin
  runId = marker
  const response = await wire(`${origin}/__r3_test_identity`)
  expect(response.ok).toBe(true)
  expect(await response.json()).toEqual({ run_id: runId })
})

afterEach(() => { cleanup(); vi.restoreAllMocks() })

type Observation = {
  request_id: string
  receipt_id: string
  report_id: string | null
  card_id: string | null
  admission_state: string
}

function transport(label: string, loseFirstResponse = false) {
  const observations: Observation[] = []
  const bodies: string[] = []
  const send = vi.fn<typeof fetch>().mockImplementation(async (path, init) => {
    if (path !== '/api/reports' || init?.method !== 'POST' || typeof init.body !== 'string') {
      throw new Error('Unexpected client route or request shape')
    }
    bodies.push(init.body)
    const response = await wire(`${origin}/api/reports`, init)
    expect(response.ok).toBe(true)
    const receipt = await response.clone().json()
    const request = JSON.parse(init.body)
    expect(receipt.request_id).toBe(request.request_id)
    expect(receipt.receipt_generation).toBe('r3-intake-receipt/v1')
    observations.push({ request_id: request.request_id, receipt_id: receipt.receipt_id,
      report_id: receipt.report_id, card_id: receipt.card_id, admission_state: receipt.admission_state })
    console.info('R3_HTTP_OBSERVATION', JSON.stringify({ run_id: runId, label,
      call: observations.length, ...observations[observations.length - 1] }))
    if (loseFirstResponse && observations.length === 1) {
      throw new TypeError('Fictional loss after actual API acceptance')
    }
    return response
  })
  return { send, observations, bodies }
}

function enter(text: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: text } })
}

it('receives an affirmative-only report through the actual HTTP adapter', async () => {
  const api = transport('affirmative-only')
  const submission = createReportSubmission(api.send)
  render(<ReportPage submission={submission} />)
  fireEvent.click(screen.getByRole('checkbox'))
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(api.send).toHaveBeenCalledTimes(1)
  expect(JSON.parse(api.bodies[0]).content_text).toBe('')
  expect(JSON.parse(api.bodies[0]).affirmative_emergency_request).toBe(true)
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(api.observations[0].receipt_id)
  expect(submission.getSnapshot().request).toBeNull()
  expect(screen.getByRole('status').textContent).toContain('does not confirm that a person has read')
}, 15000)

it('recovers a lost accepted response with the same actual receipt', async () => {
  const api = transport('lost-response', true)
  const submission = createReportSubmission(api.send)
  render(<ReportPage submission={submission} />)
  enter('Fictional smoke near an exit in the rehearsal building.')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const retry = await screen.findByRole('button', { name: 'Try again' }, { timeout: 10000 })
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(api.observations).toHaveLength(1)
  expect(submission.getSnapshot().request?.request_id).toBe(api.observations[0].request_id)
  fireEvent.click(retry)
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(api.send).toHaveBeenCalledTimes(2)
  expect(api.bodies[1]).toBe(api.bodies[0])
  expect(api.observations[1].receipt_id).toBe(api.observations[0].receipt_id)
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(api.observations[0].receipt_id)
}, 25000)

it('preserves two deliberate submissions despite identical narrative', async () => {
  const api = transport('separate-identical')
  const submission = createReportSubmission(api.send)
  render(<ReportPage submission={submission} />)
  const text = 'Fictional smoke near the rehearsal entrance.'
  enter(text)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  fireEvent.click(screen.getByRole('button', { name: 'Start another report' }))
  enter(text)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(api.send).toHaveBeenCalledTimes(2)
  expect(api.observations[1].request_id).not.toBe(api.observations[0].request_id)
  expect(api.observations[1].receipt_id).not.toBe(api.observations[0].receipt_id)
}, 25000)


it('submits affirmative whitespace through the actual API as one empty narrative', async () => {
  const api = transport('affirmative-whitespace')
  const submission = createReportSubmission(api.send)
  render(<ReportPage submission={submission} />)
  enter(' \n\t')
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(api.send).toHaveBeenCalledTimes(1)
  expect(JSON.parse(api.bodies[0]).content_text).toBe('')
  expect(JSON.parse(api.bodies[0]).affirmative_emergency_request).toBe(true)
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(api.observations[0].receipt_id)
}, 15000)

it('receives a complete 20000-code-point report through the actual API', async () => {
  const api = transport('code-point-limit')
  const submission = createReportSubmission(api.send)
  render(<ReportPage submission={submission} />)
  const text = '🙂'.repeat(20000)
  enter(text)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(api.send).toHaveBeenCalledTimes(1)
  expect(JSON.parse(api.bodies[0]).content_text).toBe(text)
}, 15000)

it('keeps an actual validation-rejected draft for explicit correction under a new identity', async () => {
  const accepted = transport('validation-recovery')
  let rejectedId: string | undefined
  const send = vi.fn<typeof fetch>().mockImplementation(async (path, init) => {
    if (path !== '/api/reports' || init?.method !== 'POST' || typeof init.body !== 'string') {
      throw new Error('Unexpected client route or request shape')
    }
    if (rejectedId === undefined) {
      const response = await wire(`${origin}/api/reports`, init)
      expect(response.status).toBe(422)
      rejectedId = JSON.parse(init.body).request_id
      console.info('R3_HTTP_VALIDATION', JSON.stringify({ run_id: runId, request_id: rejectedId, status: response.status }))
      return response
    }
    return accepted.send(path, init)
  })
  const submission = createReportSubmission(send)
  render(<ReportPage submission={submission} />)
  enter('\u200b')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(/server could not validate/, {}, { timeout: 10000 })
  expect(submission.getSnapshot().request?.request_id).toBe(rejectedId)
  expect(submission.getSnapshot().receipt).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Start a separate report' }))
  expect(screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?').value).toBe('\u200b')
  expect(screen.getByText(/An earlier submission remains unconfirmed/)).toBeTruthy()
  expect(send).toHaveBeenCalledTimes(1)
  enter('Fictional hinge needs repair in the rehearsal room.')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.', {}, { timeout: 10000 })
  expect(send).toHaveBeenCalledTimes(2)
  expect(accepted.observations).toHaveLength(1)
  expect(accepted.observations[0].request_id).not.toBe(rejectedId)
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(accepted.observations[0].receipt_id)
}, 25000)
