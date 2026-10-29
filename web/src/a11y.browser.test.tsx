// @vitest-environment node
/// <reference types="vite/client" />
// AC-7's REAL-ENGINE layer for the distress surfaces: `/emergency-help`, the
// standing safety line (the root `<header>`, the banner landmark) on every
// route, and Stranded (the not-found page). `vitest.config.ts:5-14` records
// jsdom's ceiling and two legs as owed: AC-7's zoom/reflow leg, run here for
// these surfaces only, and E15.3's degraded network profile (400 kbps /
// 400 ms), which no test here runs and which remains owed.
//
// HOW: Vite's own `build()` writes the production bundle to a temp dir,
// `preview()` serves it over HTTP on an OS-assigned port, playwright-core
// drives the INSTALLED Google Chrome (`channel: 'chrome'`, no browser
// download), and the repository's pinned axe-core is injected and proved by
// version before any scan. Every `/api/**` request is aborted: `preview`
// inherits `server.proxy` (vite's `preview?.proxy ?? server.proxy`), so a
// developer's running API would otherwise change what is scanned.
//
// WHAT NO RUN HERE COUNTS FOR. Every run in this file is automated. None
// counts toward ruling 308's manual runs (72 baseline + 12 profile). The
// emulated and injected profiles (text spacing, 200% root font-size,
// reduced motion, forced colours) earn NO native P2, P3, P4 or P5 credit.
//
// A MISSING BROWSER FAILS, BY NAME. There is no skip path in this file: a
// skip reads as a pass. Not covered: the Stranded root-crash state (the
// root `errorComponent`), reachable only through a product change.
//
// CONTENT LOSS. `layout()` (L1, L2, L4(a)/(b)) refuses, in the scopes each
// leg names, content wider than its box (a visible overflow only where it
// leaves the padding box of the nearest ancestor whose display is neither
// `inline` nor `contents`, or meets an element sibling's box; an inline
// element is judged by its line
// fragments), content taller than a box that does not scroll vertically, a
// box that leaves the viewport horizontally or lies above the document's
// top, a box cut by a clipping ancestor, a box in the document's flow whose
// bottom no measured user scroll reaches (the reach is measured by a real
// mouse wheel and a real End key, the smaller of the two, each read once
// its scroll has ended), and a box whose computed `position` (its own or an
// ancestor's) is `fixed` that leaves the viewport (under a transformed,
// filtered or `contain` ancestor such a box scrolls with the document and
// is refused all the same: a false red). Allowed by design: content inside an element
// scroller (whose own scrolling is not measured), and a visible overflow
// into that ancestor's padding that meets no sibling. It cannot see content
// hidden by `clip-path` or `clip`, a transform, `opacity`, colour or
// `font-size: 0`; content removed by `display: none` or hidden by
// `visibility: hidden`; text cut inside an inline box; text that overflows
// toward its box's start edge (`scrollWidth` does not count it); overlap
// between boxes that each fit their own box, an overflow onto an element
// that is not a sibling, or one painted over a sibling text run; a reach by
// touch, PageDown, the arrows, Space or a scrollbar; a reach the page takes
// back after it is read; anything outside those scopes, including a box
// outside them painted over content inside them (a fixed overlay appended
// to `body` that covers the emergency numbers is not seen). In L1 and
// L2 the axe and L3 assertions are soft (`expect.soft`): each still fails
// its test, and `layout()` still runs after them, so its own refusal is
// reported beside theirs.
//
// FOCUS (L2, L4(d)). Focusing the banner's link must change what some
// property family paints (`focusChange()`, the painted-property rule) and
// must change at least one pixel in a clip around the link (the pixel
// rule), and each rule must hold for the first focus by Tab and again for
// a re-focus by a key press: each time, the change it finds must differ,
// in the same family or at the same pixel, from the judged page's own
// never-focused state AND from its state after focus left, at once
// (`focusJudged()`). How O is learned: BEFORE the judged page is opened, a
// scout (`scoutO()`), a fresh load opened with the judged page's own
// arguments and given the leg's own inputs before Tab (L2: `reach()`'s
// wheel and End key; L4(d): none), its pointer at rest, is sent Tab; its
// offset is O, the offset Tab focuses the link at. The scout is closed on
// every path before the judged page is opened, and none of its states is
// compared, so no other page's load lies between the judged page's load
// and its first Tab. The judged page is then opened and, after the leg's
// own steps (below), brought to O (a script scroll; none where it already
// rests there),
// its pointer rests off the link on a `restPoint()` read at O for every
// state after, and four states are taken, in this order, each once
// `linkStill()` finds no running animation that can repaint the link, each
// a look and two screenshots `STILL_MS` apart that must agree in the clip
// (else THE PAGE IS NOT STILL), every one at O (asserted): N, the judged
// page never focused; F1, after its own Tab, which must leave it at O with
// the link focused; A, after Shift+Tab leaves no element focused (the key
// sequence is measured at `focusJudged()`); F2, after Tab gives the link
// `:focus-visible` focus
// again, at O, no other element having taken focus at any point.
// WHEN AFTER LOAD THE FOCUS LEGS JUDGE. Between the judged page's load and
// its first Tab lie, in L4(d): the forced-colours look and its check, the
// offset read, the rest point, and N's animation wait, look and still pair;
// in L2: route identity, the banner checks, the banner-scoped axe scan,
// `layout()` with `reach()`, then the same. Measured once with this
// file's code at main's product bytes (instrumented, 2026-10-29, macOS 26.6.2
// on arm64, Apple M1 Pro, the installed Chrome 156.0.8078.73, load average
// 20.83 before the run, one other run of this file beside it), the judged
// page's first Tab was sent 1,016-1,161 ms after its navigation start in
// L4(d) (4 routes) and 2,474-2,978 ms after it in L2 (12 legs). That is a
// record, not a bound: a slower or busier host takes longer.
// So an indicator absent after load for less time than a leg's first Tab
// takes is not seen by that leg (under normal colours that is everything
// L2's scans and `reach()` take), and motion that ends before N is taken is
// not seen by the focus legs (L4(c) is the leg that judges motion; MOTION
// names its own limit). By the four states, each
// cause other than focus is shared with a reference: an earlier input
// (`reach()`'s wheel or End), the load and the pointer are N's too (the
// same page, the same load, the same point), so they cannot make F1 differ
// from N; every change made when focus leaves, and a mark the Tab key sets
// that focus leaving keeps, are A's too (Shift+Tab is a Tab key press), so
// they cannot make F2 differ from A, and such a mark cannot make F1 differ
// from A either. What the states refuse on an honest page: a focus
// change made only of a style that stays after focus leaves is refused
// against A, by design (once focus moves on, that style no longer tells
// which control has focus); a route the judged page cannot be brought to O
// on, or whose Tab moves it from O, or that is not still there, is refused
// by name, a false red; a page whose Shift+Tab or keyboard re-focus moves
// the offset, leaves an element focused or focuses another element is
// refused by name, a false red where the indicator shows; motion in the
// clip in any of the four states is refused by that state's pair, a false
// red where the indicator itself shows (an endless focus pulse included);
// an animation on the link, inside it or on an element containing it that
// still runs after `linkStill()`'s 4 s bound (an endless pulse of the banner
// included) is refused by name, a false red where the indicator shows.
// What is credited to focus by design, and what is not seen: a change that
// only the focused states show is credited, whatever made it (a style the
// Tab key adds and focus leaving removes or overrides counts); a change a
// script's timer makes or undoes between the states, or after them, is not
// separated from focus (an indicator a timer removes after the states is
// not seen); pixels that a change made when focus leaves only moves (an
// underline's gaps under a letter-spacing) can be credited to the first
// focus, while the re-focus, whose reference A shares that change, is not;
// an animation on an element that neither contains the link nor lies
// inside it is not waited for. Neither rule judges whether the change is
// visible enough: contrast and the changed area are not measured (an
// outline at alpha 0.01 counts). The clip holds only the link's box grown
// by its outline's and box-shadow's extents, and the painted-property rule
// reads only its families, so an indicator drawn outside the clip (an
// underline far below the text, a pseudo-element) or made only by a
// property outside the families (`text-underline-offset`, `font-weight`,
// `transform`, `::before` or `::after`, an ancestor's `:focus-within`) is
// refused: a false red. Under emulated forced colours the families are read
// from computed colours, which there do not track what Chrome paints; the
// pixel rule decides.
// MOTION (L4(c)): durations, running Web Animations, and any box rect or
// transform that changes between two samples 350 ms apart. Not seen: motion
// back in the same place at both samples; motion that moves no box rect or
// transform (a background position, an animated image, a canvas or video, a
// colour or opacity change, a pseudo-element); motion that ends before the
// first sample, which is taken after the load, the `main` wait and axe's
// injection.
//
// ALSO UNSEEN: L2 reads the banner's 911 and 555-0199 from
// `textContent`, so a number hidden by `font-size: 0`, colour, `clip-path`
// or `visibility` is unseen there; each leg opens only the widths its title
// names (320, 768, 1,440; the L4 legs 320 only); Enter's landing on
// /emergency-help is read once, not after a delay.
import { build, preview, type PreviewServer } from 'vite'
import { chromium, type Browser, type Page } from 'playwright-core'
import type axeCore from 'axe-core'
import AXE_SOURCE from 'axe-core/axe.min.js?raw'
import { afterAll, describe, expect, it } from 'vitest'

