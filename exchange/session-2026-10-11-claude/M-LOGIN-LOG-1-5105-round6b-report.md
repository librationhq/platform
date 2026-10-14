*Saved verbatim by the orchestrating hand from maker 5105's round-6b SubagentHandback message (LOGIN-LOG-1: door 5132's row re-pinned on its re-cut header, the README's disclosure line, the message's A9 clause naming seven controls; the s6 dry run exit 0 reaching check_pins, s5 refusing, the real run into tw9 with main's check_landing clean over it; 26 controls on the final pins incl. c21–c23b; the round ran in two parts around the load hold; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:54 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried; the hand verified the package shas against it before door 5132's round 2 was briefed.*

MAKER 5105 — LOGIN-LOG-1 landing package, ROUND 6b — COMPLETE (resumed after the load hold)

J = `<scratchpad>/5105/land/`. Nothing was pushed or fetched, nothing was written in H or W, and no module was run.

**Final window:** `291feb96d646e2e0fb27919c826963ce07f2932ae4d7b8f06d59439aae5070bc`, 380 lines, `bash -n` exit 0.

**Load at each heavy step** (host `uptime`, IST): 10:47 5.58, 5.38, 6.47 and 6.31; 10:48 5.94; 10:50 4.47; 10:51 4.09; 10:52 4.06. Every heavy step started at a 1-minute load of 8 or below.

## 1. What changed in round 6b
Round 6's files are kept as `*.r6.*`: the nine package files and the four helpers (`carry_5105.r6.py`, `quotes_5105.r6.py`, `sums_5105.r6.py`, `controls/rebuild_5105.r6.py`).

**Door 5132's row is re-pinned.**
- In H, `exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md` was re-cut by H commit `c9e247ee5`.
- New sha256: **`b07033467c171ff43a42871544578f9837f9f0141515d7c8bd2d0296da62bf32`**. The old one was `0d765003276d7886929eb2e0ef3b6c39ef2c372cce16d826c651c270935311bb`.
- The file is 258 lines. Its last line is still `REFUSED`, and its cited lines did not move: `:207` B1, `:214` B2, `:230` A6.
- Guard over the row: raw `[]`, net `[]`.

**Text changes, before → after.**
- `carry-fixed.txt` row 6: `0d765003…11bb` → `b07033467c17…bf32`.
- `README-doors-login1.md` (now 43 lines):
  - :23, sha column: `` `0d765003276d7886` `` → `` `b07033467c171ff4` ``.
  - New :37: "- **Door 5132's round-1 report:** its first line, the hand's save header, was re-cut to the bare form on 2026-10-14."
- `land-msg-login1.txt` :56, the A9 clause:
  - Before: "controls for the tip's sealed paths, entry 40, the evidence directory and a README placeholder;"
  - After: "controls for the tip's sealed paths, entry 40, the evidence directory, a README placeholder, the stranger-source contract and the capability ledger, rule 36's rulings file and cited lines, and the §22 seal;"
- Banner, log entry and makers README are unchanged.

**Window diff, round 6 (04d4d759) → round 6b (291feb96):**
```
47,48c47,48
< PIN_MSG=cebaf7133bc38c1ce1a80ab5c612bc6ace338b68fef00a34d95e35c54b66c423   # the message with its two placeholders
< PIN_README_DOORS=ab14aa0f4d96013730ea2704eb6e716173854d5bc41a0eca2bcec846e3968a25
---
> PIN_MSG=fe5df198c7e7b6bb9f1988dacd0e28a489baaf8bf8a7f51f13c3a1df4ca51d76   # the message with its two placeholders
> PIN_README_DOORS=e87c960047d1701c0ff74b1e47206c85f927688f6e4894061133d4fdef93e67a
67c67
< 0d765003276d7886929eb2e0ef3b6c39ef2c372cce16d826c651c270935311bb exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md evidence/doors/login-log-1-2026-10-14 REFUSED
---
> b07033467c171ff43a42871544578f9837f9f0141515d7c8bd2d0296da62bf32 exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md evidence/doors/login-log-1-2026-10-14 REFUSED
```
The cumulative diff from round 5b is `runs/window-r5b-to-r6b.diff`: 29 changed lines, the same shape as round 6's, carrying these pins.

## 2. Checks on the texts
- **`check_landing.py --message`** on the d56d84227 fill: exit 0, printing "founder 2026-10-13 · rulings 259 (class 6) and 270 (exchange/RULINGS_2026-10-13.…".
- **`interpret-trailers --parse`:** `Landing-Basis Claude-Session Co-Authored-By`. The message's last blank line is line 75 of 78.
- **Person-data guard over the five texts:**
  - message: raw `['email']`, net `[]`; the one hit is the Co-Authored-By noreply address;
  - banner, log entry and both READMEs: raw `[]`, net `[]`.
