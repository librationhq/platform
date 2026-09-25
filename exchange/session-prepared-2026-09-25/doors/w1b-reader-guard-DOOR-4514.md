# DOOR 4514: W-1b, the reader guard, the stale comments, the old literal, and ReportPage's raw body

- **Worker:** 4514 (Claude Opus 5.5, door). I made nothing I judge here. I spawned no agents.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4514`, detached at `4ba676ce`. It is now removed (`git worktree remove` exit 0; `worktree list | grep -c door-4514` gives 0).
- **Nothing committed or pushed.** Every plant, sabotage and temporary witness was reverted inside that worktree. `git status --porcelain` gave 0 lines after each one.
- **Scratch:** everything is under `…/scratchpad/4514/`: the plant runner, the probes and every raw log. I did not touch the maker's worktree `…/w1b-4511`.
- **Written:** 2026-09-24T14:30Z, per the clock.

## 0. The commit pinned

```
$ git fetch origin; git rev-parse origin/claude/w1b-reader-guard-4511 origin/main; git log -1 --format='%H %P' 4ba676ce
4ba676cef31627ab5fd263b5ead7d25864c13ad7
6a4ff229b1f7ec3fad501aadba4b90d686b2b6c8
4ba676cef31627ab5fd263b5ead7d25864c13ad7 6a4ff229b1f7ec3fad501aadba4b90d686b2b6c8
```

- The remote tip is `4ba676ce`, its single parent is `6a4ff229`, and `6a4ff229` is current `origin/main`.
- I reviewed exactly `git diff 6a4ff229..4ba676ce`: 5 paths, 220 insertions and 8 deletions.

```
209	0	packages/spine/tests/test_console_lexicon.py
1	1	packages/spine/tests/test_console_panel_sentences.py
1	1	web/src/ReportPage.tsx
6	4	web/src/console/CaseRoom.tsx
3	2	web/src/console/Escalations.tsx
```

## 1. The verdict in brief

**SAFE. No BEHAVIOUR or SECURITY defect was found.**

**Product.** Nothing the console or the member page renders changed.
- In the 3 changed web files, every string literal, template chunk and JSX text node is byte-identical between parent and tip.
- Once comments are removed, `CaseRoom.tsx` and `Escalations.tsx` are identical code. `ReportPage.tsx` differs in exactly one expression.
- Its thrown message goes into a catch with no binding, and nothing renders it. I drove this with sentinels in both the body and `statusText`: only the fixed "Not received." banner rendered.

**The guard.**
- It goes red on every reader shape the brief named:
  - `body?.detail ||`
  - `body.detail ??`, where the `??` pin also goes red
  - a helper in another file (`web/src/refusal.ts`)
- It stays green on `detail` inside comments and inside strings.
- Emptying the file set turns it red, and so does skipping a file.
- Cross-checked against TypeScript's own parser: the lexer blanks 0 of the 5,096 identifiers in the 16 scanned files. Its `detail` token lines match the parser's exactly.

**Shapes that hide a real reader.** I found some, and I weighed them against the brief's "BEHAVIOUR defect of the guard" framing. I classify all of them as advisory:
- None exists on the tree (measured).
- None changes product behaviour.
- Most fall inside ceilings the maker named: the F9 lexer ceiling (a regex holding a quote, JSX text holding `//`) and F4b (computed keys).
- The one idiomatic-looking shape is a guarded throw whose fallback template re-reads `${body.detail}`. The scan's list misses it, but the census-by-equality pin still turns it red. See A1.

**Tests, all green:**
- all 7 Python modules the brief names;
- vitest 281/281;
- build exit 0;
- `check_landing` reports all five checks clean.

**Other checks:**
- No `-` or `+` line carries ⌁ or ⚑.
- No sealed-set path is touched.
- The three trailers are present.
- Red-first reproduces on the parent's product bytes.

## Item 1 — The scan bites and does not lie: COVERED