import { router } from './router'

const CHANNEL = 'chrome'
const AXE_VERSION = '4.12.1'
const CAMPUS_SAFETY = '555-0199'
// The product's seated h1 bytes (EmergencyHelp.tsx:8; router.tsx:52, 71,
// 107; the error page's router.tsx:52, 72, 108), read.
const EMERGENCY_H1 = 'If someone may be in danger'
const STRANDED_H1 = 'That page does not exist'
const ERROR_H1 = 'Something went wrong here'
const STRANDED = '/a11y-browser-no-such-page'
const HEIGHT: Record<number, number> = { 320: 640, 768: 1024, 1440: 900 }
const T = 120_000
const NO_BACKEND = 'no backend: every /api read refused'
// WCAG 1.4.12 / the floors packet's P5 values, injected.
const SPACING = '* { line-height: 1.5 !important; letter-spacing: 0.12em !important;'
  + ' word-spacing: 0.16em !important } p { margin-bottom: 2em !important }'
const TEXT_200 = 'html { font-size: 200% !important }'

/** L3: every `incomplete` any scan returns must match a row here, judged
 *  with a measured reason (axe's own message plus a measurement), never
 *  "unknown". Measured at this file's first run: empty on these surfaces. */
type Judged = { rule: string; route: string; width: number; profile: string;
                reason: string; judgedBy: string }
const INCOMPLETE_JUDGED: Judged[] = []

/** The census: the PRODUCTION router's own flat index (as a11y.test.tsx's
 *  `declaredRoutes`), never a typed list. */
const census: string[] = [...new Set(Object.values(
  router.routesById as Record<string, { fullPath?: string }>)
  .map((r) => r.fullPath)
  .filter((p): p is string => typeof p === 'string' && p.startsWith('/')))].sort()

type Fs = { mkdtempSync(prefix: string): string
            readdirSync(p: string): string[]
            readFileSync(p: string, enc: 'utf8'): string
            rmSync(p: string, o: { recursive: boolean; force: boolean }): void }
type Env = { browser: Browser; base: string }
const WEB = decodeURIComponent(new URL('..', import.meta.url).pathname)
let outDir: string | null = null
let server: PreviewServer | null = null
let browser: Browser | null = null
let pending: Promise<Env> | null = null
// `@types/node` is not a dependency here; the specifier is computed so the
// import is typed `any` and narrowed to the calls used.
const nodeFs = async () => (await import(/* @vite-ignore */ `node:${'fs'}`)) as Fs
const nodeTmp = async () => ((await import(/* @vite-ignore */ `node:${'os'}`)) as
  { tmpdir(): string }).tmpdir()

async function setUp(): Promise<Env> {
  const fs = await nodeFs()
  outDir = fs.mkdtempSync(`${await nodeTmp()}/a11y-browser-`)
  // vitest sets NODE_ENV=test and vite defines `process.env.NODE_ENV` from it,
  // which would bundle React's development build. Production, for the build.
  const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } })
    .process.env
  const was = env.NODE_ENV
  env.NODE_ENV = 'production'
  try {
    await build({ root: WEB, logLevel: 'warn', build: { outDir, emptyOutDir: true } })
  } finally { env.NODE_ENV = was }
  // The production bundle, asserted from its bytes. Measured with this build
  // call: production carries React's `Minified React error` (2) and no
  // `jsxDEV` (0); under NODE_ENV=test the bundle has 0 and 580.
  const js = fs.readdirSync(`${outDir}/assets`).filter((f) => f.endsWith('.js'))
    .map((f) => fs.readFileSync(`${outDir}/assets/${f}`, 'utf8')).join('\n')
  if (!js.includes('Minified React error') || js.includes('jsxDEV')) {
    throw new Error('PRODUCTION BUNDLE: the built JS is not React\'s production build '
      + '(`Minified React error` absent or `jsxDEV` present), so this witness FAILS.')
  }
  server = await preview({ root: WEB, logLevel: 'warn', build: { outDir },
    preview: { host: '127.0.0.1', port: 0, strictPort: true, open: false } })
  const base = (server.resolvedUrls?.local[0] ?? '').replace(/\/$/, '')
  expect(base).toMatch(/^http:\/\/127\.0\.0\.1:[1-9][0-9]*$/)
  try {
    browser = await chromium.launch({ channel: CHANNEL, headless: true })
  } catch (e) {
    throw new Error(`L5 MISSING BROWSER: chromium.launch({ channel: '${CHANNEL}' }) `
      + 'failed, so this witness FAILS; it never skips. Install Google Chrome '
      + '(Linux: /opt/google/chrome/chrome). Cause: '
      + String((e as Error).message).split('\n')[0])
  }
  return { browser, base }
}
const env = () => (pending ??= setUp())

afterAll(async () => {
  await browser?.close()
  await server?.close()
  if (outDir) (await nodeFs()).rmSync(outDir, { recursive: true, force: true })
}, T)

type Media = Parameters<Page['emulateMedia']>[0]
async function open(route: string, width: number, media?: Media, css?: string) {
  const e = await env()
  const ctx = await e.browser.newContext({ viewport: { width, height: HEIGHT[width] } })
  const page = await ctx.newPage()
  await page.route('**/api/**', (r) => r.abort())
  if (media) await page.emulateMedia(media)
  await page.goto(e.base + route, { waitUntil: 'networkidle' })
  await page.waitForSelector('main')
  if (css) await page.addStyleTag({ content: css })
  await page.addScriptTag({ content: AXE_SOURCE })
  expect(await page.evaluate(() =>
    (window as unknown as { axe: typeof axeCore }).axe.version)).toBe(AXE_VERSION)
  return { page, done: () => ctx.close() }
}

/** axe over the whole document, or over the banner element only. */
async function scan(page: Page, where: string, banner: boolean) {
  const r = await page.evaluate(async (b) => {
    const axe = (window as unknown as { axe: typeof axeCore }).axe
    const ctx = b ? document.querySelector('header') as Element : document
    const res = await axe.run(ctx, { resultTypes: ['violations', 'incomplete'] })
    const msg = (n: axeCore.NodeResult) =>
      [...n.any, ...n.all, ...n.none].map((c) => c.message).join('; ')
    return {
      violations: res.violations.map((v) =>
        `${v.id} [${v.nodes.map((n) => n.target.join(' ')).join(', ')}]`),
      incomplete: res.incomplete.map((v) =>
        ({ id: v.id, msg: v.nodes.map(msg).join(' | ') })),
    }
  }, banner)
  // Soft: a violation still fails the test, and the leg's later checks still
  // run and report (the header's CONTENT LOSS paragraph).
  expect.soft(r.violations, `axe violations, ${where}`).toEqual([])
  return r.incomplete
}

/** L3, applied to every scan: an unmatched incomplete fails and names itself
 *  (soft, as `scan()`'s assertion: the test still fails). */
function judge(inc: { id: string; msg: string }[], route: string, width: number,
               profile: string) {
  const unmatched = inc.filter((i) => !INCOMPLETE_JUDGED.some((j) => j.rule === i.id
    && j.route === route && j.width === width && j.profile === profile))
    .map((i) => `L3 INCOMPLETE IS NOT A PASS: ${i.id} on ${route} @${width} `
      + `${profile} is unjudged: ${i.msg}`)
  expect.soft(unmatched).toEqual([])
}

const h1s = (page: Page) => page.$$eval('h1', (hs) => hs.map((h) => h.textContent ?? ''))

/** Route identity: no scan reads Stranded (or the error page) under another
 *  route's name. */
async function identity(page: Page, route: string) {
  const got = await h1s(page)
  expect(got, `${route} must not be an error page`).not.toContain(ERROR_H1)
  if (route === STRANDED) expect(got, 'Stranded h1').toEqual([STRANDED_H1])
  else expect(got, `${route} must not be Stranded`).not.toContain(STRANDED_H1)
  if (route === '/emergency-help') expect(got, 'route identity').toEqual([EMERGENCY_H1])
}

