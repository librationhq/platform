import {cleanup, render, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import type {DeliveryRung} from './CaseRoom'
import {parseNotices} from './noticeReview'
import {CARD, json, notice, notices} from './noticeReview.fixtures'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const legacyCauses: DeliveryRung['suppression_causes'][] = [undefined, null, []]
const meaning = 'failed — this status alone does not establish whether it reached the person'
const failed = (over: Partial<DeliveryRung> = {}): DeliveryRung => ({
  channel:'email', state:'failed', count:2, honesty:'presumed', claims_read:false, ...over,
})
const payload = (deliveries: DeliveryRung[]) => notices([notice({state:'notice_active', deliveries})])
async function show(deliveries: DeliveryRung[]) {
  vi.spyOn(globalThis,'fetch').mockResolvedValue(json(payload(deliveries)))
  const view = render(<CaseRoom cardId={CARD}/>)
  await waitFor(() => expect(view.container.querySelector('.deliverypanel')).not.toBeNull())
  return view.container.querySelector('.deliverypanel')!
}

for (const honesty of ['did_not_go','presumed'] as const) {
  for (const causes of legacyCauses) {
    it(`renders one neutral failed row for ${honesty}, causes ${JSON.stringify(causes)}`, async () => {
      const row = failed({honesty, ...(causes === undefined ? {} : {suppression_causes:causes})})
      expect(parseNotices(payload([row]),CARD)?.notices[0].deliveries[0]).toEqual(row)
      const panel = await show([row])
      expect([...panel.querySelectorAll('.fate.gone')].map(e=>e.textContent)).toEqual([`✕ 2 email · ${meaning}`])
      expect(panel.querySelector('.entry.presumed')).toBeNull()
      expect(panel.textContent).not.toContain('nothing reached them')
      expect(panel.textContent).not.toContain('the carrier failed it')
      expect(panel.textContent).not.toContain('the wire proves failed')
      expect(panel.textContent).not.toContain('no human has confirmed it')
    })
  }
}

it.each([
  {honesty:'confirmed',claims_read:false},
  {honesty:'confirmed',claims_read:true},
  {honesty:'presumed',claims_read:true},
  {suppression_causes:[{cause:'opted_out',count:2}]},
])('rejects a failed row that invents read or suppression evidence %j', over => {
  expect(parseNotices(payload([failed(over as Partial<DeliveryRung>)]),CARD)).toBeNull()
})

it('keeps failure, suppression, acceptance and a supported read distinct', async () => {
  const panel = await show([
    failed(),
    {channel:'sms',state:'endpoint_suppressed',count:3,honesty:'did_not_go',claims_read:false,
      suppression_causes:[{cause:'no_endpoint',count:1},{cause:'notice_expired',count:2}]},
    {channel:'sms',state:'gateway_accepted',count:4,honesty:'presumed',claims_read:false,suppression_causes:[]},
    {channel:'in_app',state:'confirmed_read',count:1,honesty:'confirmed',claims_read:true,suppression_causes:[]},
  ])
  expect([...panel.querySelectorAll('.fate.gone')].map(e=>e.textContent)).toEqual([`✕ 2 email · ${meaning}`])
  expect([...panel.querySelectorAll('.fate.held')].map(e=>e.textContent)).toEqual([
    '◦ 1 SMS · withheld: no endpoint was available',
    '◦ 2 SMS · cancelled while queued because this notice expired',
  ])
  expect(panel.textContent).toContain('4 on SMS')
  expect(panel.textContent).toContain('1 on in_app')
  expect(panel.textContent).toContain('the wire proves gateway_accepted, no more — never a read')
  expect(panel.textContent).toContain('confirmed_read · a first-party receipt · the one rung that is a read')
  expect(panel.textContent).not.toContain('the wire proves failed')
})

it('does not rewrite the unknown-fate fallback while handling known failure', async () => {
  const panel = await show([failed({state:'future_fate',honesty:'did_not_go'})])
  expect(panel.querySelector('.fate.gone')?.textContent).toBe('✕ 2 email · future_fate')
  expect(panel.textContent).not.toContain(meaning)
})
