*Saved verbatim by the orchestrating hand from worker 4905's second SubagentHandback message (the resend of a truncated first hand-back); extracted by scratchpad/handback.py at 06:21 IST, 2026-10-11. This hand-back is the authoritative text of door 4905; the file DOOR-FD1-m-cure6-bypass.md beside it was written by the door itself through bash and differs in wording. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-FD1-m: third-vantage bypass door, ruling 64(b), over FD-1 cure 6 (worker 4905)

Report file saved: YES — `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-m-cure6-bypass.md` (written via bash, not the Write tool; this hand-back is authoritative). 1742 words.

**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`, HEAD `0bd5164df` (clean: `git status --porcelain` 0 lines, before and after). BEFORE `6d3df41b9`, AFTER `0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd`. `git diff --numstat 6d3df41b9 0bd5164df` = `75 83 packages/spine/tests/test_member_surface_floor.py` (net -8; only path). Checker sha256 AFTER `28314c26753bebdb…`, 619 lines; main.tsx pin `8f20baeda094060f…` = real main.tsx bytes. Exports match these shas.

**Method.** Fresh `git archive` exports of both shas under `scratchpad/4905/`. Maker 4864's drivers copied + `cmp`-verified byte-identical (`door4892_probes.py` differs only in the renamed import line, disclosed). 166 union cases + 47 Z-probes, one mutation each (0 BADCASE), on `python3` 3.14.3, `/opt/homebrew/bin/python3.12` 3.12.14, `/usr/bin/python3` 3.9.6. Web runs used a scratch `node_modules` of per-entry links to W. Nothing fetched/pushed/installed; nothing written in W.

## 1. Assertion inventory, BEFORE → AFTER

AST walk (`ast_inv.py`): **BEFORE 35 → AFTER 36.** Of 35, **28 survive byte-identical**; 7 removed/replaced; 8 new.

Removed/replaced (what covers it AFTER, driven at AFTER):
- **Tree-builder model** (`_SPECIAL`/`_CLOSES_IN_SCOPE`/`_FOREIGN` + end-tag scope + self-closed-foreign pop) → **`_SKELETON` token pin** (:343). Door 4893's B1 bypass Y1/Y1b/Y7a now RED by the pin — confirmed green→red on all 3 interpreters.
- **comment-before-header slice** `raw[:min(found)]` (B:346) → `assertNotIn("<!--", raw[:roots[0]["at"]])` (:347) + pin. H01/H02/H04 RED, H03 RED (skeleton diff).
- **header `up==['html','body']`** (B:362) → `(tag,up)==('header',[html,body])` (:367). S-F/S-G RED.
- **href-in-set loop** (B:401) → exact list (:403). Z06a/b/c RED.
- **main.tsx three regexes** (B:470/472/478) → **sha256 pin** (:471). S-D, G03, X05, D30, G09, P2, D10, Qp1/Qp2/Qp4, F1 RED by hash mismatch.

New (what stays outside): `_SKELETON` (:343) pins **tag names/declarations through `<div id="root">` only** — attributes outside (kept hiding/href/repeat/self-closed rules apply to found header + descendants), everything after `#root` (the `<script src>`, scripts, base/refresh) outside; no-comment-before-root (:347); one-doctype (:349); no 2nd html/head/body (:350); sha256 pin (:471) binds main.tsx bytes exactly — **what loads main.tsx and its imported modules are outside** (router/SafetyLine stay covered by census + SafetyFrame checks).

## 2. Bypasses of the pin, driven on AFTER

