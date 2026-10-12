*Saved verbatim by the orchestrating hand from worker 4918's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:14 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4918: ruling 64(b), the third vantage, over FD-1 cure 7 of `packages/spine/tests/test_member_surface_floor.py`

**Subject checked against the bytes.**
- BEFORE is `0bd5164df`: sha256 `28314c26…e5ee4`, 619 lines.
- AFTER is `cd3921f6d`: sha256 `4dba4a27…9336`, 524 lines.
- `git diff --stat` shows 1 file, 81 lines added and 176 removed.
- `diff -r` of the two exports' `web/` returns rc=0.
- `web/index.html` is 1,742 bytes and hashes to `945636a1…e4fc`, which equals `_INDEX_SHA256` (:244). `main.tsx` hashes to `8f20baed…c14`, which equals `_MAIN_SHA256` (:249).
- Clock from `date`: 07:00 to 07:11 IST.

## 1. The enumeration
I listed the assertions with an AST walk (`scratchpad/4918/ast4918.py`). BEFORE has 36 and AFTER has 26; I matched them by `ast.dump`.

**Unchanged: 22, AST-identical.** Lines are BEFORE→AFTER.
- `router.tsx` root: 317→265 (`createRootRoute` is present) and 320→268 (the root has a `component`).
- The frame in `SafetyLine.tsx`:
  - 412→298: `createContext(false)`;
  - 417→303: the `present = useContext(...)` statement ends there;
  - 422→308: the guard `{!present && (` is found;
  - 427→313: the guard says no more;
  - 429→315: the line is unconditional past the guard.
- The census (`.ts/.tsx/.js/.jsx` under `web/src`, minus `*.test.tsx`): 458→357 (claims) and 467→366 (named set).
- The main.tsx byte pin: 471→376.
- The SafetyLine test: 478→383, 486→391, 489→394.
- The ROOT test: 507→412, 517→422.
- The routes test: 531→436, 534→439, 537→442.
- The hooks and `Stranded` test: 556→461, 559→464, 590→495, 609→514.

**Deleted: 14, replaced by the pin at :373.** Every one of them evaluates only `raw = INDEX.read_text()` (BEFORE :331) or `_Served(raw)` (:332):
- :336, an element with the id exists;
- :343, the tag skeleton up to `#root`;
- :347, no `<!--` before `#root`;
- :349, one doctype;
- :350, one html, one head and one body;
- :354, no repeated attribute;
- :358, no self-closed non-void element;
- :362, exactly one element with the id;
- :367, the id is on a `<header>` under [html, body];
- :388, no hiding attribute or style on the header, its ancestors or its descendants;
- :397, no blocking script before the header;
- :403, the header's links are [tel:911, tel:555-0199, /emergency-help];
- :408 and :409, "911" and "555-0199" are in the header text.

The teeth partly re-hold some of them: :290 covers part of :336 and :362, and :294 covers part of :403 and :408.

**New: 4.**
- :290, `raw.count(b'id="standing-safety"') == 1`.
- :294, `b'href="tel:911"'` is in `raw[i:raw.index(b"</header>", i)]`.
- :370, `modes == []`. This applies the :347 regex `import\.meta\.env|process\.env\.NODE_ENV` to the raw text of each census file.
- :373, the sha256 of the index.html bytes equals `_INDEX_SHA256`.

36 − 14 + 4 = 26.

**AFTER refuses everything BEFORE's 14 refused.**
- The 14 deleted checks depend only on index.html's bytes and on constants (`_SKELETON`, `_VOID`, `CAMPUS_SAFETY`). On any input that leaves those bytes at the pinned value, they compute what they compute on the base page, where they pass (N0 is rc=0 at c6 on all three interpreters). So they never refused such an input.
- On any input that changes the bytes, :373 is reached unconditionally. `_assert_the_always_line` (:273–379) has no branch, no try and no early return. If an earlier assertion fails or errors first, the test is red anyway.
- Both calling tests still call the helper: BEFORE :505 and :588 became AFTER :410 and :493.
- The only assumption is that SHA-256 has no second preimage.

