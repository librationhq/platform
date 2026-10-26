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
// leaves the parent's padding box or meets a sibling's box), content taller
// than a box that does not scroll vertically, a box that leaves the viewport
// horizontally or lies above the document's top, and a box cut by a clipping
// ancestor. Allowed by design: content reached by vertical scrolling (the
// document's, or a scroll container's), and a visible overflow into the
// parent's padding that meets no sibling. It cannot see content hidden by
// `clip-path` or `clip`, a transform, `opacity`, colour or `font-size: 0`;
// text cut inside an inline box; text that overflows toward its box's start
// edge (`scrollWidth` does not count it); overlap between boxes that each fit
// their own box, or an overflow onto an element that is not a sibling;
// anything outside those scopes. In L1 and L2 the axe and L3 assertions are
// soft (`expect.soft`): each still fails its test, and `layout()` still runs
// after them, so its own refusal is reported beside theirs.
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
 *         the parent's padding box, and content past the box's own edge
 *         that meets the border box of any element sibling with a non-empty
 *         box (text painted over another box; the rules and the measured
 *         cause are beside the code);
 *   (ii)  content taller than its box, `scrollHeight > clientHeight + 1`,
 *         unless `overflow-y` is auto or scroll;
 *   and for each element with a non-empty box:
 *   (iii) a box that leaves the viewport horizontally, or whose top lies
 *         above the document's top (`top + scrollY < -0.5`: no scrolling
 *         reaches it);
 *   (iv)  a box cut by a clipping ancestor: horizontally by any ancestor whose
 *         `overflow-x` is not `visible`, vertically by any whose `overflow-y`
 *         is hidden or clip.
 *  A focusable control keeps round 1's stricter rule: an empty box fails, and
 *  so does a box cut on any side by any ancestor whose overflow is not
 *  `visible`. ALLOWED BY DESIGN: content reachable by vertical scrolling (the
 *  document's, or a scroll container's: the reading direction), and a
 *  visible overflow into the parent's padding that meets no sibling. CANNOT
 *  SEE: content hidden by `clip-path` or `clip`, a transform, `opacity`,
 *  colour or `font-size: 0`; text cut inside an inline box (inline boxes
 *  report no scroll size); text that overflows toward its box's start edge
 *  (`scrollWidth` does not count it); two boxes that each fit their own box
 *  but overlap each other; an overflow onto an element that is not a
 *  sibling; anything outside the scopes it is given. */
