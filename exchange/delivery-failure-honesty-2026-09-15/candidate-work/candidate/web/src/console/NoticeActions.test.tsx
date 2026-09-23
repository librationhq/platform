import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CaseRoom } from './CaseRoom'
import type { Seat } from './CaseRoom'
import { CARD, CARD2, N1, N2, SEAT, OTHER, notice, notices, refusal, json, deferred, wire } from './noticeReview.fixtures'
import { PRIOR_ATTEMPT, SESSION_REQUIRED, UNKNOWN } from './noticeReview'

const shell = (seat: Seat | null = SEAT, cardId = CARD) => <main className="console"><CaseRoom cardId={cardId} seat={seat} /></main>
const approveReason = 'Why this notice, in your words'
const rejectReason = 'Why you are refusing, in your words'
async function reason(value = 'A visible reason.', label = approveReason) {
  fireEvent.change(await screen.findByLabelText(label), { target: { value } })
}
async function open(act: 'approve' | 'reject' = 'approve') {
  fireEvent.click(screen.getByRole('button', { name: act === 'approve' ? 'Review notice approval' : 'Review notice refusal' }))
  return await screen.findByRole('button', { name: act === 'approve' ? 'Approve this notice' : 'Refuse this notice' })
}
const flush = async () => { await act(async () => { await Promise.resolve() }) }
afterEach(() => vi.restoreAllMocks())

describe('two untimed notice acts', () => {
  it('requires visible one-line reasons; pointer down or keydown alone never prepares or commits', async () => {
    const w = wire(); render(shell())
    const opener = await screen.findByRole('button', { name: 'Review notice approval' })
    expect((opener as HTMLButtonElement).disabled).toBe(true)
    await reason(' \u200b '); expect((opener as HTMLButtonElement).disabled).toBe(true)
    await reason('A reason.');
    fireEvent.pointerDown(opener); fireEvent.keyDown(opener, { key: 'Enter' }); await flush()
    expect(w.preparations()).toHaveLength(0); expect(w.finals()).toHaveLength(0)
    fireEvent.click(opener)
    const final = await screen.findByRole('button', { name: 'Approve this notice' })
    expect(w.preparations()).toHaveLength(1); expect(w.finals()).toHaveLength(0)
    expect(document.activeElement?.tagName).toBe('H3')
    fireEvent.pointerDown(final); fireEvent.pointerCancel(final); fireEvent.keyDown(final, { key: ' ' }); await flush()
    expect(w.finals()).toHaveLength(0)
  })
  it('keeps approval and refusal reasons independent and permits both reviews without either final', async () => {
    const w = wire(); render(shell())
    await reason('Approval words.'); await reason('Refusal words.', rejectReason)
    await open(); await open('reject')
    expect(w.preparations().map(c => JSON.parse(String(c.init?.body)))).toEqual([{ reason: 'Approval words.' }, { reason: 'Refusal words.' }])
    expect(w.finals()).toHaveLength(0)
    expect((screen.getByRole('button', { name: 'Approve this notice' }) as HTMLButtonElement).disabled).toBe(false)
    expect((screen.getByRole('button', { name: 'Refuse this notice' }) as HTMLButtonElement).disabled).toBe(false)
  })
  it('refusal works without assessment or rendered words, displays server stored reason, and submits raw bytes', async () => {
    const n = notice({ recipient_count: null, words: { source: 'notice_columns', body: null, refusal: 'No available rendered words.', instruction: null } })
    const w = wire(notices([n])); const raw = '  \ufeffBecause this is wrong.\u00a0'
    w.control.hook = url => { if (url.endsWith('/reject-review')) return json({ ...refusal(raw, n), recorded_reason: '\ufeffBecause this is wrong.' }) }
    const v = render(shell())
    await reason(raw, rejectReason)
    expect((screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement).disabled).toBe(true)
    const final = await open('reject')
    const recorded = screen.getByText('Reason to be recorded').nextElementSibling!
    expect(recorded.textContent).toBe('\ufeffBecause this is wrong.')
    expect(recorded.tagName).toBe('DD')
    expect(recorded.closest('.contactreview')).toBeTruthy() // frozen CSS uses pre-wrap
    expect(v.container.textContent).toContain('nothing carries it to the drafter')
    fireEvent.click(final)
    await waitFor(() => expect(w.finals()).toHaveLength(1))
    expect(JSON.parse(String(w.finals()[0].init?.body))).toEqual({ reason: raw, review_commitment: 'c'.repeat(64) })
    await screen.findByText(/Notice refusal recorded by/)
    expect(v.container.textContent).not.toContain('sealed by')
  })
  it.each(['notice_active', 'approved', 'dispatched', 'rejected', 'superseded'])('offers neither action for %s', async state => {
    const w = wire(notices([notice({ state })])); render(shell())
    await screen.findByRole('heading', { name: 'Notice' })
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(w.preparations()).toHaveLength(0)
  })
  it.each([null, { handle: SEAT.handle, display_name: SEAT.display_name }, { ...SEAT, operator_id: '' }])('allows ordinary unsigned reading but no action with identity %j', async seat => {
    const w = wire(); render(shell(seat as Seat | null))
    await screen.findByText(/Sign in to approve this notice/)
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(w.preparations()).toHaveLength(0)
  })
  it('does not turn changed reason back to identical bytes into reuse of an older prepared review', async () => {
    const w = wire(); render(shell()); await reason('Initial reason.'); const final = await open()
    const input = screen.getByLabelText(approveReason, { selector: 'input' })
    fireEvent.change(input, { target: { value: 'Changed reason.' } })
    fireEvent.change(input, { target: { value: 'Initial reason.' } })
    expect((final as HTMLButtonElement).disabled).toBe(true)
    fireEvent.click(final); expect(w.finals()).toHaveLength(0)
  })
})

