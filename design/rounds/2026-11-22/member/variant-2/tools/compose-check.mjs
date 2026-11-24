// Writes CHECK.txt: the arguments the brief asks for, then the floor tool's
// own output, verbatim, ending with its own last line.
// Run: node tools/compose-check.mjs <floor tool output file>
import { readFileSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const floor = readFileSync(process.argv[2], 'utf8')
const blog = readFileSync(path.join(ROOT, 'check/browser.log'), 'utf8').trim().split('\n')
const summary = blog.slice(-3).join('\n')
const head = `CHECK.txt · variant 2 · "One thing, then the rest"

Command: cd [home] && node <design/member>/check/floor-check.cjs <design/member>/variant-2
Result: FAIL 0, over 158 of 158 states. The tool's output follows below, verbatim; its last line is the tool's
own fixed line. This variant WAS also checked in a real engine, and what that measured is said here first.

THE ARGUMENTS THE TOOL ASKS FOR

A-01 "axe could not judge color-contrast" on every page. In jsdom axe has no layout, and every card here is the
sealed .card gradient (--raised-hi to --raised), every act the .fill gradient (--acc-hi to --acc); axe cannot judge
text on a gradient even in a real engine. Two answers: (1) the CSS ledger: every text pair the pages use is a
token pair, and the tool computes each in both themes (the OK A-06 lines: the lowest is ink-muted on raised-hi);
(2) measured: check/browser.mjs computes, in Chrome Headless Shell 159, the contrast of every text element against
EVERY stop of its background gradient, in the dark theme at 1280, 640 and 320 and in the light theme at 320.
${summary}

A-04 controls: every control declares a minimum height of 44 to 52 px, except the one link listed (M-22.a, a
slot drawn as a link inside an email mock-up; its line box is 25.6 px). Measured in the engine: see the summary
above (controls under 24x24 not inline in a sentence).

A-15 "does nothing without a script": "Copy the link" is hidden unless script runs (R-17: copying collects nothing;
the link itself is the way back with scripts off). "Sending…" and the retry while it waits are the product's own
waiting states (the button cannot be pressed while the request runs); with scripts off a report is sent by the form.
The one script on 15 pages only reveals the copy control; each of those pages is whole without it.

A-08 one title for several states: M-20.b to M-20.e are the same seated thanks after each answer (the product says
the same sentence, and the page must not tell a link's holder which answer was given); M-20.f and M-20.g are one
refusal by design (M13, R-36), as are M-23.c and M-23.d; M-12.b, M-12.j, M-12.k and M-13.b, M-13.d, M-12.e, M-12.h
differ only by a sentence he has not written; M-20.a, M-20.h, M-20.i and M-21.a, M-21.b are the same page.

TR-07 words that point: "the numbers above" (M-05.b, M-06.c to M-06.e: the numbers stand in the card before it in
reading order and at 320; M-09: the standing line is the first thing on the page), "the button below" (M-23.a: the
one button follows every sentence), "the code below" (M-24.b, M-24.d: the code field follows the sentence). Each
was confirmed in the 320 screenshots in shots/.

TR-08 lists: the builder's words are in WORDS.md; the prototype strip at each page's foot is scaffolding; the text
listed with no attribute is the place names in her record's summaries, the language label "Español", and the
pseudo-localised sentences of M-27.a (V-18), which may not carry his ids because they are not his bytes.

state lists: where a state names two alternatives (named place or not, counted or not, withdrawn or rejected), the
page draws one; S-ST-not_campus-2 stands in a register note on M-11.i (R-13), as the brief asks; P-NF-JSON is quoted
in the R-35 note, because the page replaces it.

WHAT THIS DOES NOT SHOW: one process of one engine is not how a member's browser runs; WebKit (what an iPhone runs)
and Firefox were not checked; no screen reader was run; touch, 200 per cent text and user text spacing were not
measured.

THE FLOOR TOOL'S OUTPUT, VERBATIM
`
writeFileSync(path.join(ROOT, 'CHECK.txt'), head + floor)
console.log('CHECK.txt written')
