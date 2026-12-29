/// <reference types="vite/client" />
// FD1 independent witness support. No product implementation or main import.
import { StrictMode } from 'react'
import ReactDOM, { type Root } from 'react-dom/client'
import { act, fireEvent, render, waitFor, cleanup } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { expect, vi } from 'vitest'
import html from '../index.html?raw'
import { router } from './router'

export const WORDS = 'The fictional north ramp is blocked.'
export const REPORT = '10000000-0000-4000-8000-000000000031'
export const CARD = '10000000-0000-4000-8000-000000000032'
export const PENDING = 'Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.'
export const UNCONFIRMED = 'Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.'
export const SAFETY = 'Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency. Is this an emergency?'
export const calm = {
  '/api/console/session/whoami': { operator_id: 'fictional-op', handle: 'fictional-seat', display_name: 'Fictional Operator', tenant_id: 'fictional-campus', seat: 'dean' },
  '/api/console/send-posture': { sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null, last_beat_at: null },
  '/api/console/send-posture/serious-event': {
    active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
    this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
  },
  '/api/console/queue': { rows: [], total: 0, assist_banner: null, backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } },
  '/api/console/escalations': { escalations: [] },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': { pages: [], assignments: [], follow_ups: [] },
  // issue 528: the shield seats' record requests, none waiting
  '/api/console/record-requests': { requests: [], floods: [], reference_is: 'a reference for finding the request, never proof of identity' },
  // issue 652: open appeals on this campus, none waiting
  '/api/console/appeals': { appeals: [] },
  // Wave N (#3748 Group 2): PG-1 on-call roster & live manual-required pages
  '/api/console/oncall/roster': { revision: null, primary: null, backup: null },
  '/api/console/pages/manual-required': { pages: [], prompt: 'No manual path needed.' },
  // issue 3743: institutional retention schedules, holds, and clocks (empty)
  '/api/console/retention?clocks_after=': {
    active_policy: null, policy_history: [], pending_proposals: [],
    legal_holds: [], clocks: [], can_manage_policy: true, can_manage_holds: true,
    can_manage_person_holds: true,
  },
  '/api/console/beat-alarm': { page_id: null, raised_at: null, delivery: null, seat_ref: null, hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null },
}
export const admitted = (extra: Record<string, unknown> = {}) => ({ disposition: 'admitted', card_id: CARD, report_id: REPORT, emergency_redirect: false, ...extra })
export const response = (body: unknown) => new Response(JSON.stringify(body), { status: 200, headers: { 'Content-Type': 'application/json' } })
export function deferred() {
  let resolve!: (value: Response) => void
  let reject!: (reason: Error) => void
  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}