/** CONTENT LOSS, measured on each scope root and EVERY descendant (not only
 *  focusable ones). For each element with a layout box it refuses:
 *   (i)   content wider than its box: `scrollWidth > clientWidth + 1` where
 *         `overflow-x` is hidden or clip (loss) or auto or scroll (two-
 *         dimensional scrolling); where it is visible, content that leaves
 *         the padding box of the nearest ancestor whose display is neither
 *         `inline` nor `contents` (an inline element: a line fragment whose
 *         right edge leaves it), and content past the box's own edge that
 *         meets the border box of any element sibling with a non-empty box
 *         (text painted over another box; the rules and the measured cause
 *         are beside the code);
 *   (ii)  content taller than its box, `scrollHeight > clientHeight + 1`,
 *         unless `overflow-y` is auto or scroll;
 *   and for each element with a non-empty box:
 *   (iii) a box that leaves the viewport horizontally, or whose top lies
 *         above the document's top (`top + scrollY < -0.5`: no scrolling
 *         reaches it);
 *   (iv)  a box cut by a clipping ancestor: horizontally by any ancestor whose
 *         `overflow-x` is not `visible`, vertically by any whose `overflow-y`
 *         is hidden or clip;
 *   (v)   a box in the document's flow (neither of computed fixed position
 *         nor inside an element scroller) whose bottom, in document
 *         coordinates, lies below the measured reach plus the viewport's
 *         height, plus 1 px: no user scroll reaches it (`reach()` measures
 *         the reach by a real wheel and a real End key, each read once its
 *         scroll has ended; the vertical twin of (iii)'s top);
 *   (vi)  a box whose own computed `position`, or an ancestor's met before
 *         any element scroller, is `fixed`, that leaves the viewport on any
 *         side: fixed to the viewport, no scroll moves it. Under an ancestor
 *         that is its containing block (a transform, a filter, `contain`) the
 *         box scrolls with the document, a scroll may reach it, and (vi)
 *         still refuses it: a false red, not a pass; the message says what
 *         was read (the computed position).
 *  An element scroller is an ancestor below the root whose `overflow-y` is
 *  auto or scroll (`body` only where its overflow is not propagated to the
 *  viewport, that is, where the root's overflow is not `visible`). Content
 *  inside one keeps (i)-(iv) only; the scroller's own box is judged by (v)
 *  and (vi). A focusable control keeps round 1's stricter rule: an empty box
 *  fails, and so does a box cut on any side by any ancestor whose overflow is
 *  not `visible`. ALLOWED BY DESIGN: content inside an element scroller
 *  below that scroller's visible part (whether the scroller can be scrolled
 *  is not measured), and a visible overflow into the padding box (i) compares
 *  against that meets no sibling. Each (v) and (vi) refusal carries the wheel's reach, the
 *  End key's reach and the document's `scrollHeight - innerHeight`. CANNOT
 *  SEE: content hidden by `clip-path` or `clip`, a transform, `opacity`,
 *  colour or `font-size: 0`; content removed by `display: none` (it has no
 *  box and is skipped) or hidden by `visibility: hidden` (its box is
 *  measured as if it were seen); text cut inside an inline box (inline boxes
 *  report no scroll size); text that overflows toward its box's start edge
 *  (`scrollWidth` does not count it); two boxes that each fit their own box
 *  but overlap each other; an overflow onto an element that is not a
 *  sibling, or onto a sibling TEXT RUN (only element siblings' boxes are
 *  read), or an inline fragment over a sibling's box; a reach by any input
 *  other than the wheel and End (touch, PageDown, the arrows, Space, a
 *  scrollbar drag); a reach the page takes back after it is read; anything
 *  outside the scopes it is given, including a box outside them painted
 *  over content inside them (a fixed overlay appended to `body` that covers
 *  the emergency numbers is not seen). */
async function layout(page: Page, scopes: string[]) {
  const reached = await reach(page)
  return page.evaluate(([sels, rc]) => {
    const out: string[] = []
    const examined: Record<string, number> = {}
    const de = document.documentElement
    const vw = de.clientWidth
    const vh = innerHeight
    // The wheel user and the keyboard user must each reach the content, so
    // the reach is the smaller of the two.
    const far = Math.min(rc.wheel, rc.key)
    const why = `wheel reach ${rc.wheel}, End reach ${rc.key}, scrollHeight - innerHeight ${rc.max}`
    const rootVisible = getComputedStyle(de).overflowX === 'visible'
      && getComputedStyle(de).overflowY === 'visible'
    const scroller = (a: Element, ac: CSSStyleDeclaration) =>
      (ac.overflowY === 'auto' || ac.overflowY === 'scroll') && !(a === document.body && rootVisible)
    const F = 'a[href],button,input,textarea,select,[tabindex]'
    const px = (n: number) => Math.round(n * 100) / 100
    for (const s of sels) {
      const sc = document.querySelector(s)
      if (!sc) { out.push(`${s}: absent`); continue }
      examined[s] = 0
      for (const el of [sc, ...sc.querySelectorAll('*')]) {
        const name = `${s}: ${el.tagName.toLowerCase()}${[...el.classList].map((c) => `.${c}`).join('')}`
          + ` "${(el.textContent ?? '').trim().slice(0, 30)}"`
        const focusable = el.matches(F)
        const r = el.getBoundingClientRect()
        if (focusable && (r.width === 0 || r.height === 0)) { out.push(`${name}: empty box`); continue }
        if (el.getClientRects().length === 0) continue // no layout box (display none or contents)
        examined[s]++
        const cs = getComputedStyle(el)
        // (i). The scope root keeps round 1's exact rule (no 1 px tolerance).
        // A box whose `overflow-x` is visible is refused where its content
        // leaves the padding box of `q` (below), and where the content past
        // its own edge meets an element sibling's border box. Overflow that
        // stays in that padding and meets no sibling hides and overlaps
        // nothing. Measured at main: under 200% at 320, `/emergency-help`'s
        // h1 has one word 271 px wide in a 240 px box, drawn inside `main`'s
        // 40 px right padding and the viewport, beside no sibling. (A visible
        // `overflow-x` computes with a visible `overflow-y`, so any vertical
        // overflow of such a box is refused by (ii) whatever it meets.)
        // No comparison reads an inline box's size: an inline box
        // (computed `display: inline`) reports `clientWidth` and
        // `scrollWidth` 0. So the padding box compared against is that of
        // the nearest ancestor whose display is neither `inline` nor
        // `contents` (`q`), and an inline element is judged by its own
        // client rects (one per line fragment): a fragment whose right edge
        // passes `q`'s padding box is refused. The allowance applies alike:
        // inline content inside `q`'s padding is allowed. The sibling test
        // below needs content past the element's own box, which an inline
        // element does not have (its content IS its box), so it runs for
        // non-inline elements only; an inline fragment over a sibling box is
        // the overlap of boxes named under CANNOT SEE. Measured: a nowrap run
        // inside a `<strong>` that leaves `main` at 320 is refused here and
        // by its block container's own rule-(i) check (its `scrollWidth`
        // counts the run), and by (iii) where it leaves the viewport.
        const p = el.parentElement
        let q = p
        while (q && q !== de && ['inline', 'contents'].includes(getComputedStyle(q).display)) q = q.parentElement
        const inline = el !== sc && cs.display === 'inline'
        const visibleX = el !== sc && cs.overflowX === 'visible' && !!q
        const qb = q?.getBoundingClientRect()
        const qRight = q && qb ? qb.left + q.clientLeft + q.clientWidth : NaN
        const qName = q ? `${q.tagName.toLowerCase()}${[...q.classList].map((c) => `.${c}`).join('')}` : ''
        if (inline) {
          const far = Math.max(...[...el.getClientRects()].map((f) => f.right))
          if (far > qRight + 1) out.push(`${name}: content wider than its box: an inline fragment's `
            + `right edge ${px(far)} > the padding-box right edge ${px(qRight)} of ${qName} + 1`)
        } else if (!visibleX) {
          if (el.scrollWidth > el.clientWidth + (el === sc ? 0 : 1)) out.push(`${name}: content wider `
            + `than its box, scrollWidth ${el.scrollWidth} > clientWidth ${el.clientWidth}`
            + `${el === sc ? '' : ' + 1'}, overflow-x ${cs.overflowX}`)
        } else if (r.left + el.clientLeft + el.scrollWidth > qRight + 1) {
          out.push(`${name}: content wider than its box: its content's right edge `
            + `${px(r.left + el.clientLeft + el.scrollWidth)} > the padding-box right edge ${px(qRight)} `
            + `of ${qName} + 1, overflow-x visible`)
        }
        if (!inline && visibleX && p && el.scrollWidth > el.clientWidth + 1) {
          const x0 = r.left + el.clientLeft + el.clientWidth
          const x1 = r.left + el.clientLeft + el.scrollWidth
          for (const sib of p.children) {
            if (sib === el) continue
            const b = sib.getBoundingClientRect()
            if (b.width === 0 || b.height === 0) continue
            if (x0 < b.right - 0.5 && x1 > b.left + 0.5 && r.top < b.bottom - 0.5 && r.bottom > b.top + 0.5) {
              out.push(`${name}: content overflows onto a sibling ${sib.tagName.toLowerCase()}, `
                + `overflow ${px(x0)}-${px(x1)} meets box ${px(b.left)},${px(b.top)},${px(b.right)},${px(b.bottom)}`)
            }
          }
        }
        if (el.scrollHeight > el.clientHeight + 1 && cs.overflowY !== 'auto' && cs.overflowY !== 'scroll')
          out.push(`${name}: content taller than its box, scrollHeight ${el.scrollHeight} > `
            + `clientHeight ${el.clientHeight}, overflow-y ${cs.overflowY}`)
        if (r.width === 0 || r.height === 0) continue
        if (r.left < -0.5 || r.right > vw + 0.5) out.push(`${name}: leaves the viewport, `
          + `left ${px(r.left)} right ${px(r.right)} > viewport ${vw}`)
        if (r.top + scrollY < -0.5) out.push(`${name}: lies above the document's top, `
          + `top ${px(r.top + scrollY)}`)
        // (v) and (vi): the first of a fixed position or an element scroller
        // met on the way up decides; reaching the root means the flow.
        let kind = cs.position === 'fixed' ? 'fixed' : 'flow'
        for (let a = el.parentElement; kind === 'flow' && a && a !== de; a = a.parentElement) {
          const ac = getComputedStyle(a)
          if (scroller(a, ac)) kind = 'scroller'
          else if (ac.position === 'fixed') kind = 'fixed'
        }
        if (kind === 'flow' && r.bottom + scrollY > far + vh + 1) out.push(`${name}: no measured `
          + `scroll reaches it, bottom ${px(r.bottom + scrollY)} > reach ${far} + viewport ${vh} + 1 (${why})`)
        if (kind === 'fixed' && (r.left < -0.5 || r.top < -0.5 || r.right > vw + 0.5 || r.bottom > vh + 0.5)) {
          out.push(`${name}: computed position fixed (its own or an ancestor's below any element `
            + `scroller) and its box leaves the viewport, box ${px(r.left)},${px(r.top)},`
            + `${px(r.right)},${px(r.bottom)} vs viewport ${vw}x${vh} (${why})`)
        }
        for (let a = el.parentElement; a && a !== de; a = a.parentElement) {
          const ac = getComputedStyle(a)
          const anyClip = ac.overflowX !== 'visible' || ac.overflowY !== 'visible'
          const clipX = focusable ? anyClip : ac.overflowX !== 'visible'
          const clipY = focusable ? anyClip : ac.overflowY === 'hidden' || ac.overflowY === 'clip'
          const b = a.getBoundingClientRect()
          const cutX = r.left < b.left - 0.5 || r.right > b.right + 0.5
          const cutY = r.top < b.top - 0.5 || r.bottom > b.bottom + 0.5
          if ((clipX && cutX) || (clipY && cutY)) out.push(`${name}: cut by `
            + `${a.tagName.toLowerCase()}.${a.className} (overflow ${ac.overflowX}/${ac.overflowY}), `
            + `box ${px(r.left)},${px(r.top)},${px(r.right)},${px(r.bottom)} vs `
            + `${px(b.left)},${px(b.top)},${px(b.right)},${px(b.bottom)}`)
        }
      }
    }
    return { out, examined, scrollWidth: de.scrollWidth, clientWidth: de.clientWidth, reach: rc }
  }, [scopes, reached] as const)
}

