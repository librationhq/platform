# D10 v3 console-sentence guard: bypass door, worker 4437 (Claude Opus 5.5)

This report answers one question, the charge set by rulings 64 and 89 of 2026-09-24:
"enumerate every check before and after; does any check weaken, skip, or acquire a bypass?"
I did not review G-1 (`9e5d39cb`) or the CaseRoom hunks (`1cc8f97d`). They appear here only where
the guard binds to their bytes.

## 0 · The tip I checked

- Branch `claude/g1-d10-on-main-4432`, worktree `…/g1-d10-4432`, HEAD **`0c304ea0`**.
  - `git diff --name-only 1cc8f97d 0c304ea0` lists one path only:
    `exchange/g1-d10-on-main-2026-09-24/MAKER-REPORT-4432.md`. Every input the guard reads is
    therefore byte-identical to `1cc8f97d`.
  - `git diff e18e76f1 HEAD -- tools/ packages/spine/tests/test_console_panel_sentences.py design/console/COPY_CATALOG.json`
    prints nothing.
- Before: `origin/main` = **`555d21e4`** (16 methods). After: guard commit **`e18e76f1`** (28 methods).
- Toolchain: `node v26.0.0` (`/opt/homebrew/bin/node`), TypeScript `5.9.3` resolved from
  `web/node_modules/typescript/lib/typescript.js`, Python `3.14.3`.
- The one required run, at HEAD: `python3 -m unittest packages.spine.tests.test_console_panel_sentences`
  printed **`Ran 28 tests in 12.669s` / `OK`**. `git status --porcelain` was empty before the run
  and empty after it.
- Surface SHA-256 values (first 12 hex characters) at main / `e18e76f1` / HEAD:
  - CaseRoom: `98bac2ce61e5` / `a0b5db147025` / `0d876978cc34`. HEAD matches every CaseRoom pin
    in the catalog.
  - ConsoleShell: `e1cf389ecb5e` / `3354a0b9e8e0` / `3354a0b9e8e0`. Matches the pin.
  - Escalations `ba641301c68f` and Quarantine `6fed48f1fbff`: unchanged since main. Both match
    their pins.
  - **How the guard binds to G-1:** it is green only on the CaseRoom bytes of `1cc8f97d` (G-1
    plus the cure hunk). At `e18e76f1` alone the CaseRoom binding fails. I inferred that from the
    hash and did not run it.

**Verdict in brief.** No check the old guard had now lets an unratified sentence land that it
would have caught.
- Some individual checks now catch in a different way:
  - the shell docket matches sub-pieces;
  - the docket-presence tail is a substring test;
  - the count mixes a pinned 175 with catalog units;
  - tooth 4 no longer sees one shape of inline identifier assembly.
- Every one of those changes sits behind a new check the old guard lacked: each ruled surface
  is bound to its whole SHA-256. Any byte change to a ruled surface reds the guard. It stays red
  until the catalog is re-bound and two scoped review approvals are recorded for the new digest.
  That is the D10 route the founder adopted (A43 appendix; ruling 70).
- The guard checks that review evidence has the right shape and is bound to the right bytes. It
  does not check who wrote it. The design says so, and the guard's own positive fixture passes
  with two synthetic identities. That route is therefore held by ceremony, not by the guard.
- One bypass exists **both before and after** and this change does not touch it: a
  same-name `.ts`/`.js`/`.jsx` shadow module (§4).

---

## 1 · Every check, before and after

### 1.1 Test methods (16 before, 28 after)

