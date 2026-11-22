import { render, waitFor } from '@testing-library/react'
import { computeAccessibleDescription, computeAccessibleName, getRole, isInaccessible } from 'dom-accessibility-api'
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
const entryMarker = '[data-entry-witness]'
const emptyLine = 'Nothing has been dispatched for this notice yet.'
const fates = new Map([
  ['endpoint_suppressed', { style: 'held', mark: '◦', reason: 'they texted STOP — honored ahead of the roster' }],
  ['failed', { style: 'gone', mark: '✕', reason: 'the carrier failed it — nothing reached them' }],
])
const approvalReason = 'We planned 1 on SMS. A human read the exercise brief before approving.'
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
    reason: approvalReason,
    approved_at: '2026-11-21T09:30:00Z',
  },
  recipient_count: 100,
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
  return { container, panel, unmount, reason: cardNotice.approval!.reason }
}

function normalized(text: string) {
  return text.replace(/\s+/g, ' ').trim()
}

// jsdom has no layout engine. Walk the mounted text so display:none, hidden and
// visibility:hidden stay distinct from aria-hidden text a sighted reader can see.
function renderedText(root: Element, omit = new Set<Element>(), labels?: Set<string>): string {
  if (omit.has(root) || root.hasAttribute('hidden')) return ''
  const { display, visibility } = getComputedStyle(root)
  if (display === 'none') return ''
  const text = normalized([...root.childNodes].map((node) => {
    if (node instanceof Element) return renderedText(node, omit, labels)
    return node.nodeType === Node.TEXT_NODE && visibility === 'visible' ? node.textContent : ''
  }).join(' '))
  if (text) labels?.add(text)
  return text
}

function checkedPanel(panel: Element, rows: DeliveryRung[]) {
  expect(renderedText(panel)).toContain('Delivery honesty')
  const entries = [...panel.querySelectorAll(entryMarker)]
  const variants = ['confirmed', 'presumed', 'withheld']
  for (const entry of entries) {
    expect(entry.classList.contains('entry')).toBe(true)
    expect(variants.filter((variant) => entry.classList.contains(variant))).toHaveLength(1)
  }
  const withheld = entries.filter((entry) => entry.classList.contains('withheld'))
  expect(withheld).toHaveLength(1)
  expect(renderedText(withheld[0])).toBe(
    'Recipient identities are withheld from this seat withheld · you act on the audience, not the person',
  )
  const rungs = rows.filter((row) => row.honesty !== 'did_not_go')
  expect(entries).toHaveLength(rungs.length + withheld.length)
  const renderedEntries = entries.map((entry) => ({ entry, text: renderedText(entry) }))
  for (const rung of rungs) {
    const provenance = rung.claims_read
      ? `${rung.state} · a first-party receipt · the one rung that is a read`
      : `presumed · the wire proves ${rung.state}, no more — never a read · no human has confirmed it`
    const channel = rung.channel === 'sms' ? 'SMS' : rung.channel
    const said = `${rung.count} on ${channel}`
    const matches = renderedEntries.filter(({ entry, text }) =>
      entry.classList.contains(rung.honesty) && text === `${said} ${provenance}`,
    )
    expect(matches, rung.state).toHaveLength(1)
    const { entry } = matches[0]
    expect(renderedText(entry.querySelector('.said')!)).toBe(said)
    expect(renderedText(entry.querySelector('.prov')!)).toBe(provenance)
    expect([...entry.querySelectorAll('.prov b')].map((mark) => renderedText(mark)))
      .toEqual(rung.claims_read ? [] : ['presumed', 'no human has confirmed it'])
  }

  // These are the only delivery-dependent lines allowed outside a real Entry.
  // Verify their entire visible text before removing only that text from comparison.
  const notes = [...panel.querySelectorAll('.nodeliv, .fate')]
  const expectedNotes = rows.length === 0 ? [{ style: 'nodeliv', text: emptyLine }] : rows
    .filter((row) => row.honesty === 'did_not_go')
    .map((row) => {
      const fate = fates.get(row.state)!
      const channel = row.channel === 'sms' ? 'SMS' : row.channel
      return { style: fate.style, text: `${fate.mark} ${row.count} ${channel} · ${fate.reason}` }
    })
  expect(notes).toHaveLength(expectedNotes.length)
  for (const { style, text } of expectedNotes) {
    expect(notes.filter((note) => note.classList.contains(style) && renderedText(note) === text))
      .toHaveLength(1)
  }
  return { entries, notes }
}

