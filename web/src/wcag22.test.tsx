// Founder Ruling 347 — WCAG 2.2 AA Accessibility Floor (raising the floor
// from WCAG 2.1 AA, which D-008 at DECISIONS.md:375 ratified).
//
// Ruling 347 (verbatim): "Every surface that members or operators use now has
// WCAG 2.2 AA as its accessibility floor, up from WCAG 2.1 AA, which D-008
// (DECISIONS.md:375) ratified; among the criteria 2.2 adds are target size,
// focus that is never hidden, and sign-in that is accessible."
//
// Why this witness evaluates the REAL CSS stylesheets alongside rendered DOM:
// jsdom has no layout engine (every box measures 0x0), so axe-core returns
// `incomplete` for geometry-dependent WCAG 2.2 AA rules such as `target-size`.
// Parsing the actual served sheets (`tokens.css`, `console-tokens.css`,
// `console-shell.css`), resolving their custom properties and cascade rules,
// and pairing that with live DOM/event tests closes that gap honestly.
//
// Every evaluator below is paired with negative ("kill table") fixtures so a
// broken check cannot pass vacuously.
/// <reference types="vite/client" />
import consoleTokensCss from './console/console-tokens.css?raw'
import consoleShellCss from './console/console-shell.css?raw'

import { cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

// `web/vitest.config.ts` (a WALL-CHECKS file) narrows `css.include` to the two
// console sheets, so `tokens.css?raw` is stubbed to `''` under Vitest. Read
// `tokens.css` directly via Node's builtin `node:fs` (no `@types/node` needed)
// so this test inspects the exact bytes served for the member surface too.
type BuiltinFs = {
  existsSync(path: string): boolean
  readFileSync(path: string, encoding: 'utf8'): string
}
type NodeProcessLike = { getBuiltinModule?: (id: string) => BuiltinFs | undefined }
const tokensCss: string = (() => {
  const proc = (globalThis as { process?: NodeProcessLike }).process
  const fs = proc?.getBuiltinModule?.('node:fs')
  if (!fs) {
    throw new Error('node:fs unavailable: cannot read web/src/tokens.css')
  }
  const candidate = fs.existsSync('src/tokens.css')
    ? 'src/tokens.css'
    : 'web/src/tokens.css'
  return fs.readFileSync(candidate, 'utf8')
})()

const ROOT_FONT_PX = 16
const WCAG22_MIN_TARGET_PX = 24
const MIN_FOCUS_OUTLINE_PX = 2
const MIN_SCROLL_MARGIN_PX = 24

type CssRule = {
  selectors: string[]
  declarations: Record<string, string>
}

function stripComments(css: string): string {
  return css.replace(/\/\*[\s\S]*?\*\//g, '')
}

/** Parse top-level and media-nested style rules (skipping @keyframes blocks). */
function parseCssRules(css: string): CssRule[] {
  const clean = stripComments(css)
  const rules: CssRule[] = []

  function walk(src: string) {
    let i = 0
    while (i < src.length) {
      while (i < src.length && /\s/.test(src[i])) i++
      if (i >= src.length) break
      const brace = src.indexOf('{', i)
      if (brace === -1) break
      const prelude = src.slice(i, brace).trim()
      let depth = 1
      let j = brace + 1
      while (j < src.length && depth > 0) {
        if (src[j] === '{') depth++
        else if (src[j] === '}') depth--
        j++
      }
      const body = src.slice(brace + 1, j - 1)
      i = j
      if (prelude.startsWith('@keyframes')) continue
      if (prelude.startsWith('@')) {
        walk(body)
        continue
      }
      const declarations: Record<string, string> = {}
      for (const part of body.split(';')) {
        const colon = part.indexOf(':')
        if (colon === -1) continue
        const prop = part.slice(0, colon).trim().toLowerCase()
        const val = part.slice(colon + 1).trim()
        if (prop && val) declarations[prop] = val
      }
      const selectors = prelude
        .split(',')
        .map((s) => s.trim().replace(/\s+/g, ' '))
        .filter(Boolean)
      if (selectors.length && Object.keys(declarations).length) {
        rules.push({ selectors, declarations })
      }
    }
  }

  walk(clean)
  return rules
}

/** Extract custom properties (`--name: value`) from one or more CSS sheets. */
function extractCustomProperties(cssList: string[]): Record<string, string> {
  const vars: Record<string, string> = {}
  for (const css of cssList) {
    for (const rule of parseCssRules(css)) {
      for (const [prop, val] of Object.entries(rule.declarations)) {
        if (prop.startsWith('--') && !(prop in vars)) {
          vars[prop] = val
        }
      }
    }
  }
  return vars
}

function resolveVars(value: string, vars: Record<string, string>): string {
  let out = value
  for (let pass = 0; pass < 5; pass++) {
    const next = out.replace(/var\(\s*(--[a-z0-9-]+)\s*(?:,\s*([^)]+))?\)/gi, (_, name: string, fallback?: string) => {
      if (name in vars) return vars[name]
      return fallback ? fallback.trim() : `var(${name})`
    })
    if (next === out) break
    out = next
  }
  return out
}

function parseLengthPx(raw: string | undefined, vars: Record<string, string>, baseFontPx = ROOT_FONT_PX): number | null {
  if (!raw) return null
  const val = resolveVars(raw, vars).replace(/!important/i, '').trim()
  if (val === '0') return 0
  const px = /^(-?\d*\.?\d+)px$/i.exec(val)
  if (px) return parseFloat(px[1])
  const rem = /^(-?\d*\.?\d+)rem$/i.exec(val)
  if (rem) return parseFloat(rem[1]) * ROOT_FONT_PX
  const em = /^(-?\d*\.?\d+)em$/i.exec(val)
  if (em) return parseFloat(em[1]) * baseFontPx
  return null
}

type BoxEdges = { top: number; right: number; bottom: number; left: number }

function parsePadding(decls: Record<string, string>, vars: Record<string, string>, baseFontPx: number): BoxEdges {
  const edges: BoxEdges = { top: 0, right: 0, bottom: 0, left: 0 }
  if (decls.padding) {
    const parts = resolveVars(decls.padding, vars)
      .replace(/!important/i, '')
      .trim()
      .split(/\s+/)
      .map((p) => parseLengthPx(p, vars, baseFontPx) ?? 0)
    if (parts.length === 1) {
      edges.top = edges.right = edges.bottom = edges.left = parts[0]
    } else if (parts.length === 2) {
      edges.top = edges.bottom = parts[0]
      edges.right = edges.left = parts[1]
    } else if (parts.length === 3) {
      edges.top = parts[0]
      edges.right = edges.left = parts[1]
      edges.bottom = parts[2]
    } else if (parts.length >= 4) {
      edges.top = parts[0]
      edges.right = parts[1]
      edges.bottom = parts[2]
      edges.left = parts[3]
    }
  }
  const pt = parseLengthPx(decls['padding-top'], vars, baseFontPx)
  const pr = parseLengthPx(decls['padding-right'], vars, baseFontPx)
  const pb = parseLengthPx(decls['padding-bottom'], vars, baseFontPx)
  const pl = parseLengthPx(decls['padding-left'], vars, baseFontPx)
  if (pt !== null) edges.top = pt
  if (pr !== null) edges.right = pr
  if (pb !== null) edges.bottom = pb
  if (pl !== null) edges.left = pl
  return edges
}

function parseBorderWidthPx(raw: string | undefined, vars: Record<string, string>): number {
  if (!raw) return 0
  const val = resolveVars(raw, vars).replace(/!important/i, '').trim()
  if (/^(none|0)$/i.test(val)) return 0
  const token = val.split(/\s+/).find((t) => /^\d*\.?\d+(px|rem|em)$/i.test(t))
  return token ? (parseLengthPx(token, vars) ?? 0) : 0
}

function parseFontMetrics(
  decls: Record<string, string>,
  vars: Record<string, string>,
  inheritedFontPx: number,
  inheritedLineHeight: number,
): { fontSizePx: number; lineHeightPx: number } {
  let fontSizePx = inheritedFontPx
  let lineHeightPx = inheritedFontPx * inheritedLineHeight

  if (decls.font && !/^inherit$/i.test(decls.font.trim())) {
    const resolved = resolveVars(decls.font, vars)
    const slash = /(\d*\.?\d+(?:px|rem|em))\s*\/\s*(\d*\.?\d+(?:px|rem|em)?)/i.exec(resolved)
    if (slash) {
      const fs = parseLengthPx(slash[1], vars, inheritedFontPx)
      if (fs !== null) fontSizePx = fs
      const lhRaw = slash[2]
      const lhPx = parseLengthPx(lhRaw, vars, fontSizePx)
      lineHeightPx = lhPx !== null ? lhPx : fontSizePx * parseFloat(lhRaw)
    } else {
      const fsMatch = /(\d*\.?\d+(?:px|rem|em))/i.exec(resolved)
      if (fsMatch) {
        const fs = parseLengthPx(fsMatch[1], vars, inheritedFontPx)
        if (fs !== null) {
          fontSizePx = fs
          lineHeightPx = fs * inheritedLineHeight
        }
      }
    }
  }

  if (decls['font-size']) {
    const fs = parseLengthPx(decls['font-size'], vars, inheritedFontPx)
    if (fs !== null) {
      fontSizePx = fs
      lineHeightPx = fs * inheritedLineHeight
    }
  }

  if (decls['line-height']) {
    const raw = resolveVars(decls['line-height'], vars).trim()
    const lhPx = parseLengthPx(raw, vars, fontSizePx)
    if (lhPx !== null) {
      lineHeightPx = lhPx
    } else if (/^\d*\.?\d+$/.test(raw)) {
      lineHeightPx = fontSizePx * parseFloat(raw)
    }
  }

  return { fontSizePx, lineHeightPx }
}

type ControlSubject = {
  name: string
  /** Selectors matched in cascade order (lowest to highest priority). */
  matchSelectors: string[]
  /** Inherited font-size / line-height context (member vs console). */
  baseFontPx: number
  baseLineHeight: number
  /** Whether the element is a native `<select>` whose default height can be <24px unless explicitly styled. */
  isNativeSelect?: boolean
}

type TargetSizeFinding = {
  subject: string
  estimatedHeightPx: number
  explicitMinHeightPx: number | null
  explicitMinWidthPx: number | null
  widthIsFull: boolean
  reason: string
}

/** Compute effective target size for named non-inline interactive controls
 *  using the real CSS rules and resolved custom properties (SC 2.5.8). */
function auditTargetSizes(
  cssList: string[],
  subjects: ControlSubject[],
): TargetSizeFinding[] {
  const vars = extractCustomProperties(cssList)
  const rules = cssList.flatMap(parseCssRules)
  const violations: TargetSizeFinding[] = []

  for (const subject of subjects) {
    const merged: Record<string, string> = {}
    let matchedCount = 0
    for (const wanted of subject.matchSelectors) {
      for (const rule of rules) {
        if (rule.selectors.includes(wanted)) {
          matchedCount++
          Object.assign(merged, rule.declarations)
        }
      }
    }

    const { fontSizePx, lineHeightPx } = parseFontMetrics(
      merged,
      vars,
      subject.baseFontPx,
      subject.baseLineHeight,
    )
    const pad = parsePadding(merged, vars, fontSizePx)
    const borderTop = merged['border-top']
      ? parseBorderWidthPx(merged['border-top'], vars)
      : parseBorderWidthPx(merged.border, vars)
    const borderBottom = merged['border-bottom']
      ? parseBorderWidthPx(merged['border-bottom'], vars)
      : parseBorderWidthPx(merged.border, vars)
    const borderLeft = merged['border-left']
      ? parseBorderWidthPx(merged['border-left'], vars)
      : parseBorderWidthPx(merged.border, vars)
    const borderRight = merged['border-right']
      ? parseBorderWidthPx(merged['border-right'], vars)
      : parseBorderWidthPx(merged.border, vars)

    const explicitHeight = parseLengthPx(merged.height, vars, fontSizePx)
    const explicitMinHeight = parseLengthPx(merged['min-height'], vars, fontSizePx)
    const explicitWidth = parseLengthPx(merged.width, vars, fontSizePx)
    const explicitMinWidth = parseLengthPx(merged['min-width'], vars, fontSizePx)
    const widthIsFull = (merged.width ?? '').trim() === '100%'
    const horizChromePx = pad.left + pad.right + borderLeft + borderRight

    // For unstyled native <select>, browser defaults render ~19-21px without CSS.
    const contentHeight = subject.isNativeSelect && matchedCount === 0
      ? 20
      : lineHeightPx + pad.top + pad.bottom + borderTop + borderBottom
    const boxHeight = explicitHeight !== null ? explicitHeight : contentHeight
    const effectiveHeight = explicitMinHeight !== null
      ? Math.max(boxHeight, explicitMinHeight)
      : boxHeight

    if (effectiveHeight < WCAG22_MIN_TARGET_PX) {
      violations.push({
        subject: subject.name,
        estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
        explicitMinHeightPx: explicitMinHeight,
        explicitMinWidthPx: explicitMinWidth,
        widthIsFull,
        reason: `effective height ${effectiveHeight.toFixed(1)}px < ${WCAG22_MIN_TARGET_PX}px (SC 2.5.8 Target Size Minimum)`,
      })
      continue
    }

    const widthGuaranteed = widthIsFull
      || (explicitWidth !== null && explicitWidth >= WCAG22_MIN_TARGET_PX)
      || (explicitMinWidth !== null && explicitMinWidth >= WCAG22_MIN_TARGET_PX)
      || horizChromePx >= WCAG22_MIN_TARGET_PX
    if (!widthGuaranteed) {
      violations.push({
        subject: subject.name,
        estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
        explicitMinHeightPx: explicitMinHeight,
        explicitMinWidthPx: explicitMinWidth,
        widthIsFull,
        reason: `horizontal target size not guaranteed >= ${WCAG22_MIN_TARGET_PX}px (min-width=${explicitMinWidth ?? 'none'}, horiz padding+border=${horizChromePx.toFixed(1)}px, SC 2.5.8)`,
      })
      continue
    }

    if (subject.isNativeSelect && (explicitMinHeight === null || explicitMinHeight < WCAG22_MIN_TARGET_PX) && pad.top + pad.bottom === 0) {
      violations.push({
        subject: subject.name,
        estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
        explicitMinHeightPx: explicitMinHeight,
        explicitMinWidthPx: explicitMinWidth,
        widthIsFull,
        reason: `native <select> has no min-height >= ${WCAG22_MIN_TARGET_PX}px or vertical padding (SC 2.5.8)`,
      })
    }
  }

  return violations
}

/** Sweep every interactive-control CSS rule across all sheets for explicit
 *  sub-24px heights or widths (`height`/`min-height`/`width` < 24px). */
function auditSub24InteractiveRules(cssList: string[]): string[] {
  const vars = extractCustomProperties(cssList)
  const rules = cssList.flatMap(parseCssRules)
  const interactiveSel = /(?:^|[\s>+~])(?:button|input|select|textarea|\.(?:fill|ghost|quiet|sealbtn|freezecover|freezethrow|signhold|reasonin|nav-item|tab))(?:$|[.\s[:>+~])/i
  const findings: string[] = []

  for (const rule of rules) {
    const hits = rule.selectors.filter((s) => interactiveSel.test(s) && !s.includes('::') && !/\bsmall\b/.test(s))
    if (!hits.length) continue
    const h = parseLengthPx(rule.declarations.height, vars)
    const mh = parseLengthPx(rule.declarations['min-height'], vars)
    const w = parseLengthPx(rule.declarations.width, vars)
    if (h !== null && h > 0 && h < WCAG22_MIN_TARGET_PX && (mh ?? 0) < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: height ${h}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
    if (mh !== null && mh > 0 && mh < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: min-height ${mh}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
    if (w !== null && w > 0 && w < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: width ${w}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
  }

  return findings
}

type FocusAuditResult = {
  violations: string[]
  stickyOrFixedBars: { selector: string; position: string; estimatedHeightPx: number; edge: 'top' | 'bottom' | 'unknown' }[]
  focusScrollMarginTopPx: number
  focusScrollMarginBottomPx: number
}

/** Audit WCAG 2.2 SC 2.4.11 (Focus Not Obscured — Minimum) and SC 2.4.7
 *  (Focus Visible) across the real stylesheets. */
function auditFocusNotObscured(
  cssList: string[],
  requiredFocusSelectors: string[],
): FocusAuditResult {
  const vars = extractCustomProperties(cssList)
  const rules = cssList.flatMap(parseCssRules)
  const violations: string[] = []
  const stickyOrFixedBars: FocusAuditResult['stickyOrFixedBars'] = []

  let maxScrollMarginTop = 0
  let maxScrollMarginBottom = 0
  const coveredFocusSelectors = new Set<string>()

  for (const rule of rules) {
    const decls = rule.declarations
    const pos = (decls.position ?? '').trim().toLowerCase()
    if (pos === 'sticky' || pos === 'fixed') {
      const h = parseLengthPx(decls.height, vars)
        ?? parseLengthPx(decls['min-height'], vars)
        ?? (() => {
          const { fontSizePx, lineHeightPx } = parseFontMetrics(decls, vars, ROOT_FONT_PX, 1.5)
          const pad = parsePadding(decls, vars, fontSizePx)
          return lineHeightPx + pad.top + pad.bottom
        })()
      const edge: 'top' | 'bottom' | 'unknown' = 'top' in decls
        ? 'top'
        : 'bottom' in decls
          ? 'bottom'
          : 'unknown'
      stickyOrFixedBars.push({
        selector: rule.selectors.join(', '),
        position: pos,
        estimatedHeightPx: Number(h.toFixed(1)),
        edge,
      })
    }

    const hasFocusPseudo = rule.selectors.some((s) => /:focus(?:-visible)?\b/.test(s))
    if (hasFocusPseudo) {
      const outline = (decls.outline ?? '').trim().toLowerCase()
      if (outline === 'none' || outline === '0' || outline === '0px') {
        const hasReplacement = Boolean(decls['box-shadow'] || decls.border)
        if (!hasReplacement) {
          violations.push(`focus outline suppressed without replacement on ${rule.selectors.join(', ')}`)
        }
      } else if (outline) {
        const outlineWidth = parseBorderWidthPx(outline, vars)
        if (outlineWidth >= MIN_FOCUS_OUTLINE_PX) {
          for (const sel of rule.selectors) coveredFocusSelectors.add(sel)
        } else {
          violations.push(`focus outline width ${outlineWidth}px < ${MIN_FOCUS_OUTLINE_PX}px on ${rule.selectors.join(', ')}`)
        }
      }

      const smAll = parseLengthPx(decls['scroll-margin'], vars)
      const smBlock = parseLengthPx(decls['scroll-margin-block'], vars)
      const smTop = parseLengthPx(decls['scroll-margin-top'], vars) ?? smBlock ?? smAll ?? 0
      const smBottom = parseLengthPx(decls['scroll-margin-bottom'], vars) ?? smBlock ?? smAll ?? 0
      if (smTop > maxScrollMarginTop) maxScrollMarginTop = smTop
      if (smBottom > maxScrollMarginBottom) maxScrollMarginBottom = smBottom
    }

    // Also honour html/root scroll-padding-top / scroll-padding-bottom
    if (rule.selectors.some((s) => /^(html|:root|\*)$/.test(s))) {
      const spTop = parseLengthPx(decls['scroll-padding-top'], vars) ?? 0
      const spBottom = parseLengthPx(decls['scroll-padding-bottom'], vars) ?? 0
      if (spTop > maxScrollMarginTop) maxScrollMarginTop = spTop
      if (spBottom > maxScrollMarginBottom) maxScrollMarginBottom = spBottom
    }
  }

  for (const required of requiredFocusSelectors) {
    if (!coveredFocusSelectors.has(required)) {
      violations.push(`missing visible :focus-visible rule (>= ${MIN_FOCUS_OUTLINE_PX}px outline) for selector "${required}"`)
    }
  }

  if (maxScrollMarginTop < MIN_SCROLL_MARGIN_PX) {
    violations.push(`focus scroll-margin-top is ${maxScrollMarginTop}px; expected >= ${MIN_SCROLL_MARGIN_PX}px so focused controls clear viewport edges and headers (SC 2.4.11)`)
  }
  if (maxScrollMarginBottom < MIN_SCROLL_MARGIN_PX) {
    violations.push(`focus scroll-margin-bottom is ${maxScrollMarginBottom}px; expected >= ${MIN_SCROLL_MARGIN_PX}px so focused controls clear viewport edges and footers (SC 2.4.11)`)
  }

  for (const bar of stickyOrFixedBars) {
    if (bar.edge === 'top' || bar.edge === 'unknown') {
      if (maxScrollMarginTop < bar.estimatedHeightPx) {
        violations.push(`${bar.position} bar "${bar.selector}" (~${bar.estimatedHeightPx}px) can obscure focused controls (scroll-margin-top ${maxScrollMarginTop}px < ${bar.estimatedHeightPx}px, SC 2.4.11)`)
      }
    }
    if (bar.edge === 'bottom') {
      if (maxScrollMarginBottom < bar.estimatedHeightPx) {
        violations.push(`${bar.position} bar "${bar.selector}" (~${bar.estimatedHeightPx}px) can obscure focused controls (scroll-margin-bottom ${maxScrollMarginBottom}px < ${bar.estimatedHeightPx}px, SC 2.4.11)`)
      }
    }
  }

  return {
    violations,
    stickyOrFixedBars,
    focusScrollMarginTopPx: maxScrollMarginTop,
    focusScrollMarginBottomPx: maxScrollMarginBottom,
  }
}

const CAPTCHA_PATTERN = /\b(captcha|recaptcha|hcaptcha|turnstile|i am not a robot|prove you are human|solve the puzzle|type the characters|select all images)\b/i

/** Audit WCAG 2.2 SC 3.3.8 (Accessible Authentication — Minimum) against a
 *  rendered DOM container containing a sign-in or entry surface. */
function auditAccessibleAuth(container: HTMLElement): string[] {
  const violations: string[] = []

  // 1. No cognitive-function / CAPTCHA / puzzle gates.
  const visibleText = container.textContent ?? ''
  if (CAPTCHA_PATTERN.test(visibleText)) {
    violations.push('cognitive-function or CAPTCHA gate text found on surface (SC 3.3.8)')
  }
  const suspiciousEls = container.querySelectorAll(
    '[class*="captcha" i], [id*="captcha" i], [name*="captcha" i], [data-sitekey]',
  )
  if (suspiciousEls.length > 0) {
    violations.push(`CAPTCHA element(s) found (${suspiciousEls.length}) blocking accessible authentication (SC 3.3.8)`)
  }

  // 2. Credential inputs must allow paste (password managers / copy-paste) and
  //    must carry honest autocomplete tokens (never autocomplete="off").
  const forms = Array.from(container.querySelectorAll('form'))
  for (const form of forms) {
    const passwordInputs = Array.from(form.querySelectorAll<HTMLInputElement>('input[type="password"]'))
    const isAuthForm = passwordInputs.length > 0
    if (!isAuthForm) {
      // Non-auth forms (e.g. member report intake) must still allow pasting.
      const textFields = Array.from(form.querySelectorAll<HTMLElement>('input, textarea'))
      for (const field of textFields) {
        const ev = new Event('paste', { bubbles: true, cancelable: true })
        field.dispatchEvent(ev)
        if (ev.defaultPrevented) {
          violations.push(`paste event blocked on ${field.tagName.toLowerCase()}#${field.id || '(no-id)'}`)
        }
      }
      continue
    }

    const credInputs = Array.from(form.querySelectorAll<HTMLInputElement>('input:not([type="hidden"]):not([type="submit"]):not([type="checkbox"])'))
    for (const input of credInputs) {
      const pasteEvent = new Event('paste', { bubbles: true, cancelable: true })
      input.dispatchEvent(pasteEvent)
      if (pasteEvent.defaultPrevented) {
        violations.push(`paste blocked (preventDefault called) on auth input #${input.id || input.name || input.type} — breaks password managers (SC 3.3.8)`)
      }

      const ac = (input.getAttribute('autocomplete') ?? '').trim().toLowerCase()
      if (ac === 'off' || ac === 'false') {
        violations.push(`autocomplete="${ac}" on auth input #${input.id || input.name || input.type} impedes password managers (SC 3.3.8)`)
      } else if (!ac) {
        violations.push(`missing autocomplete attribute on auth input #${input.id || input.name || input.type} (expected "username" or "current-password", SC 3.3.8)`)
      } else if (input.type === 'password' && ac !== 'current-password' && ac !== 'new-password') {
        violations.push(`unexpected autocomplete="${ac}" on password input #${input.id || input.name} (SC 3.3.8)`)
      }
    }
  }

  return violations
}

/** Mount the production router at one route (mirrors a11y.test.tsx). */
async function mountRoute(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  await router.load()
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

const CONSOLE_CALM_READS: Record<string, unknown> = {
  '/api/console/session/whoami': {
    operator_id: 'op-1',
    handle: 'dean-rivera',
    display_name: 'Dean Rivera',
    tenant_id: 't-1',
    seat: 'dean',
  },
  '/api/console/send-posture': {
    sends_open: true,
    frozen_for_campus: false,
    thrown_by: null,
    reason: null,
    at: null,
    last_beat_at: null,
  },
  '/api/console/queue': {
    rows: [],
    total: 0,
    assist_banner: null,
    backlog: {
      waiting: 0,
      waiting_tripwire: 0,
      oldest_enqueued_at: null,
      waiting_deferred: 0,
    },
  },
  '/api/console/escalations': { escalations: [] },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': { pages: [], assignments: [], follow_ups: [] },
  '/api/console/record-requests': {
    requests: [],
    floods: [],
    second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  },
}

const REAL_CONTROLS: ControlSubject[] = [
  // Member surface (`web/src/tokens.css`)
  { name: 'member button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.55 },
  { name: 'member input', matchSelectors: ['input', 'textarea, input'], baseFontPx: 16, baseLineHeight: 1.55 },
  { name: 'member textarea', matchSelectors: ['textarea', 'textarea, input'], baseFontPx: 16, baseLineHeight: 1.55 },
  { name: 'member select', matchSelectors: ['select'], baseFontPx: 16, baseLineHeight: 1.55, isNativeSelect: true },
  // Operator console (`console-tokens.css` + `console-shell.css`, layered over `tokens.css`)
  { name: 'console .fill', matchSelectors: ['button', '.console button', '.console .fill'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .ghost', matchSelectors: ['.console .ghost'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .ghost.freezecover', matchSelectors: ['button', '.console button', '.console .ghost', '.console .freezecover'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .quiet', matchSelectors: ['button', '.console button', '.console .quiet'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .sealbtn', matchSelectors: ['.console .sealbtn'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .reasonin', matchSelectors: ['input', 'textarea, input', '.console input', '.console .reasonin'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .signin input', matchSelectors: ['input', 'textarea, input', '.console input', '.console .signin input'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .signin a.fill', matchSelectors: ['.console .fill', '.console .signin .fill', '.console .signin a.fill'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .ledger-cutoff input', matchSelectors: ['input', 'textarea, input', '.console input', '.console .ledger-cutoff input'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .ledger-cutoff-controls button', matchSelectors: ['button', '.console button', '.console .quiet', '.console .ledger-cutoff-controls button'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console .signhold.freezethrow', matchSelectors: ['button', '.console button', '.console .fill', '.console .signhold', '.console .freezethrow'], baseFontPx: 16, baseLineHeight: 1.6 },
  { name: 'console bare select (RecordRequests)', matchSelectors: ['select', '.console select'], baseFontPx: 16, baseLineHeight: 1.6, isNativeSelect: true },
]

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('Ruling 347 — WCAG 2.2 AA Accessibility Floor', () => {
  it('loads the real stylesheets as non-empty bytes (silence is never a pass)', () => {
    expect(tokensCss.length).toBeGreaterThan(200)
    expect(consoleTokensCss.length).toBeGreaterThan(1000)
    expect(consoleShellCss.length).toBeGreaterThan(1000)
  })

  describe('WCAG 2.2 SC 2.5.8 — Target Size (Minimum >= 24x24 CSS px)', () => {
    it('every non-inline interactive control on member and operator surfaces meets >= 24x24 CSS px', () => {
      const sheets = [tokensCss, consoleTokensCss, consoleShellCss]
      const violations = auditTargetSizes(sheets, REAL_CONTROLS)
      expect(violations).toEqual([])
      expect(auditSub24InteractiveRules(sheets)).toEqual([])
    })

    it('kill table: catches an 18px button, unpadded 14px/1.2 .freezecover, and unstyled <select>', () => {
      const broken18px = auditTargetSizes(
        ['button { font-size: 12px; line-height: 1; height: 18px; padding: 0; }'],
        [{ name: 'tiny button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5 }],
      )
      expect(broken18px).toHaveLength(1)
      expect(broken18px[0].estimatedHeightPx).toBeLessThan(24)

      const brokenFreezeCover = auditTargetSizes(
        [
          '.console { --fs-link: 14px; } .console .ghost { font: 500 var(--fs-link) / 1.2 var(--ui); border: none; }',
          '.console .freezecover { padding: 0; }',
        ],
        [{ name: 'console .ghost.freezecover', matchSelectors: ['.console .ghost', '.console .freezecover'], baseFontPx: 16, baseLineHeight: 1.6 }],
      )
      expect(brokenFreezeCover).toHaveLength(1)
      expect(brokenFreezeCover[0].estimatedHeightPx).toBeCloseTo(16.8, 1)

      const brokenSelect = auditTargetSizes(
        ['body { margin: 0; }'],
        [{ name: 'bare select', matchSelectors: ['select'], baseFontPx: 16, baseLineHeight: 1.55, isNativeSelect: true }],
      )
      expect(brokenSelect).toHaveLength(1)

      const sub24Rule = auditSub24InteractiveRules(['.console .tab { height: 20px; }'])
      expect(sub24Rule).toHaveLength(1)

      const narrowButton = auditTargetSizes(
        ['button { min-height: 24px; padding: 4px 0; border: none; }'],
        [{ name: 'narrow icon button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5 }],
      )
      expect(narrowButton).toHaveLength(1)
      expect(narrowButton[0].reason).toContain('horizontal target size')
    })
  })

  describe('WCAG 2.2 SC 2.4.11 & SC 2.4.7 — Focus Not Obscured & Focus Visible', () => {
    it('member surface and operator console keep focus visible and unobstructed across all controls', () => {
      const memberAudit = auditFocusNotObscured(
        [tokensCss],
        [
          'textarea:focus-visible',
          'input:focus-visible',
          'select:focus-visible',
          'button:focus-visible',
          'a:focus-visible',
          '[tabindex]:focus-visible',
        ],
      )
      expect(memberAudit.violations).toEqual([])
      expect(memberAudit.focusScrollMarginTopPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
      expect(memberAudit.focusScrollMarginBottomPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)

      const consoleAudit = auditFocusNotObscured(
        [consoleTokensCss, consoleShellCss],
        ['.console :focus-visible'],
      )
      expect(consoleAudit.violations).toEqual([])
      expect(consoleAudit.focusScrollMarginTopPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
      expect(consoleAudit.focusScrollMarginBottomPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
    })

    it('kill table: catches sticky/fixed bars with insufficient scroll-margin, outline: none, and missing focus selectors', () => {
      const stickyObscures = auditFocusNotObscured(
        [
          'header.safety { position: sticky; top: 0; height: 64px; }',
          'button:focus-visible { outline: 2px solid #7aa2ff; scroll-margin-top: 24px; scroll-margin-bottom: 24px; }',
        ],
        ['button:focus-visible'],
      )
      expect(stickyObscures.stickyOrFixedBars).toHaveLength(1)
      expect(stickyObscures.violations.some((v) => v.includes('obscure'))).toBe(true)

      const fixedFooterObscures = auditFocusNotObscured(
        [
          'footer.bar { position: fixed; bottom: 0; height: 48px; }',
          'button:focus-visible { outline: 2px solid #7aa2ff; scroll-margin-top: 32px; scroll-margin-bottom: 24px; }',
        ],
        ['button:focus-visible'],
      )
      expect(fixedFooterObscures.violations.some((v) => v.includes('scroll-margin-bottom'))).toBe(true)

      const outlineSuppressed = auditFocusNotObscured(
        ['button:focus-visible { outline: none; scroll-margin-top: 32px; scroll-margin-bottom: 32px; }'],
        ['button:focus-visible'],
      )
      expect(outlineSuppressed.violations.some((v) => v.includes('suppressed'))).toBe(true)

      const missingTabindex = auditFocusNotObscured(
        ['button:focus-visible { outline: 2px solid #7aa2ff; scroll-margin-top: 32px; scroll-margin-bottom: 32px; }'],
        ['button:focus-visible', '[tabindex]:focus-visible'],
      )
      expect(missingTabindex.violations.some((v) => v.includes('[tabindex]:focus-visible'))).toBe(true)
    })
  })

  describe('WCAG 2.2 SC 3.3.8 — Accessible Authentication (Minimum)', () => {
    it('operator console sign-in allows paste, carries honest autocomplete, and has zero CAPTCHA/cognitive gates', async () => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        const url = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url
        if (url.startsWith('/api/console/session/whoami')) {
          return new Response(JSON.stringify({ detail: 'sign in required' }), {
            status: 401,
            headers: { 'Content-Type': 'application/json' },
          })
        }
        return new Response(JSON.stringify({}), { status: 401 })
      })

      const { container } = await mountRoute('/console')
      await waitFor(() => expect(container.querySelector('#op-password')).toBeTruthy())

      const handle = container.querySelector<HTMLInputElement>('#op-handle')!
      const password = container.querySelector<HTMLInputElement>('#op-password')!
      expect(handle.getAttribute('autocomplete')).toBe('username')
      expect(password.type).toBe('password')
      expect(password.getAttribute('autocomplete')).toBe('current-password')

      expect(auditAccessibleAuth(container)).toEqual([])
    })

    it('retired password door offers direct federated SSO crossing with no cognitive gate', async () => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        const url = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url
        if (url.startsWith('/api/console/session/whoami')) {
          return new Response(JSON.stringify({ detail: 'sign in required' }), { status: 401 })
        }
        if (url.startsWith('/api/console/session/login')) {
          return new Response(
            JSON.stringify({ detail: 'This campus signs in through its identity provider.' }),
            { status: 410, headers: { 'Content-Type': 'application/json' } },
          )
        }
        return new Response(JSON.stringify({}), { status: 401 })
      })

      const { container } = await mountRoute('/console')
      await waitFor(() => expect(container.querySelector('#op-password')).toBeTruthy())

      const handle = container.querySelector<HTMLInputElement>('#op-handle')!
      const password = container.querySelector<HTMLInputElement>('#op-password')!
      fireEvent.change(handle, { target: { value: 'dean-rivera' } })
      fireEvent.change(password, { target: { value: 'fictional-passphrase' } })
      fireEvent.submit(container.querySelector('form')!)

      await waitFor(() => expect(container.querySelector('a.fill[href="/api/console/session/oidc/start"]')).toBeTruthy())
      expect(auditAccessibleAuth(container)).toEqual([])
    })

    it('member front door (/) and emergency help (/emergency-help) have zero auth/CAPTCHA gates and allow paste', async () => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
        new Response(JSON.stringify({ elevate_safety_line: false }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )

      const reportView = await mountRoute('/')
      expect(reportView.container.querySelector('input[type="password"]')).toBeNull()
      expect(auditAccessibleAuth(reportView.container)).toEqual([])
      reportView.unmount()

      const helpView = await mountRoute('/emergency-help')
      expect(helpView.container.querySelector('a[href="tel:911"]')).toBeTruthy()
      expect(auditAccessibleAuth(helpView.container)).toEqual([])
    })

    it('kill table: catches blocked paste, autocomplete="off", missing autocomplete, and CAPTCHA gates', () => {
      const blockedPaste = render(
        <form>
          <input id="u" autoComplete="username" />
          <input id="p" type="password" autoComplete="current-password" onPaste={(e) => e.preventDefault()} />
        </form>,
      )
      expect(auditAccessibleAuth(blockedPaste.container).some((v) => v.includes('paste blocked'))).toBe(true)
      blockedPaste.unmount()

      const autocompleteOff = render(
        <form>
          <input id="u" autoComplete="username" />
          <input id="p" type="password" autoComplete="off" />
        </form>,
      )
      expect(auditAccessibleAuth(autocompleteOff.container).some((v) => v.includes('autocomplete="off"'))).toBe(true)
      autocompleteOff.unmount()

      const missingAutocomplete = render(
        <form>
          <input id="u" autoComplete="username" />
          <input id="p" type="password" />
        </form>,
      )
      expect(auditAccessibleAuth(missingAutocomplete.container).some((v) => v.includes('missing autocomplete'))).toBe(true)
      missingAutocomplete.unmount()

      const captchaGate = render(
        <form>
          <input id="u" autoComplete="username" />
          <input id="p" type="password" autoComplete="current-password" />
          <label htmlFor="cap">Solve the puzzle to prove you are human</label>
          <input id="cap" name="captcha" autoComplete="off" />
        </form>,
      )
      const capViolations = auditAccessibleAuth(captchaGate.container)
      expect(capViolations.some((v) => v.includes('CAPTCHA'))).toBe(true)
      expect(capViolations.some((v) => v.includes('cognitive-function'))).toBe(true)
    })
  })

  describe('axe-core explicit WCAG 2.2 AA tag floor across member and operator surfaces', () => {
    const WCAG22_RUN_ONLY = {
      type: 'tag' as const,
      values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'],
    }

    it('passes axe-core WCAG 2.2 AA tags on /, /emergency-help, /console (sign-in), and /console (signed-in)', async () => {
      // 1. Member surfaces
      vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
        new Response(JSON.stringify({ elevate_safety_line: false }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
      for (const path of ['/', '/emergency-help']) {
        const view = await mountRoute(path)
        const res = await axe.run(view.container, {
          runOnly: WCAG22_RUN_ONLY,
          resultTypes: ['violations', 'incomplete'],
        })
        expect(res.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
        view.unmount()
      }

      // 2. Operator console sign-in (401)
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
        new Response(JSON.stringify({ detail: 'sign in required' }), {
          status: 401,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
      const signInView = await mountRoute('/console')
      await waitFor(() => expect(signInView.container.querySelector('#op-password')).toBeTruthy())
      const signInAxe = await axe.run(signInView.container, {
        runOnly: WCAG22_RUN_ONLY,
        resultTypes: ['violations', 'incomplete'],
      })
      expect(signInAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
      signInView.unmount()

      // 3. Operator console signed-in calm surface
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        const url = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url
        const key = Object.keys(CONSOLE_CALM_READS).find((k) => url.startsWith(k))
        return new Response(JSON.stringify(key ? CONSOLE_CALM_READS[key] : {}), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      })
      const consoleView = await mountRoute('/console')
      await waitFor(() => expect(consoleView.container.querySelector('.freezecover')).toBeTruthy())
      const consoleAxe = await axe.run(consoleView.container, {
        runOnly: WCAG22_RUN_ONLY,
        resultTypes: ['violations', 'incomplete'],
      })
      expect(consoleAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    })
  })
})