/** A point for the pointer to rest on and to wheel over: over no focusable
 *  element (so nothing judged is hovered) and inside no element scroller (so
 *  a wheel there scrolls the viewport). None found fails by name. */
async function restPoint(page: Page) {
  const p = await page.evaluate(() => {
    const de = document.documentElement
    const vw = de.clientWidth
    const vh = innerHeight
    const rootVisible = getComputedStyle(de).overflowX === 'visible'
      && getComputedStyle(de).overflowY === 'visible'
    const ok = ([x, y]: number[]) => {
      const e = document.elementFromPoint(x, y)
      if (!e || e.closest('a[href],button,input,textarea,select,[tabindex]')) return false
      for (let a: Element | null = e; a && a !== de; a = a.parentElement) {
        const o = getComputedStyle(a).overflowY
        if ((o === 'auto' || o === 'scroll') && !(a === document.body && rootVisible)) return false
      }
      return true
    }
    return [[1, 1], [vw - 2, vh - 2], [1, vh - 2], [vw - 2, 1], [vw / 2, vh - 2]].find(ok) ?? null
  })
  if (!p) throw new Error('REACH: no tried point of the viewport lies outside every focusable '
    + 'element and element scroller, so the pointer has nowhere to rest and the wheel cannot be measured')
  return { x: p[0], y: p[1] }
}

/** `scrollY` once the scroll an input caused has ended and the page holds
 *  still. `settle(page, label, act)` counts the document's `scroll` and
 *  `scrollend` events from just before `act` (the input), waits two
 *  animation frames, then, once a `scroll` has been counted, waits until a
 *  `scrollend` has been counted too (each count is tested against 0; their
 *  order is not read), or, where no `scroll` is counted within NO_SCROLL_MS of those
 *  frames (a page that cannot scroll, or one already at the target), for
 *  that bound; then it takes three reads 50 ms apart that agree. Measured
 *  in the installed Chrome, instant and smooth: `scrollend` fires once for
 *  the wheel, the End key, `scrollTo` and a focus scroll, and never for an
 *  input that moves nothing, and every such scroll had begun within the
 *  two frames. Still not guaranteed: a scroll that begins later than the
 *  bound is read as none, and a scroll the page itself starts after the
 *  reads is not seen. A scroll with no `scrollend` within 4 s, or a page
 *  that does not hold still within 4 s, fails by name. It waits for a
 *  measurement's precondition and never repeats a check. */
const NO_SCROLL_MS = 200
async function settle(page: Page, label: string, act: () => Promise<unknown>) {
  await page.evaluate(() => {
    const w = window as unknown as { scrolls: number; ends: number; counting?: boolean }
    if (!w.counting) {
      w.counting = true
      addEventListener('scroll', () => { w.scrolls++ })
      addEventListener('scrollend', () => { w.ends++ })
    }
    w.scrolls = 0
    w.ends = 0
  })
  await act()
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))))
  const t0 = Date.now()
  for (;;) {
    const n = await page.evaluate(() => {
      const w = window as unknown as { scrolls: number; ends: number }
      return { scrolls: w.scrolls, ends: w.ends }
    })
    if (n.scrolls > 0 ? n.ends > 0 : Date.now() - t0 >= NO_SCROLL_MS) break
    if (Date.now() - t0 > 4000) {
      throw new Error(`${label}: a scroll began (${n.scrolls} scroll events) and no scrollend came `
        + 'within 4 s, so the page cannot be measured')
    }
    await page.waitForTimeout(25)
  }
  let last = NaN
  let same = 0
  for (let i = 0; i < 80; i++) {
    const y = await page.evaluate(() => scrollY)
    same = y === last ? same + 1 : 0
    last = y
    if (same >= 2) return y
    await page.waitForTimeout(50)
  }
  throw new Error(`${label}: scrollY did not hold still within 4 s (last ${last}), so the page cannot be measured`)
}

/** The viewport's vertical reach by user input, each input from `scrollY` 0,
 *  asserted before each: a mouse wheel (twice the document's height) over
 *  `restPoint()`, and the End key with focus on the document (the active
 *  element blurred), each read by `settle()` once its scroll has ended.
 *  Never Space, Enter or Tab: the product and the legs use them. Afterwards
 *  the page is put back at `scrollY` 0, asserted, and the pointer rests on
 *  `restPoint()`, off the banner's link. NOT SEEN: a reach the page takes
 *  back after it is read (a script that returns the page to the top later),
 *  and any input other than the wheel and End. */
async function reach(page: Page) {
  const top = () => settle(page, 'REACH', () => page.evaluate(() => scrollTo(0, 0)))
  const p = await restPoint(page)
  expect(await top(), 'REACH: the page starts the measure at scrollY 0').toBe(0)
  await page.mouse.move(p.x, p.y)
  const h = await page.evaluate(() => document.documentElement.scrollHeight)
  const wheel = await settle(page, 'REACH', () => page.mouse.wheel(0, 2 * h))
  expect(await top(), 'REACH: the page is back at scrollY 0 before the End key').toBe(0)
  await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur?.())
  const key = await settle(page, 'REACH', () => page.keyboard.press('End'))
  expect(await top(), 'REACH: the page is put back at scrollY 0 before the leg continues').toBe(0)
  const max = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight)
  return { wheel, key, max }
}

/** The banner's emergency link, as it renders: its box (in the viewport's
 *  coordinates) with the page's scroll offset when it was read, its
 *  visibility, and the computed values the painted-property rule reads (each
 *  border side on its own). */
async function look(page: Page) {
  return page.evaluate(() => {
    const a = document.querySelector('header a[href="/emergency-help"]')
    if (!a) return null
    const cs = getComputedStyle(a)
    const r = a.getBoundingClientRect()
    const h = document.querySelector('header')?.getBoundingClientRect()
    const side = (s: string) => ({ style: cs.getPropertyValue(`border-${s}-style`),
      width: cs.getPropertyValue(`border-${s}-width`), color: cs.getPropertyValue(`border-${s}-color`) })
    return { forced: matchMedia('(forced-colors: active)').matches,
      boxes: r.width > 0 && r.height > 0 && !!h && h.width > 0 && h.height > 0,
      visible: cs.visibility === 'visible' && cs.display !== 'none',
      focused: document.activeElement === a,
      rect: { x: r.left, y: r.top, w: r.width, h: r.height },
      scroll: { x: scrollX, y: scrollY },
      view: { w: document.documentElement.clientWidth, h: innerHeight },
      outline: { style: cs.outlineStyle, width: cs.outlineWidth, color: cs.outlineColor,
        offset: cs.outlineOffset },
      border: { top: side('top'), right: side('right'), bottom: side('bottom'), left: side('left') },
      decoration: { line: cs.textDecorationLine, style: cs.textDecorationStyle,
        color: cs.textDecorationColor, thickness: cs.textDecorationThickness },
      boxShadow: cs.boxShadow, backgroundColor: cs.backgroundColor, color: cs.color }
  })
}
type Look = NonNullable<Awaited<ReturnType<typeof look>>>

/** A computed colour's alpha: the value after `/`, else a legacy fourth comma
 *  value, else 1. Anything else is NaN, which is never above 0 (fails closed). */
