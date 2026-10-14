*Saved verbatim by the orchestrating hand from maker 5105's round-5 SubagentHandback message (LOGIN-LOG-1's held runs on the real REG-1-landed stand-in: the full dry run reaching check_pins with the seal intact at d405f18b…, the real run committed and clean on main's check_landing (five checks), nine module and checker runs green on a checkout-index copy, c10 biting, the run paragraph filled from the captures, re-pinned, every control re-run; one slip disclosed — three runs started above the load limit and re-run below it, the message quoting only the re-runs; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:07 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This report holds the run figures the message quotes, so the package carries it as a fixed row (rule 38) — round 5b.*

# MAKER 5105 — LOGIN-LOG-1, round 5: the held runs, on "modules ok"

Every held run is done and green. The package now sits on its final pins: window `a31e5a2399adcff2`, message `11bcdedd0ba3ef55`, `SUMS-login1.txt` 28 rows `48786e8a70a23f28`. A fresh banner door can read it.

On the real REG-1-landed stand-in:
- The window's full dry run reaches `check_pins.py` and the seal holds.
- A real run, committed as one commit, passes main's `check_landing.py` on all five checks.
- All nine module runs on that commit are OK.
- c10 bites, and every control refused again on the final pins.

Clock 08:54:12 → 09:05:04 IST, 2026-10-14. Nothing pushed, no fetch, no `gh` call, nothing in H or W (both porcelain 0), 0 containers named 5105, no `dry.*` left, no `rm -rf`.

**One slip.** I issued six runs in one batch, and three heavy ones started above the load limit of 8: `test_health_seam` at 11.92, `test_section22_seal` at 10.99, `test_suite_integrity` at 10.99. `check_pins.py` and `check_source` also ran around then without an `uptime` read. All five were green. I waited for the load to fall to 6.97 and re-ran each at ≤8. The message quotes only the re-runs (captures `*.rerun.txt`).

## (1) The pinned window's full dry run on stand-in 2 (`s6`, main `d56d84227`)
- Run with `EXPECT_BASE=d56d84227`, `LANDMSG=filled/land-msg-login1.fill-d56d84227.txt`, and `BANNER_DOOR=…/journeys/DOOR-EM1-banner-r2-5122.md`. That report ends SAFE and is not named in the banner.
- Load 6.19 at the start. Exit 0, both on the round-4 pin (`runs/dry-s6-full.txt`) and on the final pin (`runs/dry-s6-full.final.txt`). Lines from the final run:
```
  merge: git merge --no-ff --no-commit 3fe1f0ee3 over the merge base e397136c5, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md
  §22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d
  staged: 23 paths = 12 branch-side + 11 carried records; five sealed, admitted; the working tree equals the index
DRY RUN — every refusal passed and the merge, the resolution, the seal check, the carry and their checks held in a temporary clone (deleted); <clone> was not written
```
- **How the seal is checked inside the window:**
  - `check_pins.py`'s line must be `grep -qx '• §22 seal: ✓ intact (5 blocks)'`.
  - The derived manifest sha and `CANON_SECTION22_SHA256` must equal `"$PIN_SEAL $PIN_SEAL"`, all 64 hex.
- **Pasted whole from the landing copy** (`runs/m5/seal-derived.txt`):
  - `derived d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`
  - `CANON_SECTION22_SHA256 d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`
  - These equal the pinned `d405f18b…`. The five manifest lines lead with `34c88f3081f4b41d…  .github/workflows/ai-code-gates.yml`.

## (2) The real run into a fresh throwaway
- `tw4`: a `--shared` clone of `s6-remote.git`, origin GitHub with an insteadOf, push URL in GitHub's SSH form.
- Run with the realrun copy (one line differs: the insteadOf refusal echoes), `PYTHONPATH=<scratch bcrypt>`, and the stand-in `gh`.
- Load 5.34. Exit 0 (`runs/realrun-tw4.txt`):
```
  the gate's python3 imports bcrypt 5.0.0
  staged: 23 paths = 12 branch-side + 11 carried records; five sealed, admitted; the working tree equals the index
  fix_plan: +37 -0   log: +6 -0   (removed must be 0)
  residue: 25 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — before the gate: bcrypt 5.0.0 installed in the gate's python3 and recorded (checked above). Gate: …
```
- **Staged:** `23 files changed, 1761 insertions(+), 21 deletions(-)`. Under `evidence/`: 11 files, +1384. Outside it: `12 files changed, 377 insertions(+), 21 deletions(-)`.
- **Committed** with a fictional identity, using the filled message, as `f923da1b3d158362356173fe65cb68ccfd68ef07`: one parent, porcelain 0.
- **Main's `check_landing.py --base d56d84227 --head f923da1b3`** (`runs/check-landing-tw4.txt`): `check_landing_exit=0`.
  - `• sealed set: ✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word`
  - trailers ✓; append-only ✓; digests ✓
  - `• person-data: ✓ clean over 1804 added line(s) in 25 file(s)`
  - `check_landing: ✓ all five checks clean`
