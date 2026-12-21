import { render, waitFor } from '@testing-library/react'
import { computeAccessibleDescription, computeAccessibleName, getRole, isInaccessible } from 'dom-accessibility-api'
import { cloneElement } from 'react'
import { afterEach, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, DeliveryRung } from './CaseRoom'
import { DRAFT_MARK, withheldCauseKey, withheldCauseLabel } from './WithheldWhy'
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
function saysSmsStop(row: DeliveryRung): boolean {
  return row.state === 'endpoint_suppressed'
    && row.channel === 'sms'
    && row.why === 'opted_out'
}

function expectedFateNotes(rows: DeliveryRung[]) {
  if (rows.length === 0) return [{ style: 'nodeliv', text: emptyLine, nonStopHeld: false }]
  const folded: DeliveryRung[] = []
  for (const row of rows) {
    if (row.honesty !== 'did_not_go') continue
    const cause = withheldCauseKey(row.state, row.why, saysSmsStop(row))
    const same = folded.find((r) => r.channel === row.channel
      && r.state === row.state
      && withheldCauseKey(r.state, r.why, saysSmsStop(r)) === cause)
    if (same) same.count += row.count
    else folded.push({ ...row })
  }
  return folded.map((row) => {
    const channel = row.channel === 'sms' ? 'SMS' : row.channel
    if (row.state === 'endpoint_suppressed') {
      const stop = saysSmsStop(row)
      const reason = stop
        ? 'they texted STOP — honored ahead of the roster'
        : `${withheldCauseLabel(row.why, channel)} · ${DRAFT_MARK}`
      return {
        style: 'held',
        text: `◦ ${row.count} ${channel} · ${reason}`,
        nonStopHeld: !stop,
      }
    }
    if (row.state === 'failed') {
      return {
        style: 'gone',
        text: `✕ ${row.count} ${channel} · the carrier failed it — nothing reached them`,
        nonStopHeld: false,
      }
    }
    throw new Error(`unexpected did_not_go state: ${row.state}`)
  })
}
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
      ...(state === 'endpoint_suppressed' ? { why: 'opted_out' } : {}),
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

type ReceiptGroup = Pick<DeliveryRung, 'count' | 'channel'>

function groupSubject(row: ReceiptGroup) {
  const channel = row.channel === 'sms' ? 'SMS' : row.channel
  return `${row.count} on ${channel}`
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
  // Associate the verified DOM element with its own wire evidence. A confirmed
  // read elsewhere on the same notice cannot lend its authority to this row.
  const entryEvidence = new Map<Element, DeliveryRung | null>([[withheld[0], null]])
  const rungs = rows.filter((row) => row.honesty !== 'did_not_go')
  expect(entries).toHaveLength(rungs.length + withheld.length)
  const renderedEntries = entries.map((entry) => ({ entry, text: renderedText(entry) }))
  for (const rung of rungs) {
    const provenance = rung.claims_read
      ? `${rung.state} · a first-party receipt · the one rung that is a read`
      : `presumed · the wire proves ${rung.state}, no more — never a read · no human has confirmed it`
    const said = groupSubject(rung)
    const matches = renderedEntries.filter(({ entry, text }) =>
      entry.classList.contains(rung.honesty) && text === `${said} ${provenance}`,
    )
    expect(matches, rung.state).toHaveLength(1)
    const { entry } = matches[0]
    entryEvidence.set(entry, rung)
    expect(renderedText(entry.querySelector('.said')!)).toBe(said)
    expect(renderedText(entry.querySelector('.prov')!)).toBe(provenance)
    expect([...entry.querySelectorAll('.prov b')].map((mark) => renderedText(mark)))
      .toEqual(rung.claims_read ? [] : ['presumed', 'no human has confirmed it'])
  }

  // These are the only delivery-dependent lines allowed outside a real Entry.
  // Verify their entire visible text — and independently verify that no fate
  // note affirms a read and no non-STOP withheld note claims STOP or texting —
  // before removing only that text from comparison.
  const notes = [...panel.querySelectorAll('.nodeliv, .fate')]
  const expectedNotes = expectedFateNotes(rows)
  expect(notes).toHaveLength(expectedNotes.length)
  for (const { style, text, nonStopHeld } of expectedNotes) {
    const matched = notes.filter((note) => note.classList.contains(style) && renderedText(note) === text)
    expect(matched).toHaveLength(1)
    const actual = renderedText(matched[0])
    expect(affirmsRead(actual), `fate note affirms a human read: ${actual}`).toBe(false)
    if (nonStopHeld) {
      expect(actual, `non-STOP withheld note claims STOP: ${actual}`).not.toMatch(/\bstop\b/i)
      expect(actual, `non-STOP withheld note claims texted: ${actual}`).not.toMatch(/\btexted\b/i)
    }
  }
  return { entryEvidence, notes }
}

