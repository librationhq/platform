/// <reference types="vite/client" />
import consoleShellCss from './console-shell.css?raw'
import consoleTokensCss from './console-tokens.css?raw'

import { describe, expect, it } from 'vitest'

type CssRule = {
  selectors: string[]
  declarations: Record<string, string>
  media: string | null
}

type Rgb = readonly [number, number, number]

const GRADIENT_FN = /\b(?:repeating-)?(?:linear|radial|conic)-gradient\s*\(/i
const LIGHT_SCOPE = '@media (prefers-color-scheme: light)'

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

      if (/^@(?:-webkit-|-moz-)?keyframes\b/i.test(prelude)) continue
      if (prelude.startsWith('@media')) {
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
        const val = part.slice(colon + 1).trim().replace(/\s+/g, ' ')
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

function findGradientBackgrounds(css: string): Array<{ selector: string; property: string; value: string }> {
  const hits: Array<{ selector: string; property: string; value: string }> = []
  for (const rule of parseCssRules(css)) {
    for (const prop of ['background', 'background-image']) {
      const value = rule.declarations[prop]
      if (value && GRADIENT_FN.test(value)) {
        hits.push({ selector: rule.selectors.join(', '), property: prop, value })
      }
    }
  }
  return hits
}

function extractBraceBlock(css: string, marker: string): string {
  const idx = css.indexOf(marker)
  if (idx === -1) return ''
  const open = css.indexOf('{', idx + marker.length)
  if (open === -1) return ''
  let depth = 1
  let i = open + 1
  while (i < css.length && depth > 0) {
    if (css[i] === '{') depth++
    else if (css[i] === '}') depth--
    i++
  }
  return css.slice(open + 1, i - 1)
}

function parseTokenMap(css: string): Record<'dark' | 'light', Record<string, string>> {
  const clean = stripComments(css)
  const lightIdx = clean.indexOf(LIGHT_SCOPE)
  const darkSection = lightIdx === -1 ? clean : clean.slice(0, lightIdx)
  const lightSection = extractBraceBlock(clean, LIGHT_SCOPE)

  const readDecls = (src: string): Record<string, string> => {
    const out: Record<string, string> = {}
    for (const m of src.matchAll(/(--[a-z0-9-]+)\s*:\s*([^;]+);/g)) {
      out[m[1]] = m[2].trim()
    }
    return out
  }

  const dark = readDecls(darkSection)
  const light = { ...dark, ...readDecls(lightSection) }
  return { dark, light }
}

function resolveRgb(raw: string, over: Rgb | null): Rgb | null {
  const value = raw.trim()
  if (value.startsWith('#')) {
    let digits = value.slice(1)
    if (digits.length === 3) {
      digits = digits.split('').map((c) => c + c).join('')
    }
    if (digits.length !== 6) return null
    return [
      parseInt(digits.slice(0, 2), 16),
      parseInt(digits.slice(2, 4), 16),
      parseInt(digits.slice(4, 6), 16),
    ]
  }
  const m = value.match(
    /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)$/i,
  )
  if (!m) return null
  const r = Number(m[1])
  const g = Number(m[2])
  const b = Number(m[3])
  const a = m[4] !== undefined ? Number(m[4]) : 1
  if (a >= 1) return [Math.round(r), Math.round(g), Math.round(b)]
  if (!over) return null
  return [
    Math.round(r * a + over[0] * (1 - a)),
    Math.round(g * a + over[1] * (1 - a)),
    Math.round(b * a + over[2] * (1 - a)),
  ]
}

function relLuminance([r, g, b]: Rgb): number {
  const lin = (channel: number) => {
    const c = channel / 255
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
  }
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
}

function contrastRatio(fg: Rgb, bg: Rgb): number {
  const lf = relLuminance(fg)
  const lb = relLuminance(bg)
  return (Math.max(lf, lb) + 0.05) / (Math.min(lf, lb) + 0.05)
}

function findRule(css: string, selector: string): CssRule | undefined {
  return parseCssRules(css).find((r) => r.media === null && r.selectors.includes(selector))
}

describe('Console contrast surfaces — deterministic solid backgrounds for axe-core', () => {
  it('uses no CSS background gradients in console-tokens.css or console-shell.css', () => {
    expect(findGradientBackgrounds(consoleTokensCss)).toEqual([])
    expect(findGradientBackgrounds(consoleShellCss)).toEqual([])
  })

  it('pins .console .card, .console .fill, and .console .sealbtn to solid tokens with inset bevel highlights', () => {
    const card = findRule(consoleTokensCss, '.console .card')
    expect(card?.declarations['background']).toBe('var(--raised)')
    expect(card?.declarations['box-shadow']).toContain('inset 0 1px 0 var(--raised-hi)')
    expect(card?.declarations['box-shadow']).toContain('var(--sh1)')

    const fill = findRule(consoleTokensCss, '.console .fill')
    expect(fill?.declarations['background']).toBe('var(--acc)')
    expect(fill?.declarations['box-shadow']).toContain('inset 0 1px 0 var(--acc-hi)')

    const sealbtn = findRule(consoleShellCss, '.console .sealbtn')
    expect(sealbtn?.declarations['background']).toBe('var(--seal-deep)')
    expect(sealbtn?.declarations['box-shadow']).toContain('inset 0 1px 0 var(--seal)')
  })

  it('proves WCAG 2.2 AA (>= 4.5:1) contrast on the solid card, fill, and sealbtn surfaces in both dark and light themes', () => {
    const themes = parseTokenMap(consoleTokensCss)
    const pairs: Array<[string, string]> = [
      ['--ink', '--raised'],
      ['--ink-soft', '--raised'],
      ['--ink-muted', '--raised'],
      ['--seal-text', '--raised'],
      ['--warn-text', '--raised'],
      ['--alarm-text', '--raised'],
      ['--struct-text', '--raised'],
      ['--on-acc', '--acc'],
      ['--on-acc-soft', '--acc'],
      ['--on-seal', '--seal-deep'],
      ['--on-seal-soft', '--seal-deep'],
    ]

    for (const mode of ['dark', 'light'] as const) {
      const tokens = themes[mode]
      for (const [fgToken, bgToken] of pairs) {
        const bg = resolveRgb(tokens[bgToken] ?? '', null)
        expect(bg, `${mode}: ${bgToken} must resolve to a solid colour`).not.toBeNull()
        const fg = resolveRgb(tokens[fgToken] ?? '', bg)
        expect(fg, `${mode}: ${fgToken} must resolve over ${bgToken}`).not.toBeNull()
        const ratio = contrastRatio(fg!, bg!)
        expect(
          ratio,
          `${mode}: ${fgToken} on ${bgToken} (${ratio.toFixed(2)}:1) must meet 4.5:1`,
        ).toBeGreaterThanOrEqual(4.5)
      }
    }
  })

  it('kill table: catches linear, radial, conic, and background-image gradients', () => {
    expect(
      findGradientBackgrounds('.console .card { background: linear-gradient(var(--raised-hi), var(--raised)); }'),
    ).toHaveLength(1)
    expect(
      findGradientBackgrounds('.console .fill { background-image: radial-gradient(var(--acc-hi), var(--acc)); }'),
    ).toHaveLength(1)
    expect(
      findGradientBackgrounds('.console .sealbtn { background: conic-gradient(var(--seal), var(--seal-deep)); }'),
    ).toHaveLength(1)
  })
})