## 2. The superset, driven
- **Drivers.** I copied them from 4912 into my scratch; `cmp` of every copy against 4912's gives rc=0. Against the doors' own originals, 16 of 17 are identical. `door4892_probes.py` differs from `4892/probes.py` only at line 58, an import rename.
- **Exports.** Fresh `git archive` of both shas. The `rm -rf` of the three walled paths was a no-op.
- **Runs.** 258 cases on each export under 3 interpreters, with 0 BADCASE.

| | 3.14.3 | 3.12.14 | 3.9.6 |
|---|---|---|---|
| red, before→after | 183→240 | 184→240 | 178→240 |
| red→green | [] | [] | [] |
| green→red | 57 | 56 | 62 |

- **Where the green→red cases fail first:**
  - 3.14: index pin 52, id tooth 1 (H06), 911 tooth 2 (Zb1, Zb3), mode tooth 2 (Zc1, Zc2).
  - 3.12: 51, 1, 2, 2.
  - 3.9: 57, 1, 2, 2.
- **Cases that edit `index.html` or `main.tsx`:** 214. None of them is green after, on any interpreter.
- **Cases that edit only other files:** 44. The only ones whose verdict moved are Zc1 and Zc2, on all three interpreters.
- **Interpreter disagreements:** before, 1 (3.12) and 13 (3.9); after, 0 and 0.
- **18 cases are green after.** Each edits only other files and was green before: N0, D06, D07, Y6, G06, G08, G11, D09, D15–D18, D37, D40, D41, F2, F3, Zc4.

These figures match the maker's 7b report.

## 3. The three teeth as bypass surface
Each page probe edits index.html and re-pins `_INDEX_SHA256` (`4918/probe4918.py`), so only the teeth judge it. I ran the same page on BEFORE, which has no index pin. I also ran it through the full web suite (`npm --prefix <copy>/web test`); the unedited control gives 408 passed. All three interpreters agree on every checker verdict.

| probe | AFTER, re-pinned | BEFORE | web suite |
|---|---|---|---|
| `ID="…"` | red :290 (0 != 1) | green | 408 passed |
| `id='…'` | red :290 | green | 408 passed |
| `id = "…"` | red :290 | green | 408 passed |
| unquoted id | red :290 | green | 408 passed |
| `standing&#45;safety` | red :290 | green | 408 passed |
| exact id bytes in a `<!-- -->`, `ID=` on the header | green | red :347 | 408 passed |
| header deleted; `<!-- id="standing-safety" href="tel:911" </header> -->` plus `<p ID="standing-safety"></p>` | green | red :343 | 2 failed (FD-PE, FD-PM) |
| header closed with `</HEADER>`, no lowercase close | ValueError, rc=1 | green | 408 passed |
| `</HEADER>`, header's tel:911 dropped, `<!-- </header> -->` before the script | green | red :403 | 2 failed (FD-PE, FD-PM) |
| nested `<header></header>` before the 911 | red :294 | red :343 | not run |
| S2c | green | red :367 | 3 failed (FD-PF, FD-PE, FD-PM) |

**(a) The id tooth.** Every other spelling a browser honours makes the tooth fail: the count is 0, so these are false reds, not misses. The way past it is the reverse: put the exact bytes somewhere a browser ignores, such as a comment.

**(b) The sliced 911 tooth.**
- If `</header>` is absent, `raw.index` raises ValueError. Unittest records an error and the run exits rc=1 (my probe here, and Y7a and Y7b in the set). The runner treats any nonzero exit as a failure (`evals/statespec_shards.py:522`, `ok = proc.returncode == 0`). So it fails closed.
- A nested `</header>` ends the slice early, which gives a false red.
- `</HEADER>` followed by a later lowercase `</header>` stretches the slice over `#root`'s tel:911. That is S2b's hole by another route; the suite refuses it.
- S2c passes the teeth and the suite refuses it, as the maker said.

**(c) The mode tooth.** I drove two probes.
- **C1:** the F1 patch guarded by `import.meta['env'].MODE !== 'test'`, placed in SafetyLine.tsx. The checker is green on all three interpreters and the suite gives 408 passed. This ceiling is named (:105–107, :344–346).
- **C2:** the same patch with the literal `import.meta.env`, in a new `web/src/boot.mjs` imported by router.tsx. The checker is green on all three and the suite gives 408 passed. This ceiling is **not named**: the file lists spellings, not its file set.
- Both C1 and C2 are also green at BEFORE on all three interpreters, so nothing is lost relative to BEFORE.