- **Repeated on the final pins** into a second throwaway, `tw5` (load 4.76): exit 0, with the same `staged:`, `residue: 25 lines` and `READY` (`runs/realrun-tw5.final.txt`).
  - Committed as `834146a5b171df85c675376d0b3fae55269138a1`. Its tree `a4cfa81fd69b7426138473e13edf582d9735a87c` equals `f923da1b3`'s, so the module runs below hold for the final landing tree.
  - `check_landing.py` over it: `✓ all five checks clean` (`runs/check-landing-tw5.final.txt`).

## (3) Module runs on a checkout-index copy of `f923da1b3`
- The copy, `mods5/`, holds 1911 of 1954 tracked paths; the 43 walled names are excluded and unopened.
- One run per call, `SPINE_TEST_WORKER=5105`, bcrypt from my scratch site. Captures are under `<S>/5105/land/runs/m5/`.

| run | last lines | load before | capture |
|---|---|---|---|
| `test_login_never_logs_the_password` | `Ran 4 tests in 18.901s` · `OK` | 5.55 | `test_login_never_logs_the_password.txt` |
| `test_session` | `Ran 18 tests in 16.981s` · `OK` | 6.96 | `test_session.txt` |
| `test_session_oidc` | `Ran 40 tests in 34.531s` · `OK` | 7.42 | `test_session_oidc.txt` |
| `test_health_seam` | `Ran 31 tests in 17.326s` · `OK` | 6.67 | `test_health_seam.rerun.txt` (first run 11.92: 31 OK) |
| `test_section22_seal` | `Ran 12 tests in 0.305s` · `OK` | 6.39 | `test_section22_seal.rerun.txt` (first run 10.99: 12 OK) |
| `check_pins.py` | `• §22 seal: ✓ intact (5 blocks)`, all five lines ✓, exit 0 | 5.74 | `check_pins.rerun.txt` |
| `check_source` | `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c` | 5.36 | `check_source.rerun.txt` |
| `test_suite_integrity` | `Ran 6 tests in 37.580s` · `OK` | 5.95 | `test_suite_integrity.rerun.txt` (first run 10.99: 6 OK) |
| `test_fictional_register` | `Ran 13 tests in 11.878s` · `OK` | 6.29 | `test_fictional_register.txt` |

`test_fictional_register` ran in an indexed copy, `idx5/` (`git init`, `add -A`, 1911 files, 0 walled), as REG-1's maker did.