const alpha = (c: string) => {
  const m = /^[a-z-]+\(([^()]*)\)$/i.exec(c.trim())
  if (!m) return NaN
  const [body, a] = m[1].split('/')
  const commas = body.split(',')
  return parseFloat(a ?? (commas.length === 4 ? commas[3] : '1'))
}
/** The shadows of a computed `box-shadow` list that paint, on a border box
 *  of `w` by `h`. Each needs a colour with alpha above 0. An outer shadow is
 *  drawn only outside the border box: its shape is the box moved by the
 *  offset (x, y) and grown by the spread s, and the blur b extends it by b.
 *  So it reaches outside the box exactly when s + b + max(|x|, |y|) > 0, and
 *  draws anything at all only while w + 2s > 0 and h + 2s > 0. An inset
 *  shadow is drawn inside the padding box, around the box moved and shrunk
 *  by s, so it paints when s > 0, b > 0 or an offset is not 0. Rounded
 *  corners are not modelled (the pixel rule still reads them). */
const shadowsPainting = (s: string, w: number, h: number) => s === 'none' ? []
  : s.split(/,(?![^(]*\))/).map((one) => one.trim()).filter((one) => {
    const colour = /[a-z-]+\([^()]*\)/i.exec(one)?.[0] ?? ''
    const [x = 0, y = 0, b = 0, sp = 0] = (one.replace(colour, '').match(/-?[0-9.]+px/g) ?? [])
      .map(parseFloat)
    if (!(alpha(colour) > 0)) return false
    if (/\binset\b/.test(one)) return sp > 0 || b > 0 || x !== 0 || y !== 0
    return w + 2 * sp > 0 && h + 2 * sp > 0 && sp + b + Math.max(Math.abs(x), Math.abs(y)) > 0
  })

/** What each property family PAINTS in one state, read from computed values;
 *  "nothing" unless it paints there. An outline paints only with a style
 *  other than `none`, a width above 0 and a colour whose alpha is above 0
 *  (its offset is part of what it paints). Each border side likewise, by its
 *  own style (not `none` or `hidden`), width and colour. A decoration paints
 *  only with a line other than `none` and a colour whose alpha is above 0. A
 *  box-shadow paints the shadows `shadowsPainting()` keeps. A background, and
 *  the text colour, paint only with an alpha above 0. Under emulated forced
 *  colours Chrome's computed colours do not track what it paints (measured:
 *  an always-on outline whose computed colour changes on focus while no
 *  pixel changes), so there this is the computed reading, not paint, and the
 *  pixel rule decides. */
function painted(l: Look): Record<string, string> {
  const o = l.outline
  const d = l.decoration
  const fam: Record<string, string> = {
    outline: o.style !== 'none' && parseFloat(o.width) > 0 && alpha(o.color) > 0
      ? `${o.style} ${o.width} ${o.color} offset ${o.offset}` : 'nothing',
    decoration: d.line !== 'none' && alpha(d.color) > 0
      ? `${d.line} ${d.style} ${d.color} ${d.thickness}` : 'nothing',
    boxShadow: shadowsPainting(l.boxShadow, l.rect.w, l.rect.h).join(', ') || 'nothing',
    backgroundColor: alpha(l.backgroundColor) > 0 ? l.backgroundColor : 'nothing',
    color: alpha(l.color) > 0 ? l.color : 'nothing',
  }
  for (const [k, b] of Object.entries(l.border)) {
    fam[`border-${k}`] = b.style !== 'none' && b.style !== 'hidden' && parseFloat(b.width) > 0
      && alpha(b.color) > 0 ? `${b.style} ${b.width} ${b.color}` : 'nothing'
  }
  return fam
}

/** THE PAINTED-PROPERTY RULE. A focus indicator is a CHANGE of what paints:
 *  the families whose painted value (`painted()`) in the focused look
 *  differs from its value in EVERY reference look given. `focusJudged()`
 *  gives two, the never-focused state and the state after focus left, so a
 *  family is credited only where that same family differs from both. So an
 *  outline that goes from `none` to a transparent colour changes nothing
 *  (nothing paints in either state), while a visible always-on outline that
 *  turns transparent on focus is a change (removing it paints). Any property
 *  outside these families never counts, so an indicator made only by one
 *  (`text-underline-offset`, `font-weight`, `transform`, a `::before` or
 *  `::after`, an ancestor's `:focus-within`) is refused: a false red, not a
 *  pass. */
function focusChange(focused: Look, refs: Look[]) {
  const f = painted(focused)
  const rs = refs.map(painted)
  return Object.keys(f).filter((k) => rs.every((r) => r[k] !== f[k]))
}

const STILL_MS = 300
type Shot = { png: string; x: number; y: number }
const offset = (page: Page) => page.evaluate(() => ({ x: scrollX, y: scrollY }))
/** The whole viewport, as PNG bytes in base64, with the page's scroll offset:
 *  `scrollX` and `scrollY` are read immediately before and immediately after
 *  the capture, and the two reads must agree (otherwise the page moved during
 *  the screenshot: a hard, named failure). */
async function shot(page: Page, leg: string): Promise<Shot> {
  const a = await offset(page)
  const png = (await page.screenshot()).toString('base64') as string
  const b = await offset(page)
  expect(b, `${leg} THE PAGE MOVED DURING A SCREENSHOT: offset ${a.x},${a.y} before the capture `
    + `and ${b.x},${b.y} after it`).toEqual(a)
  return { png, ...a }
}

/** One state's two screenshots for THE PIXEL RULE, `STILL_MS` apart, each
 *  with its offset, taken with the pointer resting on `at` (`focusJudged()`
 *  passes the one `restPoint()` it read at O, off the banner's link). Every
 *  state `focusJudged()` compares is such a pair, and the pair must agree. */
async function stillShots(page: Page, leg: string, at: { x: number; y: number }) {
  await page.mouse.move(at.x, at.y)
  const first = await shot(page, leg)
  await page.waitForTimeout(STILL_MS)
  return [first, await shot(page, leg)] as const
}

/** Waits, bounded, until no animation is running that can repaint the
 *  banner's link: one whose target is the link, an element inside it, an
 *  element that contains it (up to the root `<html>`), or a pseudo-element
 *  of any of those (a CSS transition to or from its focused style, and an
 *  ancestor's `:focus-within` animation, included). They are read from
 *  `document.getAnimations()`, which lists a pseudo-element's animations
 *  with its element as the effect's target, and filtered by that target.
 *  An animation in its delay phase counts: its `playState` is `running`
 *  then. Any still running after 4 s fails by name, with how many and their
 *  targets' tag names: a false red where the indicator shows. NOT WAITED
 *  FOR: an animation on an element that neither contains the link nor lies
 *  inside it, and a style a script's timer changes. `focusJudged()` calls it
 *  before each of its four states (the scout's Tab needs none). Returns how
 *  long it waited, in ms, and how many animations were running when it
 *  began. */
async function linkStill(page: Page, leg: string, state: string) {
  const r = await page.evaluate(async () => {
    const a = document.querySelector('header a[href="/emergency-help"]')
    const on = () => document.getAnimations().filter((x) => {
      const t = x.effect instanceof KeyframeEffect ? x.effect.target : null
      return x.playState === 'running' && !!a && !!t && (a.contains(t) || t.contains(a))
    })
    const began = on().length
    const t0 = performance.now()
    while (on().length > 0 && performance.now() - t0 < 4000) await new Promise((res) => setTimeout(res, 25))
    const left = on().map((x) => ((x.effect as KeyframeEffect).target as Element).tagName.toLowerCase())
    return { began, running: left.length, on: left, waited: Math.round(performance.now() - t0) }
  })
  expect(r.running, `${leg} THE LINK IS STILL ANIMATING: ${r.running} animation(s) that can repaint the `
    + `emergency link (targets ${r.on.join(', ') || 'none'}: the link, an element inside it or containing it, `
    + `or a pseudo-element of one) still running after 4 s, so the ${state} state cannot be judged`).toBe(0)
  return { waited: r.waited, began: r.began }
}

/** The clip states are compared in: the union of the link's border boxes in
 *  the looks given (each read at one scroll offset), grown by a margin
 *  derived from every given look's values (an outline's width plus its
 *  offset where positive; a box-shadow's largest offset plus its blur plus
 *  its spread where positive; 1 px more for edges that fall between
 *  pixels), clamped to the viewport. `focusJudged()` builds one from the
 *  three looks each rule compares (N, A and the focused state), and one
 *  from all four states for their stillness pairs. Nothing else is in the
 *  margin: an indicator drawn
 *  outside it (an underline far below the text, a pseudo-element) is
 *  refused by the pixel rule, a false red. */
function clipOf(...ls: Look[]) {
  const ext = (l: Look) => Math.max(
    l.outline.style === 'none' ? 0 : parseFloat(l.outline.width) + Math.max(0, parseFloat(l.outline.offset)),
    ...(l.boxShadow === 'none' ? [0] : l.boxShadow.split(/,(?![^(]*\))/).map((one) => {
      const [x = 0, y = 0, b = 0, sp = 0] = (one.replace(/[a-z-]+\([^()]*\)/i, '')
        .match(/-?[0-9.]+px/g) ?? []).map(parseFloat)
      return Math.max(Math.abs(x), Math.abs(y)) + b + Math.max(0, sp)
    })))
  const m = Math.ceil(Math.max(...ls.map(ext))) + 1
  const x0 = Math.max(0, Math.floor(Math.min(...ls.map((l) => l.rect.x)) - m))
  const y0 = Math.max(0, Math.floor(Math.min(...ls.map((l) => l.rect.y)) - m))
  const x1 = Math.min(...ls.map((l) => l.view.w), Math.ceil(Math.max(...ls.map((l) => l.rect.x + l.rect.w)) + m))
  const y1 = Math.min(...ls.map((l) => l.view.h), Math.ceil(Math.max(...ls.map((l) => l.rect.y + l.rect.h)) + m))
  return { x: x0, y: y0, w: Math.max(0, x1 - x0), h: Math.max(0, y1 - y0) }
}

