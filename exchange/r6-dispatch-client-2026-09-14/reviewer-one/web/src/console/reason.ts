// THE CONSOLE'S HALF OF ONE LAW: a reason must contain a character a human
// can see. The server's half — and the whole measurement — is
// `packages/spine/reasons.py`; read that first, it carries the driven table.
//
// **WHY THIS FILE EXISTS AT ALL.** Every acting panel gated its button on
// `reason.trim().length > 0`, and `String.prototype.trim` removes the
// ECMAScript *WhiteSpace* production — which does NOT include U+200B or
// U+200D. Driven in this runtime:
//
//     case            trim().length > 0   this predicate
//     ZWSP U+200B     true                false
//     ZWJ  U+200D     true                false
//     BOM  U+FEFF     false               false
//     U+3000          false               false
//     "  "            false               false
//     "repair done"   true                true
//     "repair done​"  true                true   ← visible + invisible
//
// So the SIGN button armed on a reason that renders as nothing, and the
// server (before its own cure) sealed it. Note the BOM row: JS strips U+FEFF
// and Python does not — the two runtimes disagreed about which invisible was
// which, which is exactly why neither language's whitespace routine is the
// right question to ask.
//
// **THE PREDICATE IS THE SERVER'S, TRANSLITERATED.** `\p{C}` is Unicode
// `Other`, `\p{Z}` is `Separator`; their complement is what Python's
// `str.isprintable()` calls printable, minus the ASCII space that
// `isspace()` removes there. Not a denylist of known-bad characters — a
// denylist is only as current as whoever last remembered to extend it.
//
// **THE BUTTON MUST NEVER ARM WHERE THE SERVER WOULD REFUSE, AND THE ONE
// PLACE IT STILL CAN IS MEASURED.** Across all 1,112,064 non-surrogate code
// points the two predicates agree except for 4,803 characters assigned in
// Unicode 17 (this runtime's ICU) and unassigned in Unicode 16 (the server
// Python's `unicodedata`). All 4,803 fall the safe way — the button arms and
// the server answers 422, which the panel already renders honestly. ZERO
// fall the other way, so no lawful operator is ever blocked by a disagreement
// the server would not have made.
//
// It NEVER rewrites what the operator typed: the panels post `reason`, not a
// cleaned copy of it. Refuse or accept, never silently mutate.

const VISIBLE = /[^\p{C}\p{Z}]/u

/** True when `reason` holds at least one character a human can see. */
export function hasVisibleCharacter(reason: string): boolean {
  return VISIBLE.test(reason)
}
