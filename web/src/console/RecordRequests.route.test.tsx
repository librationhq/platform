// Issue 528, round three (the founder's ruling on issue 961, "Two separate
// presses"): every act on the shield seats' panel has a second route beside
// the hold. Enter, or a click that does not end a completed hold, opens a
// confirm step in place (the accountability line, Confirm and Cancel), and
// the act is sent only on Confirm. No timer is advanced on that route; the
// hold still commits on the drawn clock and not before. Fictional data only.
import { act, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { HOLD_MS, RecordRequests } from './RecordRequests'

const SEAT = { handle: 'shield-officer' }
const ID = 'aaaaaaaa-0000-4000-8000-000000000001'
const FLOOD = 'ffffffff-0000-4000-8000-000000000001'
const request = {
  request_id: ID, reference: 'aaaaaaaa', created_at: '2026-11-25T09:00:00+00:00',
  age_minutes: 30, state: 'waiting', routed_to: 'shield_officer', escalated: false,
  passed_by: null, pass_reason: null, interim_class: null, interim_by: null,
  final_class: null, final_by: null, words: 'Fictional words about Loop Hall.',
  words_removed: false, tripwire: false, flood: null, folded_count: 0, folded: [] }
const listing = {
  requests: [request], second_seat: true,
  floods: [{ flood_id: FLOOD, reference: 'ffffffff', opened_at: '2026-11-25T02:00:00+00:00',
             marked: 2, unanswered: 2 }],
  reference_is: 'a reference for finding the request, never proof of identity' }
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

/** The four acts: the hold's label, the choice that readies it (if any),
 *  and the URL its POST reaches. */
const ACTS: { name: string; hold: RegExp; ready?: [string, string]; url: string }[] = [
  { name: 'the answer', hold: /Hold to record this answer/, ready: ['Answer', 'not_proved'],
    url: `/api/console/record-requests/${ID}/answer` },
  { name: 'the pass', hold: /Hold to pass to the backup/, ready: ['Reason to pass', 'may_concern_me'],
    url: `/api/console/record-requests/${ID}/pass` },
  { name: 'closing the flood', hold: /Hold to close the flood$|Hold to close the flood(?! and)/,
    url: `/api/console/record-requests/floods/${FLOOD}/end` },
  { name: 'the bulk answer', hold: /Hold to close the flood and answer/,
    url: `/api/console/record-requests/floods/${FLOOD}/end` },
]

let posted: string[] = []
afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks() })

async function open(a: (typeof ACTS)[number], ready = true) {
  posted = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (init?.method === 'POST') {
      posted.push(String(input))
      return reply({ answered: 0 })
    }
    return reply(listing)
  })
  render(<RecordRequests seat={SEAT} />)
  await screen.findByRole('article')
  if (a.ready && ready) {
    fireEvent.change(screen.getByLabelText(a.ready[0]), { target: { value: a.ready[1] } })
  }
  vi.useFakeTimers()
  return screen.getByRole('button', { name: a.hold })
}
const settle = () => act(async () => { await vi.advanceTimersByTimeAsync(0) })
const step = () => screen.queryByRole('group', { name: /Confirm: / })
const sent = (a: (typeof ACTS)[number]) => posted.filter(u => u === a.url)