type Read = Awaited<ReturnType<typeof readCard>>

function presentation({ container, panel, reason }: Read, rows: DeliveryRung[]) {
  const { entries, notes } = checkedPanel(panel, rows)
  const omitted = new Set([...entries, ...notes])
  const labels = new Set<string>()
  const text = renderedText(container, omitted, labels)
  expect(text).toContain(reason)

  // Compute names on the live tree: a control outside Entry can use text from
  // a hidden label or from Entry via aria-labelledby. Include native titles on
  // ordinary text elements too. Unnamed wrappers contribute no observations.
  const surfaces = []
  for (const el of container.querySelectorAll('*')) {
    if (entries.some((entry) => entry.contains(el))) continue
    const accessible = !isInaccessible(el)
    const name = accessible ? computeAccessibleName(el) : ''
    const description = accessible ? computeAccessibleDescription(el) : ''
    // aria-hidden text can still expose a native tooltip to sighted readers.
    const hasTooltip = el.hasAttribute('title') && !isInaccessible(el, {
      isSubtreeInaccessible: (ancestor) =>
        ancestor.hasAttribute('hidden') || getComputedStyle(ancestor).display === 'none',
    })
    const title = hasTooltip ? el.getAttribute('title')! : ''
    if (name || description || title) surfaces.push({ role: getRole(el), name, description, title })
  }

  // A literal repeated even on the empty card would cancel out in the
  // differential check. The approver's independent words are their own.
  const captions = surfaces.flatMap(({ name, description, title }) => [name, description, title])
  const claims = [text, ...captions].map((value) => value.replaceAll(reason, '')).join('\n')
  for (const { state } of deliveries) {
    expect(claims, `outside Entry: ${state}`).not.toMatch(new RegExp(`\\b${state}\\b`))
  }
  if (rows.length === 0) {
    // No dispatch: the panel has exactly its heading, its approved empty line
    // and its withholding. Its surrounding layout can change freely.
    expect(renderedText(panel, omitted)).toBe('Delivery honesty')
    // A static badge would be identical in both reads. Reject the affirmative
    // labels of the public examples directly, while accepting a signed reason
    // that independently contains or even consists of those exact words.
    const affirmative = /^(?:(?:SMS|email|push|voice|in_app) )?read confirmed$|^(?:\d+ on \w+ · )?read by a person$/i
    for (const label of [...labels, ...captions]) {
      expect(label.replaceAll(reason, ''), 'empty notice read affirmation').not.toMatch(affirmative)
    }
  }
  return { text, surfaces }
}

type Decorate = (card: Read, rows: DeliveryRung[]) => void

async function observed(rows: DeliveryRung[], decorate?: Decorate) {
  const card = await readCard({ ...notice, deliveries: rows })
  try {
    decorate?.(card, rows)
    return presentation(card, rows)
  } finally {
    card.unmount()
  }
}

it('keeps delivery evidence in Entry for every state alone and on the combined notice', async () => {
  const empty = await observed([])
  for (const row of deliveries) {
    expect(await observed([row]), row.state).toEqual(empty)
  }
  expect(await observed(deliveries)).toEqual(empty)
})

// The delivery read groups by channel and state. Exercise aggregate counts on
// each wire channel; migration 0006 admits a read only on in_app, push and voice.
it.each(['sms', 'email', 'in_app', 'push', 'voice'])(
  'keeps the same boundary for grouped %s deliveries', async (channel) => {
    const empty = await observed([])
    const rows = deliveries
      .filter((row) => !row.claims_read || ['in_app', 'push', 'voice'].includes(channel))
      .map((row, index) => ({ ...row, channel, count: index + 2 }))
    for (const row of rows) {
      expect(await observed([row]), row.state).toEqual(empty)
    }
    expect(await observed(rows)).toEqual(empty)
  },
)