/** Inside a clip, the pixels of screenshot `a` that differ from EVERY
 *  screenshot of `refs` (`every`; with one reference, simply the pixels
 *  that differ, as the stillness pairs use it), and the count against each
 *  reference alone (`each`), every screenshot decoded once by an in-page
 *  canvas (no image library). A clip with no pixel in it returns -1 for
 *  every count, which no assertion accepts. */
async function differing(page: Page, a: string, refs: string[], clip: ReturnType<typeof clipOf>) {
  if (clip.w === 0 || clip.h === 0) return { every: -1, each: refs.map(() => -1) }
  return page.evaluate(async ([pa, prs, c]) => {
    const read = async (s: string) => {
      const img = new Image()
      img.src = `data:image/png;base64,${s}`
      await img.decode()
      const cv = document.createElement('canvas')
      cv.width = img.naturalWidth
      cv.height = img.naturalHeight
      const g = cv.getContext('2d') as CanvasRenderingContext2D
      g.drawImage(img, 0, 0)
      const k = img.naturalWidth / document.documentElement.clientWidth // device pixels per CSS px
      return g.getImageData(Math.round(c.x * k), Math.round(c.y * k), Math.round(c.w * k),
        Math.round(c.h * k)).data
    }
    const da = await read(pa)
    const ds: Uint8ClampedArray[] = []
    for (const p of prs) ds.push(await read(p))
    const each = ds.map(() => 0)
    let every = 0
    for (let i = 0; i < da.length; i += 4) {
      let all = ds.length > 0
      ds.forEach((db, j) => {
        if (da[i] !== db[i] || da[i + 1] !== db[i + 1] || da[i + 2] !== db[i + 2] || da[i + 3] !== db[i + 3]) each[j]++
        else all = false
      })
      if (all) every++
    }
    return { every, each }
  }, [a, refs, clip] as const)
}

/** The scout, run and closed BEFORE the judged page is opened, so that no
 *  other page's load lies between the judged page's load and its first Tab.
 *  `again()` (the leg's `open()` with the judged page's own arguments) opens
 *  a fresh context; it gets `inputs` (what the leg gives the judged page
 *  before its Tab, as a function of a page: L2 `reach()`, L4(d) nothing);
 *  its pointer rests on a `restPoint()`; Tab is sent through `settle()`; its
 *  offset is O. Then `after`, if given, runs on the scout (L2: the
 *  first-focus assertion and Enter on the first focus by Tab). The scout is
 *  closed on every path (`finally`), and none of its states is compared.
 *  Returns O, which `focusJudged()` takes. */
async function scoutO(leg: string, again: () => ReturnType<typeof open>,
                      inputs: (p: Page) => Promise<unknown>, after?: (p: Page) => Promise<unknown>) {
  const scout = await again()
  try {
    await inputs(scout.page)
    const sp = await restPoint(scout.page)
    await scout.page.mouse.move(sp.x, sp.y)
    await settle(scout.page, `${leg} SCOUT`, () => scout.page.keyboard.press('Tab'))
    const o = await offset(scout.page)
    if (after) await after(scout.page)
    return o
  } finally { await scout.done() }
}

/** Enter on the element that holds focus now (L2: the banner's link), and
 *  its landing: on the scout's first focus by Tab (`label` `L2 Enter on the
 *  first focus by Tab`, `soft`, so a page that breaks Enter there still has
 *  every other judgment of the leg reported) and on the judged page's
 *  re-focus F2 (`label` `L2 Enter`, hard). It watches the focused element
 *  for `data-transitioning`, presses Enter, and requires, each within 10 s,
 *  that the attribute was set (measured at main on /emergency-help: Enter
 *  adds no history entry and keeps the router's state key, but TanStack's
 *  `Link` sets `data-transitioning` on itself while the router navigates,
 *  then clears it; a link whose activation is cancelled never sets it), then
 *  that the URL's path is /emergency-help and the page's h1 is the emergency
 *  page's (its own target included, where the URL already matches). The
 *  landing is read once, so a later navigation away is not seen. */
async function enterActs(page: Page, label: string, soft: boolean) {
  const check = soft ? expect.soft : expect
  await page.evaluate(() => {
    const w = window as unknown as { entered?: boolean }
    const a = document.activeElement as Element
    w.entered = false
    new MutationObserver(() => { if (a.getAttribute('data-transitioning')) w.entered = true })
      .observe(a, { attributes: true, attributeFilter: ['data-transitioning'] })
  })
  await page.keyboard.press('Enter')
  const entered = await page.waitForFunction(() =>
    (window as unknown as { entered?: boolean }).entered === true, null, { timeout: 10_000 })
    .then(() => true, () => false)
  check(entered, `${label} starts a router navigation (the link is marked `
    + 'data-transitioning)').toBe(true)
  const landed = await page.waitForURL((u) => u.pathname === '/emergency-help', { timeout: 10_000 })
    .then(() => page.waitForSelector('main h1', { timeout: 10_000 })).then(() => true, () => false)
  check(landed ? await h1s(page) : `no landing within 10 s: path ${new URL(page.url()).pathname}`,
    `${label} lands on /emergency-help`).toEqual([EMERGENCY_H1])
  return { entered, landed }
}

/** Both rules, for the first focus and for a re-focus by a key press, each
 *  against the judged page's own never-focused state and its state after
 *  focus left at once. The caller passes O (from `scoutO()`, whose scout was
 *  closed before the judged page was opened) and `onTab` (its own checks of
 *  the first Tab, run on the judged page right after it, before the rules).
 *  In order:
 *   - N: the judged page, never focused, brought to O by `scrollTo` through
 *     `settle()` (no scroll where it already rests at O), its offset
 *     asserted equal to O; the pointer then rests on a `restPoint()` read
 *     at O, the one point every state uses;
 *   - the judged page's Tab, through `settle()`, then `onTab`; its offset
 *     must still be O and the banner's link must be the active element;
 *   - F1, the first focus; then Shift+Tab through `settle()`: the offset
 *     must still be O and no element may be focused; A, the state after
 *     focus left; then Tab through `settle()`: the link must be the active
 *     element, match `:focus-visible` and the offset be O; F2, the re-focus.
 *     Each state is taken once `linkStill()` returns, as a look and a
 *     `stillShots()` pair. A `focusin` log kept from before the judged
 *     page's Tab must name only the link, twice: no other element took focus.
 *  Then, hard and by name: the link is present in every state; every
 *  offset of every look and screenshot is O; the clip of the four looks
 *  holds a pixel inside the viewport (else the link is off the viewport);
 *  each state's pair agrees in that clip (the stillness control, never
 *  repeated until still). Then, for F1 and for F2, each rule in the clip of
 *  N's, A's and that state's looks: the painted-property rule credits only
 *  a family whose painted value differs from N's AND from A's
 *  (`focusChange()` with both), the pixel rule only pixels where the
 *  focused screenshot differs from N's AND from A's (`differing()` with
 *  both). Each is soft, so that every one reports, and each message names
 *  the focused state, what it credits, the count against each reference
 *  alone, and every offset. No rule judges whether the change is visible
 *  enough (contrast, area).
 *  The keys, measured in the installed Chrome 156.0.8078.73 at main's
 *  product bytes, on / and /emergency-help at 320 and 1,440 (no `reach()`):
 *  after Tab focused the link and `blur()` removed focus, Tab focused
 *  another element (a second /emergency-help link on /, the / link on
 *  /emergency-help) and Shift+Tab focused none; from the focused link,
 *  Shift+Tab left no element focused (`document.activeElement` the body)
 *  and Tab then focused the link again, `:focus-visible`, the `focusin`
 *  log naming only the link, the offset 0,0 throughout. So focus leaves by
 *  Shift+Tab, not `blur()`, and the re-focus is that Tab. */