**Method.** My runner (`scratchpad/4514/plant.py`) works one plant at a time:
1. It applies the plant inside my worktree.
2. It runs `SPINE_TEST_WORKER=4514 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_console_lexicon` as one process.
3. It restores the original bytes and counts the `git status --porcelain` lines.

Output, verbatim and trimmed (the full log is `scratchpad/4514/item1-plants.txt`):

```
=== p1_optional_or
PLANT console/Ledger.tsx:203:         if (r.status === 409) throw new Error(body?.detail || 'refused')
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…NoReaderRendersARawDetail…)
"console/Ledger.tsx:203: if (r.status === 409) throw new Error(body?.detail || 'refused')"
Ran 19 tests in 0.332s
FAILED (failures=1)
RESTORED; git status --porcelain lines: 0
=== p2_dot_nullish
PLANT console/Escalations.tsx:416:         if (r.status === 422) throw new Error(body.detail ?? 'refused')
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…NoReaderRendersARawDetail…)
"console/Escalations.tsx:416: if (r.status === 422) throw new Error(body.detail ?? 'refused')"
FAIL: test_no_surface_composes_prose_where_the_map_answers_null (…TheMapIsTheOnlyHome…)
AssertionError: unexpectedly None : Escalations.tsx:416 falls back to something OTHER than the wire's own word. …
Ran 19 tests in 0.325s
FAILED (failures=2)
RESTORED; git status --porcelain lines: 0
=== p3_helper_other_file
PLANT refusal.ts:1: // the refusal's own sentence, read once for every panel
PLANT console/Storm.tsx:212:         if (r.status === 409) throw new Error(refusalOf(body) || 'refused')
PLANT console/Storm.tsx:2: import { refusalOf } from '../refusal'
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…NoReaderRendersARawDetail…)
'refusal.ts:3: return body?.detail || null'
Ran 19 tests in 0.334s
FAILED (failures=1)
RESTORED; git status --porcelain lines: 0
=== p4_comment_only
PLANT console/Storm.tsx:214:         // was: throw new Error(body?.detail || `x`); body.detail is a LIST on a 422
Ran 19 tests in 0.325s
OK
RESTORED; git status --porcelain lines: 0
=== p5_string_only
PLANT console/Storm.tsx:214:         const note = 'body?.detail || the fallback' + "read the detail" + `a detail ${r.status} detail`
Ran 19 tests in 0.319s
OK
RESTORED; git status --porcelain lines: 0
```

**What the plants show:**
- Each red names the exact `file:line`.
- The helper plant sits in `web/src/refusal.ts`, outside `console/`, and is still caught. The scan's reach really is all of `web/src`.
- p4 also plants a second line, `/* const detail = body.detail || parsed.detail */`, and it stays green.
- The worktree was clean after every plant.

**The census, also driven.** Each sabotage was reverted by `git checkout 4ba676ce -- <file>`, and porcelain gave 0 afterwards.

