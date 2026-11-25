// Issue 528: the shield seats' panel for record requests — a person asked
// what the campus holds or did about her, and a named human answers. The
// panel's acts are native controls a keyboard reaches; each act is
// announced; her words render as inert text. Fictional data only.
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { RecordRequests } from './RecordRequests'

const SEAT = { handle: 'shield-officer' }
const MARKUP = '<img src=x onerror="alert(1)"><b>bold</b> What do you hold?'
const item = (over: Record<string, unknown> = {}) => ({
  request_id: 'aaaaaaaa-0000-4000-8000-000000000001', reference: 'aaaaaaaa',
  created_at: '2026-11-25T09:00:00+00:00', age_minutes: 30, state: 'waiting',
  routed_to: 'shield_officer', escalated: false, passed_by: null,
  pass_reason: null, interim_class: null, interim_by: null,
  final_class: null, final_by: null, words: MARKUP, words_removed: false,
  tripwire: false, flood: null, folded_count: 0, folded: [], ...over })
const listed = (requests: unknown[], floods: unknown[] = []) => ({
  requests, floods,
  reference_is: 'a reference for finding the request, never proof of identity' })
const reply = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status })

afterEach(() => vi.restoreAllMocks())

describe('record requests for the shield seats', () => {
  it('renders her words as inert text, never as markup', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(reply(listed([item()])))
    const { container } = render(<RecordRequests seat={SEAT} />)
    await waitFor(() => expect(container.textContent).toContain(MARKUP))
    expect(container.querySelector('img')).toBeNull()
    expect(container.querySelector('article b')).toBeNull()
    expect(container.textContent).toContain('never proof of identity')
  })

  it('answers by keyboard-reachable controls and announces the act', async () => {
    const calls: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      calls.push({ url, body: init?.body ? JSON.parse(String(init.body)) : null })
      if (init?.method === 'POST') return reply({ answer_class: 'proofing_needed' })
      return reply(listed([item()]))
    })
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const choice = within(article).getByLabelText('Answer')
    const record = within(article).getByRole('button', { name: 'Record this answer' })
    fireEvent.change(choice, { target: { value: 'proofing_needed' } })
    for (const control of [choice, record]) {
      expect(control.tabIndex).toBe(0)
      control.focus()
      expect(document.activeElement).toBe(control)
    }
    fireEvent.click(record)
    await waitFor(() => expect(screen.getByRole('status').textContent)
      .toContain('Answer recorded for aaaaaaaa'))
    expect(calls.find(c => c.url.endsWith('/answer'))).toEqual({
      url: '/api/console/record-requests/aaaaaaaa-0000-4000-8000-000000000001/answer',
      body: { answer_class: 'proofing_needed' } })
  })

  it('passes to the backup with a closed reason, and announces a refusal', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        return reply({ detail: 'only the shield officer passes a request to the backup' }, 409)
      }
      return reply(listed([item()]))
    })
    render(<RecordRequests seat={{ handle: 'shield-backup' }} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'),
      { target: { value: 'conflict_of_interest' } })
    fireEvent.click(within(article).getByRole('button', { name: 'Pass to the backup' }))
    await waitFor(() => expect(screen.getByRole('status').textContent)
      .toContain('Refused: it already has that answer, it was passed on, only the officer may pass it, or no active backup can receive it.'))
  })

  it('a seat that holds no shield role sees nothing', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(reply({ detail: 'no' }, 403))
    const { container } = render(<RecordRequests seat={{ handle: 'dean-rivera' }} />)
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalled())
    expect(container.textContent).toBe('')
  })

  it('says when her words were removed, and an open flood can be closed', async () => {
    const calls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      calls.push(`${init?.method ?? 'GET'} ${String(input)} ${init?.body ?? ''}`)
      if (init?.method === 'POST') return reply({ answered: 2 })
      return reply(listed([item({ words: null, words_removed: true,
        state: 'interim', interim_class: 'proofing_needed' })],
      [{ flood_id: 'ffffffff-0000-4000-8000-000000000001', reference: 'ffffffff',
         opened_at: '2026-11-25T02:00:00+00:00', marked: 2, unanswered: 2 }]))
    })
    const { container } = render(<RecordRequests seat={SEAT} />)
    await waitFor(() => expect(container.textContent).toContain('Her words were removed'))
    fireEvent.click(screen.getByRole('button',
      { name: 'Close the flood and answer every marked request: not a record request' }))
    await waitFor(() => expect(screen.getByRole('status').textContent)
      .toContain('Flood ffffffff closed; 2 requests answered'))
    expect(calls.some(c => c.startsWith(
      'POST /api/console/record-requests/floods/ffffffff-0000-4000-8000-000000000001/end'
      ) && c.includes('"answer_all_not_a_record_request":true'))).toBe(true)
  })

  // Round two (issue 528's attack, decisions A and B): a request that shares
  // words with another is listed whole under its group, with its own
  // reference and its own controls; with no active backup no pass is offered.
  it('lists every request of a group with its own reference and its own answer', async () => {
    const calls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      calls.push(`${init?.method ?? 'GET'} ${String(input)}`)
      if (init?.method === 'POST') return reply({ answer_class: 'answered_after_proof' })
      return reply(listed([item({ folded_count: 1, folded: [item({
        request_id: 'bbbbbbbb-0000-4000-8000-000000000002', reference: 'bbbbbbbb' })] })]))
    })
    render(<RecordRequests seat={SEAT} />)
    const member = await screen.findByRole('article', { name: 'Request bbbbbbbb' })
    fireEvent.change(within(member).getByLabelText('Answer'),
      { target: { value: 'answered_after_proof' } })
    fireEvent.click(within(member).getByRole('button', { name: 'Record this answer' }))
    await waitFor(() => expect(calls).toContain(
      'POST /api/console/record-requests/bbbbbbbb-0000-4000-8000-000000000002/answer'))
  })

  it('offers no pass when no active backup can receive it', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      reply({ ...listed([item()]), second_seat: false }))
    const { container } = render(<RecordRequests seat={SEAT} />)
    await waitFor(() => expect(container.textContent).toContain('aaaaaaaa'))
    expect(screen.queryByRole('button', { name: 'Pass to the backup' })).toBeNull()
    expect(container.textContent).toContain('No active backup seat can receive a pass.')
  })

  it('an accepted answer empties its choice, and a refusal keeps it', async () => {
    let status = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return reply({ detail: 'no' }, status)
      return reply(listed([item()]))
    })
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const choice = within(article).getByLabelText('Answer') as HTMLSelectElement
    fireEvent.change(choice, { target: { value: 'not_proved' } })
    fireEvent.click(within(article).getByRole('button', { name: 'Record this answer' }))
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Refused'))
    expect((within(await screen.findByRole('article')).getByLabelText('Answer') as HTMLSelectElement).value)
      .toBe('not_proved')
    status = 200
    fireEvent.click(within(await screen.findByRole('article')).getByRole('button', { name: 'Record this answer' }))
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Answer recorded'))
    expect((within(await screen.findByRole('article')).getByLabelText('Answer') as HTMLSelectElement).value)
      .toBe('')
  })
})
