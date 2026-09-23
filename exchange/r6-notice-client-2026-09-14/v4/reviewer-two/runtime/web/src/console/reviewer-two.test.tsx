import { afterEach, describe, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { CaseRoom } from './CaseRoom'
import { CARD, N1, N2, SEAT, approval, refusal, notice, notices, json, deferred, wire } from './noticeReview.fixtures'
import { UNKNOWN, SESSION_REQUIRED, INVALID_REFUSAL } from './noticeReview'
const approvalReason = 'Why this notice, in your words'
const refusalReason = 'Why you are refusing, in your words'
afterEach(() => { cleanup(); vi.restoreAllMocks() })
const flush = () => act(async () => { await Promise.resolve(); await Promise.resolve() })
async function approve() {
  fireEvent.change(await screen.findByLabelText(approvalReason), { target: { value: 'Reviewed fictional reason.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Approve this notice' }))
}
describe('independent actual-contract refusal validation', () => {
  it.each([[409, []], [422, [null, 'not a validation issue']]])('retains ambiguity for malformed HTTP %s detail %j', async (status, detail) => {
    const w = wire()
    w.control.hook = url => url.endsWith('/approve') ? json({ detail }, status as number) : undefined
    render(<CaseRoom cardId={CARD} seat={SEAT} />)
    await approve()
    await waitFor(() => expect(screen.getByRole('button', { name: 'Back to edit' }).hasAttribute('disabled')).toBe(false))
    const before = Array.from(document.querySelectorAll('[role="status"]')).map(n => n.textContent)
    console.log('Reviewer malformed refusal actual statuses:', JSON.stringify({ status, detail, before }))
    expect(screen.queryByText(UNKNOWN, { exact: false })).not.toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
    expect((screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement).disabled).toBe(true)
    expect(w.finals()).toHaveLength(1)
  })
  it('refuses a contradictory recorded reason instead of offering confirmation for words the server cannot record from this raw input', async () => {
    const raw = '  Keep this original reason.  '
    const w = wire()
    w.control.hook = url => url.endsWith('/reject-review')
      ? json({ ...refusal(raw), recorded_reason: 'An unrelated invented reason.' }) : undefined
    render(<CaseRoom cardId={CARD} seat={SEAT} />)
    fireEvent.change(await screen.findByLabelText(refusalReason), { target: { value: raw } })
    fireEvent.click(screen.getByRole('button', { name: 'Review notice refusal' }))
    await flush()
    await waitFor(() => expect(w.preparations()).toHaveLength(1))
    console.log('Reviewer contradictory recorded reason rendered:', document.querySelector('.caseroom')?.textContent)
    expect(screen.queryByRole('button', { name: 'Refuse this notice' })).toBeNull()
    expect(screen.queryByText(INVALID_REFUSAL)).not.toBeNull()
    expect(w.finals()).toHaveLength(0)
  })
  it('still allows editing and fresh review after a proper definite 409', async () => {
    const w = wire()
    w.control.hook = url => url.endsWith('/approve') ? json({ detail: 'This attempt did not record an approval.' }, 409) : undefined
    render(<CaseRoom cardId={CARD} seat={SEAT} />)
    await approve()
    await screen.findByText('This attempt did not record an approval.', { exact: false })
    fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
    const opener = screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement
    expect(opener.disabled).toBe(false)
    fireEvent.click(opener)
    await screen.findByRole('button', { name: 'Approve this notice' })
    expect(w.preparations()).toHaveLength(2)
    expect(w.finals()).toHaveLength(1)
  })
})
describe('independent visit/body race controls', () => {
  it.each(['completed', '401'])('late old %s cannot change a same-UUID renamed actor draft, reread or focus', async outcome => {
    const w = wire(notices([notice(), notice({ notice_id: N2 })])), late = deferred<Response>()
    w.control.hook = url => url === `/api/console/notices/${N1}/approve` ? late.promise : undefined
    const v = render(<CaseRoom cardId={CARD} seat={SEAT} />)
    await waitFor(() => expect(v.container.querySelectorAll('.casenote')).toHaveLength(2))
    let first = v.container.querySelector<HTMLElement>('.casenote')!
    fireEvent.change(within(first).getByLabelText(approvalReason), { target: { value: 'Old private reason.' } })
    fireEvent.click(within(first).getByRole('button', { name: 'Review notice approval' }))
    fireEvent.click(await within(first).findByRole('button', { name: 'Approve this notice' }))
    const renamed = { ...SEAT, display_name: 'Renamed Example Operator', seat: 'Renamed Example Campus · Renamed Example Operator' }
    w.state.actor = renamed
    v.rerender(<CaseRoom cardId={CARD} seat={renamed} />)
    await waitFor(() => expect(v.container.querySelectorAll('.casenote')).toHaveLength(2))
    const current = v.container.querySelectorAll<HTMLElement>('.casenote')[1]
    const input = within(current).getByLabelText(approvalReason) as HTMLInputElement
    fireEvent.change(input, { target: { value: 'Current private draft stays.' } }); input.focus()
    const readCount = w.calls.filter(c => !c.init?.method).length
    late.resolve(outcome === '401' ? json({ detail: 'Old session has ended.' }, 401)
      : json({ approval_id: N2, state: 'approved', approved_by: SEAT.handle }))
    await flush()
    expect(document.activeElement).toBe(input)
    expect(input.value).toBe('Current private draft stays.')
    expect(w.calls.filter(c => !c.init?.method)).toHaveLength(readCount)
    expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
    expect(v.container.textContent).not.toContain('Old private reason.')
    expect(v.container.textContent).not.toContain(`reviewed actor ${SEAT.display_name}`)
    expect(w.finals()).toHaveLength(1)
  })
  it('current final 401 redacts before a delayed body and its late body cannot retake recovery focus', async () => {
    const w = wire(), body = deferred<unknown>()
    w.control.hook = url => url.endsWith('/approve') ? { status: 401, ok: false, json: () => body.promise } as Response : undefined
    render(<><input aria-label="Independent recovery input" /><CaseRoom cardId={CARD} seat={SEAT} /></>)
    await approve()
    const status = await screen.findByText(SESSION_REQUIRED)
    expect(document.activeElement).toBe(status)
    expect(screen.queryByText('Reviewed notice words.', { exact: false })).toBeNull()
    expect(screen.queryByLabelText(approvalReason)).toBeNull()
    const recovery = screen.getByLabelText('Independent recovery input'); recovery.focus()
    body.resolve({ detail: 'Late unauthorized body' }); await flush()
    expect(document.activeElement).toBe(recovery)
    expect(screen.queryByText('Late unauthorized body', { exact: false })).toBeNull()
    expect(w.finals()).toHaveLength(1)
  })
})
