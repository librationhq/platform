import {cleanup, fireEvent, render, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import type {DeliveryRung} from './CaseRoom'
import {parseNotices} from './noticeReview'
import {CARD, N2, json, notice, notices, wire} from './noticeReview.fixtures'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const meaning = 'failed — this status alone does not establish whether it reached the person'
const failed = (over: Partial<DeliveryRung> = {}): DeliveryRung => ({channel:'email', state:'failed', count:1, honesty:'presumed', claims_read:false, ...over})

it('attributes mixed old/new failed counts to each channel and each notice without merging people', async () => {
  wire(notices([
    notice({state:'notice_active', deliveries:[failed({count:3,honesty:'did_not_go'}), failed({channel:'sms',count:1})]}),
    notice({notice_id:N2,state:'notice_active',deliveries:[failed({count:2})]}),
  ]))
  const view = render(<CaseRoom cardId={CARD}/>)
  await waitFor(() => expect(view.container.querySelectorAll('.deliverypanel')).toHaveLength(2))
  const rows = [...view.container.querySelectorAll('.deliverypanel')].map(panel => [...panel.querySelectorAll('.fate.gone')].map(row=>row.textContent))
  expect(rows).toEqual([[`✕ 3 email · ${meaning}`,`✕ 1 SMS · ${meaning}`],[`✕ 2 email · ${meaning}`]])
  expect(view.container.querySelector('.entry.presumed')).toBeNull()
  expect(view.container.textContent).not.toMatch(/nothing reached them|the carrier failed it|the wire proves failed/)
})

it('public rereads migrate old to corrected categories and then remove obsolete failed rows', async () => {
  const transport = wire(notices([notice({state:'notice_active',deliveries:[failed({count:2,honesty:'did_not_go'})]})]))
  const view = render(<CaseRoom cardId={CARD}/>)
  await waitFor(() => expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 2 email · ${meaning}`))
  transport.state.read = notices([notice({state:'notice_active',deliveries:[failed({count:3})]})])
  fireEvent.click(view.getByRole('button',{name:'Reload case'}))
  await waitFor(() => expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 3 email · ${meaning}`))
  transport.state.read = notices([notice({state:'notice_active',deliveries:[]})])
  fireEvent.click(view.getByRole('button',{name:'Reload case'}))
  await waitFor(() => expect(transport.calls).toHaveLength(3))
  await waitFor(() => expect(view.container.querySelector('.casenote')).not.toBeNull())
  expect(view.container.querySelector('.fate.gone')).toBeNull()
  expect(view.container.textContent).not.toContain(meaning)
  expect(transport.calls.every(call=>!call.init?.method)).toBe(true)
})

it.each([
  {honesty:['presumed']},
  {claims_read:'false'},
  {state:['failed']},
  {suppression_causes:{cause:'opted_out',count:1}},
  {suppression_causes:[{cause:'unavailable',count:1}]},
  {detail:'PRIVATE-FICTIONAL-DETAIL'},
])('refuses malformed failure fields without copying private/cause evidence %j', over => {
  const payload = notices([notice({state:'notice_active', deliveries:[{...failed(),...over} as unknown as DeliveryRung]})])
  expect(parseNotices(payload,CARD)).toBeNull()
})

it('newly rejected false-confirmed classification must not deny the existing case or record', async () => {
  const payload = notices([notice({state:'notice_active', words:{source:'notice_columns',body:'A populated fictional notice exists.',refusal:null,instruction:null},
    deliveries:[failed({honesty:'confirmed',claims_read:false})]})])
  expect(payload.notices).toHaveLength(1)
  const transport = vi.spyOn(globalThis,'fetch').mockResolvedValue(json(payload,200))
  const view = render(<CaseRoom cardId={CARD}/>)
  await waitFor(() => expect(view.getByRole('status')).toBeTruthy())
  expect(transport).toHaveBeenCalledTimes(1)
  expect(view.container.querySelector('.casenote')).toBeNull()
  expect(view.container.querySelector('.entry.confirmed')).toBeNull()
  // A body failed verification; no lookup established that the card/record is absent.
  expect(view.getByRole('status').textContent).not.toMatch(/no case|no record/i)
})