**(a) Attributes.** REFUSED: `hidden`/`inert`/`popover`/`aria-hidden`/`style=display:none` on header, line, or any ancestor (Z01–Z05d rc=1); href changes on the 3 anchors (Z06a/b/c rc=1); id change on header (Z08 rc=1); an `<iframe>` changes the sequence → RED by pin. ALLOWED (rc=0 both shas), harmless: `class` incl. `console`/`holdring` (Z07a/b/c — class cosmetic, hiding walk reads only inline style not stylesheets, pre-existing ceiling); `tabindex=-1`/`contenteditable` (Z09/Z10); `dir`/`lang`/`translate=no` (Z11). **Inline event handlers refused nowhere**: `onclick` (Z12 rc=0) and `<body onload="…remove()">` (Z13 rc=0) pass — pre-existing (bf rc=0; checker reads static markup; FD-PM's innerHTML injection runs no handler); same class as H18. → A3.

**(b) Tokenizer differentials keeping the sequence.** Harmless green on both (sequence unchanged, hides nothing): entity/slash/unquoted/`<`-in-attr, CRLF, BOM, NBSP-before-doctype, uppercase `<!doctype html>` (Zb1–4, Zb6–8, Zb9b). Pin is **stricter** than BEFORE: legacy-compat doctype (Zb9 af RED), PI before header (Zb10c af RED — `handle_pi=handle_decl`), CDATA (Zb11 af RED). Bogus comment `<!x …>`/`</ x>` adds no token (handle_comment not overridden) → green both (Zb10/b; X07 the maker's named green) — correct, browser treats them as hidden. One interpreter differential on a new probe: `<![endif]>` before header green on 3.14 (comment) but RED on 3.12/3.9 (decl token) — Zb10d; CI runs 3.12 where it is conservatively refused → no bypass. → A4.

**(c) main.tsx pin.** Byte-identical main.tsx importing a different module: its `./router`/`./SafetyLine` imports are not hashed but ARE covered — G01 RED by census, G02/S-C RED by SafetyFrame regexes. A `vite` alias / `tsconfig paths` remap of `./SafetyLine` is **outside the checker** (configs not read; none declared today) — ceiling, Could-not-verify. **A changed `<script src>` at index.html:38 (after `#root`, outside the pin) is refused by nothing**: Zc3 (src → wrapper that patches `getElementById` then imports `./main`) rc=0 both shas; FD-PF/PM/PE import `./main` directly so they miss it too — real gap but **pre-existing, not a cure-6 regression**. → A2.

**(d) Door 4892's FD-PF bypasses.** F1 (main detects test) now **REFUSED by the sha pin** (F1 af rc=1). F2 (frame draws only with `#root main`) — checker passes (door 4892), **held by the suite**: my run gave `Tests 6 failed | 26 passed` on `FrontDoor.test.tsx`. F3 (off-screen line) — named jsdom ceiling, pre-existing. The three backstops are green on honest AFTER bytes: `Test Files 3 passed (3)` (FD-PF/PM/PE).

## 3. Nothing red turned green

166 cases × 3 interpreters (`cmp6.py`, 0 BADCASE): **red→green = `[]`** on 3.14.3/3.12.14/3.9.6; the three agree on all 166 at both shas. **BEFORE red 98 → AFTER red 140; green→red 42.** The maker's prose said "41, one short — re-derive"; `cmp6.py` is authoritative at 42, reconciling as **26 holes-closed + 16 safe false-reds = 42** (the two name-sets partition the 42 with no overlap/gap — verified). Every BEFORE-red in the union is still red.

**One honest exception, outside the 166 (my probes), benign:** Z15a/Z15b flip bf-red → af-green on all 3 interpreters. The edit strips the header's `id` at the skeleton position (leaving `<header hidden>`, still a `header` token → pin passes) and puts a full valid id-bearing header copy after `#root` as a direct child of `<body>`. The page still serves a visible 911 line (the copy passes hiding/href/text) → no harm reaches a member; the BEFORE refusal was the incidental comment-slice rule hitting `#root`'s comment, and the split itself is pre-existing (Z15c, no comment, green on both). → A1.

## 4. Discovery

Filename unchanged. Four `def test_` names identical (:476/:491/:524/:543). `grep -nE 'skip|try:|except|expectedFailure|SkipTest|pytest|@unittest'` matches only comment/message text (:376, :541) — no skip/try/except/expectedFailure. Imports `hashlib, pathlib, re, unittest, html.parser` (:112–116); **hashlib used only at :472, the main.tsx sha256 pin** — confined to the pin.

## BLOCKING

**None.** No pre-existing check was weakened to reach harm. Every removed check is covered by a pin I drove RED at AFTER (door 4893's B1 tree-model bypass is closed; the three main.tsx regexes are replaced by a sha pin refusing S-D/G03/X05/D30/F1). On 166 cases × 3 interpreters nothing went red→green. The pin's false satisfactions I found (the Z15 header-split, the class/tabindex/handler attribute ceilings, the after-`#root` `<script src>`) either do not reach a harmful served line or are pre-existing, not introduced by cure 6.

## Advisory

- **A1.** The pin can be satisfied by two different header elements: the `_SKELETON` pin needs only a `header` token before `#root`, while the id/content checks bind whichever element carries `id="standing-safety"`. A skeleton-position `<header hidden>` with no id plus a valid id-bearing copy elsewhere in `<body>` passes (Z15a/b af rc=0; red at BEFORE only via the old comment-slice). Not harmful today (the copy must be fully valid/visible) but the design docstring (:62–76) assumes the skeleton header *is* the line. Cure for the hand: require the id-bearing header at the pinned skeleton position.
- **A2.** A changed `<script src>` in index.html (after `#root`, outside the pin) is refused by nothing; FD-PF/PM/PE import `./main` directly, so a wrapper entry that patches the DOM before importing main is caught by no gate (Zc3). Pre-existing, not a cure-6 regression. Backstop: pin the `<script src>` value or have a behavioural test load index.html's actual script.
- **A3.** Inline event handlers are read by nothing: `onclick`/`onload` on a pinned element (Z12/Z13) pass; a `<body onload>` that removes the header is green. Pre-existing (same class as H18).
- **A4.** The pin inherits html.parser's version-dependent marked-section handling: `<![endif]>` before `#root` is green on 3.14 but red on 3.12/3.9 (Zb10d). CI/gate run 3.12, where it is conservatively refused — safe direction on the gated interpreter, worth noting.
- **A5.** Lawful main.tsx/skeleton edits are now ruling-64 changes by design (D10, Qp1 false-red under the sha pin; any served-markup edit red under the skeleton pin). Disclosed by the maker; the cost of pinning over modelling.

## Could not verify

- **Real-browser behaviour** for the attribute ceilings (stylesheet class, off-screen, opacity, onload execution), Z15's copy under a real cascade, and Zc3's module resolution. I measured the stdlib parser, jsdom (FD-PF/PM/PE), and the spec; I ran no browser.
- **A `vite`/`tsconfig` remap of `./SafetyLine`** — outside the checker; none exists today, but I did not exhaustively prove no resolution path reaches a substitute module.
- **CI's Linux Python 3.12** — I used local 3.12.14.
- **The full 408-test web suite on honest bytes** — I ran the three FD backstops (green) and F2 (suite refuses), not the whole suite; door 4892 measured 408.
- **Footprint:** my runs wrote only under `scratchpad/4905/`; W's HEAD is `0bd5164df`, `git status --porcelain` empty. No walled path opened; nothing fetched/pushed/installed/run in W.

SAFE