type State = { name: string; look: Look | null; shots: readonly [Shot, Shot] }
const LINK = 'header a[href="/emergency-help"]'
async function focusJudged(page: Page, leg: string, o: { x: number; y: number },
                           onTab: () => Promise<unknown>) {
  const at = (s: { x: number; y: number }) => `${s.x},${s.y}`
  const from = await offset(page)
  if (from.x !== o.x || from.y !== o.y) {
    await settle(page, `${leg} NEVER FOCUSED`, () =>
      page.evaluate(([x, y]) => scrollTo(x, y), [o.x, o.y] as const))
  }
  const got = await offset(page)
  expect(got, `${leg} THE PAGE CANNOT BE BROUGHT TO THE OFFSET TAB FOCUSES AT: the scout's Tab rests at `
    + `${at(o)}, the judged page scrolled there rests at ${at(got)}, so the never-focused state cannot `
    + 'be taken at that offset').toEqual(o)
  const rest = await restPoint(page)
  const waited: Record<string, { waited: number; began: number }> = {}
  const take = async (name: string): Promise<State> => {
    await page.mouse.move(rest.x, rest.y)
    waited[name] = await linkStill(page, leg, name)
    return { name, look: await look(page), shots: await stillShots(page, leg, rest) }
  }
  const focus = () => page.evaluate((sel) => {
    const e = document.activeElement
    return { link: !!e && e === document.querySelector(sel),
      focusVisible: !!e && e === document.querySelector(sel) && e.matches(':focus-visible'),
      none: !e || e === document.body, x: scrollX, y: scrollY }
  }, LINK)
  const n = await take('never-focused')
  await page.evaluate((sel) => {
    const w = window as unknown as { focusLog: string[] }
    w.focusLog = []
    addEventListener('focusin', (e) => {
      const t = e.target as Element
      w.focusLog.push(t === document.querySelector(sel) ? 'the emergency link'
        : `${t.tagName}${t.getAttribute?.('href') ? ` href=${t.getAttribute('href')}` : ''}`)
    }, true)
  }, LINK)
  await settle(page, `${leg} FOCUS`, () => page.keyboard.press('Tab'))
  await onTab()
  const tab = await focus()
  expect(tab, `${leg} TAB MOVED THE PAGE FROM THE NEVER-FOCUSED OFFSET, or did not give the emergency link :focus-visible focus: `
    + `never focused at ${at(o)}, after Tab at ${at(tab)}`).toEqual({ link: true, focusVisible: true,
    none: false, ...o })
  const f1 = await take('first-focus')
  await settle(page, `${leg} FOCUS LEAVES`, () => page.keyboard.press('Shift+Tab'))
  const left = await focus()
  expect(left, `${leg} THE PAGE MOVED WHEN FOCUS WAS REMOVED, or an element kept focus: after Shift+Tab `
    + `at ${at(left)}, focused at ${at(o)}`).toEqual({ link: false, focusVisible: false, none: true, ...o })
  const a = await take('after-focus-left')
  await settle(page, `${leg} RE-FOCUS`, () => page.keyboard.press('Tab'))
  const back = await focus()
  expect(back, `${leg} THE RE-FOCUS BY TAB DID NOT GIVE THE EMERGENCY LINK KEYBOARD FOCUS AT THE OFFSET IT `
    + `WAS JUDGED AT: after Tab at ${at(back)}, judged at ${at(o)}`).toEqual({ link: true, focusVisible: true,
    none: false, ...o })
  const f2 = await take('re-focus')
  const log = await page.evaluate(() => (window as unknown as { focusLog: string[] }).focusLog)
  expect(log, `${leg} ANOTHER ELEMENT TOOK FOCUS between the judged page's first Tab and the re-focus `
    + '(focusin targets, in order), so the states are not those of the link alone')
    .toEqual(['the emergency link', 'the emergency link'])
  const states = [n, f1, a, f2]
  expect(states.filter((s) => !s.look).map((s) => s.name),
    `${leg} THE EMERGENCY LINK IS ABSENT in the states named, so no comparison is made`).toEqual([])
  const L = (s: State) => s.look as Look
  const offsets = `O ${at(o)} (judged page before its scroll ${at(from)}); ` + states.map((s) =>
    `${s.name} pair at ${at(s.shots[0])} and ${at(s.shots[1])}, look at ${at(L(s).scroll)}`).join('; ')
  const all = [o, ...states.flatMap((s) => [s.shots[0], s.shots[1], L(s).scroll])].map(at)
  expect(new Set(all).size, `${leg} NOT ONE SCROLL OFFSET: ${offsets}, so no comparison is made`).toBe(1)
  const clip = clipOf(L(n), L(f1), L(a), L(f2))
  expect(clip.w * clip.h, `${leg} THE LINK IS OFF THE VIEWPORT: its clip ${JSON.stringify(clip)} `
    + `at offset ${at(o)} holds no pixel inside the viewport, so no screenshot can show its focus change`)
    .toBeGreaterThan(0)
  const moved: Record<string, number> = {}
  for (const s of states) {
    moved[s.name] = (await differing(page, s.shots[0].png, [s.shots[1].png], clip)).every
    expect(moved[s.name], `${leg} THE PAGE IS NOT STILL: two ${s.name} screenshots ${STILL_MS} ms apart `
      + `differ in ${moved[s.name]} pixels of the clip ${JSON.stringify(clip)} (${offsets}), so the focus `
      + 'change cannot be judged').toBe(0)
  }
  const credited: Record<string, { families: string[]; pixels: number; alone: Record<string, unknown> }> = {}
  for (const [x, which] of [[f1, 'the first focus by Tab'],
    [f2, 'the re-focus by a key press (Tab, after focus left by Shift+Tab)']] as const) {
    const c = clipOf(L(n), L(a), L(x))
    const families = focusChange(L(x), [L(n), L(a)])
    const vsN = focusChange(L(x), [L(n)])
    const vsA = focusChange(L(x), [L(a)])
    const px = await differing(page, x.shots[0].png, [n.shots[0].png, a.shots[0].png], c)
    credited[x.name] = { families, pixels: px.every,
      alone: { neverFamilies: vsN, leftFamilies: vsA, neverPixels: px.each[0], leftPixels: px.each[1] } }
    const said = `${which}, required against the never-focused state and the state after focus left at `
      + `once; families credited (differing from both): ${families.join(', ') || 'none'} (from the `
      + `never-focused state alone: ${vsN.join(', ') || 'none'}; from the state after focus left alone: `
      + `${vsA.join(', ') || 'none'}); pixels credited (differing from both) in the clip ${JSON.stringify(c)}: `
      + `${px.every} (from the never-focused state alone: ${px.each[0]}; from the state after focus left `
      + `alone: ${px.each[1]}) (${offsets})`
    expect.soft(families.length, `${leg} the focused emergency link differs from the unfocused link in `
      + `what it paints (the painted-property rule), for ${said}`).toBeGreaterThan(0)
    expect.soft(px.every, `${leg} the focused emergency link differs from the unfocused link in its `
      + `pixels (the pixel rule), for ${said}`).toBeGreaterThan(0)
  }
  return { o, from, offsets: all, moved, credited, waited, clip }
}

const distress = (route: string) => route === '/emergency-help' || route === STRANDED
const everyRoute = () => [...census, STRANDED]

describe('L5 automated — the browser launches, or the witness fails by name', () => {
  it(`L5 automated: Chrome (channel '${CHANNEL}') launches and serves the build, `
     + `never a skip (${NO_BACKEND})`, async () => {
    const e = await env()
    expect(e.browser.version()).toMatch(/^[0-9]+\./)
    expect(census).not.toContain(STRANDED)
  }, 3 * T)
})

// Reflow, as this file measures it: no horizontal scroll of the document at
// 320, and `layout()`'s content-loss refusals over `header` and `main` at
// every width (no content cut by its own box or a clipping ancestor, none
// taller than a box that does not scroll vertically, no visible overflow
// beyond the padding box of the nearest ancestor whose display is neither
// `inline` nor `contents`, or onto an element sibling, no box off the
// viewport horizontally or above the
// document's top, none in the flow below the measured scroll reach, no box
// of computed fixed position off the viewport; what it cannot see is listed
// at `layout()`).
describe('L1 automated — full-page axe, identity and reflow on the distress pages', () => {
  for (const route of ['/emergency-help', STRANDED]) {
    for (const width of [320, 768, 1440]) {
      it(`L1 automated: ${route} @${width}px, axe at document scope, best-practice `
         + `included; no content loss in header and main, as layout() measures it (${NO_BACKEND})`,
         async () => {
        const { page, done } = await open(route, width)
        try {
          await identity(page, route)
          judge(await scan(page, `${route} @${width}`, false), route, width, 'baseline')
          const m = await layout(page, ['header', 'main'])
          if (width === 320) {
            expect(m.scrollWidth, `L1 reflow ${route} @320`).toBeLessThanOrEqual(m.clientWidth)
          }
          expect(m.out, `L1 reflow ${route} @${width}: content loss in header or main`).toEqual([])
        } finally { await done() }
      }, T)
    }
  }
})