- **Guard over the ten rows:** `net-dirty [] raw-dirty [] receipt-runs 0 digest-lines 0`. The account name appears 6 times across 4 files.
- **`quotes_5105.py`:** `failures []`.
- **Wrap:** the banner bytes are unchanged (d67c40d44fe04bb1). Only basenames of 39–44 characters break the wrap, and the 38-character cap refuses those. The round-2 name (28 characters) gives 45 lines, longest 78, no bad line.

## 3. Dry runs and the real run (final pins)
**s6 dry run** (`H_DRY=controls/hdry3`, `BANNER_DOOR=…/DOOR-LOGIN-banner-r0-0000.md`): exit 0 (`runs/dry-s6-full.r6b.txt`, 24f986b48d72ef50).
```
  sealed: main moved none of the 12 since e397136c5; the tip moves exactly the five
  REG-1 on the base: its register entry heading once; none of LOGIN-LOG-1's 2 register lines; no entry 40
  rule 36: 13 cited lines open as cited, on main at this base
  merge: git merge --no-ff --no-commit 3fe1f0ee3 over the merge base e397136c5, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md
  §22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d
  sealed: exactly the five staged, each the tip's blob, admitted by the founder's dated basis (ruling 274)
  migrations: 133, 0001-0133 contiguous; LOGIN-LOG-1 adds none
  staged: 25 paths = 12 branch-side + 13 carried records; five sealed, admitted; the working tree equals the index
DRY RUN — nothing written. Would insert 45 banner lines + 1 blank (+46 -0) at fix_plan.md line 19, directly under the Now anchor, …
```

**s5 dry run:** exit 1 (`runs/dry-s1.r6b.txt`).
`REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`

**Real run into tw9**, a fresh `--shared` clone of `s6-remote.git`.
- Setup:
  - origin set to the GitHub URL, rewritten to the stand-in by insteadOf;
  - pushurl set to the GitHub SSH form; nothing was pushed;
  - bcrypt 5.0.0 on PYTHONPATH;
  - the realrun harness, two lines off the pinned window.
- Result: exit 0 (`runs/realrun-tw9.r6b.txt`, 257eaba61ef34eba).
```
  HARNESS (maker 5105): a real run behind the stand-in's insteadOf; the pinned window refuses this
  staged: 25 paths = 12 branch-side + 13 carried records; five sealed, admitted; the working tree equals the index
  fix_plan: +46 -0   log: +6 -0   (removed must be 0)
  residue: 27 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — before the gate: bcrypt 5.0.0 installed in the gate's python3 and recorded (checked above). …
```
- Committed with a fictional identity as `6adbc8ae65297fa5ac90a05195901a3162b00327`.
- Main's checker, `check_landing.py --base d56d84227 --head HEAD`: exit 0 (`runs/check-landing-tw9.r6b.txt`, 7bea496586848a2d).
```
check_landing: base d56d84227  head HEAD  1 commit(s)  27 path(s)
• sealed set: ✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2229 added line(s) in 27 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```
- Read-back of the commit:
  - 45 banner lines, at most 78 characters, 0 bad openers, line 64 blank;
  - the carried `DOOR-LOGIN-banner-5132.md` is b07033467c171ff4;
  - the doors README holds both the re-cut sentence and the new sha16;
  - the commit message holds the new A9 clause.

## 4. Controls on the final pins: 26 runs, each exit 1, each refusing at its own guard (last line verbatim)
- c1: `REFUSE: HEAD d56d84227 != 025aa6b5c`
- c2a: `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`
- c2b: `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn`
- c3: `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines`
- c4 (hdry4: the re-cut 5132 report plus one byte): `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md in the hand's checkout is not the pinned bytes`
- c5: `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line`
- c6: `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git` (0 porcelain lines)
- c7: `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git` (0 porcelain lines)
- c8: `REFUSE: git rewrites origin to <J>/s6-remote.git (a url.<base>.insteadOf), which is not the GitHub remote` (0 porcelain lines)
- c9: `REFUSE: the message differs from the pinned bytes beyond its two fills`
- c10: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
- c11: `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore`
- c12: `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · rulings 259 (class 6) and 270 (exchange/RULINGS_20…`
- c13: `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate` (0 porcelain lines)
- c14: `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38`
- c15: `REFUSE: the carried records are 13 files, not 14 (8 under evidence/doors/login-log-1-2026-10-14, 5 under evidence/makers/login-log-1-2026-10-14)`
- c16: `REFUSE: DOOR-EM1-banner-r2-5122.md is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)`
- c17: `REFUSE: the tip's sealed paths are not the five`
- c18: `REFUSE: main already holds a register entry 40`
- c19: `REFUSE: main already holds an evidence directory for LOGIN-LOG-1`
- c20: `REFUSE: __BANNER_NAME__ is not exactly once in <J>/controls/README-doors-c20.md`
- **c21**, new, window :202. Window copy with `TIP=fea54ac722628ffcb44e1c167ed9e380fc92e455`, a child of `3fe1f0ee3` that appends one byte to `exchange/CAPABILITY_LEDGER.md`, run in `controls/tipside`:
  `REFUSE: the tip changes the stranger-source contract or the capability ledger` (0 porcelain lines)
