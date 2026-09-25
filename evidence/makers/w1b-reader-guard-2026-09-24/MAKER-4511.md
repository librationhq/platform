*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4511: W-1b, a class guard for the console's refusal readers; the stale comments and the old literal

- **Worker:** 4511 (Claude Opus 5.5, maker). I spawned no agents. Makers and checkers are different agents: I judge nothing I made here.
- **Branch:** `claude/w1b-reader-guard-4511`, pushed. The remote ref is confirmed with `git ls-remote`: `4ba676cef31627ab5fd263b5ead7d25864c13ad7 refs/heads/claude/w1b-reader-guard-4511`.
- **Commit:** `4ba676cef31627ab5fd263b5ead7d25864c13ad7`. It is one commit, and there is no pull request.
- **Base:**
  - At the start, `git fetch` gave origin/main = `bd48f85cfc74c738025ea034ce17c809b64822db`, and the worktree was cut there.
  - Before I committed, origin/main moved to `6a4ff229b1f7ec3fad501aadba4b90d686b2b6c8`. A shared-repo fetch from outside this worker moved it.
  - That movement touches no `web/`, no `db/migrations`, no `design/`, and neither of my two test files. The 20 paths are evidence, `packages/spine/{api,notify,protect,statespec,store}`, other test modules, and `session/HANDOFF_LOG.md`.
  - My uncommitted work was **fast-forwarded** onto it with `git merge --ff-only origin/main`. Nothing was rewritten, and nothing had been pushed yet.
  - **The commit's parent is `6a4ff229`**, which is current main, as the landing rule requires.
- **Worktree:** `~/Work/.libration-platform-worktrees/w1b-4511`. It is clean (`git status --porcelain` → 0). I left it for the door. `web/node_modules` came from `npm ci` because it was absent, and `web/dist` came from the build. Both are ignored.

## 1. Failure modes, enumerated before any code

This list was written to `scratchpad/4511/failure-modes-first.md` at 2026-09-24T14:08:16Z, before the first line of code. These are the ways a future reader can render a caller's word or a raw body:

| # | Failure mode | Disposition |
|---|---|---|
| F1 | `body?.detail \|\|`, `.detail \|\|` or `.detail ??` in a new reader with no typeof rule. A LIST or object then renders as "[object Object]". | **CURED.** The scan denies every `detail` token in code that no allowed shape covers. |
| F2 | The rule itself is weakened: `=== 'object'`, `: body.detail` in place of `: null`, the typeof on `body` but the read on `parsed`, or code between the rule and its throw. | **CURED.** The allowed shape is W-1's exact rule. It uses one backreferenced variable, requires `: null`, and allows only whitespace or comments between the rule and its `throw new Error(detail \|\| <template>)`. |
| F3 | `detail` bound without the rule (`const detail = body?.detail`, `const { detail } = body`, `(await r.json()).detail`, `body['detail']`), then `detail \|\|`. | **CURED.** Default deny. A `'detail'` string literal is kept visible to the scan, so `['detail']` cannot hide a read. |
| F4a | `detail` read through a helper in any `web/src` `.ts`/`.tsx` file. | **CURED.** The scan covers every non-test `.ts`/`.tsx` under `web/src`, which is more than `console/*.tsx`. |
| F4b | A computed key (`body[k]`, `Object.values(body)`) or the whole body stringified. | **NOT cured. Witness only.** It is named in the scan's residual. The 24 vitest witnesses hold only the twelve W-1 sites, and only behaviourally. |
| F5a | A `detail` reader outside the console, such as `ReportPage.tsx`. | **CURED.** The scan spans `web/src`. |
| F5b | A raw body: `throw new Error(await r.text())`. | **The instance is CURED** (A5, one line). **The class is not guarded:** a future `r.text()` whose message someone later renders is not scanned. Named. |
| F6 | A `??` fallback whose right side is not a lexicon word. | **WITNESSED by the existing `??` pin** (`_BARE_READ` plus `FALLBACK_SITES` equality). The new scan also reds `detail ?? …`. I drove this and did not commit the plant (§5). |
| F7 | The scan matches its own docstring, a comment or a string instead of code. Examples: a commented-out rule satisfies "preceded by", or a comment quoting `body?.detail \|\|` goes red. | **CURED.** The scan reads a code-only view (`_code_of`). A committed witness, `test_the_scan_reads_code_not_comments_or_strings`, was red first against an identity lexer. The scan lives in a `.py` file, so it never scans itself. |
| F8 | The scan passes over nothing: an empty file set, a moved directory, or a file renamed or skipped. | **CURED.** `console/*.tsx` is asserted non-empty, and the fifteen guarded readers are pinned **by equality** with their paths. The sabotage in §6 shows it. |
| F9 | The lexer's own ceiling. JSX text holding an apostrophe that pairs with a later quote on the same line, `//` inside JSX text, or a regex literal holding a quote or `//` could blank code to the end of that line. | **NOT cured.** Measured (§4), and marked with a `ponytail:` comment that names the upgrade: TypeScript's own scanner, in the vitest suite. |
| F10 | A caller's word inside a **string** `detail` that the server echoes back. | **Not this unit.** W-1's design renders a string `detail` verbatim, as a React text node with no HTML sink. This is a server-side concern. Named. |