async function layout(page: Page, scopes: string[]) {
  return page.evaluate((sels) => {
    const out: string[] = []
    const examined: Record<string, number> = {}
    const de = document.documentElement
    const vw = de.clientWidth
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
        // leaves its PARENT's padding box, and where the content past its own
        // edge meets an element sibling's border box. Overflow that stays in
        // the parent's padding and meets no sibling hides and overlaps
        // nothing. Measured at main: under 200% at 320, `/emergency-help`'s
        // h1 has one word 271 px wide in a 240 px box, drawn inside `main`'s
        // 40 px right padding and the viewport, beside no sibling. (A visible
        // `overflow-x` computes with a visible `overflow-y`, so any vertical
        // overflow of such a box is refused by (ii) whatever it meets.)
        const p = el.parentElement
        const visibleX = el !== sc && cs.overflowX === 'visible' && !!p
        const wide = !visibleX || !p
          ? el.scrollWidth > el.clientWidth + (el === sc ? 0 : 1)
          : r.left + el.clientLeft + el.scrollWidth
            > p.getBoundingClientRect().left + p.clientLeft + p.clientWidth + 1
        if (wide) out.push(`${name}: content wider than its box, `
          + `scrollWidth ${el.scrollWidth} > clientWidth ${el.clientWidth}, overflow-x ${cs.overflowX}`)
        if (visibleX && p && el.scrollWidth > el.clientWidth + 1) {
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
    return { out, examined, scrollWidth: de.scrollWidth, clientWidth: de.clientWidth }
  }, scopes)
}

/** The banner's emergency link, as it renders: its box, its visibility, and
 *  the computed properties a focus indicator can change. */
async function look(page: Page) {
  return page.evaluate(() => {
    const a = document.querySelector('header a[href="/emergency-help"]')
    if (!a) return null
    const cs = getComputedStyle(a)
    const r = a.getBoundingClientRect()
    const h = document.querySelector('header')?.getBoundingClientRect()
    return { forced: matchMedia('(forced-colors: active)').matches,
      boxes: r.width > 0 && r.height > 0 && !!h && h.width > 0 && h.height > 0,
      visible: cs.visibility === 'visible' && cs.display !== 'none',
      focused: document.activeElement === a,
      outline: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0,
      border: cs.borderStyle.split(' ').some((s) => s !== 'none')
        && cs.borderWidth.split(' ').some((w) => parseFloat(w) > 0),
      decoration: cs.textDecorationLine !== 'none',
      props: { outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth,
        outlineColor: cs.outlineColor, outlineOffset: cs.outlineOffset,
        borderStyle: cs.borderStyle, borderWidth: cs.borderWidth, borderColor: cs.borderColor,
        textDecorationLine: cs.textDecorationLine, textDecorationStyle: cs.textDecorationStyle,
        textDecorationColor: cs.textDecorationColor,
        textDecorationThickness: cs.textDecorationThickness,
        backgroundColor: cs.backgroundColor, boxShadow: cs.boxShadow, color: cs.color } }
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
/** Whether a computed `box-shadow` paints: some shadow in its list has a
 *  colour with alpha above 0 and a non-zero offset, blur or spread. */
const shadowPaints = (s: string) => s !== 'none' && s.split(/,(?![^(]*\))/).some((one) => {
  const colour = /[a-z-]+\([^()]*\)/i.exec(one)?.[0] ?? ''
  const lengths = one.replace(colour, '').match(/-?[0-9.]+px/g) ?? []
  return alpha(colour) > 0 && lengths.some((l) => parseFloat(l) !== 0)
})

/** A focus indicator is a CHANGE of state: the properties that differ between
 *  the unfocused and the focused link and paint when focused. An outline
 *  counts only if, focused, its style is not `none` and its width is above 0;
 *  a border likewise; a decoration only if its line is not `none`. A
 *  background change counts only if one of the two colours has an alpha
 *  above 0 (two transparent colours paint the same nothing); a box-shadow
 *  only if the focused shadow paints (not `none`, a colour with alpha above
 *  0, and a non-zero offset, blur or spread); a colour change only if the
 *  focused colour's alpha is above 0. Any other property never counts.
 *  Structural only: it never judges whether the change is visible enough
 *  (contrast). */
function focusChange(before: Look, after: Look) {
  const renders = (k: keyof Look['props']) => k.startsWith('outline') ? after.outline
    : k.startsWith('border') ? after.border
      : k.startsWith('textDecoration') ? after.decoration
        : k === 'backgroundColor' ? alpha(before.props[k]) > 0 || alpha(after.props[k]) > 0
          : k === 'boxShadow' ? shadowPaints(after.props[k])
            : k === 'color' ? alpha(after.props[k]) > 0 : false
  return (Object.keys(after.props) as (keyof Look['props'])[])
    .filter((k) => before.props[k] !== after.props[k] && renders(k))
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
// beyond the parent's padding box or onto a sibling, no box off the viewport
// horizontally or above the document's top; what it cannot see is listed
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
         + 'as layout() measures it, first Tab stop, the focused link differs from the unfocused '
         + 'link in a property that paints, Enter starts '
         + `a router navigation and lands on /emergency-help, banner-scoped axe (${NO_BACKEND})`,
         async () => {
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
          expect(b?.text).toContain('911')
          expect(b?.text).toContain(CAMPUS_SAFETY)
          judge(await scan(page, `banner ${route} @${width}`, true), route, width, 'banner')
          expect((await layout(page, ['header'])).out,
                 `L2 banner content loss, ${route} @${width}`).toEqual([])
          const unfocused = await look(page)
          await page.keyboard.press('Tab')
          const first = await page.evaluate(() => {
            const a = document.activeElement
            return { tag: a?.tagName ?? null, href: a?.getAttribute('href') ?? null,
                     inBanner: !!a && a.closest('header') === document.querySelector('header') }
          })
          expect(first, 'L2 first Tab stop is the banner <a href>')
            .toEqual({ tag: 'A', href: '/emergency-help', inBanner: true })
          const focused = await look(page)
          const changed = unfocused && focused ? focusChange(unfocused, focused) : []
          expect(changed.length, 'L2 the focused emergency link differs from the unfocused '
            + 'link in a property that paints (normal colours); properties changed: '
            + `${changed.join(', ') || 'none'}`)
            .toBeGreaterThan(0)
          // Enter must act on every route, its own target included, where the
          // URL already matches. Measured at main on /emergency-help: Enter
          // adds no history entry and keeps the router's state key, but
          // TanStack's `Link` sets `data-transitioning` on itself while the
          // router navigates (then clears it). A link whose activation is
          // cancelled never sets it.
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
          expect(entered, 'L2 Enter starts a router navigation (the link is marked '
            + 'data-transitioning)').toBe(true)
          await page.waitForURL((u) => u.pathname === '/emergency-help', { timeout: 10_000 })
          await page.waitForSelector('main h1')
          expect(await h1s(page), 'L2 Enter lands on /emergency-help').toEqual([EMERGENCY_H1])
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
       + 'transition duration above 0 and no running animation in the banner'
       + `${distress(route) ? ' or main' : ''} (${NO_BACKEND})`, async () => {
      const { page, done } = await open(route, 320, { reducedMotion: 'reduce' })
      try {
        const r = await page.evaluate((d) => {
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
          return {
            matches: matchMedia('(prefers-reduced-motion: reduce)').matches,
            moving: els.filter((el) => { const cs = getComputedStyle(el)
              return secs(cs.animationDuration) > 0 || secs(cs.transitionDuration) > 0 })
              .map((el) => el.tagName),
            // Script-driven motion too (Web Animations, CSS animations and
            // transitions alike): every running animation whose target is here.
            running: document.getAnimations().filter((a) => a.playState === 'running'
              && a.effect instanceof KeyframeEffect && !!a.effect.target
              && els.includes(a.effect.target)).map((a) =>
              name((a.effect as KeyframeEffect).target as Element)),
            hidden: band.filter((el) => {
              const cs = getComputedStyle(el)
              return cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0' })
              .map((el) => el.tagName),
          }
        }, distress(route))
        expect(r, `L4(c) motion under reduced motion, ${route}`)
          .toEqual({ matches: true, moving: [], running: [], hidden: [] })
      } finally { await done() }
    }, T)
    it(`L4(d) forced colours, emulated; earns no ruling-308 P3/P6 credit: ${route} @320, `
       + 'the focused emergency link differs from the unfocused link in a property that paints, '
       + `structural only, NOT colour-contrast (${NO_BACKEND})`, async () => {
      const { page, done } = await open(route, 320, { forcedColors: 'active' })
      try {
        const before = await look(page)
        expect(before && { forced: before.forced, boxes: before.boxes, visible: before.visible })
          .toEqual({ forced: true, boxes: true, visible: true })
        await page.keyboard.press('Tab')
        const after = await look(page)
        expect(after?.focused, 'L4(d) the emergency link takes keyboard focus').toBe(true)
        const changed = before && after ? focusChange(before, after) : []
        expect(changed.length, 'L4(d) the focused emergency link differs from the unfocused '
          + `link in a property that paints; properties changed: ${changed.join(', ') || 'none'}`)
          .toBeGreaterThan(0)
      } finally { await done() }
    }, T)
  }
})