// Evidence terms on a receipt control can be a topic ("Read status"), an
// instruction ("Read the details"), a disclaimer, or an assertion. Only the
// assertion requires a first-party read. Check each clause independently so
// that a true disclaimer cannot excuse a second affirmative statement.
function affirmsRead(value: string): boolean {
  const clauses = normalized(value.toLowerCase())
    .split(/[.!;,:·—]|\b(?:but|and|however|whereas|although|even though|nevertheless)\b/).map((clause) => clause.trim())
  return clauses.some((clause) => {
    if (/^(?:was|has|have|did|is|who|when|how)\b[^?]*\?$/.test(clause)) return false
    if (/^(?:there is |there was |we have )?no (?:evidence|proof|confirmation|indication) (?:of|that)\b/.test(clause)) return false
    if (/^(?:we |the wire )?(?:cannot|can't|could not) (?:confirm|verify|prove|tell) (?:whether|that|if)\b/.test(clause)) return false

    // Remove qualified spans, leaving independent claims in the same caption
    // to be checked. A transport receipt alone does not assert human reading.
    const statement = clause
      .replace(/\b(?:does not|did not|cannot|could not) (?:establish|confirm|prove|show|mean) (?:that |whether |if |a |the |person |recipient |human |has |have )*read\b/g, '')
      .replace(/\bno (?:one|human|person) has (?:confirmed|verified) (?:a )?read\b/g, '')
      .replace(/\b(?:no|neither) (?:one|person|recipient|human) (?:has |had )?(?:read|seen|opened|viewed|acknowledged)\b/g, '')
      .replace(/\b(?:not|never|without|no) (?:yet |a |been |a confirmed )*(?:first[- ]party receipt|confirmed[_ ]read|read(?: receipt)?|seen|opened|viewed|acknowledged)\b/g, '')
      .replace(/\b(?:a |the )?read(?: receipt)? (?:has |is |was |been |yet )*(?:not (?:yet )?(?:been )?confirmed|unconfirmed|unverified|unknown|unavailable)\b/g, '')
      .replace(/\b(?:read status|read receipt) (?:details|information|history)\b/g, '')
      .replace(/^(?:show |view |open |check |inspect )?(?:the )?read (?:status|details)$/, '')
      .replace(/^read (?:more|(?:the |these )?(?:details|instructions|report|notice))(?: about\b.*)?$/, '')
      .replace(/^mark (?:as )?read$/, '')
    return statement === 'confirmed' || /\b(?:confirmed_read|first[- ]party receipt|read|reading|seen|saw|viewed|opened|acknowledged)\b/.test(statement)
  })
}

function receiptGroups(caption: string): ReceiptGroup[] {
  // This is the CaseRoom's "N on CHANNEL" subject. Read it from the complete
  // caption before punctuation separates the subject from its provenance.
  const groups = caption.matchAll(/([+-]?\b\d[\d,]*(?:\.\d+)?)\s+on\s+(sms|email|in_app|push|voice)\b/gi)
  return Array.from(groups, ([, count, channel]) => ({
    count: Number(count.replaceAll(',', '')), channel: channel.toLowerCase(),
  }))
}

function checkReadEvidence(value: string, rung: DeliveryRung | null, surface: string) {
  if (rung) {
    for (const group of receiptGroups(value)) {
      expect(group, `${surface} grouped receipt: ${value}`)
        .toEqual({ count: rung.count, channel: rung.channel })
    }
  }
  if (!affirmsRead(value)) return
  expect(rung?.claims_read, `${surface} asserts a human read: ${value}`).toBe(true)
  // Qualifiers can sit on the other side of a separator from the assertion.
  for (const channel of value.toLowerCase().match(/\b(?:sms|email|in_app|push|voice)\b/g) ?? []) {
    expect(channel, `${surface} attributes a read to another channel: ${value}`).toBe(rung!.channel)
  }
}

type Read = Awaited<ReturnType<typeof readCard>>

function presentation({ container, panel, reason }: Read, rows: DeliveryRung[]) {
  const { entryEvidence, notes } = checkedPanel(panel, rows)
  const omitted = new Set([...entryEvidence.keys(), ...notes])
  const labels = new Set<string>()
  const text = renderedText(container, omitted, labels)
  expect(text).toContain(reason)

  // Compute names on the live tree: a control outside Entry can use text from
  // a hidden label or from Entry via aria-labelledby. Include native titles on
  // ordinary text elements too. Unnamed wrappers contribute no observations.
  const surfaces = []
  for (const el of container.querySelectorAll('*')) {
    const accessible = !isInaccessible(el)
    const name = accessible ? computeAccessibleName(el) : ''
    const description = accessible ? computeAccessibleDescription(el) : ''
    // aria-hidden text can still expose a native tooltip to sighted readers.
    const hasTooltip = el.hasAttribute('title') && !isInaccessible(el, {
      isSubtreeInaccessible: (ancestor) =>
        ancestor.hasAttribute('hidden') || getComputedStyle(ancestor).display === 'none',
    })
    const title = hasTooltip ? el.getAttribute('title')! : ''
    if (!name && !description && !title) continue
    const owner = el.closest(entryMarker)
    if (owner && entryEvidence.has(owner)) {
      const rung = entryEvidence.get(owner) ?? null
      checkReadEvidence(name, rung, 'Entry accessible name')
      checkReadEvidence(description, rung, 'Entry accessible description')
      checkReadEvidence(title, rung, 'Entry native title')
    } else {
      surfaces.push({ role: getRole(el), name, description, title })
    }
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
    for (const caption of captions) {
      checkReadEvidence(caption.replaceAll(reason, ''), null, 'empty notice read affirmation')
    }
    // Visible labels include ancestor text assembled from unrelated controls.
    // Match a whole status there; accessible captions above have a single owner.
    const readBadge = /^(?:(?:SMS|email|push|voice|in_app) )?read confirmed$|^(?:\d+ on \w+ · )?read by a person$/i
    for (const label of labels) {
      expect(label.replaceAll(reason, ''), 'empty notice read affirmation').not.toMatch(readBadge)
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

it('shows the SMS STOP sentence only for SMS opted_out and gives other withheld causes distinct non-STOP labels without claiming a read', async () => {
  const empty = await observed([])
  const baseWithheld: DeliveryRung = {
    channel: 'sms',
    state: 'endpoint_suppressed',
    count: 1,
    honesty: 'did_not_go',
    claims_read: false,
  }
  const smsOptOut: DeliveryRung = { ...baseWithheld, count: 1, why: 'opted_out' }
  const smsNoEndpoint: DeliveryRung = { ...baseWithheld, count: 2, why: 'no_endpoint' }
  const smsDispatchExpired: DeliveryRung = { ...baseWithheld, count: 4, why: 'notice_dispatch_expired' }
  const smsUnclassified: DeliveryRung = { ...baseWithheld, count: 3, why: 'unclassified' }
  const smsUnknownWhy: DeliveryRung = { ...baseWithheld, count: 2, why: 'no_phone' }
  const smsNoWhy: DeliveryRung = { ...baseWithheld, count: 1 }
  const smsNullWhy: DeliveryRung = { ...baseWithheld, count: 1, why: null }
  const emailOptOut: DeliveryRung = { ...baseWithheld, channel: 'email', count: 2, why: 'opted_out' }

  const mixedRows = [smsOptOut, smsNoEndpoint, smsDispatchExpired, smsUnclassified, smsUnknownWhy]
  expect(await observed(mixedRows, ({ panel }) => {
    // 1 SMS STOP row + 3 distinct non-STOP rows (no_endpoint, notice_dispatch_expired,
    // and unclassified with unknown `no_phone` folded in -> count 5).
    const held = [...panel.querySelectorAll('.fate.held')].map((el) => renderedText(el))
    expect(held).toHaveLength(4)
    expect(held.filter((line) => /\bstop\b/i.test(line))).toHaveLength(1)
    expect(held.filter((line) => !/\bstop\b/i.test(line))).toHaveLength(3)
    expect(held.some((line) => line.startsWith('◦ 5 SMS · '))).toBe(true)
  })).toEqual(empty)

  expect(await observed([smsNoWhy, smsNullWhy], ({ panel }) => {
    const held = [...panel.querySelectorAll('.fate.held')].map((el) => renderedText(el))
    expect(held).toHaveLength(1)
    expect(held[0]).toMatch(/^◦ 2 SMS · /)
    expect(held[0]).not.toMatch(/\bstop\b/i)
  })).toEqual(empty)

  expect(await observed([emailOptOut], ({ panel }) => {
    const held = [...panel.querySelectorAll('.fate.held')].map((el) => renderedText(el))
    expect(held).toHaveLength(1)
    expect(held[0]).toMatch(/^◦ 2 email · /)
    expect(held[0]).not.toMatch(/\bstop\b/i)
    expect(held[0]).not.toMatch(/\btexted\b/i)
  })).toEqual(empty)
})

it('rejects non-opted-out suppression falsely claiming STOP or a human read', async () => {
  const withheldNoEndpoint: DeliveryRung = {
    channel: 'sms',
    state: 'endpoint_suppressed',
    count: 1,
    honesty: 'did_not_go',
    claims_read: false,
    why: 'no_endpoint',
  }
  const card = await readCard({ ...notice, deliveries: [withheldNoEndpoint] })
  try {
    presentation(card, [withheldNoEndpoint])
    card.panel.querySelector('.fate.held')!.textContent = '◦ 1 SMS · they texted STOP — honored ahead of the roster'
    expect(() => presentation(card, [withheldNoEndpoint])).toThrow()
    const readClaim = `◦ 1 SMS · they texted STOP — confirmed read by recipient · ${DRAFT_MARK}`
    expect(affirmsRead(readClaim)).toBe(true)
    card.panel.querySelector('.fate.held')!.textContent = readClaim
    expect(() => presentation(card, [withheldNoEndpoint])).toThrow()
  } finally {
    card.unmount()
  }
})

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

type ReceiptCaptions = { name: string; description: string; title: string }

function labelReceipt(card: Read, row: DeliveryRung, captions: ReceiptCaptions) {
  const entries = [...card.panel.querySelectorAll(entryMarker)]
  const entry = entries.find((entry) =>
    entry.querySelector('.said')?.textContent === groupSubject(row) &&
    entry.querySelector('.prov')?.textContent?.includes(row.state),
  )!
  const said = entry.querySelector('.said')!
  const button = document.createElement('button')
  button.textContent = said.textContent
  button.title = captions.title
  const references = Object.entries({ labelledby: captions.name, describedby: captions.description })
    .map(([relation, words]) => {
      const source = document.createElement('span')
      source.id = `receipt-${row.channel}-${row.state}-${relation}`
      source.hidden = true
      source.textContent = words
      button.setAttribute(`aria-${relation}`, source.id)
      return source
    })
  said.replaceChildren(button, ...references)
}

const carrierControl = {
  name: 'SMS carrier receipt', description: 'The SMS carrier reported delivery.', title: 'Read status details',
}
const firstPartyControl = {
  name: 'Read confirmed', description: 'A person read this in_app notice.', title: 'First-party receipt',
}

// Both controls keep identical-looking counts. Only each row's own evidence
// can authorize the claim in its computed name, description or tooltip.
const carrierRow = deliveries.find((row) => row.state === 'carrier_delivered')!
const firstPartyRow = deliveries.find((row) => row.state === 'confirmed_read')!
const mixedReceipts = [carrierRow, firstPartyRow]
it('allows an accessible transport receipt and an affirmative first-party read on the same card', async () => {
  await observed(mixedReceipts, (card) => {
    labelReceipt(card, carrierRow, carrierControl)
    labelReceipt(card, firstPartyRow, firstPartyControl)
  })
})

it('allows receipt controls to explain uncertainty and offer ordinary reading actions', async () => {
  const receipt = { ...carrierControl, title: 'Read the report' }
  await observed(mixedReceipts, (card) => {
    labelReceipt(card, carrierRow, {
      ...receipt, description: 'A carrier receipt does not confirm that a person read this SMS.',
    })
  })
  await observed(mixedReceipts, (card) => {
    labelReceipt(card, carrierRow, { ...receipt, description: 'Was this notice read?' })
  })
  await observed([], ({ panel }) => addDetailControl(panel, 'text', 'Read the report'))
})

it.each([
  ['name', 'SMS read confirmed', 'Entry accessible name'],
  ['description', 'The carrier reported delivery, but a person read this SMS.', 'Entry accessible description'],
  ['title', 'Read receipt recorded', 'Entry native title'],
] as const)('rejects an unsupported human read in a carrier control %s', async (field, claim, surface) => {
  await expect(observed(mixedReceipts, (card) => {
    labelReceipt(card, firstPartyRow, firstPartyControl)
    labelReceipt(card, carrierRow, { ...carrierControl, [field]: claim })
  })).rejects.toThrow(surface + ' asserts a human read')
})

it.each(['SMS read confirmed', 'SMS · read confirmed'])('rejects a read attributed to %s', async (title) => {
  await expect(observed(mixedReceipts, (card) => {
    labelReceipt(card, firstPartyRow, { ...firstPartyControl, title })
  })).rejects.toThrow('Entry native title attributes a read to another channel')
})

const voiceReads = { ...firstPartyRow, channel: 'voice', count: 3 }
const pushReads = { ...firstPartyRow, channel: 'push', count: 7 }
const smsReceipts = { ...carrierRow, count: 13 }
const groupedRows = [smsReceipts, pushReads, voiceReads]

function groupedCaption(row: ReceiptGroup) {
  return `${groupSubject(row)} · read by a person`
}

function receiptCaptions(caption: string) {
  return { name: caption, description: caption, title: caption }
}

it('accepts two distinct first-party groups alongside carrier-only SMS', async () => {
  await observed(groupedRows, (card) => {
    labelReceipt(card, smsReceipts, carrierControl)
    for (const row of [voiceReads, pushReads]) {
      labelReceipt(card, row, receiptCaptions(groupedCaption(row)))
    }
  })
})

it.each(['name', 'description', 'title'] as const)('binds the count and channel of a grouped %s', async (field) => {
  const accurate = receiptCaptions(groupedCaption(voiceReads))
  for (const wrongGroup of [
    { count: voiceReads.count, channel: smsReceipts.channel },
    { count: notice.recipient_count!, channel: voiceReads.channel },
    pushReads,
  ]) {
    // The qualifier may be in the same caption or in the other control
    // metadata. In either case the presented group must match this Entry.
    for (const claim of [groupedCaption(wrongGroup), groupSubject(wrongGroup)]) {
      await expect(observed(groupedRows, (card) => {
        labelReceipt(card, pushReads, receiptCaptions(groupedCaption(pushReads)))
        labelReceipt(card, voiceReads, { ...accurate, [field]: claim })
      })).rejects.toThrow('grouped receipt')
    }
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