## 2. What changed

`git diff --stat origin/main..HEAD`, verbatim:

```
 packages/spine/tests/test_console_lexicon.py       | 209 +++++++++++++++++++++
 .../spine/tests/test_console_panel_sentences.py    |   2 +-
 web/src/ReportPage.tsx                             |   2 +-
 web/src/console/CaseRoom.tsx                       |  10 +-
 web/src/console/Escalations.tsx                    |   5 +-
 5 files changed, 220 insertions(+), 8 deletions(-)
```

| File | +/− | sha256 (first 16 hex) of the file at the tip |
|---|---|---|
| `packages/spine/tests/test_console_lexicon.py` | +209 / −0 | `7637bb2ceb6f97b5` |
| `packages/spine/tests/test_console_panel_sentences.py` | +1 / −1 | `bf5bfb4cb10abb7b` |
| `web/src/ReportPage.tsx` | +1 / −1 | `43d343eab883e87b` |
| `web/src/console/CaseRoom.tsx` | +6 / −4 | `8bf181f43b612894` |
| `web/src/console/Escalations.tsx` | +3 / −2 | `46c55d85ae9fb042` |

**Invariants**, measured with `origin/main..HEAD`:

- Non-comment lines changed in `web/src/console`: **0**. Every fallback sentence, every A43/A44 marker line and every throw is byte-identical.
- Changed lines that carry ⌁ or ⚑: **0**.
- `lexicon.ts` diff: **0 bytes**.
- Added lines in `web/` that carry `??`: **0**.
- Fictional data only. No person data was added, and check_landing's person-data check is clean over 220 added lines.

## 3. A3: the scan

It lives in `test_console_lexicon.py` directly after `TheMapIsTheOnlyHome`, which holds the `??` pin:

- `_code_of` at `:1129`
- the shapes at `:1212`
- `_raw_detail_reads` at `:1226`
- `class NoReaderRendersARawDetail` at `:1245`
- two tests, at `:1290` and `:1310`

The module header gains item 6.

**The rule, as W-1's code has it.** Fourteen sites spell it this way: the 12 W-1 readers, plus the `post()` helpers at `Dispatch.tsx:223-224` and `Holds.tsx:247-248`.

```
const detail = typeof <v>?.detail === 'string' ? <v>.detail : null   // <v> is body or parsed
   … whitespace or comments only …
throw new Error(detail || `<fallback> (${r.status})`)
```

**What the scan allows.** Every code token `\bdetail\b` in every non-test `.ts`/`.tsx` under `web/src` must sit inside one of three shapes. Anything else is red, reported as `file:line`.

1. **`_GUARDED_THROW`:** the rule above, with the same variable on both sides (a backreference), `: null`, and `\s*` between the rule and the throw. Comments count as whitespace here because they are blanked.
2. **`_GUARDED_TERNARY`:** the sign-in's 410 (`ConsoleShell.tsx:153-155`), `typeof <v>.detail === 'string' ? <v>.detail : '<sentence>'`. It was guarded before W-1 existed.
3. **`_UNKNOWN_TYPE`:** `{ detail?: unknown }` (`ConsoleShell.tsx:151`).

**The census.** `READER_SITES` holds 15 `(path, fallback)` rows: the 14 throws and the sign-in. The scan's found set must **equal** it, so:

- a vanished file or site goes red;
- a new reader goes red until it gets a row, which is the `FALLBACK_SITES` law ("Adding a row here is the second half of adding a reader");
- `console/*.tsx` is also asserted non-empty.

**How it reads code and not comments or strings: `_code_of`.** It is a hand lexer written in the standard library.