describe('the second route, for each of the four acts', () => {
  for (const a of ACTS) {
    it(`${a.name}: Enter, a move to Confirm and one activation send it once`, async () => {
      const control = await open(a)
      fireEvent.keyDown(control, { key: 'Enter' })
      const group = step()
      expect(group).not.toBeNull()
      expect(document.activeElement).toBe(group)
      expect(within(group as HTMLElement).getByText(/by shield-officer/)).toBeTruthy()
      const confirm = within(group as HTMLElement).getByRole('button', { name: /Confirm: / })
      confirm.focus()
      fireEvent.click(confirm)
      await settle()
      expect(sent(a)).toEqual([a.url])
    })

    it(`${a.name}: one click and one click on Confirm send it once`, async () => {
      const control = await open(a)
      fireEvent.click(control)
      fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: /Confirm: / }))
      await settle()
      expect(sent(a)).toEqual([a.url])
    })

    it(`${a.name}: Enter alone, a held Enter, Enter twice, Escape, Cancel or blur send nothing`, async () => {
      const control = await open(a)
      fireEvent.keyDown(control, { key: 'Enter' })
      await settle()
      expect(sent(a)).toEqual([])
      fireEvent.keyDown(document.activeElement as HTMLElement, { key: 'Enter' })
      fireEvent.keyDown(document.activeElement as HTMLElement, { key: 'Enter', repeat: true })
      await settle()
      expect(sent(a)).toEqual([])
      fireEvent.keyDown(step() as HTMLElement, { key: 'Escape' })
      expect(step()).toBeNull()
      expect(document.activeElement).toBe(control)
      fireEvent.click(control)
      fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: 'Cancel' }))
      expect(step()).toBeNull()
      expect(document.activeElement).toBe(control)
      fireEvent.click(control)
      fireEvent.blur(step() as HTMLElement, { relatedTarget: document.body })
      expect(step()).toBeNull()
      // focus leaving the step is hers: nothing moves it back (round three)
      expect(document.activeElement).not.toBe(control)
      fireEvent.keyDown(control, { key: 'Enter', repeat: true })
      expect(step()).toBeNull()
      await settle()
      expect(sent(a)).toEqual([])
    })

    it(`${a.name}: the hold still commits on the drawn clock and not before`, async () => {
      const control = await open(a)
      fireEvent.pointerDown(control)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
      expect(sent(a)).toEqual([])
      await act(async () => { await vi.advanceTimersByTimeAsync(1) })
      expect(sent(a)).toEqual([a.url])
      fireEvent.pointerUp(control)
      fireEvent.click(control)
      expect(step()).toBeNull()
    })
  }

  for (const a of ACTS.filter(x => x.ready)) {
    it(`${a.name}: a control that is not ready opens nothing, by either route`, async () => {
      const control = await open(a, false)
      fireEvent.keyDown(control, { key: 'Enter' })
      fireEvent.click(control)
      expect(step()).toBeNull()
      await settle()
      expect(sent(a)).toEqual([])
    })
  }

  it('Confirm pressed twice while the act is in flight sends it once', async () => {
    const a = ACTS[0]
    const control = await open(a)
    let finish: (r: Response) => void = () => {}
    vi.mocked(globalThis.fetch).mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posted.push(String(input))
        return new Promise<Response>((r) => { finish = r })
      }
      return reply(listing)
    })
    fireEvent.click(control)
    const confirm = within(step() as HTMLElement).getByRole('button', { name: /Confirm: / })
    fireEvent.click(confirm)
    fireEvent.click(confirm)
    await settle()
    expect(sent(a)).toEqual([a.url])
    finish(reply({ answer_class: 'not_proved' }))
    await settle()
  })

  it('each hold carries its weight note', async () => {
    for (const a of ACTS) {
      const control = await open(a)
      const note = control.getAttribute('aria-describedby')?.split(' ').pop()
      expect(note && document.getElementById(note)?.textContent).toBeTruthy()
      vi.useRealTimers()
      vi.restoreAllMocks()
      document.body.innerHTML = ''
    }
  })

  // Round three, the amended rule: Cancel or Escape dismisses the step in
  // place and returns focus to the hold control; focus leaving the step any
  // other way (Tab, Shift+Tab, a click elsewhere) closes it and stays where
  // she put it.
  it('Tab out of the step: the step closes and focus stays where she moved it', async () => {
    const control = await open(ACTS[0])
    fireEvent.keyDown(control, { key: 'Enter' })
    const group = step() as HTMLElement
    const next = within(screen.getAllByRole('article')[0]).getByLabelText('Reason to pass')
    const pulled = vi.spyOn(control, 'focus')   // nothing may move her focus back
    act(() => { next.focus() })   // what Tab does: focus moves on
    expect(step()).toBeNull()
    expect(document.activeElement).toBe(next)
    await settle()
    expect(document.activeElement).toBe(next)
    expect(group.isConnected).toBe(false)
    expect(pulled).not.toHaveBeenCalled()
    expect(sent(ACTS[0])).toEqual([])
  })

  it('Shift+Tab out of the step: the step closes and focus stays where she moved it', async () => {
    const control = await open(ACTS[0])
    fireEvent.click(control)
    expect(step()).not.toBeNull()
    const before = screen.getByLabelText('Answer')   // the control before the hold
    const pulled = vi.spyOn(control, 'focus')
    act(() => { before.focus() })
    expect(step()).toBeNull()
    expect(document.activeElement).toBe(before)
    await settle()
    expect(document.activeElement).toBe(before)
    expect(pulled).not.toHaveBeenCalled()
    expect(sent(ACTS[0])).toEqual([])
  })

  it('a click elsewhere: that control keeps focus and its own click runs once', async () => {
    posted = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posted.push(String(input))
      return reply(listing)
    })
    const elsewhere = vi.fn()
    render(<><RecordRequests seat={SEAT} /><button type="button" onClick={elsewhere}>Elsewhere</button></>)
    await screen.findByRole('article')
    fireEvent.change(screen.getByLabelText('Answer'), { target: { value: 'not_proved' } })
    vi.useFakeTimers()
    const control = screen.getByRole('button', { name: ACTS[0].hold })
    fireEvent.click(control)
    expect(step()).not.toBeNull()
    const other = screen.getByRole('button', { name: 'Elsewhere' })
    const pulled = vi.spyOn(control, 'focus')
    act(() => { other.focus() })   // a pointer press moves focus, then the click lands
    fireEvent.click(other)
    expect(step()).toBeNull()
    expect(elsewhere).toHaveBeenCalledTimes(1)
    expect(document.activeElement).toBe(other)
    await settle()
    expect(document.activeElement).toBe(other)
    expect(pulled).not.toHaveBeenCalled()
    expect(posted).toEqual([])
  })

  it('Cancel and Escape dismiss the step in place: focus returns to the hold control', async () => {
    const control = await open(ACTS[0])
    fireEvent.click(control)
    fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: 'Cancel' }))
    expect(step()).toBeNull()
    expect(document.activeElement).toBe(control)
    fireEvent.keyDown(control, { key: 'Enter' })
    fireEvent.keyDown(step() as HTMLElement, { key: 'Escape' })
    expect(step()).toBeNull()
    expect(document.activeElement).toBe(control)
    await settle()
    expect(document.activeElement).toBe(control)
    expect(sent(ACTS[0])).toEqual([])
  })

  // ── what the reviewer's round three found the tests would not notice ──
  it('Space then Enter commits nothing: the hold stops when the step takes focus', async () => {
    const a = ACTS[0]
    const control = await open(a)
    act(() => { control.focus() })
    fireEvent.keyDown(control, { key: ' ' })        // a hold begins
    fireEvent.keyDown(control, { key: 'Enter' })    // the step opens and takes focus
    expect(step()).not.toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    expect(sent(a)).toEqual([])
  })

  for (const a of ACTS) {
    it(`${a.name}: a second activation of the hold control while its step is open commits nothing`, async () => {
      const control = await open(a)
      fireEvent.click(control)
      expect(step()).not.toBeNull()
      fireEvent.click(control)                       // a voice or switch "click" again
      fireEvent.keyDown(control, { key: 'Enter' })
      await settle()
      expect(sent(a)).toEqual([])
    })
  }

  it('the answer\'s step shows the class it will record, above Confirm', async () => {
    const control = await open(ACTS[0])
    fireEvent.click(control)
    const group = step() as HTMLElement
    const shown = within(group).getByText('Not proved')
    const confirm = within(group).getByRole('button', { name: /Confirm: / })
    expect(shown.compareDocumentPosition(confirm) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })

  it('one in-flight state disarms both routes: the hold cannot send while Confirm is in flight, and the reverse', async () => {
    const a = ACTS[0]
    const control = await open(a)
    const finish: ((r: Response) => void)[] = []
    vi.mocked(globalThis.fetch).mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posted.push(String(input))
        return new Promise<Response>((r) => { finish.push(r) })
      }
      return reply(listing)
    })
    fireEvent.click(control)
    fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: /Confirm: / }))
    await settle()
    fireEvent.pointerDown(control)                   // the hold, while Confirm is in flight
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    fireEvent.pointerUp(control)
    expect(sent(a)).toEqual([a.url])
    finish.forEach((f) => f(reply({ answer_class: 'not_proved' })))
    await settle()
    // and the reverse: a hold in flight, then the step (the accepted act
    // emptied the chosen class, so it is chosen again)
    fireEvent.change(screen.getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(control)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(control)
    expect(sent(a)).toEqual([a.url, a.url])
    fireEvent.click(control)
    fireEvent.click(control)
    const s = step()
    if (s) fireEvent.click(within(s).getByRole('button', { name: /Confirm: / }))
    await settle()
    expect(sent(a)).toEqual([a.url, a.url])
    finish.forEach((f) => f(reply({ answer_class: 'not_proved' })))
    await settle()
  })

  for (const route of ['the step', 'the hold'] as const) {
    it(`after a success whose control is gone, focus goes to the status line (${route})`, async () => {
      posted = []
      let answered = false
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') {
          posted.push(String(input))
          answered = true
          return reply({ answer_class: 'not_proved' })
        }
        return reply(answered
          ? { ...listing, floods: [], requests: [{ ...request, state: 'answered',
              final_class: 'not_proved', final_by: 'shield-officer' }] }
          : { ...listing, floods: [] })
      })
      render(<RecordRequests seat={SEAT} />)
      await screen.findByRole('article')
      fireEvent.change(screen.getByLabelText('Answer'), { target: { value: 'not_proved' } })
      vi.useFakeTimers()
      const control = screen.getByRole('button', { name: ACTS[0].hold })
      act(() => { control.focus() })
      if (route === 'the step') {
        fireEvent.keyDown(control, { key: 'Enter' })
        fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: /Confirm: / }))
      } else {
        fireEvent.pointerDown(control)
        await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      }
      await settle()
      await settle()
      expect(control.isConnected).toBe(false)
      const status = screen.getByRole('status')
      expect(document.activeElement).toBe(status)
      expect(status.textContent).toContain('Answer recorded for aaaaaaaa')
    })
  }

  it('after a refusal, focus stays on the hold and the status line reads the refusal', async () => {
    posted = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') { posted.push(String(input)); return reply({ detail: 'no' }, 409) }
      return reply(listing)
    })
    render(<RecordRequests seat={SEAT} />)
    await screen.findByRole('article')
    fireEvent.change(screen.getByLabelText('Answer'), { target: { value: 'not_proved' } })
    vi.useFakeTimers()
    const control = screen.getByRole('button', { name: ACTS[0].hold })
    fireEvent.click(control)
    fireEvent.click(within(step() as HTMLElement).getByRole('button', { name: /Confirm: / }))
    await settle()
    expect(document.activeElement).toBe(control)
    expect(screen.getByRole('status').textContent).toContain('Refused')
  })

  it('the bulk act\'s weight note is true: the requests this seat passed on are skipped', async () => {
    const control = await open(ACTS[3])
    const note = document.getElementById((control.getAttribute('aria-describedby') as string).split(' ').pop() as string)
    expect(note?.textContent).toMatch(/except those you passed on/)
  })

  it('Confirm disarms when the reason is cleared while the step is open', async () => {
    const control = await open(ACTS[1])
    fireEvent.click(control)
    const confirm = within(step() as HTMLElement).getByRole('button', { name: /Confirm: / }) as HTMLButtonElement
    expect(confirm.disabled).toBe(false)
    fireEvent.change(screen.getByLabelText('Reason to pass'), { target: { value: '' } })
    expect(confirm.disabled).toBe(true)
  })
})