## 4. Order
- At the tip the order is:
  1. the teeth (:290, :294);
  2. the frame (:298–315);
  3. the census (:357, :366);
  4. the mode tooth (:370);
  5. the index pin (:373);
  6. the main.tsx pin (:376).
- All of them are unconditional (AST: 0 Try). So the teeth are reachable on every page, re-pinned or not. They only add anything on a re-pinned page, because there the pin passes.
- Re-pinned witnesses: S2 and S2b are red at :294, S3 and S4 are red at :290, S5 is green (`sab4912b`, all three interpreters).
- Unpinned edits that fail first on the id tooth: 7 (H06, S01, H03, H05, S-A, S-H, Z08).
- The brief's ":346" is cure 7a's line number. At the tip it is :373.

## 5. Shape
- Test methods: 4 before and 4 after, with the same names.
- No `try` blocks, decorators, or `skip*`/`expectedFailure` attributes. A grep of AFTER for try, except, skip, expectedFailure and finally finds 0 lines; BEFORE's only hit was a comment that was deleted.
- Imports: AFTER keeps `hashlib`, `pathlib`, `re` and `unittest`, and drops `html.parser.HTMLParser`.
- `hashlib` is used only at :374 and :377.
- Files read after the change: index.html (:289), SafetyLine.tsx (:297, :390), the `web/src` census (:331, :336), main.tsx (:377) and router.tsx (:411, :434, :456). All are under `web/`; none is new.

## BLOCKING
**None.** No check is weaker on any input that leaves the checker unchanged. No case moved from red to green. The one error path is red.

## Advisory
- **A1. On a re-pinned page the teeth admit four pages that BEFORE refused without any checker change:** the comment-decoy page, the deleted-header decoy, the `</HEADER>` page, and S2c. This is not a bypass, because each one needs a re-pin, which is a checker change under ruling 64. The suite refuses three of them; the comment-decoy page is the same page to a browser (408 passed). But the ponytail at :284–288 names only S2c.
  - Cure, using raw bytes only. Refuse `<!--` before `b'<div id="root">'`. Require `raw.count(b'<header id="standing-safety">') == 1`. Require the slice's `</header>` to come before `<div id="root">`.
  - I checked it in scratch (`4918/cure4918.py`). The base page passes; the four admitted pages are refused; every other probe keeps its verdict. It is still a byte check: a decoy inside an attribute value would pass it.
  - Alternatively, name the two decoy routes beside S2c at :284–288.
- **A2. The mode tooth's file set is an unnamed ceiling.** C2 (a `.mjs` file) passes both the checker and the suite. The census shares this gap: D15 (`.mts`) and D18 (`web/lib`) were already green at both shas.
  - Cure: name the ceiling at :105–107 and :344–346, or widen :333 to `(".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs")`.
  - :101's "every shipped source" overclaims: the file reads only those four suffixes under `web/src`.
- **A3. The `</HEADER>` page is a false red that ends in an error rather than a named failure.** It still fails closed.
  - Cure: before :294, `j = raw.find(b"</header>", i)` and `self.assertNotEqual(j, -1, "the standing header is not closed")`.

## Could not verify
- How C1 and C2 behave in a production bundle or a real browser. Per the brief I ran vitest only: no build and no browser.
- CI's Linux 3.12, the full oracle, and `test_suite_integrity`. None was run.
- The web verdicts for the 12 cases door 4904 counted. I did not re-run them, and I did not run the nested-header probe on the web.
- The superset argument assumes SHA-256 has no second preimage.

**Disclosures.**
- One early read-only command used `cd … && git`. It wrote nothing.
- One `rm` was refused by the harness safety check because its target was a shell variable. I re-ran it with `${D:?}`; it was a no-op on the walled paths.
- My `node_modules` was 111 per-entry links, leaving out `.vite` and `.vite-temp`.
- No `__pycache__` was left. Both worktrees are unchanged: fd1-web-cure7 has 0 porcelain lines and is at HEAD `cd3921f6d`.
- Scratch: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4918/`.

SAFE