- It blanks every `//` and `/*…*/` comment and every string or template **character** to a space. Newlines are kept, so an offset still names its line.
- Code inside a template's `${…}` is kept as code, with its own brace depth.
- Two quoted words stay visible because they belong to the rule:
  - `'string'`, so `=== 'string'` is read and not assumed (F2);
  - `'detail'`, so `body['detail']` cannot hide (F3).
- A `'` or `"` with no partner before the end of its line is treated as JSX text (`can't`) and passed over.

## 4. The lexer, cross-checked against TypeScript's own parser (beyond the brief)

- **Method:** `scratchpad/4511/ts-detail.cjs` walks every `Identifier` or `StringLiteral` whose text is `detail`, using `web/node_modules/typescript` (`createSourceFile`, TSX or TS as appropriate). It ran over the same 16 sources, and I diffed its `file → lines` against `_code_of`'s token lines.
- **Result:** `IDENTICAL`, 16 of 16 files.

```
console/CaseRoom.tsx 428,434,722,729,868,870
console/ConsoleShell.tsx 151,153,154,358,362
console/Dispatch.tsx 223,224,732,734
console/Escalations.tsx 181,190,415,417
console/Holds.tsx 247,248,578,580
console/Ledger.tsx 203,204
console/Quarantine.tsx 192,199,411,413
console/Storm.tsx 212,213
(Entry, lexicon.ts, reason.ts, EmergencyHelp, main, ReportPage, router, SafetyLine: none)
```

- **F9 ceiling, measured** (`scratchpad/4511/ceiling.py`):
  - **0** unpartnered quotes left in any file's code view, so no JSX-text apostrophe was mis-lexed.
  - The **25** mid-line `//` are all real trailing comments (lexicon.ts cites, `Dispatch.tsx:562`, `Storm.tsx:249`).
  - The two "suspicious" pairings (`Ledger.tsx:94-95`) sit inside a `/** */` block and were correctly blanked.
  - The only regex literals, `reason.ts:43` and `Dispatch.tsx:545`, hold no quote and no `//`.
- This is measured on this tree only. It is not a claim about every future tree.

## 5. The witnesses: red first, then green (verbatim)

**(a) The lexer witness plus the scan, against an identity stub** (`def _code_of(text): return text  # STUB — red first`):

