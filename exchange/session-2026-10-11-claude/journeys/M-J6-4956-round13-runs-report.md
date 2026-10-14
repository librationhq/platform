*Saved verbatim by the orchestrating hand from maker 4956's SubagentHandback message after "heavy ok" (J6's round-13 package: the real-H dry run, the real run into a throwaway, nine module and web runs on a checkout-index copy of the merged commit, the two sabotages door 5041's round 10 named, each red where it should be and restored; the texts unchanged, no re-pin; resumed at 08:07 after the 06:17 cut, the captures measured first; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:11 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand confirmed the capture files and their last lines under the package's runs/ directory before saving. This file is not carried by the window as pinned; the banner door may say whether it should be.*

MAKER 4956, J6, round 13 after "heavy ok" (resumed after the 06:17 cut): every held run is done and every one is green, and both sabotages went red where they should and were restored. The texts already state the round-11 stand-in figures, so I changed nothing and did not re-pin.

Clock: resumed and measured at 08:07:17 IST; finished at 08:09:33 IST, 2026-10-14. Nothing pushed, no fetch, no `gh`, nothing written in H or W (W at `ef62f2a2f`, porcelain 0). No container named 4956 at the end, no `cd` in a chain, no `rm` at all.

## What the cut left
I read every capture's last lines. All of them end `exit=0`, so no run was cut and none needed re-running:
- `runs/r13-dry-realH.txt` (05:44)
- `runs/r13-realrun.txt` (05:45)
- `runs/m13-governed.txt` (05:55)
- `runs/m13-overlay.txt` (06:15)
- `runs/m13-appeals.txt` (06:16)
- `runs/m13-tenancy.txt` (06:16)
- `runs/m13-integrity.txt` (06:17)
- `runs/m13-journey1.txt` (06:17)

The landed copy's `handoff.py` still hashed `e09b151f7f7db6e0` before the sabotages.

## 1. Dry run against the real H (`runs/r13-dry-realH.txt`, 05:44, load 5.24)
- Fresh clone `r13-dry2` of the stand-in; `EXPECT_BASE=850569f16`; `BANNER_DOOR=…/journeys/DOOR-EM1-banner-r2-5122.md` (a SAFE stand-in report); `MAKER_R13=…/journeys/M-J6-4956-round13-report.md`. No `H_DRY`.
- Exit 0. The key lines:
  - `provisional settings on the base: PS-1..PS-105, 105 rows, contiguous, no duplicate, no PS-106`
  - `merge: git merge-tree --merge-base=dc0adf8ee HEAD ef62f2a2f -> tree 81b84e709807, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md exchange/PROVISIONAL_SETTINGS.md packages/spine/triage/handoff.py`
  - `packages/spine/triage/handoff.py: the resolver's bytes are the pinned e09b151f7f7db6e0`
  - `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
  - `carried: evidence/makers/j6-2026-10-14/M-J6-4956-round13-report.md  dab282d0cb05aa95  pii []`
  - `staged: 57 paths = 11 branch-side + 46 carried records; no sealed path; the working tree equals the index`

## 2. Real run into a throwaway (`runs/r13-realrun.txt`, 05:45, load 4.91)
- Clone `tw13` of the stand-in, run through `harness/free-tree-window-j6.realrun.sh`, which differs from the pinned window in one line: the insteadOf refusal echoes instead.
- The stand-in `gh` was used. The push URL was the GitHub SSH remote for that run only, then unset. Exit 0:
```
  staged: 57 paths = 11 branch-side + 46 carried records; no sealed path; the working tree equals the index
  fix_plan: +50 -0   log: +6 -0   (removed must be 0)
  residue: 59 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — gate: …
```
- Committed as one commit, `651ea4037`, with a fictional identity: `59 files changed, 8450 insertions(+), 36 deletions(-)`. Of that, `evidence/` is 46 files, +5922; outside `evidence/`, `fix_plan.md` and `session/` it is `11 files changed, 2472 insertions(+), 36 deletions(-)`.
- The committed `handoff.py` hashes `e09b151f7f7db6e0`.

## 3. Modules on a `checkout-index` copy (`mt13/t`) of that commit
Walled names were excluded without being opened. `SPINE_TEST_WORKER=4956`, one per call:

| run | capture | load before | result |
|---|---|---|---|
| `test_governed_handoff` | `runs/m13-governed.txt` | 5.12 | `Ran 91 tests in 614.866s` / `OK` |
| `test_overlay_release` | `runs/m13-overlay.txt` | 4.69 | `Ran 33 tests in 1111.823s` / `OK` |
| `test_appeals` | `runs/m13-appeals.txt` | 4.95 | `Ran 42 tests in 36.861s` / `OK` |
| `test_tenancy_guard` | `runs/m13-tenancy.txt` | 5.33 | `Ran 11 tests in 17.301s` / `OK` |
| `test_suite_integrity` | `runs/m13-integrity.txt` | 6.22 | `Ran 6 tests in 36.167s` / `OK` |
| `test_journey_1_member_reports` | `runs/m13-journey1.txt` | 5.72 | `Ran 1 test in 21.042s` / `OK` |
| `npm --prefix web ci` | `runs/m13-npmci.txt` | 5.02 | `added 167 packages`, exit 0 (a registry read) |
| web suite | `runs/m13-web.txt` | 5.18 | `Test Files  12 passed (12)` / `Tests  395 passed (395)`, J6-H13 ✓ |
| `archmap.py --check` | `runs/m13-archmap.txt` | 5.33 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |

## 4. Door 5041's two sabotages on the merged `sweep`
Each was run on the landed copy with `sab_r13.py` and restored byte for byte afterwards; the file hashed `e09b151f7f7db6e0` after each.
- **Pass 1c's loop deleted** (`runs/sab13-1c.txt`, load 4.96). W-J6-1 alone goes red, at its assertion "the web report whose page never confirmed is on no human's list":
```
FAIL: test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT (…NeverRenderedWebCardIsOwnedAndEnds…)
AssertionError: Lists differ: [] != ['251fd9ef-8af6-4595-9325-88011c9ee69f']
Ran 1 test in 16.830s
FAILED (failures=1)
restored True
```
- **Pass 1d's loop deleted** (`runs/sab13-1d.txt`, load 5.08). The appeals' witness alone goes red, at its assertion "the emergency in an appeal reached no human by machine":
```
FAIL: test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine (packages.spine.tests.test_appeals.Appeals…)
AssertionError: Lists differ: [] != [('manual_required', 'no_compatible_predecessor', 'discovery_only')]
Ran 1 test in 15.946s
FAILED (failures=1)
restored True
```
- Each pass in the merged sweep is still witnessed by its own test.

## 5. The run paragraph: unchanged, no re-pin
The message already states these as the round-11 figures. Its run bullet says "the stand-in runs above are of J6 at 07cbe0da2, which this tip changes only in the renumbered setting's lines and comments and the round-12 note". Following your rule, I left it as it is: no re-pin, no new dry run or controls on new pins. This round's figures (§3–§4) are recorded in this report and in `runs/`.

## 6. The shas, unchanged since round 13's re-pin
- `free-tree-window-j6.sh` `1d1083abd3319c53…`
- `land-msg-j6.txt` `1f4dff051ef9fc9b…`
- `PIN_HANDOFF` `e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`
- `SUMS-j6.txt` sha16 `964541ac76f6fc4c`: all 27 rows re-verified, 0 mismatches.
- The carried round-13 report hashes `dab282d0cb05aa95` (sha16).

The package is ready for the fresh banner door.