- **c22**, new, window :204. The pinned window on stand-in `controls/c22` at `e7dde34cb`, where main's `exchange/RULINGS_2026-10-13.md` has one byte added:
  `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`
- **c22b**, new, window :205–226. The pinned window on stand-in `controls/c22b` at `f23d3dc1b`, where `exchange/STANDING_AUTHORITY.md` line 143 is prefixed with `x`:
  `REFUSE: exchange/STANDING_AUTHORITY.md:143 does not open '**36 · '`
- **c23**, new, window :254. Window copy whose `PIN_SEAL` has its last hex changed from `e` to `f`:
  `REFUSE: the merged tree's §22 manifest and seal are not the unit's d405f18b12f75b8d: d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`
  The refusal names the pin by its first 16 hex, which the one-hex change does not alter. The two full values are the tree's, both ending `…208e`, against the copy's pin ending `…208f`.
- **c23b**, new, window :251. Window copy with `TIP=e408e549c39186124436f36e8cdeb6c9af054862`, a child of the tip whose `CANON_SECTION22_SHA256` is one hex off, run in `controls/tipside`:
  - The refusal line (capture line 14): `REFUSE: evals/check_pins.py refuses the merged tree:`
  - check_pins' own output follows it, including `• §22 seal: ✗ THE PIN AND ITS OWN MANIFEST DISAGREE`.
  - The capture's last line is check_pins' `• canonical set: ✓ all present`.
  - 0 porcelain lines afterwards.

**Not driven:** window :252 (check_pins exits 0 but does not print the intact line). It is reachable only by tampering with check_pins itself, so it has no control. This is the one line in the seal block without a control.

**Capture digests (sha16).** c1–c20 are byte-identical to round 6's captures, because their refusal lines carry no pin value; all were re-run on window 291feb96.
- c1 02d370ecd84a5be0, c2a cead9a3af20b437c, c2b 6114b87dede52110, c3 c37397d1d4f5739d, c4 1aa8e9a0f83953c5, c5 e1970fa47af893d7, c6 91036ada94cf8b77
- c7 278af7479e853f84, c8 274ed2813c7653fe, c9 55a60a9215fd6f7d, c10 499d4356e5bf1ffb, c11 68173077eee96d60, c12 aac81091bec20ca2, c13 aac35309d1de0ec1
- c14 cab91e3fc6843d17, c15 f6133a8eb53b866f, c16 02d2dc16f30012fd, c17 941d6a255b265e78, c18 97c4923000404cee, c19 4ab2ae187bec14a5, c20 79ebc4e6c3aa70e0
- c21 6cbe7559cafc413b, c22 97ec554c59135cb1, c22b 53713a2db4810698, c23 2bf65a7a34f0e1d2, c23b 2f2027b706f17721

Round 6's captures (window 04d4d759) are kept under `controls/r6-04d4d759/`, together with `runs/dry-s6-full.r6-04d4d759.txt` and `runs/dry-s1.r6-04d4d759.txt`.

## 5. Shas (sha16, final)
| file | sha16 |
|---|---|
| free-tree-window-login1.sh | 291feb96d646e2e0 |
| land-msg-login1.txt | fe5df198c7e7b6bb |
| filled/land-msg-login1.r6-d56d84227.txt | 54b1b0a33b510287 |
| banner-login1.txt | d67c40d44fe04bb1 |
| log-entry-landing-login1.txt | d1ea381c741880e8 |
| README-doors-login1.md | e87c960047d1701c |
| README-makers-login1.md | 91f990c0117dbd56 |
| carry-fixed.txt | af65875e80fd9319 |
| resolve_5105.py | eed1770894286f03 |
| controls/rebuild_5105.py | 87b0fec8262d8489 |
| sums_5105.py | 2340c7d230fe9d22 |
| harness/free-tree-window-login1.realrun.sh | a5d25b4f87e8c60c |
| controls/window-c21-tip-ledger.sh | d2375f1bc56e0fa6 |
| controls/window-c23-pin-seal.sh | 31effc61aaccffc8 |
| controls/window-c23b-tip-seal.sh | 678b9c871c7f9533 |
| controls/msg-c22.txt | d219d9a2c3bb5347 |
| controls/msg-c22b.txt | 12b07cf869b09bcc |

**SUMS-login1.txt:** 49e72960d6875b9b, 35 rows. I re-ran it after the runs; no file had changed, and the output is byte-equal.

## 6. Revert, branch and cost
- **Revert.** Nothing was committed to a repository, apart from the scratch stand-in commits in `controls/tipside`, `controls/c22` and `controls/c22b`, and tw9's throwaway commit. To return the package to round 6, copy each `*.r6.*` over its live name: the 9 package files and the 4 helpers.
- **Branch pushed:** none. `claude/login1-5105` stays on origin at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`.
- **Cost:** tokens unmeasured.