describe('one retained competing-intent boundary per notice', () => {
  it('blocks the other prepared action synchronously while the first final is pending', async () => {
    const w = wire(), pending = deferred<Response>(); w.control.hook = url => url.endsWith('/approve') ? pending.promise : undefined
    render(shell()); await reason(); await reason('Refuse for another reason.', rejectReason)
    const approve = await open(), reject = await open('reject')
    act(() => { fireEvent.click(approve); fireEvent.click(reject); fireEvent.click(approve) })
    expect(w.finals().map(c => c.url)).toEqual([`/api/console/notices/${N1}/approve`])
    expect((reject as HTMLButtonElement).disabled).toBe(true)
    expect(screen.getAllByText('The notice approval request is in progress.', { exact: false })).toHaveLength(1)
    pending.resolve(json({ detail: 'The proposal is stale.' }, 409))
    await screen.findByText('The proposal is stale.', { exact: false })
  })
  it.each(['transport', 'malformed200', 'server500', 'unknownstatus', 'wrongactor'])('retains unknown %s across Back, public reload, and a row returning', async failure => {
    const w = wire()
    w.control.hook = url => {
      if (!url.endsWith('/approve')) return
      if (failure === 'transport') return Promise.reject(new Error('offline'))
      if (failure === 'server500') return json({ detail: 'internal failure' }, 500)
      if (failure === 'unknownstatus') return json({ detail: 'conflict with no declared semantics' }, 418)
      if (failure === 'wrongactor') return json({ approval_id: N2, state: 'approved', approved_by: OTHER.handle })
      return new Response('{', { status: 200 })
    }
    render(shell()); await reason(); fireEvent.click(await open()); await screen.findByText(UNKNOWN, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
    expect((screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement).disabled).toBe(true)
    expect((screen.getByRole('button', { name: 'Review notice refusal' }) as HTMLButtonElement).disabled).toBe(true)
    w.state.read = notices([]); fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await waitFor(() => expect(screen.queryByRole('heading', { name: 'Notice' })).toBeNull())
    expect(screen.queryByText('No notice has been drafted on this card yet.')).toBeNull()
    expect(screen.getAllByText(UNKNOWN, { exact: false })).toHaveLength(1)
    w.state.read = notices(); fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await screen.findByRole('heading', { name: 'Notice' })
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(w.finals()).toHaveLength(1)
  })
  it('keeps pending through a failed sibling reread and handles a late result after row unmount', async () => {
    const w = wire(), pending = deferred<Response>(); let rereadFails = false
    w.control.hook = (url, init) => {
      if (url.endsWith('/approve')) return pending.promise
      if (!init?.method && rereadFails) return json({ detail: 'This public read is unavailable.' }, 503)
    }
    render(shell()); await reason(); fireEvent.click(await open())
    rereadFails = true; fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await screen.findByText(/This public read is unavailable/)
    expect(screen.getAllByText('The notice approval request is in progress.', { exact: false })).toHaveLength(1)
    pending.reject(new Error('ambiguous after request'))
    const status = await screen.findByText(UNKNOWN, { exact: false })
    expect(document.activeElement).toBe(status)
    expect(w.finals()).toHaveLength(1)
  })
  it('a different notice completing cannot clear the first notice pending boundary during its sibling reload', async () => {
    const w = wire(notices([notice(), notice({ notice_id: N2 })])), pending = deferred<Response>()
    w.control.hook = url => url === `/api/console/notices/${N1}/approve` ? pending.promise : undefined
    const v = render(shell())
    await waitFor(() => expect(v.container.querySelectorAll('.casenote')).toHaveLength(2))
    const [first, second] = Array.from(v.container.querySelectorAll<HTMLElement>('.casenote'))
    fireEvent.change(within(first).getByLabelText(approveReason), { target: { value: 'Approve the first notice.' } })
    fireEvent.click(within(first).getByRole('button', { name: 'Review notice approval' }))
    fireEvent.click(await within(first).findByRole('button', { name: 'Approve this notice' }))
    fireEvent.change(within(second).getByLabelText(rejectReason), { target: { value: 'Refuse the other notice.' } })
    fireEvent.click(within(second).getByRole('button', { name: 'Review notice refusal' }))
    fireEvent.click(await within(second).findByRole('button', { name: 'Refuse this notice' }))
    await waitFor(() => expect(w.calls.filter(c => !c.init?.method)).toHaveLength(2))
    await waitFor(() => expect(v.container.querySelectorAll('.casenote')).toHaveLength(2))
    const returned = v.container.querySelector<HTMLElement>('.casenote')!
    expect(within(returned).queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(screen.getAllByText('The notice approval request is in progress.', { exact: false })).toHaveLength(1)
    pending.reject(new Error('First notice result unknown'))
    await screen.findByText(UNKNOWN, { exact: false })
    expect(w.finals()).toHaveLength(2)
  })
  it('does not optimistically publish approval as delivery or as the public stored notice state', async () => {
    const w = wire(); render(shell()); await reason(); fireEvent.click(await open())
    await screen.findByText(/Notice approval recorded by/)
    await waitFor(() => expect(w.calls.filter(c => !c.init?.method)).toHaveLength(2))
    expect(screen.getByText('not yet — no human has signed this notice', { exact: false })).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
  })
})

describe('retained outcome attribution and explicit unknown dismissal', () => {
  it('names both immutable notice/act/actor subjects after two unknown outcomes and vanished rows', async () => {
    const w = wire(notices([notice(), notice({ notice_id: N2 })]))
    const firstResult = deferred<Response>(), secondResult = deferred<Response>()
    w.control.hook = url => url.endsWith('/approve') ? firstResult.promise : url.endsWith('/reject') ? secondResult.promise : undefined
    const v = render(shell())
    await waitFor(() => expect(v.container.querySelectorAll('.casenote')).toHaveLength(2))
    const [first, second] = Array.from(v.container.querySelectorAll<HTMLElement>('.casenote'))
    fireEvent.change(within(first).getByLabelText(approveReason), { target: { value: 'Approve the first notice.' } })
    fireEvent.click(within(first).getByRole('button', { name: 'Review notice approval' }))
    fireEvent.click(await within(first).findByRole('button', { name: 'Approve this notice' }))
    fireEvent.change(within(second).getByLabelText(rejectReason), { target: { value: 'Refuse the second notice.' } })
    fireEvent.click(within(second).getByRole('button', { name: 'Review notice refusal' }))
    fireEvent.click(await within(second).findByRole('button', { name: 'Refuse this notice' }))
    w.state.read = notices([]); w.state.actor = OTHER
    fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    firstResult.reject(new Error('First result unknown')); secondResult.reject(new Error('Second result unknown'))
    await waitFor(() => expect(screen.getAllByText(UNKNOWN, { exact: false })).toHaveLength(2))
    const statuses = screen.getAllByRole('status')
    const one = statuses.find(n => n.textContent?.includes(N1)), two = statuses.find(n => n.textContent?.includes(N2))
    expect(one).toBeTruthy(); expect(two).toBeTruthy()
    expect(one?.textContent).toContain('Notice approval')
    expect(two?.textContent).toContain('Notice refusal')
    for (const node of [one, two]) {
      expect(node?.textContent).toContain(CARD)
      expect(node?.textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
      expect(node?.textContent).not.toContain(OTHER.display_name)
    }
    expect(screen.queryByText('No notice has been drafted on this card yet.')).toBeNull()
    expect(w.finals()).toHaveLength(2)
  })
  it.each(['Back to edit', 'Cancel review'])('unknown %s focuses its retained status and keeps both acts locked', async label => {
    const w = wire(); w.control.hook = url => url.endsWith('/approve') ? Promise.reject(new Error('unknown')) : undefined
    render(shell()); await reason(); fireEvent.click(await open())
    await screen.findByText(UNKNOWN, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: label }))
    const status = screen.getByText(UNKNOWN, { exact: false })
    expect(document.activeElement).toBe(status)
    expect(status.textContent).toContain(N1)
    expect(status.textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect((screen.getByLabelText(approveReason) as HTMLInputElement).disabled).toBe(true)
    expect((screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement).disabled).toBe(true)
    expect((screen.getByRole('button', { name: 'Review notice refusal' }) as HTMLButtonElement).disabled).toBe(true)
    expect(w.finals()).toHaveLength(1)
  })
})
describe('v4 refusal ownership and action-error boundaries', () => {
  it.each(['Back to edit', 'Cancel review'])('the malformed-409 retry successor keeps one final after %s and rereading', async dismiss => {
    const w = wire(); w.control.hook = url => url.endsWith('/approve') ? json({ detail: [] }, 409) : undefined
    render(shell()); await reason('Fictional repeat-boundary probe.'); fireEvent.click(await open())
    await screen.findByText(UNKNOWN, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: dismiss }))
    const approve = screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement
    const reject = screen.getByRole('button', { name: 'Review notice refusal' }) as HTMLButtonElement
    expect(approve.disabled).toBe(true); expect(reject.disabled).toBe(true)
    fireEvent.click(approve); fireEvent.click(reject)
    expect(w.preparations()).toHaveLength(1); expect(w.finals()).toHaveLength(1)
    fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await screen.findByText(UNKNOWN, { exact: false })
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(w.finals()).toHaveLength(1)
  })

  it('does not leave a detached refusal focus request armed for a later unrelated read', async () => {
    const w = wire(), pending = deferred<Response>()
    w.control.hook = url => url.endsWith('/approve') ? pending.promise : undefined
    render(<><input aria-label="Independent focus destination" />{shell()}</>)
    await reason(); fireEvent.click(await open())
    fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await waitFor(() => expect(w.calls.filter(c => !c.init?.method)).toHaveLength(2))
    pending.resolve(json({ detail: 'The detached attempt recorded no approval.' }, 409)); await flush()
    const outside = screen.getByLabelText('Independent focus destination'); outside.focus()
    w.state.read = notices([]); fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await waitFor(() => expect(w.calls.filter(c => !c.init?.method)).toHaveLength(3))
    await flush()
    expect(document.activeElement).toBe(outside)
    expect(w.finals()).toHaveLength(1)
  })
  it.each(['approve', 'reject'] as const)('malformed %s validation body stays unknown through dismissal and reread', async choice => {
    const w = wire(); w.control.hook = url => url.endsWith(`/${choice}`) ? json({ detail: [null, 'not an issue'] }, 422) : undefined
    render(shell()); await reason('Reviewed raw reason.', choice === 'approve' ? approveReason : rejectReason)
    fireEvent.click(await open(choice)); await screen.findByText(UNKNOWN, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
    expect((screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement).disabled).toBe(true)
    expect((screen.getByRole('button', { name: 'Review notice refusal' }) as HTMLButtonElement).disabled).toBe(true)
    fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await screen.findByText(UNKNOWN, { exact: false })
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(w.finals()).toHaveLength(1)
  })
  it.each(['approve', 'reject'] as const)('proper 422 issues refuse %s and permit only a fresh review', async choice => {
    const w = wire(); w.control.hook = url => url.endsWith(`/${choice}`) ? json({ detail: [{ type: 'string_too_long', loc: ['body', 'reason'], msg: 'String should have at most 2000 characters', input: 'fictional', ctx: { max_length: 2000 } }] }, 422) : undefined
    render(shell()); await reason('Reviewed raw reason.', choice === 'approve' ? approveReason : rejectReason)
    fireEvent.click(await open(choice)); await screen.findByText(`the ${choice === 'approve' ? 'approval' : 'refusal'} was refused (422)`, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
    const opener = screen.getByRole('button', { name: choice === 'approve' ? 'Review notice approval' : 'Review notice refusal' }) as HTMLButtonElement
    expect(opener.disabled).toBe(false)
    fireEvent.click(opener); await screen.findByRole('button', { name: choice === 'approve' ? 'Approve this notice' : 'Refuse this notice' })
    expect(w.preparations()).toHaveLength(2); expect(w.finals()).toHaveLength(1)
  })
})
describe('identity, card visits and 401 revocation', () => {
  it('discards stale GET A→B→A, including a body that resolves after headers', async () => {
    const w = wire(), late = deferred<unknown>(); let reads = 0
    w.control.hook = (_url, init) => {
      if (!init?.method && ++reads === 1) return { ok: true, status: 200, json: () => late.promise } as Response
    }
    const v = render(shell())
    await waitFor(() => expect(reads).toBe(1))
    v.rerender(shell(OTHER)); await screen.findByLabelText(approveReason)
    v.rerender(shell()); await screen.findByLabelText(approveReason)
    late.resolve(notices([notice({ owner_ref: 'STALE-OWNER' })])); await flush()
    expect(v.container.textContent).not.toContain('STALE-OWNER')
    await reason(); await open(); expect(w.preparations()).toHaveLength(1)
  })
  it('a stale preparation and its 401 cannot open or revoke a later identical actor visit', async () => {
    const w = wire(), late = deferred<Response>(); let prepares = 0
    w.control.hook = url => url.endsWith('/approval-review') && ++prepares === 1 ? late.promise : undefined
    const v = render(shell()); await reason(); fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
    v.rerender(shell(OTHER)); await screen.findByLabelText(approveReason)
    v.rerender(shell()); await screen.findByLabelText(approveReason)
    late.resolve(json({ detail: 'old session 401' }, 401)); await flush()
    expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
    expect(screen.queryByRole('button', { name: 'Approve this notice' })).toBeNull()
    await reason(); await open()
    expect(w.preparations()).toHaveLength(2); expect(w.finals()).toHaveLength(0)
  })
  it('card A→B→A loses the old review even with the same actor and matching card again', async () => {
    const w = wire(); const v = render(shell()); await reason(); await open()
    w.state.read = notices([notice({ notice_id: N2 })], CARD2)
    v.rerender(shell(SEAT, CARD2)); await screen.findByLabelText(approveReason)
    w.state.read = notices(); v.rerender(shell()); await screen.findByLabelText(approveReason)
    expect(screen.queryByRole('button', { name: 'Approve this notice' })).toBeNull()
    expect((screen.getByLabelText(approveReason) as HTMLInputElement).value).toBe('')
    expect(w.finals()).toHaveLength(0)
  })
  it.each(['get', 'prepare', 'final'])('current %s 401 clears acting context; explicit public reread never reauthenticates', async phase => {
    const w = wire(); let unauthorized = true
    w.control.hook = (url, init) => {
      if (unauthorized && (phase === 'get' ? !init?.method : phase === 'prepare' ? url.endsWith('/approval-review') : url.endsWith('/approve'))) return json({ detail: 'not authenticated' }, 401)
    }
    render(shell())
    if (phase !== 'get') { await reason(); if (phase === 'final') fireEvent.click(await open()); else fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' })) }
    const status = await screen.findByText(SESSION_REQUIRED)
    expect(document.activeElement).toBe(phase === 'get' ? document.body : status)
    expect(screen.queryByText('Reviewed notice words.', { exact: false })).toBeNull()
    expect(screen.queryByLabelText(approveReason)).toBeNull()
    const reads = w.calls.filter(c => !c.init?.method).length; await flush()
    expect(w.calls.filter(c => !c.init?.method)).toHaveLength(reads)
    unauthorized = false; fireEvent.click(screen.getByRole('button', { name: 'Reload case' }))
    await screen.findByText(/Sign in to approve this notice/)
    expect(screen.queryByRole('button', { name: /Review notice/ })).toBeNull()
    expect(screen.getByText(SESSION_REQUIRED)).toBeTruthy()
  })
  it('keeps a late old final separate from a current visit and retains a generic no-retry boundary', async () => {
    const w = wire(), pending = deferred<Response>(); w.control.hook = url => url.endsWith('/approve') ? pending.promise : undefined
    const v = render(shell()); await reason(); fireEvent.click(await open())
    v.rerender(shell(OTHER)); await screen.findByText(PRIOR_ATTEMPT)
    pending.resolve(json({ detail: 'old session final refusal' }, 401)); await flush()
    expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
    // The late definite refusal clears the cross-intent ambiguity. It never
    // supplies a prepared review or changes the current named actor.
    await screen.findByLabelText(approveReason)
    w.state.actor = OTHER; await reason(); await open()
    expect(screen.getByText(`${OTHER.display_name} (${OTHER.handle})`)).toBeTruthy()
  })
  it('retains an unknown old visit after returning, without old actor/reason display or a false empty state', async () => {
    const w = wire(); w.control.hook = url => url.endsWith('/approve') ? Promise.reject(new Error('unknown')) : undefined
    const v = render(shell()); await reason('OLD PRIVATE REASON'); fireEvent.click(await open()); await screen.findByText(UNKNOWN, { exact: false })
    v.rerender(shell(OTHER)); await screen.findByText(PRIOR_ATTEMPT)
    w.state.read = notices([]); v.rerender(shell()); await screen.findByText(PRIOR_ATTEMPT)
    expect(v.container.textContent).not.toContain('OLD PRIVATE REASON')
    expect(screen.queryByText('No notice has been drafted on this card yet.')).toBeNull()
    expect(w.finals()).toHaveLength(1)
  })
})
it('reports axe DOM violations and incomplete checks for both exact review surfaces', async () => {
  wire(); const v = render(shell()); await reason(); await reason('Refusal reason.', rejectReason)
  await open(); await open('reject')
  const result = await axe.run(v.container, { resultTypes: ['violations', 'incomplete'] })
  console.log('Notice actions axe incomplete (not passes):', result.incomplete.map(r => r.id))
  expect(result.violations.map(r => r.id)).toEqual([])
  expect(within(v.container).getAllByRole('button', { name: 'Cancel review' })).toHaveLength(2)
})
