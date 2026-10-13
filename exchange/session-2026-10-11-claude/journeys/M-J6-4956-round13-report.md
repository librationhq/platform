*Saved verbatim by the orchestrating hand from maker 4956's round-13 SubagentHandback message (J6's package: door 5041's round-10 A1 as a settings guard in the window with two refusal controls; the three round-10 door reports carried; the resolver re-run on a fresh stand-in copy equal to PIN_HANDOFF; the texts and window re-pinned; the dry run exit 0 on a fresh clone of the stand-in with the fixed records read from a stand-in copy of the hand's checkout because this report was not yet saved; eight controls refusing; no branch commit; one built-in safety-check refusal reported verbatim and not worked around; the modules, the web suite, the real-H dry run and the real run held; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:16 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This file is the window's MAKER_R13 input.*

MAKER 4956, J6, round 13: the round-13 package is built and every check run this round passed: the settings guard is in the window (door 5041's round-10 A1), the three round-10 reports are carried, the resolver run confirms `PIN_HANDOFF`, and the texts and window are re-pinned; the dry run passes on a fresh clone of the stand-in and all eight controls refuse.

One gap: the dry run read the reports from a stand-in copy of the hand's checkout (`H_DRY`), because this round-13 report is not saved yet and the window now takes it as its one maker input. Once you save it, a dry run on the real checkout is one more call.

This round made no branch commit. The branch tip is `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`; nothing pushed, not pushed by me. No fetch, no `gh`, nothing written in H, no container named 4956. No module, web suite or `npm` ran. Round 12's package is kept unchanged in `<S>/4956/land/r12/`, and I worked on the live files beside it.

## 1. The settings guard (door 5041's A1)
It is in the window at `free-tree-window-j6.sh:185-196`, directly after the `LASTMIG` refusal:
```
# the provisional settings at the base (door 5041's round-10 A1): every `| PS-N` row form of
# exchange/PROVISIONAL_SETTINGS.md (rows 28-68 read `| PS-28 / HOC01 |`; the lead cell's number counts, whatever follows it)
# must be exactly PS-1..PS-105, contiguous, no duplicate, no PS-106: AC-10's PS-104 and PS-105 have landed, and J6's PS-106 is free
python3 -I - <<'PY'
import collections, re, subprocess, sys
t = subprocess.run(["git", "show", "HEAD:exchange/PROVISIONAL_SETTINGS.md"], capture_output=True, text=True, check=True).stdout
nums = [int(n) for n in re.findall(r"^\| PS-(\d+)(?![0-9])", t, re.M)]
c = collections.Counter(nums)
if sorted(nums) != list(range(1, 106)):
    sys.exit(f"REFUSE: main's provisional settings are not PS-1..PS-105 (highest …, missing …, duplicate …, PS-106 …): AC-10's PS-104/PS-105 have not landed or PS-106 is taken, so this is not J6's turn")
print(f"  provisional settings on the base: PS-1..PS-105, {len(nums)} rows, contiguous, no duplicate, no PS-106")
PY
```
- **Behaviour:** the refusal is a `sys.exit` under `set -euo pipefail`, and it is the same in dry and real runs.
- **Parsed counts:** main `89416c7b7` has 103 rows; the stand-in's main `850569f16` has 105, PS-1..PS-105.
- **The pass case:** the stand-in already carries AC-10's two rows, so it needed no added commit.

## 2. The resolver on a fresh copy of the stand-in with `ef62f2a2f`
In `r13-merge`, a shared clone of `sj`, I ran `merge-tree` (tree `81b84e709807…`), then `read-tree`, then `resolve_4956.py`; it exited 0.
- The resolved `handoff.py` sha256 is `e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`, which equals `PIN_HANDOFF`.
- It is `cmp`-equal to the round-12 prediction.

## 3. The dry run
- **Inputs:** a fresh temp clone `r13-dry` of the stand-in; `EXPECT_BASE=850569f16`; the filled message; `BANNER_DOOR=…/journeys/DOOR-EM1-banner-r2-5122.md` (a SAFE banner report, used as a stand-in, since J6 has no banner door yet); `MAKER_R13=…/journeys/M-J6-4956-round13-report.md`.
- **Why `H_DRY`:** this report is not saved yet. `H_DRY=<S>/4956/land/r13-hdry` holds byte copies of the 42 fixed records and the banner report, plus a marked stand-in round-13 file.
- **Load:** the 1-minute load read 4.06 before the run. Result: exit 0.
```
provisional settings on the base: PS-1..PS-105, 105 rows, contiguous, no duplicate, no PS-106
EM-1 on the base: its three entry headings and its landing note's heading once each; none of J6's 25 register headings; no entry 38
rule 36: 18 cited lines open as cited, on main at this base
merge: git merge-tree --merge-base=dc0adf8ee HEAD ef62f2a2f -> tree 81b84e709807, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md exchange/PROVISIONAL_SETTINGS.md packages/spine/triage/handoff.py
packages/spine/triage/handoff.py: the resolver's bytes are the pinned e09b151f7f7db6e0
branch side over dc0adf8ee: 11 files: 5 at the tip's blob, 2 clean merges, 4 resolved
exchange/CHECKER_CHANGES.md: … the tail is the tip's addition over dc0adf8ee byte for byte (578 lines, 82361 bytes)
exchange/PROVISIONAL_SETTINGS.md: … (16 lines, 4135 bytes)
check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c
staged: 57 paths = 11 branch-side + 46 carried records; no sealed path; the working tree equals the index
Would insert 49 banner lines + 1 blank (+50 -0) … longest line 78 chars … Would append 6 lines (+6 -0)
```
- **Carried, among the 46 lines:**

| file | sha16 |
|---|---|
| `DOOR-J6-a-r10-5040.md` | 66fafd26fdb69d15 |
| `DOOR-J6-b-r10-5041.md` | cf6d3151416f9da6 |
| `DOOR-J6-c-r10-5042.md` | 4cc757a70b50d60f |
| `M-J6-4956-round12-report.md` | 8b8ef6176fe2e94d |

  Each gives `pii []`.

## 4. Controls (all exit 1, verbatim)
- **Main `89416c7b7`:** `REFUSE: main's last migration is 0129, not the appeals' 0132, so this is not J6's turn`. This is the earlier refusal, so the settings guard is never reached on that base.
- **To reach the guard with PS-1..103:** stand-in commit `ba1340cc5`, which removes AC-10's two rows: `REFUSE: main's provisional settings are not PS-1..PS-105 (highest 103, missing [104, 105], duplicate [], PS-106 absent): AC-10's PS-104/PS-105 have not landed or PS-106 is taken, so this is not J6's turn`.
- **PS-106 taken:** stand-in commit `83f75b1f6`, which adds a `| PS-106 |` row: `REFUSE: main's provisional settings are not PS-1..PS-105 (highest 106, missing [], duplicate [], PS-106 present): AC-10's PS-104/PS-105 have not landed or PS-106 is taken, so this is not J6's turn`.
- **Message one word off:** `REFUSE: the message differs from the pinned bytes beyond its two fills`.
- **A byte appended to a round-10 report:** `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-b-r10-5041.md in the hand's checkout is not the pinned bytes`.
- **The round-4 refusal pinned SAFE** (copy, one line): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-c-r4-5042.md does not end with its pinned last line`.
- **`MAKER_R13` given the round-12 path:** `REFUSE: MAKER_R13 is not exchange/session-2026-10-11-claude/journeys/M-J6-4956-round13-report.md`.
- The two control bases are throwaway commits in `controls13/`, made with a fictional identity and never pushed.

## 5. The carry
- **The window carries 46 files:**
  - 42 fixed rows: 30 door files (27 plus the three round-10 reports, each pinned by sha256 and ending `SAFE`), maker rounds 1–10 and 12 (11 files; round 12 is now a fixed row), and the investigation;
  - the banner door's report and `MAKER_R13`, at run time;
  - 2 READMEs.
- **By directory:** 32 under `evidence/doors/j6-2026-10-14/`, 14 under `evidence/makers/j6-2026-10-14/`.
- **Not carried:** round 11's report. It is the only J6 record that spells the GitHub SSH remote.
- **Guard:** main's guard gives net `[]` for all 42 fixed rows, and the SSH spelling appears 0 times in them. The round-12 report is raw `[]`, carries no account-name occurrence, and ends "Tip, not pushed: …".

## 6. README rows, before → after
**Doors README:**
- Table: 27 rows plus the banner row → 30 rows plus the banner row. Three rows were added:
  - `DOOR-J6-a-r10-5040.md` | 5040, ordinary | 10 | 12, and the landing's resolution | `07cbe0da2..ef62f2a2f`, and the merged `handoff.py` on the package's stand-in, by reading | SAFE | `66fafd26fdb69d15`
  - `DOOR-J6-b-r10-5041.md` | 5041, rulings 64(b), 89, 235 and 123 | 10 | 12, and the landing's resolution | the same | SAFE | `cf6d3151416f9da6`
  - `DOOR-J6-c-r10-5042.md` | 5042, design, ruling 147 | 10 | 12 | `07cbe0da2..ef62f2a2f`, by reading | SAFE | `4cc757a70b50d60f`
- **New table, "Round 10, and the advisories it left"** (door | round | file here | verdict | advisories left, by heading):
  - 5040: "**A1. The merged `failures` docstring line omits pass 1d (P3).**"; "**A2. The appeals' comment kept in the merged file goes stale at J6's landing (P3).**"
  - 5041: "**A2. Wording.**"; "**A3. Wording.**"; "**A4. Pre-existing, docstring only.**"
  - 5042: "**A1. Carried, unchanged from rounds 7 to 9:**"
  - Followed by: door 5041's round-10 A1, by heading, "is cured in the window, the guard at `free-tree-window-j6.sh:185-196`."
  - No count or reason is given beside any heading.
- **Counts:** twenty-seven → thirty fixed door files (twenty-eight → thirty-one copied).
- **Coverage:** now names rounds 2–6, 8–10 and 12 for doors 5040 and 5041, and their round-10 read of the resolution. "every round after but 7" → "every branch round after but 7". "Round 11 changed no branch byte; it built this package."
- **Conclusions:** "no door has read it yet" → the round-10 reports' read, by reading, under the load hold.
- **5042's lock-list A1:** "its round-9 A1" → "its round-9 and round-10 A1".
- **Account name:** five → six reports (5040's round 10 adds one).

**Makers README:**
- Table: 11 fixed rows plus a round-12 placeholder → 12 fixed rows plus a round-13 placeholder:
  - `M-J6-4956-round12-report.md` | maker 4956 | 12 | `ef62f2a2f` | the renumbering of J6's setting from PS-104 to PS-106, and the landing package re-pinned | `8b8ef6176fe2e94d`
  - `M-J6-4956-round13-report.md` | maker 4956 | 13 | none; this round made no branch commit | the window's settings guard (door 5041's round-10 A1), the round-10 reports carried, and this landing package re-pinned | `__R13_SHA16__`
- **Counts:** twelve → thirteen copied. "eleven fixed" → "twelve fixed". "the round-12 report it takes by its one fixed name" → "the round-13 report". "The round-12 report and the investigator's report carry none" (the account name). Round 11 is still named not carried.

## 7. The texts
The banner, the message and the entry name the round-10 reports by path and verdict word only.
- **Message:**
  - the round-12 commit "read in their round 10: …-a-r10-5040.md SAFE, …-b-r10-5041.md SAFE and …-c-r10-5042.md SAFE";
  - the resolution read by doors 5040 and 5041;
  - coverage through round 12;
  - the round-12 door item;
  - the records, 30 / 32 / 12 / 14, giving 46 (44 reports plus 2 READMEs);
  - the advisories: 5041's A1 "cured in the window, the guard at free-tree-window-j6.sh:185-196"; 5040's A1 and A2 and 5041's A2–A4 "left as named, each by its heading in the doors README"; 5042's A1 carried;
  - the basis now reads "doors 5040 and 5041 at ef62f2a2f, their rounds 9 and 10, beside design door 5042".
- **Banner:** three wording changes so that no wrapped line opens with a number. It wraps cleanly for 7 name lengths: 49 lines, longest 78, no "@".
- **Entry:** 6 lines, no "@".
- **Checks:**
  - `check_landing.py --message`: `check_landing_exit=0`;
  - `interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`, last blank line 70 of 73;
  - 24 quotes verbatim (`failures []`);
  - the guard: the message is `['email']` raw (the trailer) and `[]` net; the other four are `[]`; the SSH spelling and the account name each appear 0 times.

## 8. The shas
| file | sha256 | lines | bytes |
|---|---|---|---|
| `free-tree-window-j6.sh` | `1d1083abd3319c53801779bf2133b1b7a7cc91ef887332daccce48cb826ebee2` | 425 | 43882 |
| `land-msg-j6.txt` (PIN_MSG) | `1f4dff051ef9fc9bd5238a87bf084b432ff3e60e72eda9f56e8a6a0c54111836` | 73 | 17905 |
| `banner-j6.txt` | `bae4e56fed367b7f9040d18ce44f06dc5fa41fb87ac9783d7c9f7014b21aac12` | 1 | 3540 |
| `log-entry-landing-j6.txt` | `cead0eca935d8cfcbb004bb54781106a35085dca970cd3bebea63e9a83f534f5` | 6 | 3259 |
| `README-doors-j6.md` | `022e1615211cf10ac5e1b2e624a7433a4d7d3a7da2a882a62b06026d6b64fd19` | 75 | 10946 |
| `README-makers-j6.md` | `f0045785ea6075df39d66cf2d0bfa9077c709889ac75e7048ce71e005dfd7267` | 42 | 5793 |
| `resolve_4956.py` (unchanged) | `e6c8435a095968ee82601d6c7113032395aaf71b7b98c5f5e246f73f509a9ce2` | | |
| `carry-fixed.txt` | `5e1e470a57277d80…` | 42 rows | |

- `PIN_HANDOFF` is `e09b151f…` and `PIN_RULINGS13` is unchanged.
- `bash -n` passes.
- `SUMS-j6.txt`: 27 rows, sha16 `964541ac76f6fc4c`.
- The window run command is now: `EXPECT_BASE=<9-hex> LANDMSG=<filled> BANNER_DOOR=<banner report> MAKER_R13=exchange/session-2026-10-11-claude/journeys/M-J6-4956-round13-report.md bash <S>/4956/land/free-tree-window-j6.sh <clone>`

## 9. A safety-check refusal, reported verbatim
One command was denied by a built-in safety check, not by you. It was my `rm -rf $C/$k $C/$k-remote.git` before re-cloning two control directories. The check said: "Dangerous rm operation detected in `rm -rf $C/$k $C/$k-remote.git`. The target '$C/$k' is a shell variable expansion …". The command did not run. The directories did not exist, so I cloned them without any removal; nothing was deleted or worked around.

## 10. Held until "modules ok"
- The module runs on the round-12/13 merged state (`test_governed_handoff`, `test_overlay_release`, `test_appeals` and the rest), and the web suite.
- The real run into a throwaway, which needs this report saved in H.
- The real-H dry run, for the same reason.

Doors 5040's and 5041's round-10 reports list the same runs as owed.
