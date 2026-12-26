import { act, fireEvent, render, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { LateDisposition } from './LateDisposition'
import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand

const SESSION = { at: 'in' as const, who: { operator_id: 'fictional-operator',
  tenant_id: 'fictional-campus', handle: 'dean-rivera' } }
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const facts = () => ({
  card_id: CARD, base: 'active', applicable: true,
  holds: { card_id: CARD, overlay: 'none', live_overlays: [], unserved: [],
    in_flight: [], open_tasks: [], correction_holds: [], rest_holds: [] },
  audiences: [], work_orders: [], last_inch: [],
  capabilities: { finalizer: 'unavailable', reporter_return: 'unavailable',
    appeal: 'report_door', late_proof: 'not_evaluated',
    acceptance_transfer: 'unavailable', same_human_evaluation: 'not_evaluated' },
})
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
afterEach(() => { vi.restoreAllMocks(); window.history.replaceState({}, '', '/') })

describe('late disposition facts', () => {
  it('empty observed holds never offer closure', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(response(facts()))
    const { container, getByText } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(getByText('Late completion is not available.')).toBeTruthy())
    // ruling 252 (door 5050's A10): ~~'Reporter return and appeal are not available'~~
    expect(container.textContent).toContain('Reporter return is not available')
    expect(container.textContent).toContain('The reporter can appeal it through the report door.')
    expect(container.textContent).toContain('Proof for this disposition has not been evaluated')
    expect(container.querySelector('button')).toBeNull()
    expect(fetcher).toHaveBeenCalledWith(`/api/console/cards/${CARD}/late-disposition`)
  })
  it.each([401, 404, 503])('a %s refuses without empty facts', async (status) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response({}, status))
    const { container } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(container.querySelector('[role=status] b')?.textContent).toMatch(/\S/))
    expect(container.textContent).toContain(status === 401 ? 'Sign in to read this card.' : `Read unavailable (${status}).`)
    expect(container.textContent).not.toContain('No audience rows')
  })
  it('partial successful data remains unknown', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response({ ...facts(), audiences: [{}] }))
    const { container } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(container.textContent).toContain('The response was incomplete; obligations are unknown.'))
  })
  it('history and human claims do not turn into final-update receipts', async () => {
    const body = { ...facts(), audiences: [{ audience_idx: 2, status: 'served',
      discharged_by: null, discharge_reason_recorded: false,
      dispatch_class: 'lifecycle_dispatched', final_update: 'unavailable',
      notices: [{ notice_id: 'notice-1', state: 'notice_resolved', harm_correction: false,
        deliveries: [{ channel: 'email', state: 'dispatched', count: 1 }] }] }],
      work_orders: [{ wo_id: 'order-1', state: 'closed', created_at: '2026-09-01T00:00:00Z',
        local_close_causes: ['released'], abandoned: false, foreign_provenance: 'unknown' }],
      last_inch: [{ task_id: 'task-1', notice_id: 'notice-1', high_need: true,
        opened_at: '2026-09-01T00:00:00Z', resolved_at: '2026-09-02T00:00:00Z',
        resolved_by: 'dean-rivera', evidence: 'human_claim' }] }
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response(body))
    const { container } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(container.textContent).toContain('Final update still needed'))
    expect(container.textContent).toContain('Foreign cancellation is unknown')
    expect(container.textContent).toContain(body.last_inch[0].resolved_by)
    expect(container.textContent).toContain('not a delivery receipt')
  })
  it('switching cards removes stale facts even when the next read fails', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(response(facts())).mockResolvedValueOnce(response({},503))
    const { container, rerender } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(container.textContent).toContain('Late completion is not available.'))
    rerender(<LateDisposition session={SESSION} cardId="another-card" />)
    await waitFor(() => expect(container.textContent).toContain('Read unavailable (503).'))
    expect(container.textContent).not.toContain('No audience rows')
  })
  it('nonactive scope is stated without a close control', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response({ ...facts(), base: 'received', applicable: false }))
    const { container } = render(<LateDisposition session={SESSION} cardId={CARD} />)
    await waitFor(() => expect(container.textContent).toContain('This card is not active'))
    expect(container.querySelector('button')).toBeNull()
  })
  it('the real console mounts the panel for its selected card', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockImplementation((input) =>
      Promise.resolve(String(input).endsWith('/late-disposition') ? response(facts())
        : String(input).endsWith('/session/whoami') ? response({ ...SESSION.who, display_name: 'Dean Rivera', seat: 'Dean Rivera' })
        : response({},401)))
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${CARD}`] }) })
    const { container } = render(<RouterProvider router={router} />)
    await waitFor(() => expect(within(container).getByText('Late completion is not available.')
      .closest('section')?.getAttribute('aria-label')).toMatch(/\S/))
    expect(fetcher.mock.calls.some(([url]) => String(url) === `/api/console/cards/${CARD}/late-disposition`)).toBe(true)
  })
})


describe('late disposition across ordinary console sign-in', () => {
  it('reads the selected card after sign-in without reloading the page', async () => {
    let signedIn = false
    const fetcher = vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/login')) {
        signedIn = true
        return Promise.resolve(response({}))
      }
      if (url.endsWith('/session/whoami')) return Promise.resolve(signedIn
        ? response({ operator_id: 'fictional-operator', tenant_id: 'fictional-campus',
          handle: 'dean-rivera', display_name: 'Dean Rivera', seat: 'Dean Rivera' })
        : response({}, 401))
      if (url.endsWith('/late-disposition')) return Promise.resolve(signedIn
        ? response(facts()) : response({}, 401))
      return Promise.resolve(response({}, 401))
    })
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${CARD}`] }) })
    const view = render(<RouterProvider router={router} />)
    const form = () => within(view.getByLabelText(/\S/, { selector: 'section.signin' }))
    await waitFor(() => expect(form().getByRole('button', { name: /\S/ })).toBeTruthy())
    const readsBefore = fetcher.mock.calls.filter(([url]) => String(url).endsWith('/late-disposition')).length
    fireEvent.change(view.getByLabelText(/\S/, { selector: 'input[autocomplete=username]' }), { target: { value: 'dean-rivera' } })
    fireEvent.change(view.getByLabelText(/\S/, { selector: 'input[autocomplete=current-password]' }), { target: { value: 'meridian-sandbox' } })
    fireEvent.click(form().getByRole('button', { name: /\S/ }))
    await waitFor(() => expect(view.getByText('Dean Rivera')).toBeTruthy())
    await waitFor(() => expect(view.getByText('Late completion is not available.')).toBeTruthy())
    expect(fetcher.mock.calls.filter(([url]) => String(url).endsWith('/late-disposition')).length).toBeGreaterThan(readsBefore)
  })
})