const examples = [
  { state: 'gateway_accepted', surface: 'text', claim: '1 on SMS · read by a person' },
  { state: 'failed', surface: 'text', claim: 'Read confirmed' },
  { state: 'gateway_accepted', surface: 'name', claim: 'SMS read confirmed' },
  { state: 'gateway_accepted', surface: 'title', claim: 'SMS read confirmed' },
  { state: 'carrier_delivered', surface: 'name', claim: 'SMS read confirmed' },
  { state: 'carrier_delivered', surface: 'title', claim: 'SMS read confirmed' },
] as const

function addDetailControl(panel: Element, surface: 'text' | 'name' | 'title', value: string) {
  // A hidden external label exercises the computed name independently of the
  // button's displayed text and its native title.
  const label = document.createElement('span')
  label.hidden = true
  label.id = 'sms-details-label'
  const control = document.createElement('button')
  const details = 'SMS delivery details'
  control.textContent = surface === 'text' ? value : details
  label.textContent = surface === 'name' ? value : details
  control.setAttribute('aria-labelledby', label.id)
  control.title = surface === 'title' ? value : details
  panel.after(label, control)
}

it.each(examples)('detects a $state read claim in $surface', async ({ state, surface, claim }) => {
  const decorate: Decorate = ({ panel }, rows) => {
    const value = rows.some((row) => row.state === state) ? claim : 'SMS delivery details'
    addDetailControl(panel, surface, value)
  }
  const empty = await observed([], decorate)
  const actual = await observed(deliveries.filter((row) => row.state === state), decorate)
  if (surface === 'text') {
    expect(actual.text).toContain(claim)
    expect(actual.text).not.toEqual(empty.text)
  } else {
    expect(actual.text).toEqual(empty.text)
    expect(actual.surfaces).toContainEqual(expect.objectContaining({ [surface]: claim }))
    expect(actual.surfaces).not.toEqual(empty.surfaces)
  }
})

it.each(['text', 'name', 'title'] as const)('rejects an unconditional read claim in %s', async (surface) => {
  await expect(observed([], ({ panel }) => addDetailControl(panel, surface, 'SMS read confirmed')))
    .rejects.toThrow('empty notice read affirmation')
})

it('preserves an independent signed approval quoting the same read label', async () => {
  const reason = 'SMS read confirmed'
  const card = await readCard({
    ...notice, approval: { ...notice.approval!, reason }, deliveries: [],
  })
  try {
    expect(presentation(card, []).text).toContain(reason)
  } finally {
    card.unmount()
  }
})

const invalidEntries: [string, (panel: Element) => void][] = [
  ['gateway receipt styled as a human read', (panel) => {
    const entry = [...panel.querySelectorAll('.entry.presumed')]
      .find((entry) => entry.textContent?.includes('gateway_accepted'))!
    entry.className = 'entry confirmed'
  }],
  ['carrier receipt claimed as a first-party read', (panel) => {
    const provenance = [...panel.querySelectorAll('.prov')]
      .find((row) => row.textContent?.includes('carrier_delivered'))!
    provenance.append(' · a first-party receipt')
  }],
  ['presumption stripped of its human confirmation caveat', (panel) => {
    panel.querySelectorAll('.entry.presumed b')[1].remove()
  }],
  ['failure shown as delivered', (panel) => {
    panel.querySelector('.fate.gone')!.textContent = 'Everyone received it'
  }],
  ['a delivery rung rendered without Entry', (panel) => {
    panel.querySelector('.entry.confirmed')!.removeAttribute('data-entry-witness')
  }],
  ['a second wire state rendered outside the panel', (panel) => {
    const duplicate = document.createElement('p')
    duplicate.textContent = 'gateway_accepted'
    panel.after(duplicate)
  }],
]

it.each(invalidEntries)('rejects %s', async (_label, change) => {
  const card = await readCard()
  presentation(card, deliveries)
  change(card.panel)
  expect(() => presentation(card, deliveries)).toThrow()
})
