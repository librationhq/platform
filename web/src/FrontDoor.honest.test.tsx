/// <reference types="vite/client" />
// FD-1 cure witnesses, each written before its code and seen red first.
//
// W-SH, the failure it names: the browser run of 2026-10-04 (FD1's run-r3,
// result `observed-help-gap`) found that with the app unavailable the help
// destination answered 200 with only the standing header: no main, no
// guidance. The server returns web/index.html for `/` and `/emergency-help`
// alike, so the served file itself must carry the help.
//
// W-RW, the failure it names: the receipt told a person what is not true on
// main. On a failed send it said "Not received" when the server may have
// committed the report; on success it promised "A named person owns what
// happens next", which nothing yet does (the settlement names both false).
import { waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import html from '../index.html?raw'
import { admitted, at, CARD, closedFetch, dispose, norm, submit, WORDS } from './FrontDoor.fixture'

it('W-SH: index.html, parsed with scripting disabled, serves a main landmark with both numbers and guidance', () => {
  // A DOMParser document is jsdom's scripting-disabled parse: no script runs.
  const served = new DOMParser().parseFromString(html, 'text/html')
  const main = served.querySelector('main')
  expect(main, 'a main landmark before any script').not.toBeNull()
  // <noscript> shows only when scripting is OFF, never when the bundle fails
  // to load with scripting on, which is the case the browser run observed.
  expect(main?.closest('noscript')).toBeNull()
  expect(main?.closest('[hidden],[aria-hidden="true"]')).toBeNull()
  const links = [...(main?.querySelectorAll<HTMLAnchorElement>('a[href^="tel:"]') ?? [])]
  expect(links.map((a) => a.getAttribute('href'))).toEqual(expect.arrayContaining(['tel:911', 'tel:555-0199']))
  // Keyboard: real anchors with an href are in the tab order unless removed.
  for (const a of links) expect(a.getAttribute('tabindex')).toBeNull()
  const said = norm(main?.textContent)
  expect(said).toContain('Call 911 now.')
  expect(said).toContain('555-0199 (demo)')
  expect(said).toContain('This page works without scripts.')
  expect(said).toContain('Tap a number to call.')
  expect(said).toContain('DRAFT — not seated')
})

// Re-cut on the web cure: the doored receipt wording is left out (it is
// FD-3's, and MB-1's receipt link already answers success), so this asserts
// the admitted banner the base renders, and that it still promises nothing.
it('W-RW done: the receipt says only that the report is on the record, and shows no reference', async () => {
  const f = closedFetch({ posts: [admitted()] })
  try {
    const view = await at('/')
    await submit(view.container)
    const status = view.container.querySelector('#report-status')!
    await waitFor(() => expect(status.textContent).toContain('Received.'), { timeout: 2000 })
    const said = norm(status.textContent)
    expect.soft(said).toContain('Received. Your report is on the record.')
    expect.soft(said).not.toContain(CARD.slice(0, 8))
    // W-18: no route or channel accepts the 8-character reference, so the
    // receipt may not promise a use for it.
    expect.soft(said).not.toMatch(/use it if you ask|ask about this report/i)
    expect.soft(said).not.toMatch(/named person|owns what happens next/i)
  } finally { await dispose(f) }
})

it('W-RW failed: the page cannot confirm receipt, keeps the words, and gives the phone', async () => {
  // A 503 after the request left: the server may or may not have committed.
  const f = closedFetch({ posts: [new Response(null, { status: 503 })] })
  try {
    const view = await at('/')
    await submit(view.container)
    const status = view.container.querySelector('#report-status')!
    await waitFor(() => expect(status.querySelector('.banner')).not.toBeNull(), { timeout: 2000 })
    await waitFor(() => expect(view.container.querySelector('textarea')?.disabled).toBe(false), { timeout: 2000 })
    const said = norm(status.textContent)
    expect.soft(said).not.toMatch(/not received/i)
    expect.soft(said).toContain('We could not confirm that your report was received.')
    expect.soft(said).toContain('Your words are still in the form. You can send them again.')
    expect.soft(view.container.querySelector('textarea')?.value).toBe(WORDS)
    expect.soft([...status.querySelectorAll('a[href^="tel:"]')].map((a) => a.getAttribute('href'))).toEqual(['tel:555-0100', 'tel:911'])
    expect.soft(said).toContain('DRAFT — not seated')
  } finally { await dispose(f) }
})
