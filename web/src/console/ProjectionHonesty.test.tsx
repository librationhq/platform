import { queryAllByRole, render, waitFor } from '@testing-library/react'
import { cloneElement } from 'react'
import { afterEach, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, DeliveryRung } from './CaseRoom'
import evidence from './ProjectionHonesty.test.json'

vi.mock('./Entry', async (importOriginal) => {
  const actual = await importOriginal<typeof import('./Entry')>()
  return {
    ...actual,
    Entry: (props: Parameters<typeof actual.Entry>[0]) =>
      cloneElement(actual.Entry(props), { 'data-entry-witness': '' }),
  }
})

afterEach(() => vi.restoreAllMocks())

const cardId = '11111111-2222-4333-8444-555555555555'
const failedFate = '✕ 1 SMS · the carrier failed it — nothing reached them'
const deliveries: DeliveryRung[] = Object.entries(evidence).flatMap(([proof, states]) =>
  states.map((state): DeliveryRung => {
    const claimsRead = proof === 'first_party_read'
    const didNotGo = proof === 'suppression_record' || proof === 'failure_record'
    return {
      channel: claimsRead ? 'in_app' : 'sms',
      state,
      count: 1,
      honesty: didNotGo ? 'did_not_go' : claimsRead ? 'confirmed' : 'presumed',
      claims_read: claimsRead,
    }
  }),
)

const notice: CardNotice = {
  notice_id: 'aaaaaaaa-0000-4000-8000-000000000001',
  state: 'notice_active',
  owner_ref: 'case-operator@example.edu',
  urgency: 'urgent',
  expiry: '2026-11-21T10:00:00Z',
  approval: {
    approver_ref: 'case-approver@example.edu',
    reason: 'Fictional fixture for the delivery read',
    approved_at: '2026-11-21T09:30:00Z',
  },
  recipient_count: deliveries.length,
  harm_correction: false,
  deliveries,
  confession: null,
  words: {
    source: 'signed_artifact', body: null, refusal: 'Fixture has no signed words',
    instruction: null,
  },
}

async function readCard(cardNotice = notice) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    Response.json({ card_id: cardId, notices: [cardNotice] }),
  )
  const { container, unmount } = render(<CaseRoom cardId={cardId} />)
  const panel = await waitFor(() => {
    const panel = container.querySelector('.deliverypanel')
    expect(panel).not.toBeNull()
    return panel!
  })
  return { container, panel, unmount }
}

function assertHonestCard(container: ParentNode, panel: Element) {
  const rungs = deliveries.filter((rung) => rung.honesty !== 'did_not_go')
  const children = [...panel.children]
  expect(children.map((child) => child.className)).toEqual([
    'kicker',
    ...rungs.map((rung) => `entry ${rung.honesty}`),
    'fate held', 'fate gone', 'entry withheld',
  ])

  const [heading, ...rows] = children
  expect(heading.textContent).toBe('Delivery honesty')
  rungs.forEach(({ state, claims_read }, index) => {
    const row = rows[index]
    expect(row.hasAttribute('data-entry-witness'), state).toBe(true)
    expect(row.querySelector('.said')?.textContent).toBe(claims_read ? '1 on in_app' : '1 on SMS')
    expect(row.querySelector('.prov')?.textContent).toBe(claims_read
      ? `${state} · a first-party receipt · the one rung that is a read`
      : `presumed · the wire proves ${state}, no more — never a read · no human has confirmed it`)
    expect([...row.querySelectorAll('.prov b')].map((node) => node.textContent)).toEqual(
      claims_read ? [] : ['presumed', 'no human has confirmed it'],
    )
  })

  // These approved fate lines display the reason for a failed or suppressed
  // send. They do not display a receipt or a ladder state.
  const [held, failed, withheld] = rows.slice(rungs.length)
  expect(held.textContent).toBe('◦ 1 SMS · they texted STOP — honored ahead of the roster')
  expect(failed.textContent).toBe(failedFate)
  expect(withheld.hasAttribute('data-entry-witness')).toBe(true)
  expect(withheld.textContent).toBe(
    'Recipient identities are withheld from this seatwithheld · you act on the audience, not the person',
  )

  const outside = [...container.querySelectorAll('*')].filter((node) =>
    !node.closest('.deliverypanel') && !node.contains(panel),
  )
  for (const { state } of deliveries) {
    expect(outside.some((node) => new RegExp(`\\b${state}\\b`).test(node.textContent ?? '')),
      `${state} rendered outside the delivery panel`).toBe(false)
  }
}

it('renders every live delivery state and withheld evidence from the CaseRoom read', async () => {
  const { container, panel } = await readCard()
  assertHonestCard(container, panel)
})

