import { act, fireEvent, render, waitFor } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ReviewConfirm } from './ReviewConfirm'
import { useRef, useState } from 'react'
import type { ConfirmationResult } from './ReviewConfirm'

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (error: Error) => void
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}
const proposal: Readonly<{ target: string; reason: string }> = Object.freeze({ target: 'fictional-task', reason: 'Fictional reason' })
const base = {
  proposal, revision: 'first', ready: true, openLabel: 'Review contact claim',
  confirmLabel: 'Close this contact task', editing: <input aria-label="Fictional reason" />,
  prepareReview: async (value: typeof proposal) => value,
  renderReview: (value: typeof proposal) => <p>{value.target} · {value.reason}</p>,
  onCancel: () => {}, changedMessage: 'The proposal changed.',
  uncertainMessage: 'Outcome unknown.',
  pendingMessage: 'Fictional request in progress.',
  preparingMessage: 'Fictional review in progress.',
}

describe('ReviewConfirm native state boundaries', () => {
  it.each([
    ['Back to edit', 'absent'], ['Cancel review', 'absent'],
    ['Back to edit', 'disabled'], ['Cancel review', 'disabled'],
    ['Back to edit', 'disconnected'], ['Cancel review', 'disconnected'],
  ])('%s after an unknown result focuses its retained status when the edit ref is %s', async (control, mode) => {
    const disconnected = document.createElement('input')
    const onConfirm = vi.fn(async (): Promise<ConfirmationResult> => ({ kind: 'uncertain', message: 'Outcome unknown.' }))
    function Example() {
      const input = useRef<HTMLInputElement | null>(mode === 'disconnected' ? disconnected : null)
      return <ReviewConfirm {...base} editing={mode === 'disabled' ? <input ref={input} disabled aria-label="Unavailable edit" /> : null}
        editFocusRef={mode === 'absent' ? undefined : input} onConfirm={onConfirm} />
    }
    const view = render(<Example />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    fireEvent.click(await view.findByRole('button', { name: base.confirmLabel }))
    await view.findByText('Outcome unknown.')
    const leave = view.getByRole('button', { name: control }); leave.focus(); fireEvent.click(leave)
    const status = view.getByRole('status')
    expect(document.activeElement).toBe(status); expect(status.textContent).toBe('Outcome unknown.')
    expect(status.tabIndex).toBe(-1); expect(status.isConnected).toBe(true)
    const opener = view.getByRole('button', { name: base.openLabel }) as HTMLButtonElement
    expect(opener.disabled).toBe(true); fireEvent.click(opener); expect(onConfirm).toHaveBeenCalledTimes(1)
  })
  it('cancel restores the edit field after a required reason is cleared and the opener becomes disabled', async () => {
    const pending = deferred<typeof proposal>()
    function RequiredReason() {
      const [reason, setReason] = useState('Fictional reason')
      const input = useRef<HTMLInputElement>(null)
      return <ReviewConfirm {...base} ready={reason.length > 0} revision={reason}
        editing={<input ref={input} aria-label="Required fictional reason" value={reason} onChange={event => setReason(event.target.value)} />}
        editFocusRef={input} onCancel={() => setReason('')} prepareReview={() => pending.promise}
        onConfirm={async () => ({ kind: 'refused', message: 'Not submitted.' })} />
    }
    const view = render(<RequiredReason />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    const cancel = view.getByRole('button', { name: 'Cancel review' }); cancel.focus(); fireEvent.click(cancel)
    const input = view.getByLabelText('Required fictional reason') as HTMLInputElement
    await waitFor(() => expect(document.activeElement).toBe(input))
    expect(input.value).toBe('')
    expect((view.getByRole('button', { name: base.openLabel }) as HTMLButtonElement).disabled).toBe(true)
    await act(async () => pending.resolve(proposal))
  })
  it.each([
    ['Review page acknowledgment', 'Acknowledge this page'],
    ['Review assignment acknowledgment', 'Acknowledge this assignment'],
  ])('cancel during %s preparation restores the enabled native opener when no edit field exists', async (openLabel, confirmLabel) => {
    const pending = deferred<typeof proposal>()
    const onConfirm = vi.fn(async (): Promise<ConfirmationResult> => ({ kind: 'completed', message: 'Fictional result.' }))
    const view = render(<ReviewConfirm {...base} openLabel={openLabel} confirmLabel={confirmLabel}
      editing={null} prepareReview={() => pending.promise} onConfirm={onConfirm} />)
    const opener = view.getByRole('button', { name: openLabel }) as HTMLButtonElement
    opener.focus(); fireEvent.click(opener)
    const cancel = view.getByRole('button', { name: 'Cancel review' }); cancel.focus(); fireEvent.click(cancel)
    await waitFor(() => expect(document.activeElement).toBe(opener))
    expect(opener.disabled).toBe(false); expect(opener.tabIndex).toBe(0)
    await act(async () => pending.resolve(proposal))
    expect(view.queryByRole('button', { name: confirmLabel })).toBeNull()
    expect(onConfirm).not.toHaveBeenCalled()
  })
  it('discards a review response when the proposal changed during preparation', async () => {
    const pending = deferred<typeof proposal>()
    const onConfirm = vi.fn(async (): Promise<ConfirmationResult> => ({ kind: 'completed', message: 'Read pending.' }))
    const view = render(<ReviewConfirm {...base} prepareReview={() => pending.promise} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    view.rerender(<ReviewConfirm {...base} revision="second" prepareReview={() => pending.promise} onConfirm={onConfirm} />)
    await act(async () => { pending.resolve(proposal) })
    expect(view.queryByRole('button', { name: base.confirmLabel })).toBeNull()
    expect(view.getByRole('status').textContent).toBe(base.changedMessage)
    expect(onConfirm).not.toHaveBeenCalled()
  })

  it('issues only one preparation for simultaneous opener activations', async () => {
    const pending = deferred<typeof proposal>()
    const prepareReview = vi.fn(() => pending.promise)
    const view = render(<ReviewConfirm {...base} prepareReview={prepareReview}
      onConfirm={async () => ({ kind: 'refused', message: 'Fictional refusal.' })} />)
    const opener = view.getByRole('button', { name: base.openLabel })
    act(() => {
      opener.dispatchEvent(new MouseEvent('click', { bubbles: true }))
      opener.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    })
    expect(prepareReview).toHaveBeenCalledTimes(1)
    await act(async () => { pending.resolve(proposal) })
  })

  it('synchronously latches final activation and retains a definite refusal until a fresh review', async () => {
    const pending = deferred<ConfirmationResult>()
    const onConfirm = vi.fn((_snapshot: typeof proposal) => pending.promise)
    const view = render(<ReviewConfirm {...base} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    const final = await view.findByRole('button', { name: base.confirmLabel })
    act(() => {
      final.dispatchEvent(new MouseEvent('click', { bubbles: true }))
      final.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    })
    expect(onConfirm).toHaveBeenCalledTimes(1)
    expect(onConfirm.mock.calls[0][0]).toBe(proposal)
    await act(async () => { pending.resolve({ kind: 'refused', message: 'Fictional refusal.' }) })
    fireEvent.click(final)
    expect(onConfirm).toHaveBeenCalledTimes(1)
    fireEvent.click(view.getByRole('button', { name: 'Back to edit' }))
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    await waitFor(() => expect((view.getByRole('button', { name: base.confirmLabel }) as HTMLButtonElement).disabled).toBe(false))
  })

  it('an exception after submission stays unknown and cannot be retried after cancellation', async () => {
    const onConfirm = vi.fn(async () => { throw new Error('Fictional network interruption') })
    const view = render(<ReviewConfirm {...base} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    fireEvent.click(await view.findByRole('button', { name: base.confirmLabel }))
    await view.findByText(base.uncertainMessage)
    fireEvent.click(view.getByRole('button', { name: 'Cancel review' }))
    expect((view.getByRole('button', { name: base.openLabel }) as HTMLButtonElement).disabled).toBe(true)
    expect(view.getByRole('status').textContent).toBe(base.uncertainMessage)
    expect(onConfirm).toHaveBeenCalledTimes(1)
  })

  it('can cancel a pending preparation; its late result cannot replace a new review', async () => {
    const first = deferred<typeof proposal>()
    const second = deferred<typeof proposal>()
    const prepareReview = vi.fn().mockImplementationOnce(() => first.promise)
      .mockImplementationOnce(() => second.promise)
    const onConfirm = vi.fn(async (_snapshot: typeof proposal): Promise<ConfirmationResult> => ({ kind: 'refused', message: 'Fictional refusal.' }))
    const view = render(<ReviewConfirm {...base} prepareReview={prepareReview} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    fireEvent.click(view.getByRole('button', { name: 'Cancel review' }))
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    await act(async () => { second.resolve({ ...proposal, target: 'fictional-new-review' }) })
    await act(async () => { first.resolve(proposal) })
    expect(view.queryByText('fictional-task · Fictional reason')).toBeNull()
    expect(view.getByText('fictional-new-review · Fictional reason')).toBeTruthy()
    fireEvent.click(view.getByRole('button', { name: base.confirmLabel }))
    await waitFor(() => expect(onConfirm).toHaveBeenCalledTimes(1))
    expect(onConfirm.mock.calls[0][0].target).toBe('fictional-new-review')
  })

  it('keeps focus on pending review status with cancellation next in reading order', async () => {
    const pending = deferred<typeof proposal>()
    const view = render(<ReviewConfirm {...base} prepareReview={() => pending.promise}
      onConfirm={async () => ({ kind: 'refused', message: 'Fictional refusal.' })} />)
    const opener = view.getByRole('button', { name: base.openLabel })
    opener.focus()
    fireEvent.click(opener)
    const status = await view.findByRole('status')
    expect(status.textContent).toBe(base.preparingMessage)
    expect(document.activeElement).toBe(status)
    const cancel = view.getByRole('button', { name: 'Cancel review' })
    expect(status.compareDocumentPosition(cancel) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    fireEvent.click(cancel)
    await act(async () => { pending.resolve(proposal) })
    expect(view.queryByRole('button', { name: base.confirmLabel })).toBeNull()
  })

  it.each(['refused', 'uncertain'] as const)('focuses the %s result before recovery controls without authorizing another try', async (kind) => {
    const pending = deferred<ConfirmationResult>()
    const onConfirm = vi.fn((_snapshot: typeof proposal) => pending.promise)
    const view = render(<ReviewConfirm {...base} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    const final = await view.findByRole('button', { name: base.confirmLabel })
    final.focus()
    fireEvent.click(final)
    const status = await view.findByRole('status')
    expect(status.textContent).toBe(base.pendingMessage)
    expect(document.activeElement).toBe(status)
    await act(async () => { pending.resolve({ kind, message: `Fictional ${kind} result.` }) })
    expect(document.activeElement).toBe(status)
    expect(status.textContent).toBe(`Fictional ${kind} result.`)
    const back = view.getByRole('button', { name: 'Back to edit' })
    const cancel = view.getByRole('button', { name: 'Cancel review' })
    expect(status.compareDocumentPosition(back) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    expect(back.compareDocumentPosition(cancel) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    expect((back as HTMLButtonElement).disabled).toBe(false)
    expect((cancel as HTMLButtonElement).disabled).toBe(false)
    fireEvent.click(final)
    expect(onConfirm).toHaveBeenCalledTimes(1)
  })

  it('never treats becoming ineligible during review as fresh authority', async () => {
    const onConfirm = vi.fn(async (): Promise<ConfirmationResult> => ({ kind: 'completed', message: 'Read pending.' }))
    const view = render(<ReviewConfirm {...base} onConfirm={onConfirm} />)
    fireEvent.click(view.getByRole('button', { name: base.openLabel }))
    const final = await view.findByRole('button', { name: base.confirmLabel })
    view.rerender(<ReviewConfirm {...base} ready={false} onConfirm={onConfirm} />)
    fireEvent.click(final)
    expect(onConfirm).not.toHaveBeenCalled()
    expect(view.getByRole('status').textContent).toBe(base.changedMessage)
  })
})
