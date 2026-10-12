# DOOR-FD1-h: the second door under ruling 123 over FD-1 cure 3 (worker 4879)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** My harness tells sub-agents not to write report `.md` files, and my door wall says I write nothing in any worktree. I did not get around either one through the shell. The root should save this text verbatim.

**Subject.** Branch `claude/fd1-web-4848`, worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`.
- The delta runs from `30fc3379e` to `37608dc4d` (= HEAD) in five commits.
- `git diff --name-only 30fc3379e 37608dc4d` lists only `packages/spine/tests/test_member_surface_floor.py` and `web/src/FrontDoor.fixture.tsx`.
- sha256 of each file:
  - checker before: `150cf603…1e97` (464 lines); after: `ff645292…aa65` (584 lines);
  - fixture before: `af9366d0…2a06`; after: `080d4515…c0ed9`.

**Clock:** 04:41 IST, 2026-10-11, from `date`.

**Footprint:**
- `git -C W status --porcelain` printed 0 lines before and after my runs.
- All experiments ran in `<scratchpad>/4879/` on `git archive` exports.
- No walled path was opened. Nothing was fetched or pushed, and no container was started.

## THE ANSWER: YES, narrowly

**Bound bytes: no.** The checker binds no unreviewed bytes.

**Weakening: yes, on four measured inputs.** The cure makes the checker stronger on many inputs, but not on all of them. Four one-step ways of hiding the served 911 header failed the checker at 30fc3379 and pass it at 37608dc4. The gate still refuses all four through the web suite (A1), so as far as I measured nothing reaches a person. But the brief's own test, "no wider tolerance … in the checker", fails in two places. Details are in B1.

### (a) Every asserted fact is true of 37608dc4, and the bound bytes are the reviewed ones

**The checker passes in W:**
- Python 3.14.3: `Ran 4 tests in 0.011s` / `OK`, exit 0.
- `/opt/homebrew/bin/python3.12` (3.12.14): `Ran 4 tests in 0.010s` / `OK`, exit 0.

**The four product files are the same blobs at 30fc3379e and 37608dc4d** (`git rev-parse <rev>:<path>`). Their sha256s equal door D's list at 30fc3379 (`DOOR-FD1-d-ruling123.md`, "The bound files at HEAD"):

| File | Blob | sha256 (first 8 hex) |
|---|---|---|
| `web/index.html` | 2bfb69ff | 945636a1 |
| `main.tsx` | 77970fb9 | 8f20baed |
| `SafetyLine.tsx` | 165b5eaf | fa4a0634 |
| `router.tsx` | 255fa4f7 | 4cc86c86 |

**Each fact checked against the bytes with `git grep` at 37608dc4d:**
- **Census.** The only matching providers are at `SafetyLine.tsx`:12 and `main.tsx`:12. Line :20 is `</StandingSafetyPresence.Provider>`, which the pattern `(?:<|createElement\(\s*)StandingSafetyPresence` does not match.
- **Files naming the context.** Exactly `SafetyLine.tsx` (:7, :10, :12, :20) and `main.tsx` (:6, :12, :15).
- **The value main.tsx passes.** `standingSafetyPresent` is named only at `main.tsx`:8 and :12, which is twice.
- **No comment before the header.** `<!--` occurs 0 times in `index.html` lines 1–9.
- **Self-closed tags.** The only ones are the void metas at `index.html`:4 and :5.

**The census now reads 18 files, where the old one read 16.** The two new ones are `console/lexicon.ts` and `console/reason.ts`. Neither appears in `git diff --name-only a2eed0dfb 37608dc4d`, so both are main's landed bytes. The checker binds only that they do not contain the token.

### (b) No artifact outside the tree is bound

- The checker's only inputs are `WEB = …parents[3]/"web"/"src"` and `INDEX = WEB.parent/"index.html"` (checker :113–114).
- Every `read_text` (:303, :366, :403, :424, :450, :471, :494, :516) reads under those two.
- The imports are `pathlib`, `re`, `unittest` and `html.parser` (:108–111).
- A grep for `os.environ|getenv|hashlib|sha256|open\(|subprocess` matched nothing.

### (c) The two Q-15 citations are true, and neither file is bound

- **`scripts/land.sh`:535** reads `npm --prefix web test  || die "land: ✗ RED — web tests failed. Nothing committed."`
  - It was added by c7449d63a (2026-08-19); `git show` prints it as a `+` line.
  - `git log -S` also lists 187deac9c. That commit added a comment line (+324) and left the command as a context line (342), so the command has been there without a break.
- **`.github/workflows/ai-code-gates.yml`:134** reads `run: npx vitest run`, inside the job `web-tests:` that starts at :120. Both came in with 050027139 (#66, 2026-08-29).
- The branch changes neither file: `git diff --stat a2eed0dfb 37608dc4d -- <both>` printed nothing.
- The checker names these files only in comments and docstrings (:13, :158, :570). It reads neither one.

### (d) `lineContract` binds no unreviewed fixture bytes and no snapshot

- **Callers:**
  - FD-PE :19 (soft) and FD-PM :29 (soft);
  - `FrontDoor.test.tsx` :13 and :28 (hard);
  - `a11y.test.tsx` :367 (soft) and :373 (hard).
- **Soft stays where it was.** Every new check goes through `check` (fixture :100, `soft ? expect.soft : expect`). The new checks are at :106 and :109, with `hiding()` at :111–123.
- **No snapshots.** `git grep -nE 'toMatchSnapshot|toMatchInlineSnapshot|__snapshots__|toMatchFileSnapshot' 37608dc4d -- web` gave rc=1, and `web` holds no snapshot files.
- **No new reads.** The fixture's only file read is the pre-existing `../index.html?raw` (:8).
- **Case F1.** The new checker on 37608dc4's tree, with the fixture restored to its 30fc3379 bytes, gives `Ran 4 tests in 0.008s` / `OK`.

### Weakening, the brief's items

- **Skip/except grep.** `grep -nE 'skip|try:|except|expectedFailure|SkipTest'` matches only :506, `"(i) has no exception for a route someone was in a hurry with")`. That is a message string, the same as 30fc3379's :391.
- **Test names.** The four `def test_` names are identical: :441, :456, :489 and :508, against :326, :341, :374 and :393.
- **Web suite.** `npm --prefix W/web test`, run once, exit 0: `Test Files  15 passed (15)` / `Tests  407 passed (407)`. The delta changes no `.test.tsx` file.
- **Suite integrity.** `python3 -m unittest packages.spine.tests.test_suite_integrity` in W: `Ran 6 tests in 34.243s` / `OK`.
- **What only tightened:**
  - the regexes only gained the `_STATEMENT_ENDS` suffix (:237), and a longer pattern matches less;
  - the census files are a superset of the old ones;
  - the `defer` exemption is narrower (:355);
  - four assertions are new (the comment rule, repeated attributes, the named set, G09).
- **What did not:** the four inputs below, which turned from red to green.

## BLOCKING

**B1. The cure loosens two of the checker's existing refusals. Four one-step hidings of the served 911 header that 30fc3379's checker refused now pass, with no assertion changed.**

Method: each case is a fresh export of the revision's checker, `web/index.html` and `web/src`, with one edit whose anchor occurs exactly once (`4879/probe.py`).

| Case | Edit to `web/index.html` | 30fc3379 | 17d5193 | e697a09e | 37608dc4 |
|---|---|---|---|---|---|
| C1 | header `style="--a:'/*';display:none;--b:'*/'"` | rc=1 FAILED (failures=2), "<header> hides the standing header" | rc=0 OK | rc=0 OK | rc=0 `Ran 4 tests` OK |
| C1b | header `style="background:url(/*);display:none;--b:url(*/)"` | rc=1 FAILED (failures=2) | — | — | rc=0 OK |
| C2 | `<span/><div hidden></span>` before the header | rc=1 FAILED (failures=2), "['html', 'body', 'div'] != ['html', 'body']" | rc=1 FAILED | rc=0 OK | rc=0 OK |
| C2b | `<p/><div hidden></p>` before the header | rc=1 FAILED (failures=2) | — | — | rc=0 OK |
| K3 control | header `style="display:none"` | rc=1 | — | — | rc=1 |

**The two causes:**
- **C1 and C1b, from 17d5193.** `re.sub(r"/\*.*?\*/|\s", "", …)` at :343 removes "comments" that sit inside a CSS string or a `url(` token. CSS does not read comments there, so `display:none` survives in the page but is deleted from what the checker scans. The old `.replace(" ", "")` (old :259) left the text in place.
- **C2 and C2b, from e697a09e.** The new `handle_startendtag` (:265) keeps `<span/>` open. The unchanged `handle_endtag` (:273–277) then lets `</span>` pop the `<div hidden>` along with it. A browser ignores that end tag (the `div` is a special element), and for `<p/>` it closes the `p` at `<div>`, so the header sits inside the hidden div.

**Independent confirmation.** jsdom (with its spec HTML parser) agrees on all four at 37608dc4 (`4879/web_probe.py`, FD-PM and FD-PE only):
- C1 and C1b: "DIV  is hidden: expected [ 'header' ] to deeply equal []";
- C2: "expected <div hidden>…(2)</div> to be <body><span>…(1)</span></body>";
- C2b: "expected <div hidden><p></p>…".

**Why this is a YES and not a disclosed acceptance path:**
- The brief lists "no wider tolerance" in the checker as a test of weakening.
- Ruling 64, the parent of ruling 123, asks "does any weaken or gain a bypass?" The hiding walk and the direct-child check have each gained a bypass.
- Unlike the guard door D accepted, these were neither designed nor disclosed, and nothing inside the checker compensates for them.

**A cure for the hand to dispatch (I made nothing):**
- **Style:** flag a hiding declaration if either form contains it, the whitespace-stripped form or the comment-and-whitespace-stripped form. Or refuse any `/*`, or any `style`, on the walk; that second option is the maker's own named upgrade at :337–338.
- **Parser:** refuse any self-closed non-void element outside `<svg>`/`<math>`. Or make `handle_endtag` ignore an end tag whose match lies below a special element, which also closes K1 (A2).
- **Then:** re-drive the maker's 65 cases plus C1, C1b, C2 and C2b. All 65 must hold and all four must be red.

## Advisory

- **A1. The gate still refuses all four, so as far as I measured nothing reaches a person.** What is lost is the checker's redundancy.
  - At 30fc3379: FD-PM fails on each one. C1 and C1b give "standing header removed/replaced/hidden" ×4 at FD-PM :46; C2 and C2b fail the direct-child check. FD-PE passes all four. The suite reads `Tests  1 failed | 1 passed (2)` for each.
  - At 37608dc4: FD-PM and FD-PE both fail (`Tests  2 failed (2)`), FD-PE through the new `lineContract`.
  - By ruling 99's definition of signal, the checker had no unique signal on these inputs at 30fc3379.
  - That goes to severity, not to whether the instrument was weakened. Whether to land anyway is the founder's call to override; under ruling 28 there is no override below him.
- **A2. Two holes are open in both the old and the new checker:**
  - K1, an explicit `<span><div hidden></span>` before the header;
  - K2, `style="opacity:0"`.
  - Both give rc=0 OK at 30fc3379 and at 37608dc4. K1 shares C2's root cause (`handle_endtag` at :273–277).
- **A3. The maker's claim is true only of its own cases.** The report (:17) and the commit bodies of 17d5193 and e697a09e say "none red before and green after", and that holds for their 65 cases. The four cases in B1 are outside that set. The register entry should not state the claim as a general property.
- **A4. Ruling 64's third door for cure 3 should be handed C1, C1b, C2, C2b, K1 and K2,** since its question is asked per check.
- **A5. Leg A's walk over the whole subtree will refuse a decorative `aria-hidden` icon inside the header.** That is the safe direction (maker's open concern 2).

## Could not verify

- **Real-browser behaviour of C1, C1b, C2 and C2b.** I measured it in jsdom and its spec parser. It is also reasoned from CSS Syntax 3 (comments are not read inside strings or `url(` tokens) and from the HTML "in body" rules. I ran no browser.
- **The mechanism behind FD-PM :46.** I did not read FD-PM's code; I quote only its message.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **The reviews of record for the four product files.** I matched their hashes to door D's table and did not re-trace the Codex reviews.
- **Other oracle modules that read these bytes.** I did not run them.
- **Extra runs, disclosed.** 21 checker runs on scratch exports, and 10 vitest runs of FD-PM and FD-PE on scratch exports. Those used a scratch `node_modules` of per-entry links to the same targets as W's, so no vitest run wrote into W. In W itself, the one `npm test` writes only its cache to the ignored `web/.cache`.

REFUSED
