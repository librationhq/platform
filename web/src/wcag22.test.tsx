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
// `console-shell.css`), resolving their custom properties, display modes,
// media branches, and per-selector cascade rules, and pairing that with live
// DOM/event tests closes that gap honestly.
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
import './console/ConsoleShell' // before the first test: /console loads it on demand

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
  /** Enclosing `@media ...` condition, or `null` for unconditional base rules. */
  media: string | null
}

function stripComments(css: string): string {
  return css.replace(/\/\*[\s\S]*?\*\//g, '')
}

/** Parse top-level and `@media`-nested style rules.
 *  Skips semicolon-terminated statement at-rules (`@charset`, `@import`,
 *  `@namespace`) without swallowing the following style rule, skips
 *  `@keyframes` / `@font-face`, and tags every rule with its enclosing
 *  `@media` condition so media branches can be evaluated separately from base
 *  rules. */
function parseCssRules(css: string): CssRule[] {
  const clean = stripComments(css)
  const rules: CssRule[] = []

  function walk(src: string, media: string | null) {
    let i = 0
    while (i < src.length) {
      while (i < src.length && /\s/.test(src[i])) i++
      if (i >= src.length) break

      // Handle semicolon-terminated statement at-rules (@charset, @import, @namespace)
      if (src[i] === '@') {
        const semi = src.indexOf(';', i)
        const brace = src.indexOf('{', i)
        if (semi !== -1 && (brace === -1 || semi < brace)) {
          i = semi + 1
          continue
        }
      }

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

      if (/^@(?:-webkit-|-moz-)?keyframes\b/i.test(prelude) || /^@font-face\b/i.test(prelude)) {
        continue
      }
      if (prelude.startsWith('@media')) {
        const cond = prelude.replace(/^@media\s*/i, '').replace(/\s+/g, ' ').trim()
        const combined = media ? `${media} and ${cond}` : cond
        walk(body, combined)
        continue
      }
      if (prelude.startsWith('@')) {
        walk(body, media)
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
        rules.push({ selectors, declarations, media })
      }
    }
  }

  walk(clean, null)
  return rules
}

/** Extract custom properties (`--name: value`) from unconditional rules across
 *  one or more CSS sheets (base theme values). */
function extractCustomProperties(cssList: string[]): Record<string, string> {
  const vars: Record<string, string> = {}
  for (const css of cssList) {
    for (const rule of parseCssRules(css)) {
      if (rule.media !== null) continue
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

function isTransparentColor(raw: string): boolean {
  const val = raw.trim().toLowerCase()
  if (val === 'transparent') return true
  const rgba = /^rgba\(\s*[\d.]+\s*[,\s]\s*[\d.]+\s*[,\s]\s*[\d.]+\s*[,/]\s*([\d.]+%?)\s*\)$/.exec(val)
  if (rgba) {
    const alpha = rgba[1].endsWith('%') ? parseFloat(rgba[1]) / 100 : parseFloat(rgba[1])
    return alpha === 0
  }
  const hsla = /^hsla\(\s*[\d.a-z]+\s*[,\s]\s*[\d.%]+\s*[,\s]\s*[\d.%]+\s*[,/]\s*([\d.]+%?)\s*\)$/.exec(val)
  if (hsla) {
    const alpha = hsla[1].endsWith('%') ? parseFloat(hsla[1]) / 100 : parseFloat(hsla[1])
    return alpha === 0
  }
  const hex8 = /^#[0-9a-f]{8}$/.exec(val)
  if (hex8 && val.endsWith('00')) return true
  const hex4 = /^#[0-9a-f]{4}$/.exec(val)
  if (hex4 && val.endsWith('0')) return true
  return false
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
  if (/^(none|hidden|0|0px)$/i.test(val)) return 0
  const tokens = val.split(/\s+/)
  if (tokens.some((t) => /^(none|hidden)$/i.test(t))) return 0
  const token = tokens.find((t) => /^\d*\.?\d+(px|rem|em)$/i.test(t))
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
  /** HTML default display mode of the rendered tag (`inline` for `<a>`,
   *  `inline-block` for `<button>`/`<input>`/`<select>`/`<textarea>`).
   *  On `display: inline`, CSS ignores `width`, `height`, `min-width`, `min-height`. */
  defaultDisplay: 'inline' | 'inline-block' | 'block' | 'flex' | 'list-item'
  /** Whether the element is a native `<select>` whose default height can be <24px unless explicitly styled. */
  isNativeSelect?: boolean
}

type TargetSizeFinding = {
  subject: string
  branch: string
  effectiveDisplay: string
  estimatedHeightPx: number
  explicitMinHeightPx: number | null
  explicitMinWidthPx: number | null
  widthIsFull: boolean
  reason: string
}

/** Evaluate one subject under a filtered rule list (either unconditional base
 *  rules alone, or base + one specific `@media` branch). */
function evaluateSubjectTargetSize(
  subject: ControlSubject,
  rules: CssRule[],
  vars: Record<string, string>,
  branch: string,
): TargetSizeFinding | null {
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

  const effectiveDisplay = (merged.display ?? subject.defaultDisplay).replace(/!important/i, '').trim().toLowerCase()
  const isInline = effectiveDisplay === 'inline'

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

  // CSS Box Model: width, height, min-width, min-height DO NOT APPLY when display === 'inline'.
  const explicitHeight = isInline ? null : parseLengthPx(merged.height, vars, fontSizePx)
  const explicitMinHeight = isInline ? null : parseLengthPx(merged['min-height'], vars, fontSizePx)
  const explicitWidth = isInline ? null : parseLengthPx(merged.width, vars, fontSizePx)
  const explicitMinWidth = isInline ? null : parseLengthPx(merged['min-width'], vars, fontSizePx)
  const widthIsFull = !isInline && (merged.width ?? '').replace(/!important/i, '').trim() === '100%'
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
    return {
      subject: subject.name,
      branch,
      effectiveDisplay,
      estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
      explicitMinHeightPx: explicitMinHeight,
      explicitMinWidthPx: explicitMinWidth,
      widthIsFull,
      reason: `[${branch}] effective height ${effectiveHeight.toFixed(1)}px < ${WCAG22_MIN_TARGET_PX}px (display: ${effectiveDisplay}, SC 2.5.8 Target Size Minimum)`,
    }
  }

  const widthGuaranteed = widthIsFull
    || (explicitWidth !== null && explicitWidth >= WCAG22_MIN_TARGET_PX)
    || (explicitMinWidth !== null && explicitMinWidth >= WCAG22_MIN_TARGET_PX)
    || horizChromePx >= WCAG22_MIN_TARGET_PX
  if (!widthGuaranteed) {
    return {
      subject: subject.name,
      branch,
      effectiveDisplay,
      estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
      explicitMinHeightPx: explicitMinHeight,
      explicitMinWidthPx: explicitMinWidth,
      widthIsFull,
      reason: `[${branch}] horizontal target size not guaranteed >= ${WCAG22_MIN_TARGET_PX}px (display: ${effectiveDisplay}, min-width=${explicitMinWidth ?? 'none'}, horiz padding+border=${horizChromePx.toFixed(1)}px, SC 2.5.8)`,
    }
  }

  if (subject.isNativeSelect && (explicitMinHeight === null || explicitMinHeight < WCAG22_MIN_TARGET_PX) && pad.top + pad.bottom === 0) {
    return {
      subject: subject.name,
      branch,
      effectiveDisplay,
      estimatedHeightPx: Number(effectiveHeight.toFixed(1)),
      explicitMinHeightPx: explicitMinHeight,
      explicitMinWidthPx: explicitMinWidth,
      widthIsFull,
      reason: `[${branch}] native <select> has no min-height >= ${WCAG22_MIN_TARGET_PX}px or vertical padding (SC 2.5.8)`,
    }
  }

  return null
}

/** Compute effective target size for named non-inline interactive controls
 *  using the real CSS rules and resolved custom properties (SC 2.5.8).
 *  Evaluates unconditional base rules separately from every `@media` branch so
 *  a media query can never rescue a broken desktop/base rule, and a responsive
 *  branch that shrinks a target below 24px fails loudly. */
function auditTargetSizes(
  cssList: string[],
  subjects: ControlSubject[],
): TargetSizeFinding[] {
  const vars = extractCustomProperties(cssList)
  const allRules = cssList.flatMap(parseCssRules)
  const baseRules = allRules.filter((r) => r.media === null)
  const mediaBranches = [...new Set(allRules.map((r) => r.media).filter((m): m is string => m !== null))]
  const violations: TargetSizeFinding[] = []

  for (const subject of subjects) {
    const baseFinding = evaluateSubjectTargetSize(subject, baseRules, vars, 'base')
    if (baseFinding) {
      violations.push(baseFinding)
      continue
    }
    for (const media of mediaBranches) {
      const branchRules = allRules.filter((r) => r.media === null || r.media === media)
      const branchFinding = evaluateSubjectTargetSize(subject, branchRules, vars, `@media ${media}`)
      if (branchFinding) violations.push(branchFinding)
    }
  }

  return violations
}

/** Return true iff the tail compound selector targets the HTML `<small>` tag
 *  (e.g., `.console .fill small`), NOT a `.small` class (e.g., `button.small`). */
function targetsSmallElement(selector: string): boolean {
  const parts = selector.trim().split(/[\s>+~]+/)
  const tail = parts[parts.length - 1] ?? ''
  return /^small(?:$|[#.\[:])/i.test(tail)
}

/** Sweep every interactive-control CSS rule across all sheets for explicit
 *  sub-24px heights, min-heights (including `0` resets), widths, or min-widths
 *  (exempting only the `width: 100%; min-width: 0` grid-shrink idiom). */
function auditSub24InteractiveRules(cssList: string[]): string[] {
  const vars = extractCustomProperties(cssList)
  const rules = cssList.flatMap(parseCssRules)
  const interactiveSel = /(?:^|[\s>+~])(?:button|input|select|textarea|summary|\.(?:fill|ghost|quiet|sealbtn|freezecover|freezethrow|signhold|reasonin|nav-item|tab))(?:$|[.\s[:>+~])/i
  const findings: string[] = []

  for (const rule of rules) {
    const hits = rule.selectors.filter(
      (s) => interactiveSel.test(s) && !s.includes('::') && !targetsSmallElement(s),
    )
    if (!hits.length) continue
    const h = parseLengthPx(rule.declarations.height, vars)
    const mh = parseLengthPx(rule.declarations['min-height'], vars)
    const w = parseLengthPx(rule.declarations.width, vars)
    const mw = parseLengthPx(rule.declarations['min-width'], vars)
    const widthIsFull = (rule.declarations.width ?? '').replace(/!important/i, '').trim() === '100%'

    if (h !== null && h >= 0 && h < WCAG22_MIN_TARGET_PX && (mh ?? 0) < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: height ${h}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
    if (mh !== null && mh >= 0 && mh < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: min-height ${mh}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
    if (w !== null && w >= 0 && w < WCAG22_MIN_TARGET_PX && (mw ?? 0) < WCAG22_MIN_TARGET_PX) {
      findings.push(`${hits.join(', ')}: width ${w}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
    if (mw !== null && mw >= 0 && mw < WCAG22_MIN_TARGET_PX && !(mw === 0 && widthIsFull)) {
      findings.push(`${hits.join(', ')}: min-width ${mw}px < ${WCAG22_MIN_TARGET_PX}px`)
    }
  }

  return findings
}

type OutlineStatus =
  | { state: 'unset' }
  | { state: 'visible'; widthPx: number }
  | { state: 'suppressed'; reason: string }

const OUTLINE_STYLES = new Set(['auto', 'solid', 'dashed', 'dotted', 'double', 'groove', 'ridge', 'inset', 'outset'])

/** Resolve `outline` + `outline-width` + `outline-style` + `outline-color`
 *  from a selector's merged declarations. Rejects `none`, `hidden`, `0`,
 *  `0px`, width < 2px, and `transparent` / zero-alpha colors. */
function evaluateOutline(decls: Record<string, string>, vars: Record<string, string>): OutlineStatus {
  const hasAny = 'outline' in decls || 'outline-style' in decls || 'outline-width' in decls || 'outline-color' in decls
  if (!hasAny) return { state: 'unset' }

  let widthPx: number | null = null
  let style: string | null = null
  let color: string | null = null

  if ('outline' in decls) {
    const val = resolveVars(decls.outline, vars).replace(/!important/i, '').trim()
    if (/^(none|0|0px)$/i.test(val)) {
      widthPx = 0
      style = 'none'
    } else {
      for (const tok of val.split(/\s+/)) {
        const lower = tok.toLowerCase()
        if (lower === 'none' || lower === 'hidden') {
          style = lower
        } else if (OUTLINE_STYLES.has(lower)) {
          style = lower
        } else if (/^\d*\.?\d+(px|rem|em)$/i.test(tok) || tok === '0') {
          widthPx = parseLengthPx(tok, vars)
        } else {
          color = tok
        }
      }
    }
  }

  if ('outline-style' in decls) {
    style = resolveVars(decls['outline-style'], vars).replace(/!important/i, '').trim().toLowerCase()
  }
  if ('outline-width' in decls) {
    widthPx = parseLengthPx(decls['outline-width'], vars)
  }
  if ('outline-color' in decls) {
    color = resolveVars(decls['outline-color'], vars).replace(/!important/i, '').trim()
  }

  if (style === 'none' || style === 'hidden') {
    return { state: 'suppressed', reason: `outline style is "${style}"` }
  }
  if (widthPx !== null && widthPx < MIN_FOCUS_OUTLINE_PX) {
    return { state: 'suppressed', reason: `outline width ${widthPx}px < ${MIN_FOCUS_OUTLINE_PX}px` }
  }
  if (color && isTransparentColor(color)) {
    return { state: 'suppressed', reason: `outline color is "${color}" (invisible)` }
  }
  if (widthPx !== null && widthPx >= MIN_FOCUS_OUTLINE_PX && (style === null || OUTLINE_STYLES.has(style))) {
    return { state: 'visible', widthPx }
  }
  return { state: 'suppressed', reason: 'outline does not declare a visible >= 2px ring' }
}

/** True iff `box-shadow` or `border` supplies a genuinely visible focus
 *  indicator (never `none`, `0`, `0px`, or `transparent`). */
function hasVisibleFocusReplacement(decls: Record<string, string>, vars: Record<string, string>): boolean {
  if ('box-shadow' in decls) {
    const val = resolveVars(decls['box-shadow'], vars).replace(/!important/i, '').trim().toLowerCase()
    if (val && val !== 'none' && val !== '0' && val !== '0px') {
      const tokens = val.split(/\s+/)
      const hasColorTransparent = tokens.some(isTransparentColor)
      const hasNonZeroLen = tokens.some((t) => {
        const len = parseLengthPx(t, vars)
        return len !== null && Math.abs(len) > 0
      })
      if (!hasColorTransparent && hasNonZeroLen) return true
    }
  }
  if ('border' in decls || 'border-width' in decls) {
    const bw = 'border-width' in decls
      ? (parseLengthPx(decls['border-width'], vars) ?? 0)
      : parseBorderWidthPx(decls.border, vars)
    const bStyle = (decls['border-style'] ?? '').trim().toLowerCase()
    const bColor = resolveVars(decls['border-color'] ?? decls.border ?? '', vars)
      .split(/\s+/)
      .find((t) => isTransparentColor(t))
    if (bw >= MIN_FOCUS_OUTLINE_PX && bStyle !== 'none' && bStyle !== 'hidden' && !bColor) {
      return true
    }
  }
  return false
}

type FocusAuditResult = {
  violations: string[]
  stickyOrFixedBars: { selector: string; position: string; estimatedHeightPx: number; edge: 'top' | 'bottom' | 'unknown' }[]
  minScrollMarginTopPx: number
  minScrollMarginBottomPx: number
}

function resolveScrollMargins(
  decls: Record<string, string>,
  vars: Record<string, string>,
  rootScrollPadTop: number,
  rootScrollPadBottom: number,
): { top: number; bottom: number } {
  let top: number | null = null
  let bottom: number | null = null
  // Walk declaration keys in insertion order so later overrides (e.g. `scroll-margin-top: 0`) win.
  for (const [prop, raw] of Object.entries(decls)) {
    if (prop === 'scroll-margin') {
      const parts = resolveVars(raw, vars).replace(/!important/i, '').trim().split(/\s+/)
        .map((p) => parseLengthPx(p, vars))
      if (parts[0] !== null && parts[0] !== undefined) {
        top = parts[0]
        bottom = parts.length >= 3 && parts[2] !== null ? parts[2] : parts[0]
      }
    } else if (prop === 'scroll-margin-block') {
      const parts = resolveVars(raw, vars).replace(/!important/i, '').trim().split(/\s+/)
        .map((p) => parseLengthPx(p, vars))
      if (parts[0] !== null && parts[0] !== undefined) {
        top = parts[0]
        bottom = parts.length >= 2 && parts[1] !== null ? parts[1] : parts[0]
      }
    } else if (prop === 'scroll-margin-top') {
      const v = parseLengthPx(raw, vars)
      if (v !== null) top = v
    } else if (prop === 'scroll-margin-bottom') {
      const v = parseLengthPx(raw, vars)
      if (v !== null) bottom = v
    }
  }
  return {
    top: top ?? rootScrollPadTop,
    bottom: bottom ?? rootScrollPadBottom,
  }
}

/** Audit WCAG 2.2 SC 2.4.11 (Focus Not Obscured — Minimum) and SC 2.4.7
 *  (Focus Visible) across the real stylesheets, resolving declarations per
 *  required focus selector in cascade order (last write wins). */
function auditFocusNotObscured(
  cssList: string[],
  requiredFocusVisibleSelectors: string[],
): FocusAuditResult {
  const vars = extractCustomProperties(cssList)
  const allRules = cssList.flatMap(parseCssRules)
  const baseRules = allRules.filter((r) => r.media === null)
  const mediaBranches = [...new Set(allRules.map((r) => r.media).filter((m): m is string => m !== null))]

  const violations: string[] = []
  const stickyOrFixedBars: FocusAuditResult['stickyOrFixedBars'] = []

  // Collect any sticky/fixed bars across all rules.
  for (const rule of allRules) {
    const decls = rule.declarations
    const pos = (decls.position ?? '').replace(/!important/i, '').trim().toLowerCase()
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
  }

  let overallMinTop = Infinity
  let overallMinBottom = Infinity

  function auditBranch(rules: CssRule[], branch: string) {
    // 1. Check root scroll-padding (cascade order, last write wins).
    let rootScrollPadTop = 0
    let rootScrollPadBottom = 0
    for (const rule of rules) {
      if (rule.selectors.some((s) => /^(html|:root|\*)$/.test(s))) {
        const spTop = parseLengthPx(rule.declarations['scroll-padding-top'], vars)
        const spBottom = parseLengthPx(rule.declarations['scroll-padding-bottom'], vars)
        if (spTop !== null) rootScrollPadTop = spTop
        if (spBottom !== null) rootScrollPadBottom = spBottom
      }
    }

    // 2. Check ANY `:focus` / `:focus-visible` rule for silent outline suppression.
    const seenFocusSelectors = new Set<string>()
    for (const rule of rules) {
      for (const sel of rule.selectors) {
        if (/:focus(?:-visible)?\b/.test(sel)) seenFocusSelectors.add(sel)
      }
    }
    for (const sel of seenFocusSelectors) {
      const merged: Record<string, string> = {}
      for (const rule of rules) {
        if (rule.selectors.includes(sel)) {
          for (const [k, v] of Object.entries(rule.declarations)) {
            delete merged[k]
            merged[k] = v
          }
        }
      }
      const status = evaluateOutline(merged, vars)
      if (status.state === 'suppressed' && !hasVisibleFocusReplacement(merged, vars)) {
        violations.push(`[${branch}] focus outline suppressed without visible replacement on "${sel}" (${status.reason})`)
      }
    }

    // 3. Per-selector cascade audit for EVERY required focus-visible selector
    //    AND its `:focus` twin (so programmatic `.focus()` also has scroll clearance).
    for (const requiredFv of requiredFocusVisibleSelectors) {
      const focusTwin = requiredFv.replace(/:focus-visible\b/, ':focus')
      const fvDecls: Record<string, string> = {}
      const focusDecls: Record<string, string> = {}
      const combinedScrollDecls: Record<string, string> = {}

      for (const rule of rules) {
        if (rule.selectors.includes(focusTwin)) {
          for (const [k, v] of Object.entries(rule.declarations)) {
            delete focusDecls[k]
            focusDecls[k] = v
            delete combinedScrollDecls[k]
            combinedScrollDecls[k] = v
          }
        }
        if (rule.selectors.includes(requiredFv)) {
          for (const [k, v] of Object.entries(rule.declarations)) {
            delete fvDecls[k]
            fvDecls[k] = v
            delete combinedScrollDecls[k]
            combinedScrollDecls[k] = v
          }
        }
      }

      const outlineStatus = evaluateOutline(fvDecls, vars)
      if (outlineStatus.state !== 'visible' && !hasVisibleFocusReplacement(fvDecls, vars)) {
        violations.push(
          `[${branch}] missing visible :focus-visible ring (>= ${MIN_FOCUS_OUTLINE_PX}px) for "${requiredFv}"`,
        )
      }

      // Verify scroll-margin clearance on `:focus` (covers programmatic `.focus()`
      // after clicks) AND on combined `:focus` + `:focus-visible` (catches later
      // `:focus-visible { scroll-margin-top: 0 }` overrides!).
      const focusMargins = resolveScrollMargins(focusDecls, vars, rootScrollPadTop, rootScrollPadBottom)
      const combinedMargins = resolveScrollMargins(combinedScrollDecls, vars, rootScrollPadTop, rootScrollPadBottom)
      const effectiveTop = Math.min(focusMargins.top, combinedMargins.top)
      const effectiveBottom = Math.min(focusMargins.bottom, combinedMargins.bottom)

      if (effectiveTop < overallMinTop) overallMinTop = effectiveTop
      if (effectiveBottom < overallMinBottom) overallMinBottom = effectiveBottom

      if (effectiveTop < MIN_SCROLL_MARGIN_PX) {
        violations.push(
          `[${branch}] "${focusTwin}" / "${requiredFv}" scroll-margin-top is ${effectiveTop}px (< ${MIN_SCROLL_MARGIN_PX}px, SC 2.4.11)`,
        )
      }
      if (effectiveBottom < MIN_SCROLL_MARGIN_PX) {
        violations.push(
          `[${branch}] "${focusTwin}" / "${requiredFv}" scroll-margin-bottom is ${effectiveBottom}px (< ${MIN_SCROLL_MARGIN_PX}px, SC 2.4.11)`,
        )
      }

      for (const bar of stickyOrFixedBars) {
        if (bar.edge === 'top' || bar.edge === 'unknown') {
          if (effectiveTop < bar.estimatedHeightPx) {
            violations.push(
              `[${branch}] ${bar.position} bar "${bar.selector}" (~${bar.estimatedHeightPx}px) can obscure "${requiredFv}" (scroll-margin-top ${effectiveTop}px < ${bar.estimatedHeightPx}px, SC 2.4.11)`,
            )
          }
        }
        if (bar.edge === 'bottom') {
          if (effectiveBottom < bar.estimatedHeightPx) {
            violations.push(
              `[${branch}] ${bar.position} bar "${bar.selector}" (~${bar.estimatedHeightPx}px) can obscure "${requiredFv}" (scroll-margin-bottom ${effectiveBottom}px < ${bar.estimatedHeightPx}px, SC 2.4.11)`,
            )
          }
        }
      }
    }
  }

  auditBranch(baseRules, 'base')
  for (const media of mediaBranches) {
    auditBranch(allRules.filter((r) => r.media === null || r.media === media), `@media ${media}`)
  }

  return {
    violations,
    stickyOrFixedBars,
    minScrollMarginTopPx: overallMinTop === Infinity ? 0 : overallMinTop,
    minScrollMarginBottomPx: overallMinBottom === Infinity ? 0 : overallMinBottom,
  }
}

const CAPTCHA_PATTERN = /\b(captcha|recaptcha|hcaptcha|turnstile|i am not a robot|prove you are human|solve the puzzle|type the characters|select all images)\b/i

/** Audit WCAG 2.2 SC 3.3.8 (Accessible Authentication — Minimum) against a
 *  rendered DOM container — scanning credential inputs directly even when
 *  wrapped in a bare `<div>` rather than a `<form>`. */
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

  // 2. Scan ALL credential inputs directly (inside <form> OR bare <div>).
  const auditedAuthInputs = new Set<HTMLInputElement>()
  const authInputs: HTMLInputElement[] = []

  // Every password input anywhere in the container is an auth input.
  for (const pw of Array.from(container.querySelectorAll<HTMLInputElement>('input[type="password"]'))) {
    if (!auditedAuthInputs.has(pw)) {
      auditedAuthInputs.add(pw)
      authInputs.push(pw)
    }
    const scope = pw.closest('form') ?? pw.parentElement ?? container
    for (const sibling of Array.from(
      scope.querySelectorAll<HTMLInputElement>('input:not([type="hidden"]):not([type="submit"]):not([type="checkbox"]):not([type="radio"])'),
    )) {
      if (!auditedAuthInputs.has(sibling)) {
        auditedAuthInputs.add(sibling)
        authInputs.push(sibling)
      }
    }
  }

  for (const input of authInputs) {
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

  // 3. Non-auth text fields (e.g., member report intake) must still allow pasting.
  for (const field of Array.from(container.querySelectorAll<HTMLElement>('input, textarea'))) {
    if (field instanceof HTMLInputElement && auditedAuthInputs.has(field)) continue
    const ev = new Event('paste', { bubbles: true, cancelable: true })
    field.dispatchEvent(ev)
    if (ev.defaultPrevented) {
      violations.push(`paste event blocked on ${field.tagName.toLowerCase()}#${field.id || '(no-id)'}`)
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

const CONSOLE_POPULATED_READS: Record<string, unknown> = {
  '/api/console/session/whoami': {
    operator_id: 'op-1',
    handle: 'dean-rivera',
    display_name: 'Dean Rivera',
    tenant_id: 't-1',
    seat: 'dean',
  },
  '/api/console/send-posture/serious-event': {
    active: true,
    campus_wide_active: false,
    automation_suspended: false,
    episodes: [
      {
        mode_id: '11111111-2222-4333-8444-555555555522',
        activated_by: 'dean-rivera',
        reason: 'Steam line isolation near Cadwell Commons',
        scope_zone: 'cadwell-commons',
        activated_at: '2026-10-31T11:30:00.000Z',
        ttl_minutes: 60,
        expires_at: '2026-10-31T12:30:00.000Z',
        supersedes_mode_id: '11111111-2222-4333-8444-555555555521',
      },
    ],
    this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
  },
  '/api/console/send-posture': {
    sends_open: true,
    frozen_for_campus: false,
    thrown_by: null,
    reason: null,
    at: null,
    last_beat_at: null,
  },
  '/api/console/beat-alarm': {
    page_id: null,
    raised_at: null,
    delivery: null,
    seat_ref: null,
    hold_scope: null,
    acknowledged_by: null,
    acknowledged_at: null,
    observer_looked_at: null,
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
  '/api/console/escalations': {
    escalations: [
      {
        task_id: 'aaaaaaaa-0000-4000-8000-00000000c221',
        member_ref: 'member-wcag22-a1',
        notice_id: 'ffffffff-0000-4000-8000-00000000c220',
        reason: 'dispatch_expired',
        high_need: true,
        opened_at: '2026-10-31T11:45:00Z',
        notice_owner_ref: 'duty-safety-lead',
        notice_urgency: 'urgent',
        notice_harm_correction: false,
        notice_state: 'dispatch_expired',
        holding_id: 'bbbbbbbb-0000-4000-8000-00000000c221',
        held_by: 'dean-rivera',
        holder_basis: 'on_call_contact',
        held_since: '2026-10-31T11:50:00Z',
        ack_due: '2026-10-31T11:55:00Z',
      },
    ],
  },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': {
    pages: [],
    assignments: [],
    follow_ups: [
      {
        task_id: 'aaaaaaaa-0000-4000-8000-00000000c221',
        notice_id: 'ffffffff-0000-4000-8000-00000000c220',
        card_id: 'eeeeeeee-0000-4000-8000-00000000c220',
        holding_id: 'bbbbbbbb-0000-4000-8000-00000000c221',
        held_by: 'dean-rivera',
        held_since: '2026-10-31T11:50:00Z',
        ack_due: '2026-10-31T11:55:00Z',
      },
    ],
  },
  '/api/console/record-requests': {
    requests: [
      {
        request_id: 'req-wcag22-1',
        reference: 'RR-2026-0001',
        created_at: '2026-10-31T12:00:00Z',
        age_minutes: 15,
        state: 'waiting',
        routed_to: 'officer',
        escalated: false,
        passed_by: null,
        pass_reason: null,
        interim_class: null,
        final_class: null,
        final_by: null,
        words: 'Fictional record request for WCAG 2.2 AA verification.',
        words_removed: false,
      },
    ],
    floods: [],
    second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  },
  '/api/console/appeals': {
    appeals: [
      {
        appeal_id: '11111111-0000-4000-8000-00000000c652',
        card_id: 'eeeeeeee-0000-4000-8000-00000000c652',
        state: 'routed',
        held_by: 'dean-rivera',
        concerns: {
          report_id: 'ffffffff-0000-4000-8000-00000000c652',
          description: 'Fictional appeal for WCAG 2.2 AA verification.',
        },
        opened_at: '2026-10-31T12:00:00Z',
        overlay: 'none',
        emergency: false,
        this_seat: {
          may_answer: true,
          may_take_over: false,
          code: null,
          message: null,
        },
      },
    ],
  },
  '/api/console/oncall/roster': {
    revision: 1,
    primary: { seat_ref: 'oncall-primary', endpoint_tail: '42' },
    backup: null,
  },
  '/api/console/pages/manual-required': {
    pages: [],
    prompt: 'No manual path needed.',
  },
  '/api/console/retention': {
    active_policy: null,
    policy_history: [],
    pending_proposals: [],
    legal_holds: [],
    clocks: [],
    can_manage_policy: true,
    can_manage_holds: true,
    can_manage_person_holds: true,
  },
}

const REAL_CONTROLS: ControlSubject[] = [
  // Member surface (`web/src/tokens.css`)
  { name: 'member button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.55, defaultDisplay: 'inline-block' },
  { name: 'member input', matchSelectors: ['input', 'textarea, input'], baseFontPx: 16, baseLineHeight: 1.55, defaultDisplay: 'inline-block' },
  { name: 'member textarea', matchSelectors: ['textarea', 'textarea, input'], baseFontPx: 16, baseLineHeight: 1.55, defaultDisplay: 'inline-block' },
  { name: 'member select', matchSelectors: ['select'], baseFontPx: 16, baseLineHeight: 1.55, defaultDisplay: 'inline-block', isNativeSelect: true },
  // Operator console (`console-tokens.css` + `console-shell.css`, layered over `tokens.css`)
  { name: 'console .fill', matchSelectors: ['button', '.console button', '.console .fill'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  // Evaluate `.ghost` with `defaultDisplay: 'inline'` (e.g. `<a>`) so CSS must set `display: inline-block` for min-height/min-width to take effect.
  { name: 'console a.ghost', matchSelectors: ['.console .ghost'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline' },
  { name: 'console button.ghost.freezecover', matchSelectors: ['button', '.console button', '.console .ghost', '.console .freezecover'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console .quiet', matchSelectors: ['button', '.console button', '.console .quiet'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console a.sealbtn', matchSelectors: ['.console .sealbtn'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline' },
  { name: 'console .reasonin', matchSelectors: ['input', 'textarea, input', '.console input', '.console .reasonin'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console .signin input', matchSelectors: ['input', 'textarea, input', '.console input', '.console .signin input'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console .signin a.fill', matchSelectors: ['.console .fill', '.console .signin .fill', '.console .signin a.fill'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline' },
  { name: 'console .ledger-cutoff input', matchSelectors: ['input', 'textarea, input', '.console input', '.console .ledger-cutoff input'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console .ledger-cutoff-controls button', matchSelectors: ['button', '.console button', '.console .quiet', '.console .ledger-cutoff-controls button'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console .signhold.freezethrow', matchSelectors: ['button', '.console button', '.console .fill', '.console .signhold', '.console .freezethrow'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' },
  { name: 'console bare select (RecordRequests)', matchSelectors: ['select', '.console select'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block', isNativeSelect: true },
  { name: 'console summary', matchSelectors: ['summary', '.console summary'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'list-item' },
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

    it('kill table: catches sub-24px controls, inline display ignoring min-height, media-masked desktop bugs, @charset/@import, and .small/min-height:0 rules', () => {
      const broken18px = auditTargetSizes(
        ['button { font-size: 12px; line-height: 1; height: 18px; padding: 0; }'],
        [{ name: 'tiny button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5, defaultDisplay: 'inline-block' }],
      )
      expect(broken18px).toHaveLength(1)
      expect(broken18px[0].estimatedHeightPx).toBeLessThan(24)

      const brokenFreezeCover = auditTargetSizes(
        [
          '.console { --fs-link: 14px; } .console .ghost { font: 500 var(--fs-link) / 1.2 var(--ui); border: none; }',
          '.console .freezecover { padding: 0; }',
        ],
        [{ name: 'console .ghost.freezecover', matchSelectors: ['.console .ghost', '.console .freezecover'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline-block' }],
      )
      expect(brokenFreezeCover).toHaveLength(1)
      expect(brokenFreezeCover[0].estimatedHeightPx).toBeCloseTo(16.8, 1)

      // P1-2: display: inline ignores min-height / min-width
      const inlineAnchor = auditTargetSizes(
        ['a.ghost { display: inline; font-size: 14px; line-height: 1.2; min-height: 24px; min-width: 24px; padding: 0; }'],
        [{ name: 'inline a.ghost', matchSelectors: ['a.ghost'], baseFontPx: 16, baseLineHeight: 1.6, defaultDisplay: 'inline' }],
      )
      expect(inlineAnchor).toHaveLength(1)
      expect(inlineAnchor[0].effectiveDisplay).toBe('inline')
      expect(inlineAnchor[0].estimatedHeightPx).toBeCloseTo(16.8, 1)

      // P1-2: @media branch must NOT rescue a broken desktop/base rule
      const mediaMaskedDesktop = auditTargetSizes(
        ['button { height: 14px; width: 40px; padding: 0; } @media (max-width: 600px) { button { height: 44px; min-height: 44px; } }'],
        [{ name: 'desktop tiny button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5, defaultDisplay: 'inline-block' }],
      )
      expect(mediaMaskedDesktop).toHaveLength(1)
      expect(mediaMaskedDesktop[0].branch).toBe('base')

      // P1-2: @media branch that shrinks a healthy base button below 24px must fail
      const mediaShrinksMobile = auditTargetSizes(
        ['button { height: 44px; width: 44px; padding: 0; } @media (max-width: 600px) { button { height: 18px; } }'],
        [{ name: 'mobile shrunk button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5, defaultDisplay: 'inline-block' }],
      )
      expect(mediaShrinksMobile).toHaveLength(1)
      expect(mediaShrinksMobile[0].branch).toContain('@media')

      // P1-2: semicolon-terminated @charset / @import must NOT swallow the next rule
      const afterCharset = auditTargetSizes(
        ['@charset "utf-8"; @import url("./other.css"); button { height: 10px; width: 10px; padding: 0; }'],
        [{ name: 'button after charset', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5, defaultDisplay: 'inline-block' }],
      )
      expect(afterCharset).toHaveLength(1)
      expect(afterCharset[0].estimatedHeightPx).toBe(10)

      const brokenSelect = auditTargetSizes(
        ['body { margin: 0; }'],
        [{ name: 'bare select', matchSelectors: ['select'], baseFontPx: 16, baseLineHeight: 1.55, defaultDisplay: 'inline-block', isNativeSelect: true }],
      )
      expect(brokenSelect).toHaveLength(1)

      const narrowButton = auditTargetSizes(
        ['button { min-height: 24px; padding: 4px 0; border: none; }'],
        [{ name: 'narrow icon button', matchSelectors: ['button'], baseFontPx: 16, baseLineHeight: 1.5, defaultDisplay: 'inline-block' }],
      )
      expect(narrowButton).toHaveLength(1)
      expect(narrowButton[0].reason).toContain('horizontal target size')

      // P2-3: .small class selector is NOT skipped; min-height: 0 and min-width < 24 are caught
      expect(auditSub24InteractiveRules(['.console .tab { height: 20px; }'])).toHaveLength(1)
      expect(auditSub24InteractiveRules(['button.small { height: 18px; }'])).toHaveLength(1)
      expect(auditSub24InteractiveRules(['button { min-height: 0; }'])).toHaveLength(1)
      expect(auditSub24InteractiveRules(['button { min-width: 16px; }'])).toHaveLength(1)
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
          ':where([tabindex]):focus-visible',
        ],
      )
      expect(memberAudit.violations).toEqual([])
      expect(memberAudit.minScrollMarginTopPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
      expect(memberAudit.minScrollMarginBottomPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)

      const consoleAudit = auditFocusNotObscured(
        [consoleTokensCss, consoleShellCss],
        ['.console :focus-visible'],
      )
      expect(consoleAudit.violations).toEqual([])
      expect(consoleAudit.minScrollMarginTopPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
      expect(consoleAudit.minScrollMarginBottomPx).toBeGreaterThanOrEqual(MIN_SCROLL_MARGIN_PX)
    })

    it('kill table: catches sticky/fixed obscuration, no-op outline/shadow/border, transparent outline, partial selector coverage, and later scroll-margin: 0 override', () => {
      const stickyObscures = auditFocusNotObscured(
        [
          'header.safety { position: sticky; top: 0; height: 64px; }',
          'button:focus { scroll-margin-top: 24px; scroll-margin-bottom: 24px; }',
          'button:focus-visible { outline: 2px solid #7aa2ff; }',
        ],
        ['button:focus-visible'],
      )
      expect(stickyObscures.stickyOrFixedBars).toHaveLength(1)
      expect(stickyObscures.violations.some((v) => v.includes('obscure'))).toBe(true)

      const fixedFooterObscures = auditFocusNotObscured(
        [
          'footer.bar { position: fixed; bottom: 0; height: 48px; }',
          'button:focus { scroll-margin-top: 32px; scroll-margin-bottom: 24px; }',
          'button:focus-visible { outline: 2px solid #7aa2ff; }',
        ],
        ['button:focus-visible'],
      )
      expect(fixedFooterObscures.violations.some((v) => v.includes('scroll-margin-bottom'))).toBe(true)

      // P1-1: outline: none with box-shadow: none / border: none / border: 0 MUST fail
      const noneBoxShadow = auditFocusNotObscured(
        [
          'button:focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
          'button:focus-visible { outline: none; box-shadow: none; }',
        ],
        ['button:focus-visible'],
      )
      expect(noneBoxShadow.violations.some((v) => v.includes('suppressed'))).toBe(true)

      const noneBorder = auditFocusNotObscured(
        [
          'button:focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
          'button:focus-visible { outline: none; border: none; }',
        ],
        ['button:focus-visible'],
      )
      expect(noneBorder.violations.some((v) => v.includes('suppressed'))).toBe(true)

      // P1-1: transparent outline, outline-style: none, outline-width: 0, 2px none #fff
      for (const badOutline of [
        'outline: 2px solid transparent;',
        'outline: 2px none #ffffff;',
        'outline: 2px solid #7aa2ff; outline-style: none;',
        'outline: 2px solid #7aa2ff; outline-width: 0;',
      ]) {
        const res = auditFocusNotObscured(
          [
            'button:focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
            `button:focus-visible { ${badOutline} }`,
          ],
          ['button:focus-visible'],
        )
        expect(res.violations.some((v) => v.includes('suppressed'))).toBe(true)
      }

      // P1-1: scroll-margin set ONLY on a:focus (not button:focus) MUST fail for button
      const partialScrollMargin = auditFocusNotObscured(
        [
          'a:focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
          'a:focus-visible, button:focus-visible { outline: 2px solid #7aa2ff; }',
        ],
        ['a:focus-visible', 'button:focus-visible'],
      )
      expect(partialScrollMargin.violations.some((v) => v.includes('button:focus') && v.includes('scroll-margin-top'))).toBe(true)

      // P1-1: later cascade override `.console :focus-visible { scroll-margin-top: 0; }` MUST fail
      const laterOverrideZero = auditFocusNotObscured(
        [
          '.console :focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
          '.console :focus-visible { outline: 2px solid #e8eaed; }',
          '.console :focus-visible { scroll-margin-top: 0; }',
        ],
        ['.console :focus-visible'],
      )
      expect(laterOverrideZero.violations.some((v) => v.includes('scroll-margin-top is 0px'))).toBe(true)

      const missingTabindex = auditFocusNotObscured(
        [
          'button:focus { scroll-margin-top: 32px; scroll-margin-bottom: 32px; }',
          'button:focus-visible { outline: 2px solid #7aa2ff; }',
        ],
        ['button:focus-visible', ':where([tabindex]):focus-visible'],
      )
      expect(missingTabindex.violations.some((v) => v.includes(':where([tabindex]):focus-visible'))).toBe(true)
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

    it('kill table: catches blocked paste, autocomplete="off", missing autocomplete, div-wrapped password inputs, and CAPTCHA gates', () => {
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

      // P2-4: <div>-wrapped password input (no <form>) MUST still be audited
      const divWrapped = render(
        <div>
          <input id="div-u" autoComplete="username" />
          <input id="div-p" type="password" autoComplete="off" onPaste={(e) => e.preventDefault()} />
        </div>,
      )
      const divViolations = auditAccessibleAuth(divWrapped.container)
      expect(divViolations.some((v) => v.includes('paste blocked'))).toBe(true)
      expect(divViolations.some((v) => v.includes('autocomplete="off"'))).toBe(true)
      divWrapped.unmount()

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

    it('passes axe-core WCAG 2.2 AA tags on /, /emergency-help, /console (sign-in), and populated /console (signed-in)', async () => {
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

      // 3. Operator console signed-in POPULATED surface (RecordRequests <select> + hold buttons + Dispatch follow-up)
      vi.restoreAllMocks()
      const consoleKeys = Object.keys(CONSOLE_POPULATED_READS).sort((a, b) => b.length - a.length)
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        const url = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url
        const key = consoleKeys.find((k) => url.startsWith(k))
        return new Response(JSON.stringify(key ? CONSOLE_POPULATED_READS[key] : {}), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      })
      const consoleView = await mountRoute('/console')
      await waitFor(() => {
        expect(consoleView.container.querySelector('.freezecover')).toBeTruthy()
        expect(consoleView.container.querySelector('.sebox .seep')).toBeTruthy()
        expect(consoleView.container.querySelectorAll('select').length).toBeGreaterThanOrEqual(2)
        expect(consoleView.container.querySelectorAll('button.signhold').length).toBeGreaterThanOrEqual(2)
      })
      expect(consoleView.queryByText('Chain')).toBeNull()
      expect(consoleView.getByText('Supersedes')).toBeTruthy()
      const consoleAxe = await axe.run(consoleView.container, {
        runOnly: WCAG22_RUN_ONLY,
        resultTypes: ['violations', 'incomplete'],
      })
      expect(consoleAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    })
  })
})
