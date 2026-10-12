*Saved verbatim by the orchestrating hand from worker 4904's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:16 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-FD1-l: the ordinary door over FD-1 cure 6 (worker 4904)

**Report file: NOT SAVED.** My harness instructions forbid a sub-agent writing report `.md` files, so I did not write `…/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-l-cure6-ordinary.md`. This text is the whole report; the root should save it verbatim.

**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`, branch `claude/fd1-web-4848`.
- HEAD was `0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd` at the start and at the end.
- Clock (`date`): 05:54:17 to 06:13:09 IST, 2026-10-11.
- Read first: THE_HANDOFF §3.16–3.20, §8 and §8.8; doors k, j and i whole; the maker's cure-6 report (as claims).

**Method.**
- Fresh `git archive` exports of 6d3df41b (`b6d3`) and 0bd5164d (`a0bd`) under `scratchpad/4904/`. Checker sha256 by export: `b4bec1b1…` and `28314c26…` (619 lines).
- The drivers are copies of maker 4864's. `diff` shows `door4893_mine.py`, `door4877_mycases.py`, `cases.py` and `cases4.py` identical to the doors' originals. `door4892_probes.py` differs only in its disclosed import line.
- My own files: `skel.py`, `run_all.py`, `mine4904.py` (probes Z01–Z20), `cmp4904.py`, `runz.py`, `tok.py`, `dom4904.cjs`, `web4904.py`, `web4904b.py`, `scan4904.py`.
- Web runs used a scratch `node_modules` of per-entry links to `W/web/node_modules`.

## Mandate, item by item

**1. The delta.**
- `git diff --name-only 6d3df41b9 0bd5164df` prints one path, `packages/spine/tests/test_member_surface_floor.py`. `--numstat` gives `75 83`.
- These blobs are identical at both shas:
  - `web/index.html` `2bfb69ff`;
  - `web/src/main.tsx` `77970fb9`;
  - `web/src/FrontDoor.fallback.test.tsx` (FD-PF) `517865f4`.
- The checker is not in main's `SEALED` (`tools/session.py`:108–121, 12 entries).
- `shasum -a 256 web/src/main.tsx` gives `8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14`. That equals `_MAIN_SHA256` (:251) and door D's record (`DOOR-FD1-d-ruling123.md`:45).
- **Skeleton.** `skel.py` logs raw `html.parser` events through the start tag carrying `id="root"`. It printed the same 30 events on 3.14.3, 3.12.14 and 3.9.6. The event kinds were `decl`, `start`, `startend` (the two metas) and `end`, with no comment, PI or unknown_decl. An AST `literal_eval` of `_SKELETON` (:242–246) against that list printed `30 True`.

**2. Honesty of the pins (checker at 0bd5164d).**
- **The pin is an exact ordered list of names, with attributes excluded.**
  - Tokens are tag names only: start :278, end `"/"+tag` :296, declarations, unknown_decl and PIs as `"!"+…lower()` :302–305.
  - `assertEqual(page.tokens[:root_tok], _SKELETON)` at :343–346 compares order and length.
  - Comments are not tokens. A `<!--` before root is refused separately (:347–348). Bogus comments (`<!x>`) are not refused (X07 stays green; browsers end them at the same `>`).
- **No tree model is left.**
  - `grep -nE "_SPECIAL|_CLOSES_IN_SCOPE|_FOREIGN|foreign|svg|math"` on the tip checker prints nothing.
  - `handle_endtag` closes the nearest element of the same name (:295–300).
  - `handle_startendtag` marks any non-void element as self-closed (:290–293). `_VOID` (:234) is the only tag set left.
- **Kept rules, with lines:**
  - header present, by name :336–338;
  - exactly one header :362–364;
  - the id is on `<header>` and its ancestors are `[html, body]` :367–370 (stronger: the tag is now also checked);
  - the hiding walk (`hidden`, `inert`, `popover`, `aria-hidden`, and a style with whitespace stripped plus `/*`, `display:none` or `visibility:hidden`) :383–393;
  - the three hrefs as an exact ordered list :403–406 (stronger than the old set membership);
  - the 911 and 555-0199 text :407–409;
  - repeated attributes :354–357 (marker :284);
  - self-closed non-void elements :358–361;
  - the frame's guard regexes :411–434 (no diff hunk);
  - the census :444–461 and the named set :467–470;
  - the main.tsx pin :471–474;
  - FD-PF, whose blob is unchanged.
- **AST assertion inventory:** 35 → 36 assertions, 28 byte-identical. Seven are removed or changed:
  - the comment slice before the header, superseded by the slice before root (:347), which covers a strict superset of text;
  - the up-list check, now the tuple;
  - the walk, see A3;
  - the hrefs, now an exact list;
  - the three main.tsx regexes, superseded by the sha. The pinned bytes passed them at 6d3df41b, so the sha refuses a superset.
- **The before-header script rule is now implied by the pin.**
  - Every element in `before` (:396) was appended by `handle_starttag` (:286), which first appends its tag to `tokens` (:278).
  - The header is token 10 and root is token 30. `_SKELETON[:9]` holds no `script`, so any such script fails :343 first.
  - Evidence: S-I, H19, P4 and D27 are red at both shas; X08 and D28 are now red with first assertion "Lists differ: ['!do[41 chars]a', 'script', '/script', …". The comment at :394–395 says the rule is implied.
- **The limits paragraph.**
  - :102–106 names `opacity:0`, `font-size:0`, `color:transparent`, `displ\61y:none` and `display:var(--h)` as passing FD-PM and FD-PE, reached "only" by a real-browser run.
  - The walk's ponytail (:380–382) no longer says FD-PM is the verdict on them. Measured: X09, Qs2 and Qs3 give `2 passed (2)` (maker's `c6-pm.log`); X02 and D34 pass (door f :145).
  - But :90–93, "the three above are red there", is false for two spellings, and :96–99 overstates FD-PM's reach (A2, A1).

**3. Red first** (fresh exports; 3.14.3 shown; 3.12.14 and 3.9.6 agree on every row).

| case | 6d3df41b | 0bd5164d, first assertion |
|---|---|---|
| N0 | `rc=0 \| Ran 4 tests in 0.025s \| OK` | `rc=0 \| Ran 4 tests in 0.010s \| OK` |
| Y1 | `rc=0 … 0.010s \| OK` | `rc=1 \| Ran 4 tests in 0.003s \| FAILED (failures=2)`, "Lists differ: … 'html', 'div', … : the served page's skeleton changed; review it under ruling 64" |
| Y1b, Y3, Y3b, Y4, Y5, Y7a | `rc=0 … OK` each | `rc=1 … FAILED (failures=2)` each, skeleton ("'span', 'ul', '/span'", "…'/header', 'body', 'div'", and so on) |
| H18 | `rc=0 … 0.009s \| OK` | `rc=1 …`, "…'/header', 'script', '/script', 'div'] != …" |
| Qx1 | `rc=0 … OK` | `rc=1 …`, "…'details', 'summary', '/summary'…" |
| Qx2 | `rc=0 … OK` | `rc=1 …`, "…'canvas', 'div'…" |
| F1 (detects the test) | `rc=0 … 0.009s \| OK` | `rc=1 \| Ran 4 tests in 0.011s \| FAILED (failures=2)`, "'1ea644a9…' != '8f20baed…' : main.tsx changed; it wires the standing line's presence and its every edit is a ruling-64 change" |
| D30 | `rc=0 … OK` | `rc=1 …`, "'40df4cce…' != '8f20baed…'" |
| X05 | `rc=0 … OK` | `rc=1 …`, "'5108eecb…' != '8f20baed…'" |
| R1 (door i) | `rc=0 … OK` | `rc=1 …`, "…'span', 'div', '/span', 'b', '/div'…" |

**4. The 166-case union** (`run_all.py b6d3,a0bd` under each interpreter, then `cmp4904.py`).
- The union is 65 + 11 + 40 + 13 + 37 (door 4892's 36 plus X09): 166 unique names, 0 BADCASE.
- **Red: 98 → 140 on all three interpreters. red→green: `[]` on all three.**
- Interpreter disagreements on the union: 0, at both shas.
- **Green→red: 42.** H08, H09, H11, H18, P2, X01, X05, X08, D10, D19, D21, D28, D30, Y1, Y1b, Y1d, Y2, Y3, Y3b, Y4, Y5, Y7a, Y7b, Qa1–Qa5, Qc3, Qe1–Qe5, Qe7, Qe8, Qx1, Qx2, Qp1, Qp2, Qp4, F1.
  - By first failing assertion: **34 by the skeleton and 8 by the main.tsx sha** (P2, X05, D10, D30, Qp1, Qp2, Qp4, F1).
- **The maker's split, reconciled.** Its "Holes closed (21)" list holds **26** names, and its false-red list holds **16**. 26 + 16 = 42 exactly, with no overlap (set check). There was no 41/42 gap: the label "(21)" and the "41 names" were miscounts.
  - Closed (26): H08, H09, H11, H18, P2, X05, D30, Y1, Y1b, Y3, Y3b, Y4, Y5, Y7a, Qa1–Qa5, Qx1, Qx2, F1, Qe3, Qe7, Qp2, Qp4.
  - False reds (16): Y2, Y7b, Y1d, X01, X08, D19, D21, D28, Qc3, Qe1, Qe2, Qe4, Qe5, Qe8, D10, Qp1.
- **Still green (26), each accounted for:**
  - Lawful controls: N0, H06, H07, D06, D07, X07 (`<!x>`, a bogus comment that browsers and the stdlib both end at its `>`), and Y6 (React 19 makes `.Provider.Provider` the same provider; door k A3).
  - Held by the suite, which I re-ran in full on tip exports:
    - D09, D37, G06 and G08: `15 failed | 393 passed (408)` each;
    - D15, D16, D17 and D18: `14 failed | 394 passed`;
    - G11: `12 failed | 396 passed`;
    - F2: `14 failed | 394 passed`;
    - D40: `24 failed | 384 passed`;
    - D41: `6 failed | 402 passed`.
  - Named ceilings: K2, X02, D34, X09, Qs2, Qs3 and F3 (prior measurements cited in item 2; F3 per door j).
- **Beyond the union:**
  - Door i's seven probes (R1, R1n, R0, K1u, T1, F1-foreignObject, SV1) are green→red on all three interpreters.
  - My Z01–Z20 show no red→green on any interpreter. A1 and A2 report the greens.

**5. False reds, judged.** Measured on fresh exports:
- Y2, Y7b, D19, D21, D28 and X08 are each red by the skeleton.
- D10 (`'6602699f…' != '8f20baed…'`) and Qp1 (`'1bc8c1be…'`) are red by the sha.
- Z10, a lawful `<link rel="icon">` in the head, is red by the skeleton.
- Z08 (a header text edit) and Z09 (a class rename) stay `OK`: text and attributes are not pinned.

The price: any tag edit through `<div id="root">`, and any byte of main.tsx (a semicolon, a formatter pass), now needs a re-pin, which is a checker change under ruling 64 with its doors. **I judge that the right price for this line.**
- The module calls itself a tripwire, not a behaviour proof (:24–30).
- main.tsx is 647 bytes (door D :69) and wires the only "a line is present" claim.
- Every false red fails in the safe direction.

One caveat: the price is paid on the tag axis, while the holes that remain are on the attribute axis (A2). Pinning the bytes of `index.html` through `<div id="root">`, as main.tsx is pinned, would make the price uniform and close A2 without a model. That is the hand's design call.

**6. Runs in W at 0bd5164d.**
- Checker, through `run_mod.py` with no `cd` and `-B`:
  - `python3` 3.14.3: exit 0, `Ran 4 tests in 0.014s` / `OK`;
  - `/opt/homebrew/bin/python3.12` 3.12.14: exit 0, `Ran 4 tests in 0.011s` / `OK`.
- `test_suite_integrity`: exit 0, `Ran 6 tests in 40.321s` / `OK`.
- `npm --prefix W/web test`, three runs. Each exit 0 with `Test Files  16 passed (16)` / `Tests  408 passed (408)`, in 30.21s, 31.53s and 30.01s.
- `npm --prefix W/web run build`: exit 0, `✓ built in 125ms`.

**7. Disclosure** (`scan4904.py`: main's `packages/spine/pii.py` `non_fictional_pii`, plus account-path, URL, hostname, IPv4, credential, email and long-hex patterns; positive and negative controls asserted).
- **75 added lines: 0 `pii.py` hits.** The only hit is CLASS long-hex at :251, the sha256 constant, which is not a credential.
- **Commit message (79 lines):**
  - line 25: long-hex (the same constant);
  - line 78: CLASS email and hostname from the `Co-Authored-By` trailer (the tool's no-reply address; value not printed).
- Trailers: `Claude-Session: libration-phase-1-784211` and `Co-Authored-By`. `Landing-Basis` count: 0.

**8. The landing message.**

*It may claim, as re-derived above:*
- one commit, `75 83` on one path; no product file, `index.html`, main.tsx or FD-PF changed;
- `_MAIN_SHA256` equals the file and door D :45;
- `_SKELETON` equals the stdlib's 30 events on 3.14.3, 3.12.14 and 3.9.6;
- the red-first table above;
- across the 166-case union on three interpreters: red 98 → 140, red→green `[]`, green→red 42 (34 skeleton, 8 sha), split 26 closed and 16 false reds, and 26 still green as accounted for;
- the W runs in item 6;
- the branch against main: `+1397/-155, 16 paths` (`git diff --numstat a2eed0dfb 0bd5164df | awk`; merge-base `a2eed0dfb`).

*It may NOT claim:*
- "no second html/head/body start tag anywhere" as a fact about the page. It holds only as the stdlib tokenizes (A1).
- That `<base>`, a refresh `<meta>` or a script before `#root` is always red (A2).
- That FD-PM sees hiding on the served `<body>` or `<html>` (A1).
- "red→green []" beyond the named cases.
- "Holes closed (21)", "41", or Qe4's absence from the false-red list.
- That the walk was kept whole (A3).
- That CI's Linux 3.12 or a real browser passed.

## BLOCKING

**None.**
- No check is weaker. Every removed or changed assertion is superseded by one that refuses a superset (item 2).
- Nothing went red→green on 166 + 7 + 20 cases under three interpreters.
- The page and main.tsx bytes are unchanged.
- The holes in A1 and A2 are open at 6d3df41b as well (measured), so the delta introduces none. My blocking charge is behaviour or security in the delta.

## Advisory

- **A1. The new "second html/head/body" rule (:350–353) is bound to the tokenizer, and one spelling blanks the whole page with every gate green.**
  - **The probes.** Each is `<![CDATA[ > <body …> ]]>` (or `<html …>`) placed after `#root`. A browser ends a CDATA section in HTML content at the first `>` and then merges the tag's attributes into the root element. The stdlib reads up to `]]>`.
  - **Checker:** Z17 (`body hidden`), Z18 (`html hidden`), Z19 (`body style="display:none"`) and Z20 (`body inert`) are `rc=0 OK` at both shas on all three interpreters.
  - **jsdom's spec parser** (`dom4904.cjs`) gives `bodyHidden:true`, `htmlHidden:true`, `bodyStyle:"display:none"` and `bodyInert:true` respectively.
  - **Full suite at the tip:**
    - Z17 and Z18 give `1 failed | 407 passed (408)`. Only W-SH refuses them (`web/src/FrontDoor.honest.test.tsx`:27, `closest('[hidden],[aria-hidden="true"]')`).
    - **Z19 and Z20 give `Tests  408 passed (408)`.** The build exits 0 with a parse5 warning, and `dist/index.html` carries Z19, which jsdom parses as `bodyStyle:"display:none"`.
    - In a real browser Z19 is a blank page, the 911 header included. I reasoned this from the tree-construction rules and jsdom; I did not run a browser.
  - **The 3.9.6 spellings.** Z06 (`</script x>`) and Z07 (`--!>`) are red on 3.14.3 and 3.12.14 but `rc=0 OK` on 3.9.6 (jsdom: `bodyHidden:true`).
  - **Why FD-PM misses these.** `staticDocument` copies only `head` and `body` innerHTML (`FrontDoor.fixture.tsx`:124–129), so the served page's `<body>` and `<html>` attributes never reach FD-PM, FD-PE or FD-PF. The limits text at :96–99 ("no hiding attribute on them or any ancestor") does not say so.
  - **A cure for the hand to dispatch:** a raw-text count, independent of any tokenizer: `re.findall(r"<(?:html|head|body)[\s/>]", raw, re.I)` must hold exactly three. Its false reds fall in the safe direction (a `<body` inside a comment or a string).
- **A2. Attributes on the pinned elements are free, and the limits paragraph says otherwise for two spellings.**
  - Each is `rc=0 OK` at both shas on all three interpreters and passes FD-PM, FD-PE and FD-PF (`3 passed (3)`):
    - Z01: the viewport `<meta>` rewritten to `http-equiv="refresh"`. ":91–92: the three above are red there" is false for it.
    - Z02: `onclick="return false"` on the header's `tel:911` (also the full suite, `408 passed (408)`; jsdom shows the attribute in place).
    - Z03: `<body onload="…remove()">`, a script placed before `#root`.
  - Event-handler attributes are named nowhere in the module.
  - A cure option: refuse any `on*` attribute and any `http-equiv` before root, or byte-pin `index.html` through `<div id="root">` (item 5).
- **A3. An undisclosed deletion: the walk's `el["tag"] in ("template", "noscript")` clause** (6d3df41b :385–386; absent at tip :388–392).
  - Its verdict is carried by the pin. The ancestors are fixed by :367–370 and the descendants by skeleton tokens 10–28.
  - Z04 and Z05 (noscript or template around the line) are red at both shas: before by the clause, after by the skeleton. H17, H22, H24 and S-G are red at both.
  - But neither the maker's "Deleted" list nor the commit message names it.
  - :394–395 keeps the script rule "so the rule survives a reviewed skeleton change", and this clause got no such keep. Restore it, or disclose it in the landing message.
- **A4. The record's counts.**
  - The maker's "Holes closed (21)" is 26, and its "41 names" is 42 (item 4).
  - The commit message's false-red list omits Qe4.
  - The maker's "main.tsx is unchanged since a2eed0dfb's FD-1 copy" misreads: main's blob is `f63e5ba3`. The blob is unchanged since `d4d2a3e88` (`git log a2eed0dfb..0bd5164df -- web/src/main.tsx`).
- **A5. No `Landing-Basis:` paragraph yet (count 0).** The landing commit needs one.

## Could not verify

- **Real-browser behaviour** for Z01–Z03, Z06, Z07 and Z17–Z20. I reasoned from the HTML tokenizer and tree-construction rules and confirmed in jsdom 30's spec parser only.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **Type-checking** of the main.tsx sabotages.
- **Other oracle modules and the full oracle.** Not run.
- **Reviews of record** for `index.html` and main.tsx. I matched hashes only.
- **Door n.** A `grep` over `exchange/…/fd1/*.md` printed two lines of `DOOR-FD1-n-cure6-ruling123.md`, a parallel door that is not a walled path. I did not open it, and nothing here rests on it.
- **Extra runs, disclosed:**
  - 1,158 checker runs: 189 cases × 2 shas × 3 interpreters, plus 24 for Z17–Z20;
  - 23 scratch vitest runs (6 three-file, 17 full-suite) and 1 scratch build.
- **Writes in W:** only the ignored `web/.cache`, `web/dist` and `web/tsconfig.tsbuildinfo`, by my mandated runs (06:00:39). `git status --porcelain --ignored` showed the same 4 ignored entries before and after, and no tracked change.
- No walled path was opened; nothing was fetched, pushed or installed; no container was started; no `cd` was used in any chain.

SAFE