## (4) c10, the conflict-marker control
- `controls/window-c10-marker.sh` is the window plus one line after the resolver, appending `<<<<<<< control c10` to the register.
- Exit 1: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`. It was re-run on the final pins with the same result.

## (5) The run paragraph, the re-pin, and every run on the final pins
**The message's paragraph, before:** "Run on the merged state before the gate: held for the hand's heavy ok; this paragraph is filled before the banner door reads the package."

**After:**
> Run on the merged state before the gate, by maker 5105, on this package's stand-in: EM-1's stand-in, with J6 landed by J6's round-13 window (maker 5103's 025aa6b5c), then REG-1's landing made by REG-1's own pinned window with three lines changed for the stand-in and committed as one commit, d56d84227; R-1, RULINGS-1's merge beyond the rulings file, and AC-10, STAGING-1, MB-1 and the appeals as their own windows will land them are not on it:
> - the window's own dry run there: "§22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d" and "staged: 23 paths = 12 branch-side + 11 carried records; five sealed, admitted; the working tree equals the index";
> - its real run into a throwaway clone, committed as one commit, then main's evals/check_landing.py over that commit: "check_landing: ✓ all five checks clean", its sealed check reading "• sealed set: ✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word";
> - in a checkout-index copy of that commit with the walled paths excluded, one module at a time at a 1-minute load at or below 8: test_login_never_logs_the_password "Ran 4 tests in 18.901s" OK; test_session "Ran 18 tests in 16.981s" OK; test_session_oidc "Ran 40 tests in 34.531s" OK; test_health_seam "Ran 31 tests in 17.326s" OK; test_section22_seal "Ran 12 tests in 0.305s" OK; evals/check_pins.py "• §22 seal: ✓ intact (5 blocks)"; check_source "check_source: PASS, 14 bound files"; test_suite_integrity "Ran 6 tests in 37.580s" OK; and, in an indexed copy of the same tree, test_fictional_register "Ran 13 tests in 11.878s" OK.
>
> The full oracle's verdict is the gate capture's, not this message's.

**Checks on the final texts:**
- `quotes_5105.py` now checks 13 run figures against their capture files (the dry-run lines against `dry-s6-full.final.txt`), beside the 15 earlier quotations: `failures []`.
- `interpret-trailers`: `Landing-Basis Claude-Session Co-Authored-By`, contiguous after the blank at line 70 of 73.
- `check_landing.py --message`: exit 0. Its basis is unchanged: `founder 2026-10-13 · rulings 259 (class 6) and 270 …`.
- Person-data guard: message raw `['email']` (the trailer), net `[]`; banner, entry and both READMEs `[]`.

**Pins** (`pin_5105.py`; `bash -n` 0):

| file | sha16 |
|---|---|
| window `free-tree-window-login1.sh` (375 lines) | `a31e5a2399adcff2` |
| `land-msg-login1.txt` (73 lines, 17191 bytes) | `11bcdedd0ba3ef55` |
| banner | `02c6ac6fb62542d8` |
| entry | `2780fd18e524aa29` |
| doors README | `5caddee7bca1712c` |
| makers README | `8331bfc1b4e07e0d` |
| resolver | `eed1770894286f03` |
| `carry-fixed.txt` | `1b2f9d317e32dca5` |

**Copies re-derived** by `controls/rebuild_5105.py`, each differing from the window in one line:
- realrun `92b6489466e66846`
- c10 `3b569b331ff7f29f`
- `window-s1-mig0132` `8a14f65bc86ab511`
- c5 `c977106c1e89e8df`
- c12 `04d7943d628ccd51`

**Stand-in dry runs on the final pins:**
- stand-in 2 (`s6`): exit 0, the lines in (1).
- stand-in 1 (`s5`, the old J6-round-11 base, no REG-1): exit 1, `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`.

**Every control on the final pins** (exit 1 each; the real-run controls left porcelain 0):

| control | result |
|---|---|
| c1 | `REFUSE: HEAD d56d84227 != 025aa6b5c` |
| c2a (`025aa6b5c`, no REG-1) | `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn` |
| c2b | `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn` |
| c3 | `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines` |
| c4 | `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-b-r2-5110.md in the hand's checkout is not the pinned bytes` |
| c5 | `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line` |
| c6 | `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git` |
| c7 | `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git` |
| c8 | `REFUSE: git rewrites origin to <J>/s6-remote.git (a url.<base>.insteadOf), which is not the GitHub remote` |
| c9 | `REFUSE: the message differs from the pinned bytes beyond its two fills` |
| c10 | `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md` |
| c11 | `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore` |
| c12 | `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · …` |
| c13 | `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate` |
| c14 | `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38` |

**SUMS:** `SUMS-login1.txt`, 28 rows, `48786e8a70a23f28`. It adds `controls/window-c10-marker.sh`, and `quotes_5105.py` is now `a536ee787172f3c9`.

## For your run
`DRY_RUN=1` first. Then:

`EXPECT_BASE=<9-hex main> LANDMSG=<python3 -I <S>/5105/land/fill_5105.py <base9> <banner basename ≤38 chars> <out>> BANNER_DOOR=exchange/session-2026-10-11-claude/<banner report> bash <S>/5105/land/free-tree-window-login1.sh <clone>`

- The clone must hold `3fe1f0ee3`.
- bcrypt 5.0.0 must be in the gate's `python3` first; c13 is the check.

Everything is under `<S>/5105/land/`:
- the stand-ins `s6` / `s6-remote.git`;
- the throwaways `tw4` (module runs) and `tw5` (final pins);
- the landing copies `mods5/` and `idx5/`.