describe('preflight follows the resolved session', () => {
  it.each(['loading', 'out', 'error'] as const)('clears displayed facts while the seat is %s', async (at) => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockImplementation(() => Promise.resolve(response(facts())))
    const view = render(<LateDisposition cardId={CARD} session={SESSION} />)
    await waitFor(() => expect(view.getByText('Late completion is not available.')).toBeTruthy())
    view.rerender(<LateDisposition cardId={CARD} session={{ at }} />)
    expect(view.queryByText('Late completion is not available.')).toBeNull()
    expect(fetcher).toHaveBeenCalledTimes(1)
    view.rerender(<LateDisposition cardId={CARD} session={SESSION} />)
    await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(2))
    await waitFor(() => expect(view.getByText('Late completion is not available.')).toBeTruthy())
  })
  it.each(['loading', 'out', 'error'] as const)('an old in-flight result cannot fill a %s seat', async (at) => {
    let finish!: (value: Response) => void
    vi.spyOn(globalThis, 'fetch').mockReturnValue(new Promise(resolve => { finish = resolve }))
    const view = render(<LateDisposition cardId={CARD} session={SESSION} />)
    view.rerender(<LateDisposition cardId={CARD} session={{ at }} />)
    await act(async () => finish(response(facts())))
    expect(view.queryByText('Late completion is not available.')).toBeNull()
  })
  it.each(['operator_id', 'tenant_id', 'handle'] as const)('changed %s clears old facts and ignores the old read', async (field) => {
    let finishOld!: (value: Response) => void
    let finishNew!: (value: Response) => void
    const fetcher = vi.spyOn(globalThis, 'fetch')
      .mockReturnValueOnce(new Promise(resolve => { finishOld = resolve }))
      .mockReturnValueOnce(new Promise(resolve => { finishNew = resolve }))
    const view = render(<LateDisposition cardId={CARD} session={SESSION} />)
    const next = { ...SESSION, who: { ...SESSION.who, [field]: 'fictional-next' } }
    view.rerender(<LateDisposition cardId={CARD} session={next} />)
    expect(fetcher).toHaveBeenCalledTimes(2)
    await act(async () => finishNew(response({ ...facts(), base: 'received', applicable: false })))
    expect(view.getByText(/This card is not active/)).toBeTruthy()
    await act(async () => finishOld(response(facts())))
    expect(view.getByText(/This card is not active/)).toBeTruthy()
  })
  it('clears already displayed facts on an identity change before the new read resolves', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(response(facts()))
      .mockReturnValueOnce(new Promise(() => {}))
    const view = render(<LateDisposition cardId={CARD} session={SESSION} />)
    await waitFor(() => expect(view.getByText('Late completion is not available.')).toBeTruthy())
    view.rerender(<LateDisposition cardId={CARD} session={{ ...SESSION, who: { ...SESSION.who, operator_id: 'fictional-next' } }} />)
    expect(view.queryByText('Late completion is not available.')).toBeNull()
    expect(fetcher).toHaveBeenCalledTimes(2)
  })
})