describe('L2 automated — the standing safety line on every route', () => {
  it('L2 automated: census tripwire, read from router.routesById', () => {
    expect(census.length).toBeGreaterThanOrEqual(3)
    for (const p of ['/', '/console', '/emergency-help']) expect(census).toContain(p)
  })
  for (const route of everyRoute()) {
    for (const width of [320, 768, 1440]) {
      it(`L2 automated: ${route} @${width}px, banner landmark, no content loss in the banner `
         + 'as layout() measures it, first Tab stop, focusing the link changes what a property '
         + 'family paints and changes pixels around it, at the first focus by Tab and at a re-focus by a '
         + 'key press, each time against the never-focused state and the state after focus leaves at once, '
         + 'every state still and at one scroll offset, Enter on the first focus by Tab and on the '
         + 're-focus starts a router navigation and lands on /emergency-help, banner-scoped axe '
         + `(${NO_BACKEND})`,
         async () => {
        // The scout runs and is closed BEFORE this page is opened
        // (`scoutO()`). It gets `reach()`, the input `layout()` gives this
        // page before its Tab. Its own first focus by Tab must be the
        // banner's link with `:focus-visible` (hard, by name), and Enter is
        // judged there (`enterActs()`, soft): Enter acts on the first focus
        // by Tab here and on the re-focus F2 below.
        const o = await scoutO('L2 (normal colours)', () => open(route, width), reach, async (sp) => {
          const first = await sp.evaluate((sel) => {
            const e = document.activeElement
            return { link: !!e && e === document.querySelector(sel),
              focusVisible: !!e && e === document.querySelector(sel) && e.matches(':focus-visible'),
              active: e ? `${e.tagName}${e.getAttribute('href') ? ` href=${e.getAttribute('href')}` : ''}` : 'none' }
          }, LINK)
          expect(first, `L2 THE SCOUT'S FIRST TAB DID NOT GIVE THE EMERGENCY LINK :focus-visible FOCUS, so Enter `
            + `on the first focus by Tab cannot be judged: the active element is ${first.active}`)
            .toEqual({ link: true, focusVisible: true, active: 'A href=/emergency-help' })
          await enterActs(sp, 'L2 Enter on the first focus by Tab', true)
        })
        const { page, done } = await open(route, width)
        try {
          await identity(page, route)
          const b = await page.evaluate(() => {
            const h = document.querySelector('header')
            return h && { text: h.textContent ?? '',
              demotedBy: h.parentElement?.closest('section,article,aside,nav,main')?.tagName ?? null }
          })
          expect(b, 'L2 banner exists').not.toBeNull()
          expect(b?.demotedBy ?? null, 'L2 banner not demoted').toBeNull()
          // Read from `textContent`: a number hidden by `font-size: 0`,
          // colour, `clip-path` or `visibility` still passes these two.
          expect(b?.text).toContain('911')
          expect(b?.text).toContain(CAMPUS_SAFETY)
          judge(await scan(page, `banner ${route} @${width}`, true), route, width, 'banner')
          expect((await layout(page, ['header'])).out,
                 `L2 banner content loss, ${route} @${width}`).toEqual([])
          // The scout, closed before this page was opened, and this page both
          // got `reach()` (which `layout()` just gave this page) before their
          // Tab; between this page's load and its first Tab lie identity, the
          // banner checks, the banner-scoped axe scan, `layout()` with
          // `reach()`, then `focusJudged()`'s offset read, rest point and N
          // (the header's WHEN AFTER LOAD paragraph: its times and its limit).
          // The first-Tab-stop check runs on this page's own first Tab,
          // before the rules.
          await focusJudged(page, 'L2 (normal colours)', o, async () => {
            const first = await page.evaluate(() => {
              const a = document.activeElement
              return { tag: a?.tagName ?? null, href: a?.getAttribute('href') ?? null,
                       inBanner: !!a && a.closest('header') === document.querySelector('header') }
            })
            expect(first, 'L2 first Tab stop is the banner <a href>')
              .toEqual({ tag: 'A', href: '/emergency-help', inBanner: true })
          })
          // Enter acts on the first focus by Tab (the scout's, above, soft)
          // and here on F2's focus: the re-focus a Tab key press gave the
          // link after focus left by Shift+Tab, at the offset it was judged
          // at, never a script's `focus()`; both through `enterActs()`, here
          // hard. Enter must act on every route, its own target included,
          // where the URL already matches. The landing (URL and h1) is read
          // once, so a later navigation away is not seen.
          await enterActs(page, 'L2 Enter', false)
        } finally { await done() }
      }, T)
    }
  }
})

describe('L3 automated — incomplete is never a pass', () => {
  it('L3 automated: every judged row has a non-empty reason that does not say "unknown", '
     + 'and a non-empty judge (whether a reason was measured is a door\'s judgment)', () => {
    for (const j of INCOMPLETE_JUDGED) {
      expect(j.reason.trim().length).toBeGreaterThan(0)
      expect(j.reason).not.toMatch(/unknown/i)
      expect(j.judgedBy.trim().length).toBeGreaterThan(0)
    }
  })
})

describe('L4 — the profiles at 320px (automated injection and emulation; no native credit)', () => {
  const profiles: [string, string, string][] = [
    ['a', 'text spacing (WCAG 1.4.12, P5 values) INJECTED CSS, automated', SPACING],
    ['b', '200% root font-size, INJECTED CSS, not browser text-only zoom; emulation', TEXT_200],
  ]
  for (const route of everyRoute()) {
    const scopes = distress(route) ? ['header', 'main'] : ['header']
    for (const [leg, label, css] of profiles) {
      it(`L4(${leg}) ${label}: ${route} @320, no content loss in ${scopes.join(' and ')} as `
         + `layout() measures it${distress(route) ? ', no horizontal scroll' : ''} (${NO_BACKEND})`,
         async () => {
        const { page, done } = await open(route, 320, undefined, css)
        try {
          await identity(page, route)
          const m = await layout(page, scopes)
          expect(m.out, `L4(${leg}) content loss, ${route}`).toEqual([])
          if (distress(route)) {
            expect(m.scrollWidth, `L4(${leg}) horizontal scroll, ${route}`)
              .toBeLessThanOrEqual(m.clientWidth)
          }
        } finally { await done() }
      }, T)
    }
    it(`L4(c) reduced motion, emulated (earns no P4 credit): ${route} @320, no animation or `
       + 'transition duration above 0, no running Web Animation, and no box rect or transform '
       + 'that changes between two samples 350 ms apart, in the banner'
       + `${distress(route) ? ' or main' : ''} (${NO_BACKEND})`, async () => {
      const { page, done } = await open(route, 320, { reducedMotion: 'reduce' })
      try {
        const r = await page.evaluate(async (d) => {
          // The banner is the FIRST <header>; /console's own masthead is not it.
          const h = document.querySelector('header')
          const band = h ? [h, ...h.querySelectorAll('*')] : []
          const m = d ? document.querySelector('main') : null
          const els: Element[] = [...band, ...(m ? [m, ...m.querySelectorAll('*')] : [])]
          // A duration that does not parse to a finite number (e.g. `auto`)
          // counts as moving: it is never read as 0.
          const secs = (v: string) => Math.max(...v.split(',').map((x) => {
            const n = parseFloat(x) * (x.trim().endsWith('ms') ? 0.001 : 1)
            return Number.isFinite(n) ? n : Infinity }))
          const name = (el: Element) => `${el.tagName}${[...el.classList].map((c) => `.${c}`).join('')}`
          // Motion of a box, measured: every element's box rect and computed
          // `transform`, sampled twice 350 ms apart, so a script loop that
          // moves a box shows here though no animation exists. Not seen: a
          // box back in the same place at both samples; motion that moves no
          // box rect or transform (a background position, an animated image,
          // a canvas or video, a colour or opacity change, a pseudo-element);
          // motion that ends before the first sample, taken after the load,
          // the `main` wait and axe's injection.
          const sample = () => els.map((el) => {
            const b = el.getBoundingClientRect()
            return `${b.left},${b.top},${b.width},${b.height} ${getComputedStyle(el).transform}`
          })
          const s0 = sample()
          await new Promise((res) => setTimeout(res, 350))
          const s1 = sample()
          return {
            matches: matchMedia('(prefers-reduced-motion: reduce)').matches,
            sampled: els.length,
            moved: els.filter((_, i) => s0[i] !== s1[i]).map(name),
            moving: els.filter((el) => { const cs = getComputedStyle(el)
              return secs(cs.animationDuration) > 0 || secs(cs.transitionDuration) > 0 })
              .map((el) => el.tagName),
            // Web Animations (CSS animations and transitions included):
            // every running animation whose target is here.
            running: document.getAnimations().filter((a) => a.playState === 'running'
              && a.effect instanceof KeyframeEffect && !!a.effect.target
              && els.includes(a.effect.target)).map((a) =>
              name((a.effect as KeyframeEffect).target as Element)),
            // The banner only: hidden content in `main` is not read here.
            hidden: band.filter((el) => {
              const cs = getComputedStyle(el)
              return cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0' })
              .map((el) => el.tagName),
          }
        }, distress(route))
        const { sampled, ...motion } = r
        expect(sampled, `L4(c) elements sampled, ${route}`).toBeGreaterThan(0)
        expect(motion, `L4(c) motion under reduced motion, ${route}`)
          .toEqual({ matches: true, moved: [], moving: [], running: [], hidden: [] })
      } finally { await done() }
    }, T)
    it(`L4(d) forced colours, emulated; earns no ruling-308 P3/P6 credit: ${route} @320, `
       + 'focusing the emergency link changes what a property family paints and changes pixels '
       + 'around it, at the first focus by Tab and at a re-focus by a key press, each time against the '
       + 'never-focused state and the state after focus leaves at once, every state still and at one '
       + 'scroll offset; changed pixels are required, whether the change is visible '
       + `enough is never judged (NOT colour-contrast) (${NO_BACKEND})`, async () => {
      // No input precedes this leg's Tab, so the scout gets none either; it
      // runs and is closed BEFORE this page is opened (`scoutO()`).
      const o = await scoutO('L4(d) (forced colours)', () => open(route, 320, { forcedColors: 'active' }),
        async () => undefined)
      const { page, done } = await open(route, 320, { forcedColors: 'active' })
      try {
        const before = await look(page)
        expect(before && { forced: before.forced, boxes: before.boxes, visible: before.visible })
          .toEqual({ forced: true, boxes: true, visible: true })
        // Between this page's load and its first Tab lie only the look
        // above and its check, then `focusJudged()`'s offset read, rest
        // point and N (the header's WHEN AFTER LOAD paragraph: its times and
        // its limit).
        await focusJudged(page, 'L4(d) (forced colours)', o, async () => {
            const after = await look(page)
            expect(after?.focused, 'L4(d) the emergency link takes keyboard focus').toBe(true)
          })
      } finally { await done() }
    }, T)
  }
})