```
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule)
AssertionError: Lists differ: [] != ["console/CaseRoom.tsx:428: const detail =[3038 chars])`)']
"console/CaseRoom.tsx:428: const detail = typeof body?.detail === 'string' ? body.detail : null"
FAIL: test_the_scan_reads_code_not_comments_or_strings (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_the_scan_reads_code_not_comments_or_strings)
AssertionError: Tuples differ: ([1, 2, 3], []) != ([], [])
Ran 19 tests in 0.301s
FAILED (failures=2)
```

- **Why it is red:** without comment blanking, the comments between each rule and its throw break the shape, and comment and string mentions count as reads.
- **Disclosed:** between that red run and the real lexer, I removed one clause from the witness's no-offence case, `+ "detail"`. My own design keeps a `'detail'` literal visible on purpose (F3), so that clause contradicted it. The red above came from lines 1–3, the comment, the block comment and the string quote, and those remain in the committed witness.

**(b) A planted thirteenth reader** on `console/Storm.tsx:214`: `if (body) throw new Error(body?.detail || \`the read failed (${r.status})\`)`.

```
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule)
AssertionError: Lists differ: [] != ['console/Storm.tsx:214: if (body) throw n[50 chars]tus']
'console/Storm.tsx:214: if (body) throw new Error(body?.detail || `the read failed (${r.status'
Ran 19 tests in 0.301s
FAILED (failures=1)
```

**(c) F6, driven:** the same plant with `??` in place of `||`. Both guards are red.

```
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (…NoReaderRendersARawDetail…)
AssertionError: Lists differ: [] != ['console/Storm.tsx:214: if (body) throw n[50 chars]tus']
FAIL: test_no_surface_composes_prose_where_the_map_answers_null (…TheMapIsTheOnlyHome…)
AssertionError: unexpectedly None : Storm.tsx:214 falls back to something OTHER than the wire's own word. …
Ran 19 tests in 0.332s
FAILED (failures=2)
```

- **Plant removed:** `Storm.tsx` was restored from its pre-plant copy. `git diff --stat -- web/src/console/Storm.tsx` → 0 lines.

**(d) Green, on the committed tip `4ba676ce`**, with `SPINE_TEST_WORKER=4511 PYTHONDONTWRITEBYTECODE=1`, one module per process:

```
packages.spine.tests.test_console_lexicon          Ran 19 tests in 0.310s   OK
packages.spine.tests.test_console_panel_sentences  Ran 16 tests in 0.092s   OK
```

- **Baseline on main before any edit:** lexicon `Ran 17 tests in 0.298s` OK, and panel_sentences `Ran 16 tests in 0.096s` OK.
- lexicon goes from 17 to 19, which is +2: the lexer witness and the scan.
- No PostgreSQL container started, because neither module touches a database. `docker ps -a --filter name=spine-intake-test-pg-4511` printed only its header, so there was nothing to remove.

**`npm --prefix web test`** (whole suite, tip):

```
 Test Files  10 passed (10)
      Tests  281 passed (281)
   Start at  19:44:02
   Duration  29.59s (transform 1.72s, setup 0ms, import 4.16s, tests 74.94s, environment 8.43s)
```

The suite was 281 before (baseline on main, `Start at 19:38:29`) and 281 after. This unit adds no vitest test.

**`npm --prefix web run build`** (tip), exit 0. Last lines:

```
dist/index.html                   0.42 kB │ gzip:   0.29 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-B314eN1r.js   337.79 kB │ gzip: 100.26 kB

✓ built in 100ms
```

The JS bundle hash changes from door 4480's `DSDjigwY` because `ReportPage.tsx` changed. The size is the same.

## 6. The sabotage: weaken the scan to ignore one file

- **Change:** `SOURCES` filter → `if p.name != "Storm.tsx" and p.suffix in (".ts", ".tsx") and …`
- **Result:**

```
FAIL: test_every_detail_a_page_can_render_passed_the_typeof_rule (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule)
AssertionError: Lists differ: [('co[881 chars]us})')] != [('co[881 chars]us})'), ('console/Storm.tsx', 'the read failed (${r.status})')]
('console/Storm.tsx', 'the read failed (${r.status})')
Ran 19 tests in 0.332s
FAILED (failures=1)
```

- **Reverted** from the pre-sabotage copy. `grep -c 'Storm.tsx" and'` → `0`, then `Ran 19 tests in 0.323s` OK.
- The logs are in `scratchpad/4511/`: `red-stub.txt`, `redfirst-plant.txt`, `plant-nullish.txt` and `sabotage-skip-file.txt`, plus the final `vitest-tip.txt`, `build-tip.txt` and `final-*.txt`.

## 7. A2: the stale comments and the old literal (before → after)

**`CaseRoom.tsx`, SignPanel** (was `:430-431`, now `:430-432`). The marker line `// A44 sign:fallback · A44-RAT 2026-08-16` and the throw are untouched.

```
-        // The FALLBACK only — reached when a response carries no `detail` at
-        // all. A43 §2.4 ruled the family as ONE CLASS; this instance owed
+        // The FALLBACK only — reached when a response carries no string
+        // `detail`: none at all, or a validation 422's LIST (the typeof line
+        // above). A43 §2.4 ruled the family as ONE CLASS; this instance owed
```

**`CaseRoom.tsx`, RefusePanel** (was `:726-727`, now `:727-729`). The marker line `// siblings.  A43 refuse:fallback · A43-RAT 2026-08-15` is byte-identical.

```
-        // The FALLBACK only — reached when a response carries no `detail`
-        // at all (a proxy page, a 502). Ruled as one class with its five
+        // The FALLBACK only — reached when a response carries no string
+        // `detail`: none at all (a proxy page, a 502), or a validation 422's
+        // LIST (the typeof line above). Ruled as one class with its five
```

**`Escalations.tsx`, ResolveAct** (was `:186-187`, now `:186-188`). The marker `// A44 close:fallback · A44-RAT 2026-08-16` is untouched.

```
-        // The FALLBACK only — reached when a response carries no `detail` at
-        // all. A43 §2.4 ruled the family as ONE CLASS and this instance owed
+        // The FALLBACK only — reached when a response carries no string
+        // `detail`: none at all, or a validation 422's LIST (the typeof line
+        // above). A43 §2.4 ruled the family as ONE CLASS and this instance owed
```

**`test_console_panel_sentences.py:83`:**

```
-#   * the same shape, one level over: a `new Error(body?.detail || …)`
+#   * the same shape, one level over: a `new Error(detail || …)`
```

- The line's claim ("what follows `Error(` is an identifier and not a quote") still holds.
- The module stays green: `Ran 16 tests in 0.092s` OK.
- The marker parser `_MARK` needs `A4[34] <key>:`. `A43 §2.4` does not match it, and the marker and cite teeth pass.

## 8. A5: cured in one line

`web/src/ReportPage.tsx:46`:

```
-      if (!r.ok) throw new Error(await r.text())
+      if (!r.ok) throw new Error(r.statusText)
```

- **Behaviour is kept.** The only catch is `catch { setState('failed') }`, which discards the message either way.
- **Why this form:** it is the codebase's own "never render a body" form, the one `ConsoleShell.tsx:160` and `:93` already use. It adds no string literal, so it adds no prose for the readability or member-surface floors to read. No reader was added.
- `git grep 'r\.text()' web/src` (non-test) now returns 0.

## 9. Landing check

`python3 evals/check_landing.py --base origin/main --head HEAD`, verbatim:

```
check_landing: base origin/main  head HEAD  1 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 4ba676c declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 220 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

The commit ends with exactly the three trailers from the brief (Landing-Basis, Co-Authored-By, Claude-Session), with no blank line between them.

## 10. Beyond the brief

- **The scan's reach.** It covers every non-test `.ts`/`.tsx` under `web/src`, a superset of `web/src/console/*.tsx`. This cures F4a and F5a at the cost of a different glob.
- **The census is pinned by equality** (15 rows), not only checked for non-emptiness.
- **`'detail'` is kept visible**, so `body['detail']` is caught.
- **A committed lexer witness** (F7), red first against an identity stub.
- **A cross-check against TypeScript's own parser** (§4), with the F9 ceiling measured.
- **F6 driven** (`??`), so both guards were seen red.
- **The module header** gains item 6.

## 11. Not done, and why

- **The raw-body class (F5b) is not guarded.** No scan stops a future `r.text()` from flowing into a rendered message. After A5 no instance exists. A `.text()` ban would be a new rule nobody asked for, and it would red on a legitimate future plaintext read.
- **Computed-key and whole-body readers (F4b) are not detectable** by a token scan. They are named in the class docstring's framing and here.
- **No new vitest test.** The brief puts the guard in Python, beside the `??` pin.
- **Modules the brief did not list were not run:** `test_console_design`, `test_readability_floor`, `test_member_surface_floor`, `test_suite_integrity` and `test_fictional_register`. I checked statically instead:
  - `git grep` over `packages/*/tests/*.py` and `evals/*.py` finds no test that pins the changed comment text (`reached when`, `carries no \`detail\``) or ReportPage's line 46.
  - The tests that read `ReportPage.tsx` read JSX text nodes, and `r.statusText` adds none.
  - No SQL was touched, so `test_tenancy_guard` does not apply.
  - **This is not established by a run.**

## 12. Problems outside the unit (not touched)

- **The `??` pin reads raw text** (`TheMapIsTheOnlyHome.FALLBACK = re.compile(r"\?\?")` over `path.read_text()`). A `??` inside a console *comment* would turn it red, which is a false positive. It is not code-only the way the new scan is.
- **`test_console_panel_sentences._COMMENTS`** (`\{/\*.*?\*/\}|/\*.*?\*/|//[^\n]*`) is string-unaware. A `//` inside a string, such as a URL, would be struck as a comment and hide the rest of that line from teeth 1 and 4.
- **`Dispatch.tsx:733` and `Holds.tsx:579`** (`// ⚑ the read-fail fallback — the server's own \`detail\` first.`) are true only of a *string* `detail`. They carry ⚑, so they stay byte-identical. The seating unit may add a line beside them.
- **Door 4480 A1** (the seating batch: client pre-checks for control or bidi characters in a reason and for the seat-name shape, plus native `maxLength`) remains open for the seating unit.
- **origin/main moved under the worker mid-unit**, through a fetch in the shared repo. I fast-forwarded rather than landing on a stale base. The orchestrator may want briefs to re-fetch immediately before commit.

## Revert

```
git revert 4ba676cef31627ab5fd263b5ead7d25864c13ad7
```

It restores the three comments, the old literal and `ReportPage.tsx:46`, and removes the scan, the lexer and the witness. It touches nothing else.

## Cost

This worker only, about 175k tokens. Agents spawned: 0. Containers started: 0. Scratch: `/private/tmp/claude-501/-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4511/`.