```
== sabotage: census skips a file            (SOURCES filter gains  p.name != "Quarantine.tsx")
AssertionError: Lists differ: [('co[759 chars]sole/Storm.tsx', …)] != [('co[759 chars]sole/Quarantine.tsx', …)]
('console/Quarantine.tsx', 'the re-admission was refused (${r.status})')
('console/Quarantine.tsx', 'the read failed (${r.status})')
FAILED (failures=1)
== sabotage: empty source set (WEB_SRC moved)   (WEB_SRC = REPO / "web" / "srcX")
AssertionError: [] is not true : no `web/src/console/*.tsx` found — a scan over nothing passes exactly like one that scanned
FAILED (failures=1)
```

## Item 2 — The lexer: COVERED (hiding shapes exist; none on the tree; all advisory, reasons in A1–A4)

**(a) Crafted inputs.** I fed crafted inputs to the committed `_code_of` and `_raw_detail_reads`, imported from the tip (`scratchpad/4514/lexprobe.py`; full log `item2-lexprobe.txt`). "red" is the set of lines the scan reports; "census" is the list of fallbacks it records.

| # | Input (one line unless noted) | Code view, where it matters | Scan result |
|---|---|---|---|
| a | ``throw new Error(`a ${`b ${body.detail} c`} d`)`` (nested template) | ``throw new Error(`  ${`  ${body.detail}  `}  `)`` | red [1]: kept, correct |
| b | object literal in a hole, ``${ {a: body.detail}.a }`` | hole kept | red [1] |
| c | ``${ '}' + body.detail }``, a string holding `}` inside a hole | `' '` blanked, brace depth intact | red [1] |
| d | escaped backtick, then a hole | ``(`     ${body.detail}`)`` | red [1] |
| e | `'it\'s ' + body.detail` | escape handled | red [1] |
| f | `const s = 'the detail is raw'` | blanked | green, correct |
| g | `// throw new Error(detail \|\| body.detail)` + `/* throw new Error(detail */` | fully blanked | green, correct |
| h | `s.replace(/https?:\/\//, ''); throw new Error(body?.detail \|\| 'x')` | `const u = s.replace(/https?:\/\ ` then blank to end of line | **green: HIDDEN** (disclosed F9) |
| i | `s.replace(/'/g, ''); throw new Error(body?.detail \|\| 'x')` | `/'    ''                                   'x')` | **green: HIDDEN** (disclosed F9) |
| j | `const re = /[/*]/g`, a reader on the next line, a later `/** doc */` (5 lines) | lines 1–4 blanked from `/*` to the next `*/` | **reader on line 2 HIDDEN**; line 5 red. The extent is understated, see A3 |
| k | ``<p>Don't show {body.detail}, it's raw</p>`` | `<p>Don'                        's raw</p>` | **green: HIDDEN** (disclosed F9) |
| l | `<p>See https://example.edu {body.detail}</p>` | blank from `//` to end of line | **green: HIDDEN** (disclosed F9) |
| m | `<p>It's {body.detail}</p>` (lone apostrophe) | passed over | red [1], correct |
| n | ``body[`detail`] \|\| 'x'`` (template-literal key) | ``body[`      `]`` | **green: HIDDEN.** `['detail']` and `["detail"]` stay visible, the backtick form does not. See A4 |
| o | the rule, then ``throw new Error(detail \|\| `refused: ${body?.detail \|\| r.status}`)`` | hole kept, but covered by the `_GUARDED_THROW` span | **red [] but census gains `'refused: ${body?.detail \|\| r.status}'`.** See A1 |
| p | the rule, then a fallback with a nested template ``(`a ${`b`} ${body.detail}`)`` | ``[^`]*`` breaks | red [1, 2] (strict) |
| q | `<h2>Case detail</h2>` (JSX text) | JSX text is not blanked | **red [1]: FALSE RED.** See A5 |
| r | `<div className="detail" />` | `"detail"` kept on purpose | **red [1]: FALSE RED** |
| s | `onClick={(e) => { if (e.detail === 2) open() }}` (UIEvent click count) | kept | **red [1]: FALSE RED** |
| t | `new CustomEvent('seat', { detail: 1 })` | kept | **red [1]: FALSE RED** |
| u | the rule written with `"string"` in double quotes | the regex wants `'string'` | red [1, 2] (strict) |
| v | the guarded ternary, plus a second raw `+ body.detail` on the same line | the second read is outside the span | red [1], correct |
| w/x/y | `const { detail } = body` · `{ detail: d }` · `body?.["detail"]` | kept | red, correct (default deny) |
| z | `body['det' + 'ail']` | blanked | **green: HIDDEN** (F4b, named) |

**(b) The same bypasses driven through the whole module** (`item2-plants.txt`):

```
=== p6_fallback_rereads_detail_existing
REPLACE console/Storm.tsx:213: throw new Error(detail || `the read failed (${body?.detail || r.status})`)
AssertionError: Lists differ: [('co[897 chars]e/Storm.tsx', 'the read failed (${body?.detail || r.status})')] != [('co[897 chars]e/Storm.tsx', 'the read failed (${r.status})')]
FAILED (failures=1)
=== p7_fallback_rereads_detail_new_reader
PLANT console/Probe.tsx:1: export async function probe(r: Response) {
AssertionError: Lists differ: [('co[759 chars]sole/Probe.tsx', 'refused: ${body?.detail || r[197 chars]})')] != [('co[759 chars]sole/Quarantine.tsx', 'the re-admission was re[134 chars]})')]
FAILED (failures=1)
=== p8_js_helper
PLANT refusal.js:1: export const refusalOf = (body) => body?.detail || null
Ran 19 tests in 0.307s
OK
=== p9_regex_quote_same_line
PLANT console/Storm.tsx:212:         const tidy = String(body).replace(/'/g, ''); if (r.status === 409) throw new Error(body?.detail || 'refused')
Ran 19 tests in 0.292s
OK
=== p10_jsx_url_same_line
PLANT console/Probe2.tsx:1: export function Probe2({ body }: { body: any }) {
Ran 19 tests in 0.292s
OK
```

Every plant was restored, and porcelain gave 0.

p8 (`.js`) is outside `SOURCES`. But `tsc -b` refuses an untyped `.js` import under this `strict` tsconfig, which has no `allowJs`. Driven:

```
web/src/console/Storm.tsx(2,27): error TS7016: Could not find a declaration file for module '../refusal'. '…/web/src/refusal.js' implicitly has an 'any' type.
tsc exit 2
```

So the `.js` path also needs a `.d.ts` shim before it builds.

**(c) On today's tree, the lexer hides nothing.** This is my own cross-check against TypeScript 5.9's parser (`scratchpad/4514/ts-idents.cjs` and `crosscheck.py`). It covers every `Identifier` in the 16 scanned files, with offsets converted from UTF-16 code units to code points.

```
files: 16 identifiers checked: 5096 blanked identifiers: 0
regex literals: ['console/Dispatch.tsx:545 /^[0-9a-f]{8}-…-[0-9a-f]{12}$/i', 'console/reason.ts:43 /[^\\p{C}\\p{Z}]/u']
JSX text holding ' " / or `: []
detail tokens, TypeScript vs scan: IDENTICAL
  console/CaseRoom.tsx 428,428,428,435,723,723,723,731,870,870,870,872
  console/ConsoleShell.tsx 151,153,154,358,358,358,362
  console/Dispatch.tsx 223,223,223,224,732,732,732,734
  console/Escalations.tsx 181,181,181,191,416,416,416,418
  console/Holds.tsx 247,247,247,248,578,578,578,580
  console/Ledger.tsx 203,203,203,204
  console/Quarantine.tsx 192,192,192,199,411,411,411,413
  console/Storm.tsx 212,212,212,213
```

Each line number above is listed once per `detail` token on that line.

The docstring's measurement is cited at `bd48f85c`. It holds at the tip because `git diff --stat bd48f85c 6a4ff229 -- web/ <the two test files>` is empty, and `bd48f85c` is an ancestor of `6a4ff229`.

**Answer to "a shape that hides a real reader":**
- Yes: h, i, j, k, l, n and z are silent, and p8 is silent with a `.d.ts` shim. o is visible only through the census.
- **None is on the tree.** None changes product behaviour.
- h, i, k and l are the maker's disclosed F9 ceiling, and z is the disclosed F4b.
- j understates the disclosed extent: "to that line's end" is really "to the next `*/`".
- n is an undisclosed sibling of the F3 cure. p8 is an undisclosed scope gap.
- o is undisclosed and idiomatic-looking, but the equality pin turns it red.
- I classify all of these as advisory: A1–A4.

**Answer to "a shape that falsely reddens":** q, r, s, t, p and u. They are advisory, see A5.

## Item 3 — Byte-identity of every fallback sentence and marker line: COVERED

**(a) Rendered-string candidates, parent vs tip.** This uses TypeScript's parser to collect `StringLiteral`, `NoSubstitutionTemplateLiteral`, `TemplateHead`/`TemplateMiddle`/`TemplateTail` and non-empty `JsxText` in each changed web file (`scratchpad/4514/literals.cjs`). The counts are the number of such literals per file.

```
ReportPage.tsx: literals parent=      88 tip=      88 sha256 parent=2d119473a1f3681a tip=2d119473a1f3681a
  diff: identical
CaseRoom.tsx: literals parent=     241 tip=     241 sha256 parent=b46958e4812a42db tip=b46958e4812a42db
  diff: identical
Escalations.tsx: literals parent=      98 tip=      98 sha256 parent=96f005f9d057a039 tip=96f005f9d057a039
  diff: identical
```

**(b) Code with every comment removed** (TypeScript printer, `removeComments: true`). The counts are printed lines.

```
== ReportPage.tsx code-only lines parent=     122 tip=     122
27c27
<                 throw new Error(await r.text());
---
>                 throw new Error(r.statusText);
== CaseRoom.tsx code-only lines parent=     435 tip=     435
  code-only: identical
== Escalations.tsx code-only lines parent=     216 tip=     216
  code-only: identical
```

**(c) Marker lines.** The count is the number of diff lines that match.

```
$ git diff 6a4ff229..4ba676ce | grep -nE '^[-+].*(⚑|⌁)'        → grep exit 1 (none)
$ git diff 6a4ff229..4ba676ce | grep -nE '^[-+].*A4[34] [a-z:0-9]+:'   → grep exit 1 (no A43/A44 marker line added or removed)
```

**(d) The two sentence modules at parent** (`git checkout 6a4ff229 -- <both tests> web/src`) **and at tip.** Both were restored afterwards, and porcelain gave 0.

```
== PARENT 6a4ff229 test_console_lexicon          Ran 17 tests in 0.296s  OK
== PARENT 6a4ff229 test_console_panel_sentences  Ran 16 tests in 0.096s  OK
== TIP 4ba676ce test_console_lexicon             Ran 19 tests in 0.334s  OK
== TIP 4ba676ce test_console_panel_sentences     Ran 16 tests in 0.097s  OK
```

- Lexicon goes from 17 to 19, which is the 2 new tests.
- The existing class and test names are unchanged: diffing the `class`/`def test_` lines shows only the three added lines.
- The lexicon file's diff is 209 additions and 0 removals.
- The only `-` line across both test files is the old literal at `test_console_panel_sentences.py:83`. No existing check was weakened or removed.

## Item 4 — ReportPage.tsx:46: COVERED

**Static trace (tip).**
- `web/src/ReportPage.tsx:35-51`: the `try` holds the fetch, `:46` `if (!r.ok) throw new Error(r.statusText)`, and `:49` is `} catch {`, which has no binding. Its only statement is `:50` `setState('failed')`.
- The `'failed'` branch (`:107-113`) renders a fixed banner: "Not received. The send failed and this page cannot retry for you durably. …" with the fictional `555-0100 (demo)`.
- No expression reads the Error.
- `git grep -E 'ErrorBoundary|onerror|unhandledrejection|componentDidCatch' -- web/src` returns nothing, so the Error cannot escape to any renderer.

**Driven.** I wrote a temporary vitest file, `web/src/door4514-reportpage.test.tsx`, in my worktree only, and deleted it afterwards (porcelain 0). The mocked response was 422 with body `{"detail":[{"msg":"BODY-SENTINEL-4514"}]}` and `statusText: 'STATUS-SENTINEL-4514'`. I submitted the form, waited for `Not received.`, and asserted that neither `container.textContent` nor `document.body.textContent` contains `SENTINEL`:

```
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

**`statusText` carries no caller value.**
- It is the response status line's reason phrase, set by the server or proxy, and a member's request cannot write it.
- `git grep -n -E 'reason_phrase|statusText' -- packages web/src` finds no server-side reason-phrase customization. It finds only the four client reads: `ReportPage.tsx:46`, `ConsoleShell.tsx:93`, `:160` and `:510`.
- Non-test `web/src` now has 0 `.text()` reads.

**Behaviour.** Before and after, a non-OK response reaches the same `setState('failed')`. The only difference is that the body is no longer read first.

## Item 5 — Run what the maker did not: COVERED

Each module ran in its own process with `SPINE_TEST_WORKER=4514 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.<m>`, and each exited 0:

```
== test_console_design            Ran 20 tests in 0.126s   OK
== test_readability_floor         Ran 4 tests in 0.015s    OK
== test_member_surface_floor      Ran 5 tests in 0.001s    OK
== test_suite_integrity           Ran 6 tests in 25.974s   OK
== test_fictional_register        Ran 13 tests in 7.755s   OK
== test_console_lexicon           Ran 19 tests in 0.320s   OK
== test_console_panel_sentences   Ran 16 tests in 0.089s   OK
```

- None reported skips.
- `docker ps -a --filter name=spine-intake-test-pg-4514` printed only its header: no container was created, so there was nothing to remove.

`npm --prefix web test` (whole suite, tip), exit 0:

```
 Test Files  10 passed (10)
      Tests  281 passed (281)
   Start at  19:56:56
   Duration  29.53s (transform 1.23s, setup 0ms, import 3.36s, tests 74.73s, environment 7.93s)
```

`npm --prefix web run build`, exit 0. The bundle hash is the maker's `B314eN1r`:

```
dist/index.html                   0.42 kB │ gzip:   0.29 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-B314eN1r.js   337.79 kB │ gzip: 100.26 kB

✓ built in 430ms
```

**A note on two act() warnings.**
- The full suite printed 2 `An update to ReportPage inside a test was not wrapped in act(...)` lines. They come from `a11y.test.tsx`'s two 200-response tests, where line 46 does not execute.
- The maker's tip logs show the same 2.
- Running `src/a11y.test.tsx` alone gave 0 warnings at parent (14/14) and 0 at tip, twice (14/14 each).
- I did not run the full suite at parent (see Could not verify).

## Item 6 — Red-first honesty on the parent's product bytes: COVERED

I checked out `6a4ff229`'s `web/src` into my worktree and kept the tip's tests. The staged diff against the tip was `3 files changed, 7 insertions(+), 10 deletions(-)`.

```
== (a) new tests over PARENT product bytes, real lexer
Ran 19 tests in 0.339s
OK
== (b) identity lexer over PARENT product bytes      (inserted `_code_of = lambda text: text` before `_GUARDED_THROW`)
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…)
AssertionError: Lists differ: [] != ["console/CaseRoom.tsx:428: const detail =[3038 chars])`)']
"console/CaseRoom.tsx:428: const detail = typeof body?.detail === 'string' ? body.detail : null"
FAIL: test_the_scan_reads_code_not_comments_or_strings (…)
AssertionError: Tuples differ: ([1, 2, 3], []) != ([], [])
Ran 19 tests in 0.298s
FAILED (failures=2)
== (c) planted reader over PARENT product bytes, real lexer
PLANT console/Ledger.tsx:203:         if (r.status === 409) throw new Error(body?.detail || 'refused')
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…)
"console/Ledger.tsx:203: if (r.status === 409) throw new Error(body?.detail || 'refused')"
Ran 19 tests in 0.326s
FAILED (failures=1)
```

- These match the maker's reported reds: identity stub `FAILED (failures=2)` with `([1, 2, 3], [])`, and a planted reader naming its line.
- (a) is green on the parent's bytes as expected. W-1 had already cured every reader, and ReportPage's old `r.text()` holds no `detail` token (the maker names it as F5b).
- Restored with `git checkout 4ba676ce -- web/src` and the test file. Porcelain gave 0, and HEAD is `4ba676cef31627ab5fd263b5ead7d25864c13ad7`.

## Item 7 — The deterministic checker: COVERED

```
$ python3 evals/check_landing.py --base 6a4ff229 --head 4ba676ce
check_landing: base 6a4ff229  head 4ba676ce  1 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 4ba676c declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 220 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit 0
```

- **Marks rule.** Diff lines carrying ⌁ or ⚑: `-` 0, `+` 0.
- **Sealed set, independently.** I parsed `tools/session.py`'s `SEALED` (12 entries) and intersected it with the 5 changed paths. The result was `intersection: []`.
- **Person data, independently.** I swept the added lines for email, phone and `555-01xx` shapes. The one hit is line 87, which is a source cite: `Dispatch.tsx:223-224`, not a phone number. No person data.
- **Trailers**, from `git interpret-trailers --parse`:

```
Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
```

## Item 8 — Do the three rewritten comments say what the code does? COVERED (true; one nit)

**What the code does.** The fallback `detail || \`…\`` is reached exactly when `detail` is falsy, that is:
- `body` is null: the JSON parse was rejected (a proxy page or a 502) and `.catch(() => null)` caught it;
- `body.detail` is absent;
- `body.detail` is any non-string (a validation 422's list, an object, a number);
- `body.detail` is the empty string.

**The three comments.** Each says "reached when a response carries no string `detail`: none at all, or a validation 422's LIST (the typeof line above)", and RefusePanel adds "(a proxy page, a 502)". Each one sits directly between the typeof line and its throw:
- `CaseRoom.tsx:428` → `:435`
- `CaseRoom.tsx:723` → `:731`
- `Escalations.tsx:181` → `:191`

The typeof line really is above each of them.

**Verdict on the comments.** They are true. The only thing they leave out is that an empty-string `detail` also falls to the fallback (A6).

**`test_console_panel_sentences.py:83`.** It now quotes `new Error(detail || …)`, and that is the spelling of all 14 guarded throws: `git grep -n -E 'new Error\(detail \|\|' -- web/src ':!*.test.*' | wc -l` gives 14. Its claim ("what follows `Error(` is an identifier and not a quote") holds against the Error arm `_LITERAL = re.compile(r"""new Error\(\s*(['"`])(.+?)\1"""` at `:678`.

**The new module header (item 6) and the class and helper docstrings** match what the code does, apart from the `_code_of` ceiling sentence (A3) and the F3 claim about quoted keys (A4).

## BLOCKING

**None.**

## Advisory

- **A1. A guarded throw whose fallback template re-reads the raw field passes the scan's default-deny list; only the census catches it.**
  - `_raw_detail_reads` (`test_console_lexicon.py:1226`) adds the WHOLE `_GUARDED_THROW` span to `covered`. That span includes the fallback template's `${…}` holes, so ``throw new Error(detail || `refused: ${body?.detail || r.status}`)`` reports no bad line (probe o; plants p6 and p7).
  - It is red today only because the `READER_SITES` equality pin sees a new or changed fallback. That red message says the reader "is owed a row", and the docstring calls adding a row "the second half of adding a reader". The prescribed fix therefore turns it green, with a raw `detail` (a 422 list → "[object Object]") inside the fallback.
  - A scratch-only sketch closes it by covering the span minus group 2: `covered.update(range(m.start(), m.start(2))); covered.update(range(m.end(2), m.end()))`. Under it the tree stays green (`red lines [] | census equal: True`) and probe o goes red (`([2], …)`). This is a two-line cure for a follow-up. Not blocking: no such site exists, and the equality pin still stops it silently landing.
- **A2. Silent hides by the lexer ceiling (F9) and computed keys (F4b), confirmed by driving them.**
  - The ceiling shapes are: a regex holding a quote before a reader on the same line (p9), `//` in JSX text before a `{x.detail}` render (p10), and paired apostrophes around a render in JSX text (probe k).
  - The computed-key shape is `body['det' + 'ail']` (probe z).
  - All stay green, all are disclosed by the maker, and none is on the tree: 0 of 5,096 identifiers are blanked, there is no JSX text with a quote or slash, and the 2 regex literals hold neither.
  - The disclosed upgrade (TypeScript's scanner in the vitest suite) would remove the F9 class.
  - Scope, not disclosed: `SOURCES` reads only `.ts`/`.tsx`, so a `.js`/`.jsx` helper is unscanned (p8 green). This `strict` tsconfig, which has no `allowJs`, refuses it at `tsc -b` with TS7016 unless a `.d.ts` shim is added, so the practical exposure is small.
- **A3. The `_code_of` ceiling sentence understates one extent.**
  - `test_console_lexicon.py:1137-1140` says an unhandled regex literal or JSX text "could blank code to that line's end".
  - A `/*` inside a regex (``/[/*]/``) or inside JSX text blanks to the next `*/` anywhere in the file, across lines. Probe j hid a reader one line down, which a later `/** doc */` then closed.
  - The wording could say "to that line's end, or for `/*` to the next `*/`".
- **A4. The F3 cure keeps `'detail'` and `"detail"` visible but not the backtick form.**
  - ``body[`detail`]`` is blanked to ``body[`      `]`` and hides a read (probe n). The `_code_of` docstring says "`body['detail']` cannot hide a read behind a quote".
  - A one-branch cure: in `template()`, keep a hole-less template whose whole content is `detail`.
- **A5. False reds a future page could hit.**
  - The shapes: JSX text containing the word `detail` (`<h2>Case detail</h2>`), `className="detail"`, the DOM's own `UIEvent.detail` click count and `CustomEvent`'s `detail`, a nested template inside a guarded fallback, and the rule spelled with `"string"`. All were driven red (probes q, r, s, t, p, u).
  - For the DOM `detail`, the red message ("Read it through `typeof body?.detail === 'string'` …") gives the wrong advice.
  - Strictness is the right default for a guard. A sentence in the class docstring naming these would save the next maker a detour.
- **A6. The three rewritten comments omit one case.** An empty-string `detail` is a string, and `detail || …` still falls to the fallback. "carries no string `detail`" is true of every other case the code reaches. This is a wording nit: the rendered behaviour is correct, and no ⚑/⌁ line is involved.
- **A7. No committed test drives ReportPage's non-OK path.**
  - `git grep` over `web/src/a11y.test.tsx` for `status: 4xx/5xx`, `Not received`, `rejected` or `mockRejected` finds nothing.
  - The A5 line is unwitnessed in the committed suite. My temporary sentinel witness (Item 4) showed that neither the body nor `statusText` reaches the page, and it was deleted.
  - A committed twin of that witness would hold the member-surface half of the class.

## Could not verify

- **Item 1:** nothing unverified. All plants were driven, and every restore was confirmed with porcelain 0.
- **Item 2:** hiding shapes are measured on this tree only. That the lexer hides nothing on some future tree is not established; that is exactly the ceiling the maker names.
- **Item 3:** rendered strings were compared through TypeScript's literal and JSX-text extraction and the two sentence modules. No browser render was compared.
- **Item 4:** the claim that no deployed server or proxy sets a custom reason phrase is argued from the repository (`git grep` finds none), not observed on a live stack. It does not matter to the verdict, because the catch discards the message.
- **Item 5:** I did not run the whole vitest suite at the parent. So I cannot say whether the two act() warnings (from 200-path tests where line 46 does not run) also appear in a full run at the parent. Run alone, `a11y.test.tsx` showed 0 at parent and 0 at tip.
- **Item 6:** nothing unverified.
- **Item 7:** nothing unverified.
- **Item 8:** that a validation 422's `detail` is a list is taken from door 4480's report, not re-measured through a live FastAPI route.

Cost: this worker only, about 125,000 tokens (context consumed across the whole session, including tool output). Agents spawned: 0. Containers started: 0. The worktree `door-4514` is created and now removed.

SAFE