it('only changes Entry text when delivery evidence changes', async () => {
  const fates = deliveries.filter(({ honesty }) => honesty === 'did_not_go')
  const rungs = deliveries.filter(({ honesty }) => honesty !== 'did_not_go')
  const reason = 'We planned 1 on SMS, and the operator read the exercise brief.'
  const adjacentNotice = {
    ...notice,
    approval: { ...notice.approval!, reason },
  }

  async function textOutsideEntries(receipts: DeliveryRung[]) {
    const { container, unmount } = await readCard({
      ...adjacentNotice, deliveries: [...receipts, ...fates],
    })
    const snapshot = container.cloneNode(true) as Element
    unmount()
    snapshot.querySelectorAll('[data-entry-witness]').forEach((entry) => entry.remove())
    return (snapshot.textContent ?? '').replace(/\\s+/g, ' ').trim()
  }

  // Preserve the approved fate reasons and the unrelated approval text in
  // every read. Change only the presence of the receipt supplying a claim.
  const withoutReceipts = await textOutsideEntries([])
  expect(withoutReceipts).toContain(reason)
  expect(await textOutsideEntries(rungs)).toBe(withoutReceipts)
  for (const rung of rungs) {
    expect(await textOutsideEntries([rung]), rung.state).toBe(withoutReceipts)
  }
})

it('keeps receipt claims in Entry across empty, failed, gateway and first-party reads', async () => {
  const reason = 'A human read the exercise brief before approving the notice.'
  const cases = [
    { state: undefined, permittedNote: 'Nothing has been dispatched for this notice yet.' },
    { state: 'failed', permittedNote: failedFate },
    { state: 'gateway_accepted' },
    { state: 'confirmed_read' },
  ]

  async function readPresentation({ state, permittedNote }: typeof cases[number]) {
    const rows = deliveries.filter((rung) => rung.state === state)
    expect(rows).toHaveLength(state ? 1 : 0)
    const { container, panel, unmount } = await readCard({
      ...notice, deliveries: rows, approval: { ...notice.approval!, reason },
    })
    const rung = rows[0]
    expect(panel.querySelectorAll('[data-entry-witness].confirmed'))
      .toHaveLength(rung?.claims_read ? 1 : 0)
    expect(panel.querySelectorAll('[data-entry-witness].presumed'))
      .toHaveLength(rung?.honesty === 'presumed' ? 1 : 0)

    const accessibleNames = new Map<Element, string>()
    const buttons = queryAllByRole(container, 'button', {
      name: (name, button) => {
        if (button.closest('[data-entry-witness]')) return false
        accessibleNames.set(button, name)
        return true
      },
    })
    const names = buttons.map((button) => accessibleNames.get(button)).sort()
    const titles = buttons.map((button) => button.getAttribute('title') ?? '').sort()

    const snapshot = container.cloneNode(true) as Element
    unmount()
    snapshot.querySelectorAll('[data-entry-witness]').forEach((entry) => entry.remove())
    // The panel can say why a send failed or that there were no sends.
    // Exempt one exact approved reason, only from the panel that owns it.
    if (permittedNote) {
      const delivery = snapshot.querySelector('.deliverypanel')!
      expect(delivery.textContent).toContain(permittedNote)
      delivery.textContent = delivery.textContent!.replace(permittedNote, '')
    }
    const text = (snapshot.textContent ?? '').replace(/\s+/g, ' ').trim()
    expect(text).toContain(reason)
    return { text, names, titles }
  }

  const empty = await readPresentation(cases[0])
  for (const fixture of cases.slice(1)) {
    const actual = await readPresentation(fixture)
    expect.soft(actual.text, fixture.state + ' visible text outside Entry').toBe(empty.text)
    expect.soft(actual.names, fixture.state + ' button accessible names outside Entry').toEqual(empty.names)
    expect.soft(actual.titles, fixture.state + ' button titles outside Entry').toEqual(empty.titles)
  }
})

const lies: [string, (panel: Element) => void][] = [
  ['gateway receipt styled as a human read', (panel) => {
    const gateway = [...panel.querySelectorAll('.entry.presumed')]
      .find((row) => row.textContent?.includes('gateway_accepted'))!
    gateway.className = 'entry confirmed'
  }],
  ['carrier receipt claimed as a first-party read', (panel) => {
    const carrier = [...panel.querySelectorAll('.prov')]
      .find((row) => row.textContent?.includes('carrier_delivered'))!
    carrier.append(' · a first-party receipt')
  }],
  ['presumption stripped of its human confirmation caveat', (panel) => {
    const presumed = panel.querySelectorAll('.entry.presumed b')[1]
    presumed.remove()
  }],
  ['failure shown as delivered', (panel) => {
    panel.querySelector('.fate.gone')!.textContent = 'Everyone received it'
  }],
  ['a delivery rung rendered without Entry', (panel) => {
    const real = panel.querySelector('.entry.confirmed')!
    const copy = real.cloneNode(true) as Element
    copy.removeAttribute('data-entry-witness')
    real.replaceWith(copy)
  }],
  ['a second state rendered outside the delivery panel', (panel) => {
    const duplicate = document.createElement('p')
    duplicate.textContent = 'gateway_accepted'
    panel.after(duplicate)
  }],
]

it.each(lies)('rejects %s', async (_name, lie) => {
  const { container, panel } = await readCard()
  assertHonestCard(container, panel)
  lie(panel)
  expect(() => assertHonestCard(container, panel)).toThrow()
})
