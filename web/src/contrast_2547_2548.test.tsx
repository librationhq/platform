// Automated Vitest witnesses for #2547 (CSS color-scheme + <option> dark-mode
// contrast) and #2548 (WCAG 2.2 AA SC 1.4.11 >= 3.0:1 non-text contrast on
// active form controls and .quiet bordered buttons across member & console).
/// <reference types="vite/client" />
import consoleTokensCss from './console/console-tokens.css?raw'
import consoleShellCss from './console/console-shell.css?raw'

import { describe, expect, it } from 'vitest'

// Mirror `wcag22.test.tsx`: `web/vitest.config.ts` narrows `css.include` to the
// two console sheets, so `tokens.css?raw` is stubbed to `''` under Vitest.
// Read the real bytes of `tokens.css` directly via Node's builtin `node:fs`.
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

const LIGHT_MEDIA = '(prefers-color-scheme: light)'
const WCAG_NON_TEXT_MIN = 3.0
const WCAG_TEXT_AA_MIN = 4.5

type RGB = [number, number, number]
type CssRule = {
  selectors: string[]
  declarations: Record<string, string>
  media: string | null
}

function stripComments(css: string): string {
  return css.replace(/\/\*[\s\S]*?\*\//g, '')
}

function parseCssRules(css: string): CssRule[] {
  const clean = stripComments(css)
  const rules: CssRule[] = []

  function walk(src: string, media: string | null) {
    let i = 0
    while (i < src.length) {
      while (i < src.length && /\s/.test(src[i])) i++
      if (i >= src.length) break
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
      if (/^@(?:-webkit-|-moz-)?keyframes\b|^@font-face\b/i.test(prelude)) continue
      if (/^@media\b/i.test(prelude)) {
        const cond = prelude.replace(/^@media\s*/i, '').replace(/\s+/g, ' ').trim()
        walk(body, media ? `${media} and ${cond}` : cond)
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

function activeRules(cssList: string[], light: boolean): CssRule[] {
  return cssList
    .flatMap(parseCssRules)
    .filter((r) => r.media === null || (light && r.media === LIGHT_MEDIA))
}

function customProps(cssList: string[], scopeSelector: string, light: boolean): Record<string, string> {
  const vars: Record<string, string> = {}
  for (const rule of activeRules(cssList, light)) {
    if (rule.selectors.includes(scopeSelector)) {
      for (const [k, v] of Object.entries(rule.declarations)) {
        if (k.startsWith('--')) vars[k] = v
      }
    }
  }
  return vars
}

function mergedDecls(cssList: string[], matchSelectors: string[], light: boolean): Record<string, string> {
  const wanted = new Set(matchSelectors)
  const merged: Record<string, string> = {}
  for (const rule of activeRules(cssList, light)) {
    if (rule.selectors.some((s) => wanted.has(s))) {
      Object.assign(merged, rule.declarations)
    }
  }
  return merged
}

function resolveVars(raw: string, vars: Record<string, string>): string {
  let out = raw.trim()
  for (let pass = 0; pass < 6; pass++) {
    const next = out.replace(/var\(\s*(--[a-z0-9-]+)\s*(?:,\s*([^)]+))?\)/gi, (_, name: string, fallback?: string) => {
      if (name in vars) return vars[name]
      return fallback ? fallback.trim() : `var(${name})`
    })
    if (next === out) break
    out = next
  }
  return out
}

function channelLin(v: number): number {
  const c = v / 255
  return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
}

function relLuminance([r, g, b]: RGB): number {
  return 0.2126 * channelLin(r) + 0.7152 * channelLin(g) + 0.0722 * channelLin(b)
}

function contrastRatio(c1: RGB, c2: RGB): number {
  const l1 = relLuminance(c1)
  const l2 = relLuminance(c2)
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)
}

function parseColor(value: string, over?: RGB): RGB {
  const val = value.trim()
  if (val.startsWith('#')) {
    let h = val.slice(1)
    if (h.length === 3) h = h.split('').map((c) => c + c).join('')
    if (h.length !== 6) throw new Error(`Unsupported hex color: ${value}`)
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]
  }
  const m = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)$/i.exec(val)
  if (!m) throw new Error(`Unsupported color: ${value}`)
  const [r, g, b] = [Number(m[1]), Number(m[2]), Number(m[3])]
  const a = m[4] !== undefined ? Number(m[4]) : 1
  if (a >= 1) return [Math.round(r), Math.round(g), Math.round(b)]
  if (!over) throw new Error(`Translucent color ${value} requires compositing background`)
  return [
    Math.round(r * a + over[0] * (1 - a)),
    Math.round(g * a + over[1] * (1 - a)),
    Math.round(b * a + over[2] * (1 - a)),
  ]
}

function extractBorderColor(decls: Record<string, string>, vars: Record<string, string>): string | null {
  if (decls['border-color']) return resolveVars(decls['border-color'], vars)
  if (!decls.border) return null
  const resolved = resolveVars(decls.border, vars)
  if (/\b(?:none|hidden)\b/i.test(resolved)) return null
  const match = /(rgba?\([^)]+\)|#[0-9a-fA-F]{3,8})/.exec(resolved)
  return match ? match[1] : null
}

function auditBorderContrast(
  cssList: string[],
  scope: string,
  selectors: string[],
  surfaces: string[],
  fillToken: string | null,
  light: boolean,
): Record<string, number> {
  const vars = customProps(cssList, scope, light)
  const decls = mergedDecls(cssList, selectors, light)
  const rawBorder = extractBorderColor(decls, vars)
  if (!rawBorder) throw new Error(`No border color on ${selectors.join(', ')} (light=${light})`)

  const out: Record<string, number> = {}
  if (fillToken) {
    const fillRgb = parseColor(vars[fillToken])
    const borderRgb = parseColor(rawBorder, fillRgb)
    out[`fill:${fillToken}`] = contrastRatio(borderRgb, fillRgb)
    for (const s of surfaces) {
      out[`surface:${s}`] = contrastRatio(borderRgb, parseColor(vars[s]))
    }
  } else {
    for (const s of surfaces) {
      const surfRgb = parseColor(vars[s])
      out[`surface:${s}`] = contrastRatio(parseColor(rawBorder, surfRgb), surfRgb)
    }
  }
  return out
}

function auditOptionContrast(
  cssList: string[],
  scope: string,
  selectors: string[],
  light: boolean,
): number {
  const vars = customProps(cssList, scope, light)
  const decls = mergedDecls(cssList, selectors, light)
  const rawBg = decls.background ?? decls['background-color']
  const rawFg = decls.color
  if (!rawBg || !rawFg) {
    throw new Error(`Missing explicit background/color on ${selectors.join(', ')} (light=${light})`)
  }
  const bgRgb = parseColor(resolveVars(rawBg, vars))
  const fgRgb = parseColor(resolveVars(rawFg, vars), bgRgb)
  return contrastRatio(fgRgb, bgRgb)
}

describe('#2547 — CSS color-scheme & <option> dark/light contrast', () => {
  it('declares color-scheme: dark on :root and .console, and light under prefers-color-scheme: light', () => {
    expect(mergedDecls([tokensCss], [':root'], false)['color-scheme']).toBe('dark')
    expect(mergedDecls([consoleTokensCss, consoleShellCss], ['.console'], false)['color-scheme']).toBe('dark')
    expect(mergedDecls([consoleTokensCss, consoleShellCss], ['.console'], true)['color-scheme']).toBe('light')
  })

  it('explicitly styles <select> and <option> with >= 4.5:1 text contrast across member & console themes', () => {
    expect(auditOptionContrast([tokensCss], ':root', ['select'], false)).toBeGreaterThanOrEqual(WCAG_TEXT_AA_MIN)
    expect(auditOptionContrast([tokensCss], ':root', ['select option'], false)).toBeGreaterThanOrEqual(WCAG_TEXT_AA_MIN)

    const consoleSheets = [consoleTokensCss, consoleShellCss]
    for (const light of [false, true]) {
      expect(auditOptionContrast(consoleSheets, '.console', ['.console select'], light)).toBeGreaterThanOrEqual(WCAG_TEXT_AA_MIN)
      expect(auditOptionContrast(consoleSheets, '.console', ['.console select option'], light)).toBeGreaterThanOrEqual(WCAG_TEXT_AA_MIN)
      expect(auditOptionContrast(consoleSheets, '.console', ['.console select.reasonin option'], light)).toBeGreaterThanOrEqual(WCAG_TEXT_AA_MIN)
    }
  })

  it('kill table: catches cascade clobbering of color-scheme and unstyled/low-contrast <option>', () => {
    const clobbered = '@media (prefers-color-scheme: light) { .console { color-scheme: light; } } .console { color-scheme: dark; }'
    expect(mergedDecls([clobbered], ['.console'], true)['color-scheme']).not.toBe('light')
    expect(() =>
      auditOptionContrast(['.console { --raised: #17181b; --ink: #e8eaed; }'], '.console', ['.console select.reasonin option'], false),
    ).toThrow()
  })
})

describe('#2548 — WCAG 2.2 AA SC 1.4.11 (>= 3.0:1) active control & .quiet borders', () => {
  it('member active inputs, textareas, and selects meet >= 3.0:1 against --lb-bg and --lb-surface', () => {
    for (const sels of [['textarea', 'input'], ['select']]) {
      const ratios = auditBorderContrast([tokensCss], ':root', sels, ['--lb-bg', '--lb-surface'], '--lb-surface', false)
      for (const ratio of Object.values(ratios)) {
        expect(ratio).toBeGreaterThanOrEqual(WCAG_NON_TEXT_MIN)
      }
    }
  })

  it('console active inputs, selects, and .quiet buttons meet >= 3.0:1 in BOTH dark and light themes', () => {
    const sheets = [consoleTokensCss, consoleShellCss]
    const subjects: Array<[string[], string[], string | null]> = [
      [['.console .quiet'], ['--field', '--raised', '--raised-hi'], null],
      [['.console select'], ['--field', '--raised', '--raised-hi'], '--sunk'],
      [['.console .reasonin'], ['--field', '--raised', '--raised-hi'], '--sunk'],
      [['.console .signin input'], ['--raised', '--raised-hi'], '--sunk'],
      [['.console .ledger-cutoff input'], ['--field'], '--sunk'],
    ]
    for (const light of [false, true]) {
      for (const [sels, surfaces, fill] of subjects) {
        const ratios = auditBorderContrast(sheets, '.console', sels, surfaces, fill, light)
        for (const ratio of Object.values(ratios)) {
          expect(ratio).toBeGreaterThanOrEqual(WCAG_NON_TEXT_MIN)
        }
      }
    }
  })

  it('kill table: reproduces original #2548 failures on member --lb-hair and console --hair-strong', () => {
    const origMember = ':root { --lb-bg: #0f1115; --lb-surface: #171a21; --lb-hair: #2a2f3a; } textarea, input { background: var(--lb-surface); border: 1px solid var(--lb-hair); }'
    const mRatios = auditBorderContrast([origMember], ':root', ['textarea', 'input'], ['--lb-bg', '--lb-surface'], '--lb-surface', false)
    for (const ratio of Object.values(mRatios)) {
      expect(ratio).toBeLessThan(WCAG_NON_TEXT_MIN)
    }

    const origConsole = `
      .console { --field: #0d0e10; --raised: #17181b; --raised-hi: #1b1c20; --sunk: #08090b; --hair-strong: rgba(235, 237, 240, .18); }
      @media (prefers-color-scheme: light) { .console { --field: #f1f2f4; --raised: #ffffff; --raised-hi: #ffffff; --sunk: #e5e7ea; --hair-strong: rgba(23, 25, 28, .2); } }
      .console .quiet { background: none; border: 1px solid var(--hair-strong); }
    `
    for (const light of [false, true]) {
      const qRatios = auditBorderContrast([origConsole], '.console', ['.console .quiet'], ['--field', '--raised', '--raised-hi'], null, light)
      for (const ratio of Object.values(qRatios)) {
        expect(ratio).toBeLessThan(WCAG_NON_TEXT_MIN)
      }
    }
  })
})