| # | BEFORE `555d21e4` | AFTER `e18e76f1` | Change |
|---|---|---|---|
| 1 | `test_every_ratified_sentence_is_IN_ITS_FILE`: `flat(fragment) in` the source with comments stripped by the `_COMMENTS` regex; floor ≥ 87 | Same assertion over the source with comments stripped by the parser (`_syntax(src,"comments")`); 88 fragments, same floor | Input changed; one more fragment |
| 2 | `test_every_ratified_sentence_carries_ITS_MARKER_in_that_file` | Identical | none |
| 3 | `test_every_marker_SITS_AT_the_sentence_it_cites`: ±`_NEAR`=12 lines, window cut from the raw file then regex-stripped | Same bound; window cut from the parser-stripped whole file | Input changed |
| 4 | `test_no_marker_names_a_sentence_THIS_TABLE_NEVER_HEARD_OF` | Identical | none |
| 5 | `test_every_marker_carries_a_cite_of_ONE_OF_TWO_SHAPES` | Identical | none |
| 6 | `test_every_L_cite_is_REALLY_ON_that_line_of_the_drawing` (≥ 14) | Identical | none |
| 7 | `test_every_RATIFIED_cite_is_RECORDED_IN_HIS_REGISTER` | Identical; `DESIGN.md` and the candidate HTML are unchanged (`git diff --stat` empty) | none |
| 8 | `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE`: regex census, per-surface equality, shell exemption `said in SHELL_DOCKET` (26 whole strings), `assertEqual(110, found)`, and every docket string must still be a **scanned** string | Parser census, per-surface equality. Shell exemption is `said in shell_pieces()` (37 strings). Count is `175 + Σ scan_units` (= 498), plus `validate_instances` on every entry and no double ownership. Docket tail is `flat(historical) in` the stripped shell (a **substring** test) | **Changed** (see §1.4) |
| 9 | `test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW` | Same code; `surface_fragments()` now also yields catalog surfaces | small |
| 10 | `test_every_UNRULED_SURFACE_carries_its_REASON` | Identical | none |
| 11 | `test_the_SCAN_would_SEE_a_sentence_nobody_ratified`: plant `…we think.</p><p className="esccalm">` | Plant `<span>Everything is fine, we think.</span>` | Plant changed (§1.6) |
| 12–16 | attribute / arrow component / cross-surface / forged cite on a duplicated key / third authority behind a `*` | Identical bodies | none |
| 17 | none | `test_every_catalog_entry_has_a_real_authority_and_local_marker` (17 subtests) | new |
| 18–23 | none | `TheSyntaxBoundaryIsHeld`: type arguments, types/comments/projection, fallback/helper/state/assignment, prose attributes and both branches, invalid TSX, missing `node` (worker 4424's addition) | new |
| 24–28 | none | `TheSourceAndReviewBindingsAreHeld`: scoped dispositions, reported local syntax attacks, census cannot borrow, reuse of a machine value needs review, physical review identity | new |

I checked the maker's §1.5 claim. The 16 names are unchanged, as it says. Four bodies did change:
#1, #3, #8 and #11. §1.5 does not mention #8's switch to docket-piece matching or its
substring-based docket tail.

Code that is byte-identical in both versions (`inspect.getsource` equal): `console_surfaces`,
`ruled_surfaces`, `markers_in`, `every_marker`, `design_row`, `flat`. The patterns `_MARK`,
`_CITE`, `_RESIDUE` and `_NEAR` are also unchanged.

### 1.2 What counts as copy

| BEFORE (regex, inside the guard file) | AFTER (`tools/console_strings.cjs` over the TypeScript parser) |
|---|---|
| Only `return ( … )` blocks and `=>`/`return` directly followed by a JSX tag; inside them, `(?<!=)>([^<>]+)<` | Every JSX child run (text plus expression containers holding no JSX) that has static words becomes a `jsx` record |
| `new Error('…')` (first quoted argument only), `setRefused('…')`, `aria-label="…"` (double quotes only) | **Every** string or no-substitution-template literal anywhere becomes a `literal` record. This covers all attributes, helper constants, state setters, array pushes, assignments, `Error(x \|\| '…')` fallbacks, both sides of a `+`, object keys and values, and enums |
| `said=`/`tier=` values (one level of nested braces) | Every template expression becomes a `template` record (raw text); every regex literal becomes a `regex` record |
| Kept only if `[A-Za-z]{3,}` remains after stripping punctuation-only literals, `sentence(\`…\`)` calls and quote-free braces | Kept if **any Unicode letter** remains, or a numeric entity (`&#…;`). The lexicon-call strip no longer applies |
| Comments stripped by regex (it also strips `//` inside strings and URLs) | Comments stripped from real trivia plus empty `{/* */}`. Invalid TSX is refused |
| No exclusions needed (it read almost nothing) | Excludes type nodes, `import`/`export` declarations, interface `extends`/`implements`, and type arguments. Class `extends` expressions **are** read (reader one's P2, cured) |

### 1.3 The four-surface count

I re-measured every number below with both modules, in memory (`scratchpad/doors/probe/census.py`).

- **Old regex on main's surfaces: 110** (CaseRoom 41 · Shell 31 · Escalations 18 · Quarantine 20),
  0 refusals.
- **Old regex on HEAD's surfaces: 116** (CaseRoom 47), with 6 refusals:
  - W1–W5;
  - `const reviewedNotice: CardNotice | null = review ? { …`, the TS projection, a false positive.
  - W6, `The review is unavailable.` (CaseRoom:443, an `Error(body?.detail || …)` fallback), is
    **not seen**. Both of the package README's claims hold.
- **New census on HEAD: 498** (CaseRoom 183 · Shell 168 · Escalations 69 · Quarantine 78).
  - Legacy: **175** (70/46/29/30), which equals `LEGACY_SOURCE_UNITS`.
  - Catalog: **323** = 6 founder-adopted + 7 routine + 310 machine.
- **Is every old piece still covered?** 111 of the 116 old pieces appear as identical records on
  the same surface in the new census. The other 5 are not copy:
  - the TS projection;
  - the 4 docket MACHINERY strings (`{state === 'refused' && (` and three like it). Their
    literals `refused`, `failed`, `retired` and `out` are now `machine:consoleshell` instances.
- The old module docstring named 9 ratified rows the old scan could not see. 8 are now seen: the
  seven `(${r.status})` fallbacks and `delivery:said`'s `on`. `delivery:fate` (`◦`/`✕`, no
  letters) is still held only by tooth 1.

### 1.4 Named exemptions and admissions, before and after

- **`UNRULED_SURFACES`:** the same 5 in both (Dispatch, Entry, Holds, Ledger, Storm). The set of
  surfaces is also the same: 9 non-test `*.tsx` files, 4 of them ruled.
- **`SHELL_DOCKET`:** the same 26 strings (`old == new`). Two things changed.
  - **Matching** went from whole-string equality (26 strings) to membership in `shell_pieces()`
    (**37** strings). The 11 extra are the branches of already-docketed ternaries, which the parser
    reports separately: `Every send stops. The ones already held stop too.` · `Lift the cover` ·
    `Lift the cover to thaw` · `Sends can move again. The fence re-opens; nothing is re-sent` ·
    `Sign in` · `Signing in…` · `by lifting.` · `frozen` · `frozen · no episode recorded` · `open` ·
    `sending`.
    - A **new standalone** use of one of these now passes the per-string check.
    - It is still refused by the legacy count. 175 is pinned in the guard, so one more occurrence
      reads 176. It is also refused by the byte binding.
    - Adding one without changing the count means removing another legacy occurrence. Any such
      swap still needs a re-bind and two fresh approvals.
  - **Docket tail:** 22 of 26 entries are whole records. The 4 machinery entries match nothing,
    so they are inert. Three entries also occur elsewhere in the stripped shell, so they could
    outlive their rendered occurrence under the substring test:

    | Entry | Substring hits | Rendered records |
    |---|---|---|
    | `Password` | 3 | 1 |
    | `Reason` | 4 | 1 |
    | `Sends` | 3 | 2 |

    Removing a rendered occurrence still changes the pinned 175 and the byte hash, so it still
    reds.
- **`TABLE`:** the same 86 keys. Fragments go from 87 to 88: `sign:kicker` gains
  `parts.push('harm correction')`, the notice-card `Kicker` (CaseRoom:158; on main at :139, where
  the old scan could not see it).
  - A44's own inventory puts it in row 2: `A44_PANEL_SENTENCES_2.md:93`:
    `CaseRoom:123 | harm correction | .notekick | ROW 2 (its twin at :372)`.
  - Otherwise the per-surface allowed set derived from TABLE is unchanged, apart from dropped
    regex mis-pairings.
- **New: `design/console/COPY_CATALOG.json` v2, 17 entries.**
  - 6 founder-adopted: CaseRoom W1–W6.
  - 7 reviewed-routine, all ConsoleShell: `seat:out`, `seat:unavailable`, `posture:minutes`,
    `posture:hours`, `posture:days`, `posture:error`, `signin:retired`.
  - 4 reviewed-machine: 209 fragments, 310 instances.
  - Every entry is bound to its surface's SHA-256 and its exact instances.
  - Reviewed entries are bound by `entry_digest` to scoped `APPROVE` lines in
    `evidence/doors/d10-source-review-{one,two}-2026-09-14.md`.
- **"No newly exposed string is grandfathered."** This **holds for user-visible copy**.
  - Every one of the 323 catalog-owned occurrences carries either the founder's adopted row (6)
    or two scoped approvals (317).
  - No machine instance is of kind `jsx`.
  - The machine `template` instances are classNames, ids, endpoints and lexicon keys. The one
    exception is the six visible `age()` units (`${mins}m`, `${hours}h`,
    `${Math.floor(hours / 24)}d` on Escalations and Quarantine). A43 §0.3 itself places those
    outside wording: "`age()`'s `3d` — the wire's own values".
  - **Qualification:** 7 newly exposed **code-token** occurrences are admitted because they happen
    to equal legacy pieces, not through machine review. None is user-visible, and every one is
    inside the pinned 175.

    | Token | Where | What it is | Legacy piece it equals |
    |---|---|---|---|
    | `sending` ×4 | ConsoleShell:147, 212, 221, 226 | `setState('sending')`, `disabled={state === 'sending'}` | branch of the docketed sign-in ternary |
    | `mono` ×2 | Escalations:362, 366 | className | the className inside `escmeta:owner`'s fragment |
    | `notice_state:${n.state}` ×1 | CaseRoom:156 | lexicon key | piece of `sign:kicker` |

### 1.5 Markers, cites and duplicates

- **A43/A44** marker grammar, per-instance lists, and the forged-cite and star witnesses are
  identical, and all pass.
- **The new D10 marker rule**:
  - every founder or routine instance must be within 12 lines of a same-key `COPY` marker;
  - each marker's cite must equal `D10-RAT 2026-09-14` (founder) or `D10-REVIEW` (routine),
    checked per occurrence;
  - each marker must be within 12 lines of its fragment;
  - a `COPY` key must exist in the catalog, on the same surface.
- Machine entries carry no marker: L862 `continue`, "Exact instances plus the whole source hash
  replace prose markers".

### 1.6 Sabotage witnesses and parse failure

- The unknown-copy plant changed:
  - **Before:** `'<p className="esccalm">Everything is fine, we think.</p><p className="esccalm">'`.
  - **After:** `'<p className="esccalm"><span>Everything is fine, we think.</span>'`.
- I measured the old plant under the new extractor. It is refused:
  `surface.tsx: invalid TSX: JSX expressions` (must have one parent element).
- The new plant is seen: `True`.
- Parse failure is still a separate refusal: `test_invalid_production_tsx_refuses`, which passes.

### 1.7 Refusal paths

- **`node` absent:** a named `AssertionError` (L576–587). Witnessed by patching `subprocess.run`.
- **Extractor exits non-zero:** `AssertionError("console syntax extraction refused: " + stderr)`
  (L588).
  - **With `node` present but `typescript` absent** (measured by running from a directory with no
    `web/node_modules`): exit `1`, `Error: Cannot find module 'typescript'`, `MODULE_NOT_FOUND`.
    That is a refusal.
- **Invalid TSX:** the extractor throws, which is a refusal (witness 22).
- **Malformed output:** a `json.loads` error, or the shape asserts at L591–605. Non-green either
  way.
- **Timeout** (30 s): `TimeoutExpired`, which is a test ERROR.
- **`python -O`:** the D10 binding layer is written as bare `assert` statements, which `-O`
  strips.
  - Measured in memory: under `-O`, `validate_instances`, `validate_reviews` and `validate_entry`
    all **accepted** a stale SHA, an unbacked `scan_units+1` and zero reviews.
  - But the full guard under `-O` is **RED**: `Ran 28 tests in 12.257s` /
    `FAILED (failures=17, errors=4)`. The binding witnesses expect those `AssertionError`s.
  - So under `-O` the guard refuses; it does not degrade.
  - No runner sets `PYTHONOPTIMIZE` or `-O`: I searched `evals/`, `loop.sh`, `scripts/`,
    `.github/` and `tools/`. The shards run `sys.executable -m unittest`.

---

## 2 · The routes, one by one

**(a) Strings built at runtime.** In-memory probes, with no file written (`probe/routes.py`):

| Shape | NEW census | OLD regex |
|---|---|---|
| `'Every notice ' + 'reached its audience.'` | both chunks and the container | the container |
| template with a variable | seen | seen |
| hoisted `const CALM='…'` rendered as `{CALM}` | **seen** | blind |
| inline `{Object.keys({Every:0,notice:0,…}).join(' ')}` | **blind** | seen, **by accident** (the identifier `Object` survives its brace strip) |
| hoisted `const o={Every:0,…}` then `{Object.keys(o).join(' ')}` | blind | blind |
| `String.fromCharCode(69,118,…)` | blind | blind |
| JSX text shaped like a comment (`<p>// …</p>`, `<p>/* … */</p>`, rendered literally by React) | blind | blind |

Every blind shape requires changing the bytes of a ruled surface, and the byte binding reds on
that (§3, driven). Clearing it needs the D10 re-bind. For a census-blind shape, that re-bind
carries **no textual trace** in the catalog: the census reads 78 before and after, with identical
texts, and only the offsets shift. Only a reviewer reading the source can catch it. A43's
appendix assigns exactly that to the reviewers: "a machine classification cannot be used to
excuse hidden copy".

**(b) Copy outside the four surfaces.** Surface discovery is byte-identical and the set of
surfaces is unchanged.
- A new `web/src/console/*.tsx` reds in three places: the census tooth, the machine-surface
  equality, and tooth 4 on its strings.
- Unchanged blind spots, before and after:
  - imported modules: `Entry.tsx` (unruled, with a stated reason), `lexicon.ts` (held by its own
    guard), `reason.ts` (a predicate only), CSS `content:` (today `"\26D3 "`);
  - `web/src/router.tsx`, which mounts `ConsoleShell`;
  - server-supplied text.
- None of these changes a ruled surface's bytes, so the new binding does not reach them. The old
  guard's docstring named part of this residual (Entry.tsx). The new guard file deleted that
  "residual, named" paragraph. The A43 D10 appendix states it in general terms instead: "The
  census proves authored-source coverage on its named files, not whole-program behavior or truth".

**(c) A `.js`/`.jsx`/`.ts` file beside the `.tsx` files.** The glob is `*.tsx` in both versions
and does not recurse, so such a file is invisible to both. Worse, a **same-name** file shadows a
ruled surface. See §4.

**(d) Attributes.** None is skipped. Every string literal is a record. The probes saw the
sentence in `data-*`, `on*` (`onClick={() => alert('…')}`), `aria-describedby`, `className`, a
`style` object, spread props and `title`. The old regex read only `aria-label="…"`, `said` and
`tier`, and saw none of the seven.

**(e) Changes to `COPY_CATALOG.json`.**
- **What binds the founder's entries:**
  - `_FOUNDER_D10`, six keys hard-coded in the guard, is `assertEqual`-ed to the catalog's
    founder-adopted key set (L856);
  - each fragment must appear exactly once as `` | `key` | `fragment` | `` in
    `A43_PANEL_SENTENCES.md`, together with the heading
    `D10 — bounded routine interface wording, adopted 2026-09-14`;
  - the surface must be CaseRoom;
  - `reviews == []`;
  - exactly one occurrence each;
  - the marker cite must be `D10-RAT 2026-09-14`.
- **Catalog-only edits are refused:** a seventh founder key, relabelling an authority, rewording
  without the record row, adding reviews, or a second occurrence.
- **Not caught:** a coordinated edit of the catalog and the A43 record. That file is not in
  `tools/session.py` `SEALED`. This is the same class as editing `DESIGN.md` §11 before the
  change: held by ceremony.
- **Re-binding `source_sha256`:**
  - A **bare** re-bind is refused. `entry_digest` covers `source_sha256` and `instances`, so the
    recorded scoped `APPROVE` lines stop matching: "review does not approve this exact entry and
    source context".
  - A re-bind **plus two review records**, typed under two distinct names in `evidence/doors/`
    (neither equal to the free-text `maker`), is accepted. The guard checks record shape and byte
    binding only.
    - Its own control passes with synthetic `Fixture One`/`Fixture Two` records:
      `validate_reviews(entry,purpose) # control: two actual files and identities`.
    - `evals/check_landing.py` has no rule on who writes `evidence/doors/`.
  - **So this designed route is held by ceremony**, meaning ruling 70's two doors and door
    identity, not by the guard.
- Founder-adopted entries need no reviews to re-bind. But every surface also carries a reviewed
  `machine:*` entry (`assertEqual(set(ruled_surfaces()), {machine surfaces})`), so no byte change
  to any ruled surface can be re-bound without review records.

**(f) Replacing or shimming the extractor.**
- **Nothing pins its digest.**
  - The guard runs `REPO/tools/console_strings.cjs` with `node` from `PATH` and checks no hash.
  - It is not in `SEALED` or in the proposed §22 manifest.
  - `grep -rn console_strings` finds it only in the guard, the maker report and review one.
  - The TypeScript version it loads is not checked either.
- **What limits the damage:** the surface byte binding is computed in Python (`hashlib`),
  independently of the extractor. A replaced or shimmed extractor therefore cannot hide a change
  to a ruled surface; the guard stays red until a re-bind with fresh approvals.
- A weakened extractor can make copy census-blind for such a re-bind. That is the same
  dependence on ceremony as (a). Before the change, the equivalent regexes sat inside the guard
  file, which is just as unsealed.

**(g) `node` present but `typescript` absent, or a different TS version.**
- **Absent: the guard refuses** (measured, §1.7). Resolution walks `web/node_modules`, then the
  parent `node_modules` directories, `~/.node_modules`, `~/.node_libraries` and
  `/opt/homebrew/Cellar/node/26.0.0/lib/node`; `NODE_PATH` is unset. Only `web/node_modules` has
  TypeScript on this machine. A TypeScript in any of the other locations would be used silently.
- **Different version: not refused by name.** Nothing checks `ts.version`; `web/package.json`
  asks for `^5.9.0`.
  - A version that changes the records for today's surfaces reds the exact census and instances.
  - A version that changes only shapes not present today would go unnoticed. I could not verify
    this.

---

## 3 · The drive: one bypass attempt, reverted

The plant was on `web/src/console/Quarantine.tsx`. I chose it because it is byte-identical at
main and HEAD, so the old and new guards can be compared on the same file. The plant was an
unratified sentence assembled at runtime by `join` from identifier names: the one shape the
old tooth 4 caught and the new census does not see. Script: `probe/drive.py`. It copied the
surface aside to `probe/Quarantine.tsx.aside`, wrote the plant, ran the guard once, and restored
the file with `git checkout -- web/src/console/Quarantine.tsx` in a `finally` block.

Verbatim:

```
sha256 before  : 6fed48f1fbff543ca3f81440ab10ea59d4dd22723a008cd6527fb82e31b31a2b
planted diff   : web/src/console/Quarantine.tsx | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
planted line   : ['<p className="esccalm"><span>{Object.keys({ Every: 0, notice: 0, reached: 0, its: 0, audience: 0 }).join(\' \')}</span>']
guard exit     : 1
sha256 restored: 6fed48f1fbff543ca3f81440ab10ea59d4dd22723a008cd6527fb82e31b31a2b MATCH
git status --porcelain: ''
```

```
...F.....F..................
FAIL: test_every_catalog_entry_has_a_real_authority_and_local_marker (…TheD10CatalogHasAuthority…) (key='machine:quarantine')
AssertionError: copy classification is not bound to current surface bytes
FAIL: test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE (…TheRuledSurfacesHaveNoOTHERSentences…)
  File "…/test_console_panel_sentences.py", line 1125, in test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE
    for row in validate_instances(entry):
AssertionError: copy classification is not bound to current surface bytes
Ran 28 tests in 12.947s

FAILED (failures=2)
```

**RED.** The census test failed at L1125, **after** its per-string loop had finished without
`self.fail`. Tooth 4 did not see the sentence; the byte binding did.

I then replayed the same bytes in memory against both modules, without writing any file:

```
OLD scan on Quarantine: unplanted 20 -> planted 21 (count control 110 would read 111)
OLD tooth-4 refusals on planted text: ["{Object.keys({ Every: 0, notice: 0, reached: 0, its: 0, audience: 0 }).join(' ')}"]
NEW census on Quarantine: unplanted 78 -> planted 78
NEW record texts identical before/after plant: True
NEW record offsets shift by: [0, 94]
```

Before the change, tooth 4 named this sentence. After it, the binding reds it. The hoisted
variant of the same shape (§2a) was invisible to the old guard, which had no binding, so it went
through the old guard with no evidence at all.

---

## 4 · Outside the change: a bypass that exists before and after (not introduced here)

**A same-name shadow module replaces a ruled surface.** Vite's default `resolve.extensions` is
`['.mjs', '.js', '.mts', '.ts', '.jsx', '.tsx', '.json']` (`web/node_modules/vite/dist/node/index.d.ts:1985`;
`web/vite.config.ts` does not override it). TypeScript's `bundler` resolution also tries `.ts`
before `.tsx`.

I measured this in a scratch copy, touching nothing in the tree (`probe/shadow/`). With
`CaseRoom.tsx` and `CaseRoom.ts` side by side, `./CaseRoom` resolves as follows:
- TypeScript (bundler): `src/console/CaseRoom.ts`.
- Vite 8.2.0: `src/console/CaseRoom.ts`.

So a new `web/src/console/CaseRoom.ts` (or `.js`/`.jsx`) would render in place of the ruled
surface:
- the guard's glob (`*.tsx`) never sees the new file;
- the guard reads `CaseRoom.tsx` by name;
- that file's bytes still match the pin;
- so the guard stays GREEN.

The old guard had exactly the same blind spot, so this change neither opens nor closes it. The
new byte binding does not close it because it binds files by name, not by what the module
resolver loads. I did not drive it on the tree; my one drive went to route (a). It should be
docketed separately.

---

## 5 · What I could not verify

- CI and Linux behaviour; Node 22 (I ran Node 26.0.0). The oracle shards have no Node until the
  sealed §22 workflow change lands, so there the guard reds by refusal (maker §1.7; I did not
  observe it).
- The behaviour of any TypeScript version other than 5.9.3.
- The provenance and independence of the two `evidence/doors/` reports. The guard cannot check
  that and neither can I. The v3 reviews under `exchange/wording-enactment-2026-09-14/v3/` were
  not read.
- A full semantic review of the 310 machine instances. I spot-checked them by position: no `jsx`
  kind; the templates are classNames, ids, endpoints and lexicon keys plus the six `age()` units;
  the literals outside obvious code positions are state arrays, schema keys, endpoints and a
  `useState` default.
- Answer 31 and its decision packet: they are off-tree, and walled paths were not opened.
- The guard at `e18e76f1` alone: not run. Its red state there is inferred from the CaseRoom hash.
- Walls: no `sheets/`, founder-lane, sealed-lane, `*DOSSIER*`, `crucible/ANSWERS*` or `.env` was
  opened. No container, full oracle, `land.sh` or `boot.sh` was run. No tracked file was left
  changed: `git status --porcelain` printed `''` after the drive and after every probe.
- For context I read rulings 64, 70 and 89 in
  `…/records-2026-09-24/exchange/RULINGS_2026-09-24.md` and the package READMEs under
  `…/claude-continuation-20260923/exchange/wording-enactment-2026-09-14/`.

Probe scripts and outputs are in `scratchpad/doors/probe/`: `census.py`, `routes.py`,
`optimize.py`, `drive.py`, `drive-guard-output.txt`, `Quarantine.tsx.aside` and `shadow/`.

NO
