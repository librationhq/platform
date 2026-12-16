// Shared visible-glyph predicate for Quiet Cockpit refusal banners and
// operator input validation (issue 3364, DON'T 6): rejects whitespace,
// controls, zero-width/format characters, Unicode Default_Ignorable code
// points, and visually blank filler characters (such as U+2800 Braille
// Pattern Blank and U+3164 Hangul Filler) so refusal banners never render
// blank space when a server omits or supplies invisible refusal prose.

const VISIBLE_GLYPH_CHAR = /[^\p{C}\p{Z}\p{M}\s\p{Default_Ignorable_Code_Point}]/u

function isExtraNonVisible(cp: number): boolean {
  return (
    cp === 0x034f
    || cp === 0x17b4
    || cp === 0x17b5
    || cp === 0x2800
    || cp === 0x115f
    || cp === 0x1160
    || cp === 0x3164
    || cp === 0xffa0
    || cp === 0x13441
    || cp === 0x13442
    || cp === 0x16fe4
    || cp === 0x1bc9d
    || cp === 0x1d159
    || (cp >= 0x180b && cp <= 0x180f)
    || (cp >= 0xfe00 && cp <= 0xfe0f)
    || (cp >= 0xe0100 && cp <= 0xe01ef)
  )
}

/** True when `text` contains at least one genuinely visible glyph. */
export function hasGenuinelyVisibleGlyph(text: string): boolean {
  for (const ch of text) {
    if (!VISIBLE_GLYPH_CHAR.test(ch)) continue
    const cp = ch.codePointAt(0)
    if (cp === undefined || isExtraNonVisible(cp)) continue
    return true
  }
  return false
}

/** Returns `text` verbatim when it carries at least one genuinely visible
 *  glyph, otherwise `fallback`. */
export function visibleOrFallback(text: string, fallback: string): string {
  return hasGenuinelyVisibleGlyph(text) ? text : fallback
}