type Reply = unknown | ReturnType<typeof deferred>
export type Entry = { sequence: number; method: string; path: string; body: string | null; signal: AbortSignal | null; state: 'pending' | 'resolved' | 'rejected'; events: string[] }
export function closedFetch(options: { posture?: Reply; posts?: Reply[]; console?: boolean; ignoreAbort?: boolean } = {}) {
  const entries: Entry[] = [], unexpected: string[] = []
  const posts = [...(options.posts ?? [])]
  const settle: (() => void)[] = []
  const abortRemovers: (() => void)[] = []
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const request = input instanceof Request ? input : null
    const raw = request?.url ?? String(input)
    const url = new URL(raw, window.location.href)
    const entry: Entry = { sequence: entries.length + 1, method: (init?.method ?? request?.method ?? 'GET').toUpperCase(), path: url.pathname + url.search, body: typeof init?.body === 'string' ? init.body : null, signal: init?.signal ?? request?.signal ?? null, state: 'pending', events: ['initiated'] }
    entries.push(entry)
    let reply: Reply
    if (url.origin !== window.location.origin) {
      unexpected.push(`${entry.sequence}: foreign origin ${url.origin}`)
      const rejected = deferred(); rejected.reject(new Error('FD1 unexpected origin')); reply = rejected
    } else if (entry.method === 'GET' && entry.path === '/api/intake/safety-posture') {
      reply = Object.hasOwn(options, 'posture') ? options.posture : { elevate_safety_line: false }
      // Each StrictMode initiation can own a distinct controlled response slot.
      if (typeof reply === 'function') reply = reply(entry)
    } else if (options.console && entry.method === 'GET' && Object.hasOwn(calm, entry.path)) {
      reply = calm[entry.path as keyof typeof calm]
    } else if (entry.method === 'POST' && entry.path === '/api/reports' && posts.length) {
      try { expect(JSON.parse(entry.body ?? '')).toEqual({ content_text: WORDS }) }
      catch { unexpected.push(`${entry.sequence}: report body mismatch`) }
      reply = posts.shift()
    } else if (entry.method === 'POST' && entry.path === `/api/reports/${REPORT}/deflection-rendered` && (options.posts?.some((p) => typeof p === 'object' && p !== null && 'emergency_redirect' in p && p.emergency_redirect === true && 'report_id' in p && p.report_id === REPORT))) {
      // DeflectionSealOut's shape (packages/spine/api/app.py near :563)
      reply = { sealed: true, already_sealed: false }
    } else {
      unexpected.push(`${entry.sequence}: ${entry.method} ${entry.path}`)
      const rejected = deferred(); rejected.reject(new Error('FD1 unexpected request')); reply = rejected
    }
    const held = typeof reply === 'object' && reply !== null && 'promise' in reply
    const pending = held ? reply as ReturnType<typeof deferred> : null
    if (pending) settle.push(() => pending.resolve(response({ elevate_safety_line: false })))
    return new Promise<Response>((resolve, reject) => {
      let finished = false
      const done = (value: Response) => { if (!finished) { finished = true; entry.state = 'resolved'; entry.events.push('resolved'); resolve(value) } }
      const fail = (error: unknown) => { if (!finished) { finished = true; entry.state = 'rejected'; entry.events.push('rejected'); reject(error) } }
      const onAbort = () => { entry.events.push('abort'); if (!options.ignoreAbort) fail(new DOMException('Fictional client abort', 'AbortError')) }
      entry.signal?.addEventListener('abort', onAbort)
      abortRemovers.push(() => entry.signal?.removeEventListener('abort', onAbort))
      if (entry.signal?.aborted) onAbort()
      ;(pending?.promise ?? Promise.resolve(reply instanceof Response ? reply : response(reply))).then(done, fail)
    })
  })
  return {
    entries, unexpected,
    count: (method: string, path: string) => entries.filter((e) => e.method === method && e.path === path).length,
    async finish() {
      await act(async () => { for (const finish of settle) finish(); await Promise.resolve(); await Promise.resolve() })
      for (const remove of abortRemovers) remove()
      console.log('FD1 request ledger:', JSON.stringify(entries.map(({ signal, ...e }) => ({ ...e, signalPresent: signal !== null, aborted: signal?.aborted ?? false }))))
      try {
        expect(unexpected, 'unexpected requests remain visible even if caught by product').toEqual([])
        expect(entries.filter((e) => e.state === 'pending'), 'no unresolved fixture request').toEqual([])
        expect(posts, 'every selected deliberate submission was exercised').toEqual([])
      } finally { spy.mockRestore() }
    },
  }
}
export const norm = (s: string | null | undefined) => (s ?? '').replace(/\s+/g, ' ').trim()
export function banners() {
  return [...document.querySelectorAll('header')].filter((e) => e.querySelector('.safety-line') && !e.closest('main,section,article,aside,nav'))
}
export function lineContract(line: Element | null, soft = false) {
  const check = soft ? expect.soft : expect
  check(line).not.toBeNull()
  check(norm(line?.textContent)).toBe(SAFETY)
  check(line?.getAttribute('role')).toBe('note')
  check(line?.getAttribute('aria-label')).toBe('Emergency guidance')
  const anchors = line ? [...line.querySelectorAll('a')] : []
  check(anchors.map((a) => a.getAttribute('href'))).toEqual(['tel:911', 'tel:555-0199', '/emergency-help'])
  // Shown, not merely present: `hidden` on the served line's div passed every
  // test while main's suite refused it on the React line (door 4856, B1).
  for (const el of line ? [line, ...anchors] : []) check(hiding(el), `${el.tagName} ${el.getAttribute('href') ?? ''} is hidden`).toEqual([])
}
const HIDES = '[hidden],[aria-hidden="true" i],[inert],[popover],template,noscript'
// Every element from `el` up to <html> that hides it. `display` is not
// inherited, so each ancestor's computed style is read, not el's alone.
// ponytail: jsdom has no layout, so opacity, clipping and off-screen boxes are
// not seen; a real-browser run of the served page is the upgrade.
function hiding(el: Element) {
  const found: string[] = []
  for (let n: Element | null = el; n; n = n.parentElement) {
    const style = getComputedStyle(n)
    if (n.matches(HIDES) || style.display === 'none' || style.visibility === 'hidden') found.push(n.tagName.toLowerCase())
  }
  return found
}
export function staticDocument() {
  const old = { body: document.body.innerHTML, head: document.head.innerHTML, lang: document.documentElement.lang, href: window.location.href }
  const parsed = new DOMParser().parseFromString(html, 'text/html')
  for (const script of parsed.querySelectorAll('script[type="module"]')) script.remove()
  document.head.innerHTML = parsed.head.innerHTML
  document.body.innerHTML = parsed.body.innerHTML
  document.documentElement.lang = parsed.documentElement.lang
  window.history.replaceState(null, '', '/')
  return () => { document.head.innerHTML = old.head; document.body.innerHTML = old.body; document.documentElement.lang = old.lang; window.history.replaceState(null, '', old.href) }
}
export function observeRoot() {
  const original = ReactDOM.createRoot
  const roots: { root: Root; container: Parameters<typeof original>[0]; unmounted?: boolean }[] = []
  const spy = vi.spyOn(ReactDOM, 'createRoot').mockImplementation((...args) => {
    const root = original(...args); roots.push({ root, container: args[0] }); return root
  })
  return { roots, async unmount() { await act(async () => { for (const entry of roots) if (!entry.unmounted) { entry.root.unmount(); entry.unmounted = true } }); spy.mockRestore() } }
}
export async function at(path = '/', strict = false) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  // The router is a module singleton: update() moves its location but keeps
  // the last test's matches, and a new provider's first render shows them
  // (measured: FD-I mounted the previous test's /console, which fired three
  // console reads). Load the new location first, so no render is stale.
  await router.load()
  const view = render(strict ? <StrictMode><RouterProvider router={router} /></StrictMode> : <RouterProvider router={router} />)
  await waitFor(() => expect(view.container.querySelector('main')).not.toBeNull(), { timeout: 2000 })
  return view
}
export async function submit(container: HTMLElement) {
  const field = container.querySelector('textarea')!
  fireEvent.change(field, { target: { value: WORDS } })
  fireEvent.submit(container.querySelector('form')!)
}
export async function dispose(fixture: ReturnType<typeof closedFetch>) {
  cleanup()
  await fixture.finish()
}
export function errorLedger(allowed: string[] = []) {
  const unexpected: string[] = []
  const expected: string[] = []
  const record = (...args: unknown[]) => {
    const text = args.map((a) => a instanceof Error ? `${a.name}: ${a.message}` : String(a)).join(' ')
    if (allowed.some((s) => text.includes(s))) expected.push(text)
    else unexpected.push(text)
  }
  const spy = vi.spyOn(console, 'error').mockImplementation(record)
  return { expected, unexpected, finish() { try { expect(unexpected, 'unclassified console errors').toEqual([]) } finally { spy.mockRestore() } } }
}
