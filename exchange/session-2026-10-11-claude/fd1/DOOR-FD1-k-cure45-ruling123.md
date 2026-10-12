# DOOR-FD1-k: the second door under ruling 123 over FD-1 cures 4 and 5 (worker 4893)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** My harness tells sub-agents not to write report `.md` files, and my door wall says I write nothing in any worktree. Door 4879 faced the same conflict and made the same choice. The root should save this text verbatim to `exchange/session-2026-10-11-claude/fd1/DOOR-FD1-k-cure45-ruling123.md`.

**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`. HEAD is `6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864`.
- `git diff --numstat 37608dc4d 6d3df41b9` gives `59 16 packages/spine/tests/test_member_surface_floor.py` and `35 0 web/src/FrontDoor.fallback.test.tsx`.
- The four commits are 8ce9e4ce5, f8f1b8870, ab2e179d9 and 6d3df41b9.

**Clock:** 05:16–05:30 IST, 2026-10-11, from `date`.

**Footprint:**
- `git -C W status --porcelain --ignored` printed the same 4 ignored entries before and after: `web/.cache/`, `web/dist/`, `web/node_modules/`, `web/tsconfig.tsbuildinfo`. No tracked change.
- All experiments ran on `git archive` exports under `scratchpad/4893/`. I copied door 4879's `probe.py` and `web_probe.py` there, and maker 4864's `drive.py`, `cases.py`, `cases4.py`, `dcases.py` and the `door4877_*` files. I never wrote in their directories.
- Nothing was fetched or pushed, no container was started, and no walled path was opened.

## THE ANSWER: YES (narrowly). It binds no unreviewed bytes, but it weakens the instrument on two measured inputs

### Bind unreviewed bytes: NO

**(a) The checker's reads at 6d3df41b:**
- Imports are only `pathlib`, `re`, `unittest` and `html.parser` (:109–112).
- Inputs are only `WEB = …parents[3]/"web"/"src"` and `INDEX = WEB.parent/"index.html"` (:114–115).
- Every `read_text` (:332, :407, :446, :467, :493, :514, :537, :559) reads under those two.
- `git grep -nE 'os\.environ|getenv|hashlib|sha256|open\(|subprocess'` matched nothing.

**The four product files are the same blob at 30fc3379e, 37608dc4d and 6d3df41b:**
- `index.html` is `2bfb69ff`, `main.tsx` is `77970fb9`, `SafetyLine.tsx` is `165b5eaf`, `router.tsx` is `255fa4f7`.
- Their full sha256 at HEAD equal door D's lines 44–47 exactly (`945636a1…`, `8f20baed…`, `fa4a0634…`, `4cc86c86…`).

**(b) FD-PF:**
- It imports only `@testing-library/react`, `vitest` and `./FrontDoor.fixture` (:12–14), plus one `import('./main')` (:24).
- The fixture's only file read is `../index.html?raw` (fixture :8).
- `git diff --stat 37608dc4d 6d3df41b9 -- web/src/FrontDoor.fixture.tsx` printed nothing, so the fixture is not in the delta.
- Snapshot grep `toMatchSnapshot|toMatchInlineSnapshot|__snapshots__|toMatchFileSnapshot` over `web`: rc=1. No tracked `web` path matches `snap`.

**(c) What the new constants and regex bind:**
- `_SPECIAL`, `_CLOSES_IN_SCOPE` and `_FOREIGN` (:243–247) are tag-name constants.
- The census regex `(?:\.Provider)*\b(?!\.)` (:449–451) is a pattern.
- Neither binds the content of any tree file. They bind claims about HTML and React.
- The React claim is true: `react/cjs/react.development.js:995` reads `defaultValue.Provider = defaultValue;` (React 19.2.8).
- One HTML claim is false: `html` as a stop. See B1.

**(d) Sealed files and Q-15:**
- Neither delta path is in `tools/session.py`'s `SEALED` (12 entries at :108–121), and neither is `1_Vision.md` or `CAMPAIGN_CONTRACT.md`.
- `git diff 37608dc4d 6d3df41b9 | grep -c Q-15` printed `0`.
- The 9 checker lines naming Q-15, c7449d63a or 050027139 are byte-identical across the delta (`diff` rc=0). At HEAD they are lines 22, 155, 159–161, 610 and 613–615.

### Weaken the instrument: YES

**(a) Door 4879's cases, driven with its own `probe.py` text.** Results were identical under Python 3.14.3 and 3.12.14 (`door-probe-314.log`, `door-probe-312.log`).

| Case | 37608dc4 | 6d3df41b |
|---|---|---|
| C1 | `rc=0 \| Ran 4 tests in 0.009s \| OK` | `rc=1 \| Ran 4 tests in 0.002s \| FAILED (failures=2)`, "<header> hides the standing header or a line in it" |
| C1b | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, same message |
| C2 | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "Lists differ: ['span'] != []" |
| C2b | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "Lists differ: ['p'] != []" |
| K1 | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "['html', 'body', 'span', 'div'] != ['html', 'body']" |
| K2 | `rc=0 … OK` | `rc=0 … OK` (the named ceiling) |
| K3 control | `rc=1 … FAILED` | `rc=1 … FAILED` |

**(b) The union re-drive: 116 cases** (65 + 40 + 11; door 4877 has no D23 or D25), with 0 BADCASE.
- Under 3.14.3, `cmp.py` gives `red->green: []` and `cases=116 red before=73 red after=83`. The ten that turned red are D38, D42, C1, C1b, C2, C2b, K1, C1c, K1b and K1c.
- Under 3.12.14 the result is identical, and each revision agrees across the two interpreters (`red->green: []`, 73/73 and 83/83).

**The style rule is a strict superset, by construction.**
- The old `re.sub(r"/\*.*?\*/|\s", …)` can only differ from the new `re.sub(r"\s", …)` (:384) when the style contains `/*`.
- Any such style is now refused (:389).
- `assertTrue(found, …)` (:343–345) refuses earlier what `len(found) == 1` (:358) already refused.

**(c) Test names and skips:**
- The four `def test_` names are identical: :484, :499, :532 and :551, against :441, :456, :489 and :508.
- `skip|try:|except|expectedFailure|SkipTest` matches only comment or message text: :372 ("CSS skips a") and :549 ("has no exception for a route").
- In FD-PF, `\.skip|\.only|\.todo|\.fails|catch|skipIf|runIf|it\.each|describe` gave rc=1. Its `try`/`finally` (:21–34) has no catch.
- FD-PF calls `lineContract(…)` with no `soft` argument (:30), so the check is hard. The fixture's `soft = false` default (fixture :99–100) is not in the delta.

**(d) Runs in W:**
- The checker under `python3` (3.14.3): `Ran 4 tests in 0.016s` / `OK`, exit 0.
- The checker under `/opt/homebrew/bin/python3.12`: `Ran 4 tests in 0.011s` / `OK`, exit 0.
- `test_suite_integrity`: `Ran 6 tests in 41.141s` / `OK`, exit 0.
- `npm --prefix W/web test`, run once, exit 0: `Test Files  16 passed (16)` / `Tests  408 passed (408)`.
- `npm --prefix W/web run build`, exit 0: `✓ built in 123ms`.

**What decides it is a measured red→green outside the union.** It is B1.

## BLOCKING

**B1. Cure 4's end-tag model treats a stray `<html>` start tag as an element that stops `</header>`. The header then swallows `#root`, and the checker passes a served header that has lost its `tel:911` link, and even its "911" text. 37608dc4 and 30fc3379 refused both inputs.**

The rule at :304–306 ignores an end tag whenever an open `html` lies above its match (`open_tag in ("template", "html")`). `handle_starttag` (:271–281) pushes any `<html>` it meets. A browser never pushes a second `html`: a stray one only merges its attributes into the root element, and `</header>` closes the header. So the real `html` sits at the bottom of the stack, and the stop can only ever fire on a stray one. The probes are `scratchpad/4893/mine.py`; each edit occurs exactly once.

| Case | Edit to `web/index.html` | 30fc3379 | 37608dc4 | 8ce9e4ce | 6d3df41b |
|---|---|---|---|---|---|
| Y1 | `<html>` right after `<header id="standing-safety">`; the header's `href="tel:911"` changed to `href="#"` | rc=1 FAILED, "'tel:911' not found in {…'#'…} : the standing header no longer links tel:911" | rc=1 FAILED, same | rc=0 OK | `rc=0 \| Ran 4 tests in 0.009s \| OK` |
| Y1b | as Y1, and the link text `911` changed to `nine-one-one` | rc=1 FAILED | rc=1 FAILED | rc=0 OK | rc=0 OK |
| Y1c control | the href change alone | rc=1 | rc=1 | — | rc=1 |
| Y1d control | the stray `<html>` alone | rc=0 | rc=0 | — | rc=0 |

- **Interpreters.** The verdicts are the same under 3.12.14: all 39 probe×revision lines are identical (`diff` rc=0).
- **Cause.** The flip lands at 8ce9e4ce.
- **jsdom's spec parser** (`4893/dom.cjs`) gives this for Y1: `{"parent":"BODY","rootInsideHeader":false,"hrefs":["#","tel:555-0199","/emergency-help"],"has911text":true,…,"nHtml":1}`. For Y1b it gives `"has911text":false`.
- **What a member would see.** The served header has no 911 link (Y1) or no 911 at all (Y1b). After mount, React replaces `#root`, and main.tsx tells the frame a line is present, so the frame stays silent.
- **Why this is YES.** It is the species door 4879 refused. A check the instrument held, "the standing header no longer links tel:911" (:399–402, and :404 for the text), gains a bypass from an undesigned and undisclosed modelling error, and nothing in the checker compensates.

**A cure for the hand to dispatch (I made nothing):**
- One option: refuse any second `<html>`, `<head>` or `<body>` start tag outright, as the self-closed refusal does. That also closes A2's Y5.
- The other: do not push such a tag, and remove `html` from the stop at :305.
- Then re-drive the 116 cases plus Y1–Y7b. Y1 and Y1b must be red, and nothing may go from red to green.

## Advisory

- **A1. The gate still refuses Y1 and Y1b, so as far as I measured nothing reaches a person.** What is lost is the checker's redundancy.
  - `4893/web_probe.py` on a 6d3df41b export, running FD-PM, FD-PE and FD-PF, gives `Tests  2 failed | 1 passed (3)` for each case. FD-PM and FD-PE fail with "expected [ '#', 'tel:555-0199', …(1) ] to deeply equal [ 'tel:911', 'tel:555-0199', …(1) ]".
  - The base case gives `3 passed (3)`.
  - That goes to severity, not to whether the instrument was weakened. Under ruling 28 there is no override below the founder.
- **A2. Four holes are open at 30fc3379, 37608dc4 and 6d3df41b alike.** They are not weakenings. For each, the checker gives rc=0 OK at every revision, and jsdom shows the harm:
  - **Y3 and Y3b**, `<svg><span hidden/></svg>` or `<svg><div hidden/></svg>` before the header. jsdom gives `"parent":"SPAN"` and `"parent":"DIV"`, hidden. The new docstring at :283–288 says "Inside those the `/` is honoured", which is false for HTML breakout tags: they leave the svg and stay open.
  - **Y4**, `<span><ul hidden></span>`. jsdom gives `"hiddenAncestor":"UL"`. The control `section` is red at the new revision, so this is the named ceiling at :240–242.
  - **Y5**, `<body hidden>` after `</header>`. jsdom gives `"bodyHidden":true`: the whole page is hidden.
  - **Y7a**, `</header>` removed and the header's href changed to `#`. The header swallows `#root`'s static `tel:911`.
- **A3. Three more inputs go from red to green outside the union, and each is a correction, not a weakening.**
  - **Y2**, `<svg/>` before the header. It was a false red at 37608dc4; jsdom puts the header directly in BODY. Commit 8ce9e4ce.
  - **Y6**, SafetyLine's provider spelled `.Provider.Provider`. React 19.2.8 makes that the same provider. Commit f8f1b887.
  - **Y7b**, the only `tel:911` placed after `</body>`. jsdom puts it inside the header.
  - So "red→green: []" holds for the 116 cases. It is not a general property, and the register should not state it as one.
- **A4. Ruling 64's third door for these commits should be handed Y1, Y1b, Y3, Y3b, Y4, Y5 and Y7a.**

## Could not verify

- **Real-browser behaviour.** I used jsdom 30.0.1 and its spec parser, and reasoned from the HTML tree-builder rules.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **FD-PF's four sabotage claims** (S-D, G03, X05, D30). They are outside my mandate and I did not re-drive them.
- **Whether the fresh module registry FD-PF's comment claims is real.** I did not verify that vitest isolates its files.
- **The reviews of record for the four product files.** I matched their hashes to door D's lines and did not re-trace the reviews.
- **Extra runs, disclosed:**
  - 232 union case runs (116 × 2 revisions × 2 interpreters);
  - 32 runs of door 4879's probe;
  - 93 probe runs of mine (13 probes × 3 revisions × 2 interpreters, plus 5 probes × 3 commits for attribution);
  - 3 vitest runs on scratch exports, each with a scratch `node_modules` of per-entry links to W's targets.
- **What the mandated runs in W wrote.** They wrote only into the already-ignored `web/.cache`, `web/dist` and `web/tsconfig.tsbuildinfo`.

REFUSED
