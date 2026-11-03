*Saved verbatim from the report of door 6480 on EM-1-J6; nothing below this line is added or removed.*

#6480 — PRECHECK (door), J6 re-cut round 2: `claude/j6-recut-6474` at `2b06689978ed6869ff5279600ebecf7914f01a2f`, item "j6-recut", maker 6474

Worker 6480, stream L, root 6319, Claude Opus 5.5. Labels: W = the reviews directory; H = the hand's checkout; T = `<worktrees>/precheck-6480`; P = `<worktrees>/precheck-6480-p` (both detached at the head, both removed in check 11); MT = the maker's worktree (never touched). Home, scratch and temp paths are redacted here and in `evidence/`. Brief sha256 `8ae1a7fedc5299ddae92022c64ab97dd2afe799b95fa8b277da113340986ace0`, checked with `shasum -a 256` before anything else (equal). Every time is from `date -u`, from the runner's UTC clock, or from `W/6480/STARTED`.

- Registered 2026-10-25T23:53:34Z. `STARTED` = `2026-10-25T23:54:58.455448+00:00`; mandatory stop 00:54:58Z; hard stop 01:04:58Z (the runner read both from `STARTED`: `MAND=2026-10-26T00:54:58.455448+00:00 HARD=2026-10-26T01:04:58.455448+00:00`, `evidence/runner-B.log`).
- **Verdict: SAFE.** Every check, 0 to 11, ran and passed or is REPORTED, and check 6's trailer refusal is KNOWN-ROOT. Ruling 241's screen is proven: rebuilt from 6467's instrument, it reproduces 6467's B1 exactly at `166227031` (`8(a) unclassed prose hits over T1+T2: 1`) and reads `0` at this head, with residue-rule PROSE `0` over C3''s message and C3''s register addition. Maker 6452's item 9 is now finished at this head: `test_overlay_release` `Ran 33` `OK` and `test_governed_handoff` `Ran 91` `OK`, on both Python 3.14.3 and Python 3.12.14, plus the seven guards on both, door 5041's two sabotages (each red, each restored) and the web suite (`12 passed`, `395 passed`). All 22 optional modules (11 per lane) also ran, and each passed (`evidence/table.txt`: 22 optional rows, 22 with `OK`). The report is complete: no module was stopped by the clock.

## Check 0 — the subject, pinned: PASS
Capture `evidence/check0.txt` (23:55:09Z).
- `git -C "$H" rev-parse refs/heads/claude/j6-recut-6474` → `2b06689978ed6869ff5279600ebecf7914f01a2f` (rc=0).
- `git -C "$H" ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` (rc=0). At the end: check 11.
- `git -C "$H" rev-parse refs/heads/claude/em1-recut-6400 refs/heads/claude/j6-recut-6452` → `2a20100d9bd7d918e98b77990eaef601019e6a22` / `166227031df6e158277dd5669d4193586e1b0436` (rc=0).
- `tail -1` of W/6437/FINAL.md, W/6441/FINAL.md, W/6442/FINAL.md → `SAFE`, `SAFE`, `SAFE`.

## Check 1 — your own trees: PASS
Capture `evidence/check1.txt` (23:55:24Z).
- `git -C "$H" worktree add --detach <worktrees>/precheck-6480 2b06689978ed6869ff5279600ebecf7914f01a2f` → `HEAD is now at 2b0668997 register: dated re-cut note after entry 32 (provisional, J6), appended` (rc=0). The same for `<worktrees>/precheck-6480-p` → the same line (rc=0). `git -C T rev-parse HEAD` and `git -C P rev-parse HEAD` → `2b06689978ed6869ff5279600ebecf7914f01a2f` each. Both are git worktrees (not exports).
- `docker info --format '{{.ServerVersion}}'` → `29.9.2` (rc=0); `docker image inspect pgvector/pgvector:pg18 --format '{{.Id}}'` → `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` (rc=0; local, nothing pulled).
- **The 3.12 interpreter** (`python3 -I W/6480/pins312.py`, capture `evidence/venv312-pins.txt`, rc=0): pins extracted by regex from T's `.github/workflows/ai-code-gates.yml` (the `pip install` at :60-62) → `extracted pins: ['psycopg[binary]==3.3.4', 'fastapi==0.141.1', 'uvicorn==0.52.0', 'procrastinate==3.9.0', 'httpx==0.28.1']`; W/6403/venv312's interpreter by `importlib.metadata` → `interpreter version: 3.12.14`; `psycopg: pinned 3.3.4 installed 3.3.4 equal=True`, `fastapi: pinned 0.141.1 installed 0.141.1 equal=True`, `uvicorn: pinned 0.52.0 installed 0.52.0 equal=True`, `procrastinate: pinned 3.9.0 installed 3.9.0 equal=True`, `httpx: pinned 0.28.1 installed 0.28.1 equal=True`; `ALL EQUAL: True`. So W/6403/venv312 was used read-only (`PYTHONDONTWRITEBYTECODE=1`, no pip). No W/6480/venv312 was built. A macOS 3.12 run is not Linux CI.

## Check 2 — the diff is within edit scope: PASS
Capture `evidence/check2.txt` (23:57:09Z).
- (a) `git -C "$H" rev-list --parents 7d9185ace..2b0668997` (rc=0) → six rows, in a line: `2b06689978ed… 671c451f5a01…` / `671c451f5a01… 7533defd5d9d…` / `7533defd5d9d… 2a20100d9bd7…` / `2a20100d9bd7… e965c3fc12a4…` / `e965c3fc12a4… feeac099a629…` / `feeac099a629… 7d9185acef112b0da5b3123350f9de6e9428066c` (full shas in the capture). PASS.
- (b) `git -C "$H" diff --name-status 2a20100d9 2b0668997` (rc=0) → exactly 11 rows, all `M`: `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `exchange/PROVISIONAL_SETTINGS.md`, `packages/spine/api/console_api.py`, `packages/spine/console/holds.py`, `packages/spine/escalation.py`, `packages/spine/tests/test_overlay_release.py`, `packages/spine/triage/handoff.py`, `packages/spine/triage/release.py`, `web/src/console/Holds.test.tsx`, `web/src/console/Holds.tsx`. `--shortstat` → ` 11 files changed, 2490 insertions(+), 38 deletions(-)`. The `--name-only` list compared with `git -C "$H" diff --name-only dc0adf8ee ef62f2a2f` by `diff` → `diff rc=0 (0 = identical sets, same order)`, 11 names. PASS.
- (c) `git -C "$H" diff --numstat 7533defd5 671c451f5` → `3	3	packages/spine/triage/handoff.py`; `git -C "$H" diff --numstat 671c451f5 2b0668997` → `16	0	exchange/CHECKER_CHANGES.md`; `git -C "$H" diff --name-only 166227031 2b0668997` → `exchange/CHECKER_CHANGES.md`. PASS.
- (d) `git -C "$H" diff --shortstat 7d9185ace 2b0668997` → ` 30 files changed, 6913 insertions(+), 60 deletions(-)`; `--name-status` → 30 rows (13 `A`, 17 `M`); a `grep -c -E` over the 30 names for `db/migrations/`, the walled locations (`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, `DOSSIER`, `.env`) and the five named paths (`3_Engineering.md`, `evals/check_pins.py`, `.github/workflows/ai-code-gates.yml`, `Dockerfile`, `packages/spine/pyproject.toml`) → `0`. PASS.
- (e) `git -C "$H" diff --binary 7d9185ace 2b0668997 | wc -c` → `645820` (`pipestatus=0 0`), at most 800000. PASS.

## Check 3 — the carried bytes, at this head: PASS
Capture `evidence/check34.txt`, from `python3 -I -B W/6480/check34.py "$H"` (rc=0). My copy of W/6467/check34.py: every `166227031` (6 occurrences) became the full head sha; the brief's expected values were added as `EXP` and printed beside each measurement; 3(a), the addition's line count and 4(d)'s blob comparison with `166227031` were added because this brief names them (`evidence/check34.diff`).
- (a) The five paths, `rev-parse 2b0668997:<p>` = `rev-parse ef62f2a2f:<p>` = the given id, each `all-equal True`: `holds.py` `c4cbdbc4e65a326090f0b01f09be7c9b35bf407a`, `test_overlay_release.py` `1fbdeda1ad4f83fef758f809114a58e2ea0a6007`, `release.py` `dad3a8efdd8d99d185f949c5188681a56bfe2c3a`, `Holds.tsx` `111873f24a9889b5097578f44b620ca508942f92`, `Holds.test.tsx` `33e459093f396a1ba0ca71b5b8819706f7f9151e`. PASS.
- (b) Line accounting (multisets of `+`/`-` lines, `git diff -U0`, J6 net `dc0adf8ee..ef62f2a2f` against C1 `2a20100d9..7533defd5`):

  | path | +J6 | −J6 | +C1 | −C1 | identical |
  |---|---|---|---|---|---|
  | ARCHITECTURE_MAP.md | 2 | 1 | 2 | 1 | False — only the symbol-count line (`**98 modules · 498→499 public symbols**` against `**100 modules · 519→520 public symbols**`) |
  | exchange/CHECKER_CHANGES.md | 578 | 0 | 578 | 0 | True |
  | exchange/PROVISIONAL_SETTINGS.md | 16 | 0 | 16 | 0 | True |
  | packages/spine/api/console_api.py | 8 | 1 | 8 | 1 | True |
  | packages/spine/console/holds.py | 39 | 2 | 39 | 2 | True |
  | packages/spine/escalation.py | 78 | 1 | 78 | 1 | True |
  | packages/spine/tests/test_overlay_release.py | 1120 | 0 | 1120 | 0 | True |
  | packages/spine/triage/handoff.py | 41 | 4 | 41 | 4 | False — three `+` and two `-` lines on each side, all the composed docstring lines (`obligations (…)`, `discovered — pass-1 …`, `created …`) |
  | packages/spine/triage/release.py | 114 | 8 | 114 | 8 | True |
  | web/src/console/Holds.test.tsx | 324 | 5 | 324 | 5 | True |
  | web/src/console/Holds.tsx | 152 | 14 | 152 | 14 | True |

  Nine identical; the two expected differences only. PASS.
- (c) `3(c) sha256 C1 handoff.py: e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`; `3(c) pin result_sha256 (from engine object 74eed48f2): ['e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476']`; `3(c) C1 == pin: True`; `3(c) sha256 head handoff.py: 54bf4d6feb1f7ab84e91dd5867d22c5326de69862cb956c20c458c56673cb566 expected … equal True`; `3(c) AST equal (docstrings stripped) C1 vs head: True` (without stripping `False`, as a docstring-only change gives); `3(c) head grep -c unlanded: 0`; `3(c) head grep -c 'label="card_id"': 4`. (The sha256 is computed in Python over `git show` bytes, equivalent to `| shasum -a 256`.) PASS.
- (d) `^(<<<<<<<|=======|>>>>>>>)( |$)` over each of the 11 paths at the head → `conflict-marker hits []` for all 11. PASS.

## Check 4 — the register and the settings file: PASS (4(f) REPORTED)
Same capture.
- (a) `4(a) e.startswith(m): True`; `j.startswith(d): True`; `c1 == e + j[len(d):]: True`; `h.startswith(c1): True`; `show 671c451f5 == c1: True`; `addition line count: 16 (expected 16)`; `addition lines beginning '#': 0`; `addition U+00E2 count: 0`; `file ends with newline: True`. PASS.
- (b) `4(b) head register: lines 3039 bytes 554309 sha256 3627d573fc9fe05124ea31c77d0371ba00f5f53f3eb5e0d3123dada280c2311a … equal True`. PASS.
- (c) `4(c) lines beginning with the 32 (provisional) heading: 1`. PASS.
- (d) `4(d) e.startswith(m): True  m == e: True  lines m/e: 202 202`; `j.startswith(d): True`; `h == e + j[len(d):]: True`; `PS rows 106 min 1 max 106 contiguous-1..N True duplicates 0 in-order True`; `head settings: lines 218 bytes 48578 sha256 c8a36e172dd1fc434b4c9353acd80069e36b885d01660748bbc7269b7abdb5ce … equal True`; `head settings blob == 166227031's: True`. PASS.
- (e) `git -C "$H" diff 7d9185ace 2b0668997 -- exchange/CHECKER_CHANGES.md exchange/PROVISIONAL_SETTINGS.md` → `'-' lines other than '--- a/' headers: 0`. PASS.
- (f) REPORTED, for root (passes or fails nothing): the `^## \d+` lines of `h[len(m):]`, first 60 characters, and whether that exact line occurs in `m`: `'## 32a (provisional) · 2026-10-12 — the human-act census ans'  in m: False`; `'## 32b (provisional) · 2026-10-12 — the named replay re-bind'  in m: False`; `'## 32c (provisional) · 2026-10-12 — the SMS distress witness'  in m: False`; `'## 32 (provisional) · 2026-10-11 — the console holds witness'  in m: False`. Four headings share 32 (ruling 286: numbered at landing).

## Check 5 — the commits' form: PASS (identity line REPORTED)
Capture `evidence/check5.txt` (23:57:57Z).
- `git -C "$H" cat-file -p <c> | tail -2` (`pipestatus=0 0` each): `7533defd5` and `671c451f5` → `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` / `Claude-Session: https://claude.ai/code/session_011GsLFeMFuHemv6dAD1YiUM`; `2b0668997` → `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` / `Claude-Session: https://claude.ai/code/session_01HrjN6CPAsWWjUPuqZg7YFv`. The two session lines differ by design. PASS.
- `git -C "$H" log -1 --format=%B <c> | git interpret-trailers --parse` for each of the six → `Co-Authored-By Claude-Session  rows=2` for `2b0668997`, `671c451f5`, `7533defd5`, `2a20100d9`, `e965c3fc1`, `feeac099a`. PASS.
- `git -C "$H" log --format=%B 2a20100d9..2b0668997 | grep -c -E 'W/|codex-reviews|libration-campaign|scratchpad|FINAL\.md'` → `0` (`pipestatus=0 1`). Over `671c451f5..2b0668997`: `grep -cE '[0-9]{7,}'` → `0` (`pipestatus=0 1`); `grep -ci 'landing-basis'` → `0` (`pipestatus=0 1`). PASS.
- REPORTED: author and committer (name and e-mail, compared in shell variables, never printed) equal to `2a20100d9`'s: `7533defd5 author=True committer=True`, `671c451f5 author=True committer=True`, `2b0668997 author=True committer=True`.

## Check 6 — ruling 16's landing checker under KNOWN-ROOT, and the pins: PASS (KNOWN-ROOT)
Capture `evidence/check67.txt`, from `python3 -I -B W/6480/check67.py` (rc=0; it calls `os.chdir(T)`; my copy of W/6467/check67.py with T, the 3.12 interpreter = W/6403/venv312/bin/python3 and `--head` re-pointed, `evidence/check67.diff`), 23:58:20Z. Working directory T:
```
$ python3 -I -B evals/check_landing.py --base 7d9185acef112b0da5b3123350f9de6e9428066c --head 2b06689978ed6869ff5279600ebecf7914f01a2f
check_landing: base 7d9185acef11  head 2b06689978ed  6 commit(s)  30 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✗ REFUSED 6 commit(s), parsed by `git interpret-trailers --parse`
  ✗ 2b06689:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 671c451:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 7533def:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 2a20100:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ e965c3f:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ feeac09:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  A TRAILER IS A KEY IN THE COMMIT MESSAGE'S LAST PARAGRAPH.
  A blank line above a key puts it OUTSIDE the trailer block and
  git does not parse it. Keep the declaration, the session and
  the attribution CONTIGUOUS, with no blank line between them.
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 6913 added line(s) in 30 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✗ REFUSED — check(s) 3
[exit 1]
```
- The first line names `6 commit(s)  30 path(s)`. Checks 1, 2 (`2 path(s) checked; 2 standing`), 4 and 5 (`clean over 6913 added line(s) in 30 file(s)`) each print `✓` with a judgment; no could-not-judge wording occurs (`could-not-judge wording present: False`).
- KNOWN-ROOT reading, measured by script (`evidence/check6-knownroot.txt`): `rev-list 7-char prefixes: ['2b06689', '671c451', '7533def', '2a20100', 'e965c3f', 'feeac09']`; `check 3 named shas: [same]  equal: True`; `distinct reasons: ['no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session']  count: 6`; `only the one reason: True`; `closing line: ['check_landing: ✗ REFUSED — check(s) 3']  names check 3 only: True`. PASS as KNOWN-ROOT.
- `python3 -I -B evals/check_pins.py`, working directory T → `• vision pin: ✓ intact` / `• contract pin: ✓ intact` / `• floors pin: ✓ intact` / `• §22 seal: ✓ intact (5 blocks)` / `• canonical set: ✓ all present`, `[exit 0]`. PASS.

## Check 7 — the map, the partition and the import: PASS (shard numbers REPORTED)
Same capture.
- `python3 -I -B tools/archmap.py --check` in T → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `[exit 0]`. Under the 3.12 interpreter: `venv312 python -I -B tools/archmap.py  [exit 0] stdout bytes 94228 stderr b''`, `cmp-equal to ARCHITECTURE_MAP.md: True` (compared in Python, `stdout == open(…,'rb').read()`, not the `cmp` binary). PASS.
- In T, `sys.path.insert(0, 'evals'); import statespec_shards as s` (never run by name): `len(discover()) 159`; `check_complete -> []` (two arguments, `partition(mods, 6)`). PASS.
- REPORTED, by exact module name (`python3 -I -B W/6480/shards.py`, `evidence/check7-shards.txt`): `exact shard of test_overlay_release -> [3]`; `exact shard of test_governed_handoff -> [2]`. (check67.py's inherited substring match printed `[2, 3]` for `test_governed_handoff`, because it also matches `test_governed_handoff_races`; that line is in `evidence/check67.txt` and is not the reported value.)
- `python3 -c 'import sys, packages.spine.api.app; …'` in T → `3.14.3 import packages.spine.api.app ok`, `[exit 0]`; the same under W/6403/venv312 → `3.12.14 import packages.spine.api.app ok`, `[exit 0]`. PASS.

## Check 8 — the laws on the text, screened mechanically: PASS (8(a) PASS, red reproduced; 8(b), 8(c), 8(f) PASS; 8(d) PASS with lists REPORTED; 8(e) REPORTED)
T1 = `git -C "$H" log --format=%B 2a20100d9..<head>`; T2 = the `+` lines of `git -C "$H" diff -U0 7533defd5 671c451f5` plus the register at `<head>` minus the register at `671c451f5` (prefix asserted); T3a = settings at `<head>` minus settings at `2a20100d9`; T3b = `j[len(d):]` of the register.

### 8(a) Ruling 241 over T1 and T2, the instrument proven first: PASS
- **Built.** `W/6480/r241.py` is a copy of W/6467/r241.py. Unchanged in logic: the corpus (`rulings files matching exchange/*RULINGS* at 7d9185ace: 18`), `norm_map()`, `cls()`, the 24-character window, the 12-character quoted-span screen, root's two rules. Changed: (1) the head is `argv[2]`; (2) the residue rule as a second verdict column, printed on its own indented line under each hit (`residue: len N verdict pass|PROSE in [<sub-text>]`), with the sub-text (which commit's message; C2's `+` lines; C3''s register addition) so the per-text verdict can be read; it never turns a raw PROSE hit into a pass; (3) print narrowings this brief demands: a classed hit that is residue-PROSE, or lies on settings :206, prints `first40=<not printed: residue PROSE or settings:206>`; 8(b) prints at most 16 characters; 8(e) lists holder lines by file:line only, with no content. The diff against W/6467/r241.py is `evidence/r241.diff`. Residue rule implemented from this brief's text: the stripped hit; delete every match of the seven patterns in the order given; keep only letters, digits and whitespace (whitespace is kept as space, then collapsed); strip; 12 or more characters remaining = PROSE.
- **Red first, on round 1** (`python3 -I -B W/6480/r241.py "$H" 166227031df6e158277dd5669d4193586e1b0436`, rc=0, `evidence/check8-red-166227031.txt`). T1 and T2 rows, verbatim (my residue lines included):
```
rulings files matching exchange/*RULINGS* at 7d9185ace: 18
T1 commit messages: collapsed chars 3712; quoted spans >=12: 1 (skipped, no letter/digit: 0)
   window>=24 runs 8
   run at char 85 (line 3) len 27 class=path first40='exchange/CHECKER_CHANGES.md'
      residue: len 0 verdict pass in [message 166227031 (C3 message)]
   PROSE RUN at char 306 (line 7) len 25
      residue: len 25 verdict PROSE (raw PROSE; never a pass) in [message 166227031 (C3 message)]
   run at char 945 (line 19) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 166227031 (C3 message)]
   run at char 1965 (line 39) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 671c451f5]
   run at char 2694 (line 55) len 27 class=path first40='exchange/CHECKER_CHANGES.md'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 2850 (line 58) len 32 class=path first40='exchange/PROVISIONAL_SETTINGS.md'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 2950 (line 60) len 32 class=path first40='packages/spine/triage/handoff.py'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 3656 (line 74) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 7533defd5]
T2 C2+C3 additions: collapsed chars 3044; quoted spans >=12: 23 (skipped, no letter/digit: 0)
   quoted hit class=path len 32 line 11 first40='packages/spine/triage/handoff.py' files=1
      residue: len 0 verdict pass in [C3 register addition]
   window>=24 runs 4
   run at char 906 (line 9) len 34 class=path first40='`exchange/PROVISIONAL_SETTINGS.md`'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 1068 (line 11) len 34 class=path first40='`packages/spine/triage/handoff.py`'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 2408 (line 16) len 36 class=path first40='`exchange/session-2026-10-11-claude/'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 2635 (line 17) len 29 class=path first40=', `exchange/RULINGS_2026-10-1'
      residue: len 0 verdict pass in [C3 register addition]
```
  Result lines: `8(a) unclassed prose hits over T1+T2: 1`; `8(a) residue-rule PROSE over C3's message and C3's register addition: 1` (the raw PROSE row, which the residue column never passes).
  - Reproduction: with my residue lines removed, the T1 and T2 rows (`evidence/c8-6480red-T1T2.txt`, 18 lines) were compared with W/6467/evidence/check8.txt's T1 and T2 rows (`evidence/c8-6467-T1T2.txt`) by `diff` → `red T1T2 vs 6467 diff rc=0` (identical): T1 `collapsed chars 3712`, 1 quoted span ≥ 12 with no holder, 8 window runs (path at 85, 2694, 2850, 2950; session URL at 945, 1965, 3656; `PROSE RUN at char 306 (line 7) len 25`); T2 `collapsed chars 3044`, 4 window runs and 1 quoted hit, all class path; the result line `1`. It reproduces 6467's B1 exactly. The T3 rows also match 6467's except the 5 first40 fields my copy does not print (the counts, offsets and lengths are identical; `diff` exit 1 on those five fields only).
- **Then the head** (`python3 -I -B W/6480/r241.py "$H" 2b06689978ed6869ff5279600ebecf7914f01a2f`, rc=0, `evidence/check8-green-2b0668997.txt`). T1 and T2 rows, verbatim:
```
rulings files matching exchange/*RULINGS* at 7d9185ace: 18
T1 commit messages: collapsed chars 3781; quoted spans >=12: 1 (skipped, no letter/digit: 0)
   window>=24 runs 9
   run at char 85 (line 3) len 27 class=path first40='exchange/CHECKER_CHANGES.md'
      residue: len 0 verdict pass in [message 2b0668997 (C3 message)]
   run at char 264 len 24 -> stripped len 23 < 24: below threshold
   run at char 816 (line 15) len 26 class=path first40='exchange/RULINGS_2026-10-1'
      residue: len 0 verdict pass in [message 2b0668997 (C3 message)]
   run at char 1014 (line 20) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 2b0668997 (C3 message)]
   run at char 2034 (line 40) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 671c451f5]
   run at char 2763 (line 56) len 27 class=path first40='exchange/CHECKER_CHANGES.md'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 2919 (line 59) len 32 class=path first40='exchange/PROVISIONAL_SETTINGS.md'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 3019 (line 61) len 32 class=path first40='packages/spine/triage/handoff.py'
      residue: len 0 verdict pass in [message 7533defd5]
   run at char 3725 (line 75) len 33 class=session URL first40='https://claude.ai/code/session_01'
      residue: len 0 verdict pass in [message 7533defd5]
T2 C2+C3 additions: collapsed chars 3745; quoted spans >=12: 35 (skipped, no letter/digit: 0)
   quoted hit class=path len 32 line 11 first40='packages/spine/triage/handoff.py' files=1
      residue: len 0 verdict pass in [C3 register addition]
   window>=24 runs 4
   run at char 1005 (line 9) len 34 class=path first40='`exchange/PROVISIONAL_SETTINGS.md`'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 1167 (line 11) len 34 class=path first40='`packages/spine/triage/handoff.py`'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 3118 (line 16) len 36 class=path first40='`exchange/session-2026-10-11-claude/'
      residue: len 0 verdict pass in [C3 register addition]
   run at char 3358 (line 17) len 29 class=path first40=', `exchange/RULINGS_2026-10-1'
      residue: len 0 verdict pass in [C3 register addition]
```
  Result lines: `8(a) unclassed prose hits over T1+T2: 0`; `8(a) raw unclassed rows by text and kind: {('T3a settings addition', 'window'): 3, ('T3b register j[len(d):]', 'quoted'): 21, ('T3b register j[len(d):]', 'window'): 36}` (none in T1 or T2); `8(a) residue-rule PROSE rows by text and sub-text: {('T3a settings addition', 'T3a'): 5, ('T3b register j[len(d):]', 'T3b'): 58}` (none in T1 or T2); `8(a) residue-rule PROSE over C3's message and C3's register addition: 0`.
  - Every T1 and T2 hit passes both verdicts, residue `0` each: C3''s message (3 runs), C2's message (1), C1's message (4), C3''s register addition (1 quoted, 4 runs); C2's `+` lines hold no hit. No residue-rule PROSE in C1's or C2's carried text, so nothing goes to root from them. The T1 run at char 264 (C3''s message) is `stripped len 23 < 24: below threshold`.
  - **Wrap check** over C3''s message, trailers excluded (`evidence/check8x.txt`): `git interpret-trailers --parse` → 2 trailer rows; lines ending `-` or `/` → `wrap lines count: 0`. PASS.
  - **PASS**: raw `0` over T1+T2, and residue-rule PROSE `0` over C3''s message and C3''s register addition.
- **Compare, last** (`python3 -I W/6480/cmp8.py …`, rc=0, `evidence/check8-compare-6474.txt`): my T1/T2 rows against W/6474/evidence/item2-red-166227031.txt and item6a-green-HEAD.txt, normalized (the maker's inline ` residue N` field, per-text summary lines and wrap lines removed; my residue lines removed) → `check8-red-166227031.txt vs item2-red-166227031.txt: rows mine 17 maker 17; differing lines 0`; `check8-green-2b0668997.txt vs item6a-green-HEAD.txt: rows mine 18 maker 18; differing lines 0`. Counting conventions differ but agree in substance: the maker's `residue-rule PROSE hits` counts only classed hits the residue rule turns PROSE (T1 0, T2 0, T3a 2, T3b 1); mine counts raw PROSE plus those, and my residue-only count is T3a 2, T3b 1 (`evidence/check8e-summary.txt`). No difference.

### 8(b) Rule 36: PASS
`8(b) cited RULINGS tokens in T1+T2: ['exchange/RULINGS_2026-10-11.md:5', 'exchange/RULINGS_2026-10-14.md:31']`; `exchange/RULINGS_2026-10-11.md in ls-tree 7d9185ace exchange/: True`; `exchange/RULINGS_2026-10-14.md in ls-tree 7d9185ace exchange/: True`; `RULINGS_2026-10-11.md:5 first16='**Ruling 235 — w'`; `RULINGS_2026-10-14.md:31 first16='**286 — Item 9, '`. Each cited line opens the ruling it names. No other cited line.

### 8(c) Citations resolve: PASS
- `8(c) hex tokens 7-40 in T1+T2: 12`, each by `git -C "$H" cat-file -t`: `07cbe0da2: commit`, `2a20100d9: commit`, `671c451f5: commit`, `74eed48f2: commit`, `7533defd5: commit`, `7d9185ace: commit`, `a0d9abda5: tree`, `a2eed0dfb: commit`, `dc0adf8ee: commit`, `e965c3fc1: commit`, `ef62f2a2f: commit`, `feeac099a: commit`.
- `git -C "$H" show dc0adf8ee:exchange/CHECKER_CHANGES.md | wc -l` → `954`; at `2a20100d9` → `2445` (`evidence/check8x.txt`).
- In H (HEAD `7cf9d0c7c0516d23e96dedba14c7d2987b637e65`), `git ls-files --error-unmatch` finds each of `REC/journeys/DOOR-J6-a-r10-5040.md`, `DOOR-J6-b-r10-5041.md`, `DOOR-J6-c-r10-5042.md`, `DOOR-J6-banner-r4-5133.md` (`ls-files rc=0` each); `git -C "$H" show HEAD:<f> | tail -1` → `SAFE` each; `wc -l` → `159`, `118`, `61`, `183`. No `git status` was run in H.
- The cited line numbers, extracted from the note (`evidence/check8x.txt`): 5040 `:3`, `:16`, `:21`, `:72`, `:96` (max 96 ≤ 159); 5041 `:3`, `:10-11`, `:13`, `:72` (max 72 ≤ 118); 5042 `:3`, `:13`, `:19` (max 19 ≤ 61); 5133 `:3`, `:12` (max 12 ≤ 183); `:2431` and `:2445` within the register at `2a20100d9` (2445 lines). Range check only; no door report quoted.
- `git ls-tree -r --name-only` under `exchange/session-2026-10-11-claude/journeys/` names containing `J6`: `7d9185ace` → `0`; `2b0668997` → `0`.

### 8(d) Walls, person data and private references: PASS (lists REPORTED for the doors)
- `8(d) walled names in T1+T2: 0`. `8(d) attribution lines excluded (noreply@anthropic.com, mandated): 3` (named and passed); `8(d) e-mail shapes outside attribution: 0  phone shapes: 0`; `8(d) grep -c -E 'W/|codex-reviews|libration-campaign|scratchpad' over T2 (lines): 0`.
- For the doors, not judged: numbers 6300-6599: T1 none; T2 `6474 ctx='/j6-recut-6474, by maker'`, `6474 ctx=' by maker 6474 (Claude O'`, `6452 ctx=' by maker 6452 on `claud'`, `6452 ctx='/j6-recut-6452` and are '` (as the maker expected: twice each, all in the note, none in T1). `\bA[0-9]{1,2}\b`: T1 `A1 ctx='door 5040 A1, A2) What'`, `A2 ctx=' 5040 A1, A2) What cha'`, `A1 ctx=' line): - A1: the swee'`, `A2 ctx='nd 1d". - A2: pass 1d\''`, `A1 ctx='dvisories A1 and A2 na'`, `A2 ctx='es A1 and A2 named bot'`; T2 `A1 ctx=' round-10 A1 and A2 co'`, `A2 ctx='10 A1 and A2 correctio'` (door 5040's advisory labels).

### 8(f) The doors' known refusal class, by grep: PASS
`{ git -C "$H" log --format=%B 2a20100d9..2b0668997; git -C "$H" diff -U0 7533defd5 671c451f5 | grep '^+'; git -C "$H" diff -U0 671c451f5 2b0668997 | grep '^+'; } | grep -ciE 'fresh door|reads? this (branch|re-cut)|will read|fallback|legacy window'` → `0` (`pipestatus=0 1`).

## Check 8(e), for root — measured under ruling 241, both verdicts; passes or fails nothing; no span printed; whose words they are is not decided here
- `8(e) settings:206 at head: length 618  is in T3a: True` (T3a line 4).
- Its quoted spans, in order, with class, residue length and every rulings file:line at `7d9185ace` holding the span as a fixed string (`evidence/check8-green-2b0668997.txt`, 8(e) block):

  | span | length | class | residue | fixed-string holders (per line) |
  |---|---|---|---|---|
  | 1 | 30 | path | 0 | `exchange/RULINGS_2026-10-13.md:59` |
  | 2 | 68 | citation | 45 (PROSE under the residue rule) | `exchange/RULINGS_2026-10-11.md:49` |
  | 3 | 8 | commit id/digest | 0 | none |
  | 4 | 24 | path | 0 | none |
  | 5 | 4 | none | 4 | 740 lines in 16 files (each file:line listed in the capture) |
  | 6 | 9 | commit id/digest | 0 | none |
  | 7 | 64 | none | 64 | none (none whitespace-collapsed either) |
  | 8 | 4 | none | 4 | 740 lines in 16 files (listed in the capture) |

  Spans 3, 5, 6 and 8 are below the screen's 12-character threshold, so the screen itself does not class them as hits; span 7 has no holder, so it is no hit.
- Window runs on that line: `8(e) window runs on settings:206 (T3a line 4), by length, class, residue: [(31, 'path', 0), (68, 'citation', 45), (30, 'PROSE', 30)]`.
- T3 raw counts (`evidence/check8e-summary.txt`): T3a window 3, quoted 0; T3b quoted 21, window 36; total `T3 raw total: 60` — equal to 6467's 60 (3 window in T3a; 21 quoted and 36 window in T3b).
- T3 residue-rule PROSE rows beyond the raw ones: `residue-only total: 3` — T3a 2 (`quoted line 4 len 68 residue-only (class citation, residue 45)`, `window line 4 len 68 residue-only (class citation, residue 45)`: both span 2 of :206) and T3b 1 (`window line 270 len 24 residue-only (class citation, residue 12)`; T3b line 270 = register line 2715 at the head). Equal to the maker's 3 (T3a 2, T3b 1).
- T3's other prose hits, by length and location only: T3a window runs len 38 at settings :204, len 30 at :206, len 44 at :210. T3b quoted (21; lengths 1×10, 6×12, 3×16, 1×17, 1×18, 6×20, 1×21, 1×23, 1×29) and window (36; lengths 6×24, 6×25, 15×26, 1×27, 1×29, 3×30, 1×42, 1×44, 1×49, 1×50), each with its T3b line in `evidence/check8e-summary.txt` (T3b line L = register line 2445+L at the head).
- This is J6's carried text (ruling 235); the precheck counts and locates only.

## Check 9 — the documented flow and the witnesses, exercised for real
- (a) **The end-to-end flow: PASS.** W-J6-1 (`packages.spine.tests.test_overlay_release.NeverRenderedWebCardIsOwnedAndEnds.test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT`), against each lane's own Postgres, its `ok` line from each `-v` log:
  - lane A (3.14.3, worker 6480, `evidence/A-test_overlay_release.log`, line 36): `W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced), ... ok`
  - lane B (3.12.14, worker 16480, `evidence/B-test_overlay_release.log`, line 36): `W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced), ... ok`
  - and the single run in P (3.14.3, worker 16480, `evidence/B-green-WJ61.log`): `W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced), ... ok` / `Ran 1 test in 25.787s` / `OK`.
- (b) **Door 5041's two sabotages, red then restored: PASS.** In P only, worker 16480, Python 3.14.3, run by lane B's runner one at a time, with my copy `W/6480/sabotage.py` (diff against W/6467/sabotage.py: the docstring's first line and `SPINE_TEST_WORKER="16480"`; the tree passed as argv = P; `evidence/sabotage.diff`).
  - Green first: W-J6-1 → `W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced), ... ok` / `Ran 1 test in 25.787s` / `OK` (23:56:43Z–23:57:13Z); `test_appeals.Appeals.test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine` → `Door 5049's A3: a bare engaged appeal card was nominated by no ... ok` / `Ran 1 test in 29.802s` / `OK` (23:57:13Z–23:57:48Z).
  - Sabotage 1c (deleted: pass 1c's `for (card,) in _nominate(conn, t, _UNRENDERED_ENGAGED, (t, UNRENDERED_MINUTES, n)):` and its one body line; `sabotaged sha256: 7fb2f14237f108015d836e2776e7628d3c67a4bf8982ad8e7ae69eacce673468`) → `FAIL: test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT (…)`, at `test_overlay_release.py`, line 1304: `AssertionError: Lists differ: [] != ['<the test's generated card uuid; verbatim in the capture>']` with the message `the web report whose page never confirmed is on no human's list`; `Ran 1 test in 23.892s`; `FAILED (failures=1)`; `unittest exit: 1`; then `restored sha256: 54bf4d6feb1f7ab84e91dd5867d22c5326de69862cb956c20c458c56673cb566 equals C2 blob: True` (23:57:49Z–23:58:14Z). Red, as required.
  - Sabotage 1d (deleted: pass 1d's `for (card,) in _nominate(conn, t, _APPEAL_ENGAGED, (t, n)):` and its one body line; `sabotaged sha256: 4a3f4a22efe57eb1842ad68a8c7cb851fd0faeeff13e8041fa362ad2064b94ac`) → `FAIL: test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine (…)`, at `test_appeals.py`, line 1256: `AssertionError: Lists differ: [] != [('manual_required', 'no_compatible_predecessor', 'discovery_only')]` with the message `the emergency in an appeal reached no human by machine`; `Ran 1 test in 25.249s`; `FAILED (failures=1)`; `unittest exit: 1`; then `restored sha256: 54bf4d6feb1f7ab84e91dd5867d22c5326de69862cb956c20c458c56673cb566 equals C2 blob: True` (23:58:14Z–23:58:44Z). Red, as required.
  - After both restores (00:13:44Z, `evidence/check9b-after-restores.txt`): `shasum -a 256 P/packages/spine/triage/handoff.py` → `54bf4d6feb1f7ab84e91dd5867d22c5326de69862cb956c20c458c56673cb566`; `git -C P status --porcelain` → no output (`status rc=0`; line count `0`). (Captures: `evidence/B-green-WJ61.log`, `B-green-appeals.log`, `B-sabotage-1c.log`, `B-sabotage-1d.log`.)
- (c) **The web suite: PASS.** In P (`W/6480/web.sh`, my copy of W/6467/web.sh with P and W re-pointed, `evidence/web.diff`; started 23:56:57Z, ended 23:57:54Z): `npm --prefix P/web ci` → `added 167 packages, and audited 168 packages in 17s`, `npm ci exit=0`; `npm --prefix P/web test` → ` Test Files  12 passed (12)` / `      Tests  395 passed (395)`, `npm test exit=0`. `src/console/Holds.test.tsx` is among the 12 files; lines beginning `✗`, `×` or `FAIL` → `0`. (Captures: `evidence/web-ci.log`, `evidence/web-test.log`.)

## Check 10 — the modules, in two lanes: PASS (required set whole on both interpreters; every optional module ran and passed)
- **Command** (one module per process, working directory T): `SPINE_TEST_WORKER=<6480|16480> PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=T <interpreter> -P -m unittest -v packages.spine.tests.<m>`. Lane A's interpreter: `/opt/homebrew/bin/python3: Python 3.14.3`. Lane B's: `W/6403/venv312/bin/python3: Python 3.12.14`, with that `bin` first on `PATH`. For lane B's P part (check 9(b)), `python3` → `Python 3.14.3`, `PYTHONPATH=P`. One output file per module: `evidence/<lane>-<module>.log`.
- **The runner** is `W/6480/runner.py`, my copy of W/6467/runner.py (`evidence/runner.diff`). Re-pointed: T, P, W; the worker ids 6480/16480; lane B's interpreter = W/6403/venv312/bin/python3 (the venv-ready wait removed, since nothing was built); the module lists in this brief's order; and the clock, read from `W/6480/STARTED` plus 60 and 70 minutes, never typed. One process per lane, launched 23:56:43Z (`nohup /opt/homebrew/bin/python3 -I W/6480/runner.py A|B`, Bash-tool background). Before each module it reads, from `ps -axo args=` and counting only processes whose argv[0] matches `[Pp]ython[0-9.]*$`, the oracle count (`evals/(run_evals|statespec_shards)\.py`) and the ` -m unittest` count (ceiling 12), and waits while either fails. Each gate line is logged, with the 1-minute load as information only (A32). It runs `docker rm -f -v` on its own lane's container before its first module and after each one (`evidence/runner-A.log`, `evidence/runner-B.log`). The clock rule as coded: no module starts after 00:54:58Z; no optional module after 00:44:58Z; anything still running at 00:56:58Z (hard stop − 8 min) is killed by its own pid.
- **Skip count** = lines matching `... skipped` or `skipped=` in the module's log (test names and docstrings containing "skip" are not counted).
- **Gate readings.** Every gate read `oracle=0`, with a unittest count of 1 to 6 (below the ceiling of 12; `grep -oE 'gate oracle=[0-9]+ unittest=[0-9]+'` over both runner logs, counted with `sort | uniq -c`), and no line reads `WAIT`, so the runner never waited. The 1-minute load at the gate reads was informational (A32); `evidence/runner-*.log` gives each value.
- **No red in any module**, required or optional, so RECIPE §5's environmental re-run was never needed. No module was killed, and none was NOT RUN.
- **The sabotage rows' exit 0** is `sabotage.py`'s own exit. Its inner unittest exited 1, as check 9(b) requires, and its result line `FAILED (failures=1)` is the required red.
- **ok-line counts.** `test_governed_handoff` prints 85 lines ending ` ... ok` and 6 bare `ok` lines (85 + 6 = 91) in each lane. `test_suite_integrity` prints 5 + 1 = 6. This is the shape 6467's A3 describes, which attributes the bare `ok` to a multi-line docstring or an interleaved warning. I did not re-derive the cause. The measure is each module's `Ran N` and `OK` lines.
- **Counts equal the brief's expectations**: guards 13, 18, 11, 6, 13, 3, 34; `test_overlay_release` 33; `test_governed_handoff` 91; `test_governed_handoff_races` 57; `test_paging` 12, `test_stale_clock` 21, `test_appeals` 42, `test_console_holds` 25, `test_human_act_actor` 10, `test_console_panel_sentences` 16, `test_journey_1_member_reports` 1, `test_terminal_organ` 28, `test_console_text_boundary` 8, `test_console_route_guard` 9, `test_console_dispatch` 23. Lane A's ten importers carry no count in the brief; their `Ran` lines are in the table.
- **Module table** (from `W/6480/table.py` over the runner logs and module logs; the interpreter is from `<interpreter> --version`; start and end are the runner's UTC clock; the gate is the reading logged just before the module started):

| lane | module | required/optional | interpreter | start (UTC) | end (UTC) | exit | Ran line | result line | gate read before it | skip lines |
|---|---|---|---|---|---|---|---|---|---|---|
| A | test_fictional_register | required | Python 3.14.3 | 2026-10-25T23:56:43Z | 2026-10-25T23:56:58Z | 0 | Ran 13 tests in 14.556s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| A | test_pii | required | Python 3.14.3 | 2026-10-25T23:56:58Z | 2026-10-25T23:57:29Z | 0 | Ran 18 tests in 29.251s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| A | test_tenancy_guard | required | Python 3.14.3 | 2026-10-25T23:57:29Z | 2026-10-25T23:57:59Z | 0 | Ran 11 tests in 28.772s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| A | test_suite_integrity | required | Python 3.14.3 | 2026-10-25T23:57:59Z | 2026-10-25T23:58:44Z | 0 | Ran 6 tests in 44.283s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_archmap | required | Python 3.14.3 | 2026-10-25T23:58:44Z | 2026-10-25T23:58:54Z | 0 | Ran 13 tests in 5.482s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| A | test_capability_ledger | required | Python 3.14.3 | 2026-10-25T23:58:54Z | 2026-10-25T23:58:59Z | 0 | Ran 3 tests in 0.649s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| A | test_stranger | required | Python 3.14.3 | 2026-10-25T23:58:59Z | 2026-10-25T23:59:09Z | 0 | Ran 34 tests in 5.464s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| A | test_overlay_release | required | Python 3.14.3 | 2026-10-25T23:59:09Z | 2026-10-26T00:18:15Z | 0 | Ran 33 tests in 1141.291s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| A | test_governed_handoff | required | Python 3.14.3 | 2026-10-26T00:18:15Z | 2026-10-26T00:30:51Z | 0 | Ran 91 tests in 752.045s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_console_approve | optional | Python 3.14.3 | 2026-10-26T00:30:51Z | 2026-10-26T00:31:21Z | 0 | Ran 11 tests in 25.292s | OK | gate oracle=0 unittest=6 (ceiling 12) PASS | 0 |
| A | test_console_escalations | optional | Python 3.14.3 | 2026-10-26T00:31:21Z | 2026-10-26T00:31:46Z | 0 | Ran 16 tests in 23.278s | OK | gate oracle=0 unittest=6 (ceiling 12) PASS | 0 |
| A | test_console_freeze | optional | Python 3.14.3 | 2026-10-26T00:31:46Z | 2026-10-26T00:32:11Z | 0 | Ran 15 tests in 23.686s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_console_instruction | optional | Python 3.14.3 | 2026-10-26T00:32:11Z | 2026-10-26T00:32:41Z | 0 | Ran 12 tests in 25.178s | OK | gate oracle=0 unittest=6 (ceiling 12) PASS | 0 |
| A | test_console_quarantine | optional | Python 3.14.3 | 2026-10-26T00:32:41Z | 2026-10-26T00:33:16Z | 0 | Ran 25 tests in 31.063s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_console_reject | optional | Python 3.14.3 | 2026-10-26T00:33:17Z | 2026-10-26T00:33:42Z | 0 | Ran 14 tests in 23.218s | OK | gate oracle=0 unittest=6 (ceiling 12) PASS | 0 |
| A | test_health_seam | optional | Python 3.14.3 | 2026-10-26T00:33:42Z | 2026-10-26T00:34:07Z | 0 | Ran 31 tests in 22.002s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| A | test_model_routing | optional | Python 3.14.3 | 2026-10-26T00:34:07Z | 2026-10-26T00:34:52Z | 0 | Ran 17 tests in 40.125s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_reason_visible | optional | Python 3.14.3 | 2026-10-26T00:34:52Z | 2026-10-26T00:35:37Z | 0 | Ran 22 tests in 39.776s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| A | test_store_hold_api | optional | Python 3.14.3 | 2026-10-26T00:35:37Z | 2026-10-26T00:35:57Z | 0 | Ran 4 tests in 19.000s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| A | test_governed_handoff_races | optional | Python 3.14.3 | 2026-10-26T00:35:57Z | 2026-10-26T00:42:52Z | 0 | Ran 57 tests in 410.165s | OK | gate oracle=0 unittest=2 (ceiling 12) PASS | 0 |
| B | green-WJ61 | required | Python 3.14.3 | 2026-10-25T23:56:43Z | 2026-10-25T23:57:13Z | 0 | Ran 1 test in 25.787s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | green-appeals | required | Python 3.14.3 | 2026-10-25T23:57:13Z | 2026-10-25T23:57:48Z | 0 | Ran 1 test in 29.802s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | sabotage-1c | required | Python 3.14.3 | 2026-10-25T23:57:49Z | 2026-10-25T23:58:14Z | 0 | Ran 1 test in 23.892s | FAILED (failures=1) | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | sabotage-1d | required | Python 3.14.3 | 2026-10-25T23:58:14Z | 2026-10-25T23:58:44Z | 0 | Ran 1 test in 25.249s | FAILED (failures=1) | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_fictional_register | required | Python 3.12.14 | 2026-10-25T23:58:44Z | 2026-10-25T23:58:59Z | 0 | Ran 13 tests in 12.747s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| B | test_pii | required | Python 3.12.14 | 2026-10-25T23:58:59Z | 2026-10-25T23:59:29Z | 0 | Ran 18 tests in 25.579s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| B | test_tenancy_guard | required | Python 3.12.14 | 2026-10-25T23:59:29Z | 2026-10-25T23:59:54Z | 0 | Ran 11 tests in 21.196s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | test_suite_integrity | required | Python 3.12.14 | 2026-10-25T23:59:54Z | 2026-10-26T00:00:39Z | 0 | Ran 6 tests in 41.340s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | test_archmap | required | Python 3.12.14 | 2026-10-26T00:00:39Z | 2026-10-26T00:00:49Z | 0 | Ran 13 tests in 6.273s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_capability_ledger | required | Python 3.12.14 | 2026-10-26T00:00:49Z | 2026-10-26T00:00:54Z | 0 | Ran 3 tests in 0.693s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_stranger | required | Python 3.12.14 | 2026-10-26T00:00:54Z | 2026-10-26T00:01:04Z | 0 | Ran 34 tests in 6.029s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_overlay_release | required | Python 3.12.14 | 2026-10-26T00:01:04Z | 2026-10-26T00:20:05Z | 0 | Ran 33 tests in 1139.633s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_governed_handoff | required | Python 3.12.14 | 2026-10-26T00:20:05Z | 2026-10-26T00:32:51Z | 0 | Ran 91 tests in 760.104s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | test_paging | optional | Python 3.12.14 | 2026-10-26T00:32:51Z | 2026-10-26T00:33:16Z | 0 | Ran 12 tests in 23.717s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_stale_clock | optional | Python 3.12.14 | 2026-10-26T00:33:16Z | 2026-10-26T00:33:41Z | 0 | Ran 21 tests in 22.810s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_appeals | optional | Python 3.12.14 | 2026-10-26T00:33:42Z | 2026-10-26T00:34:32Z | 0 | Ran 42 tests in 45.422s | OK | gate oracle=0 unittest=5 (ceiling 12) PASS | 0 |
| B | test_console_holds | optional | Python 3.12.14 | 2026-10-26T00:34:32Z | 2026-10-26T00:35:02Z | 0 | Ran 25 tests in 26.320s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | test_human_act_actor | optional | Python 3.12.14 | 2026-10-26T00:35:02Z | 2026-10-26T00:35:27Z | 0 | Ran 10 tests in 19.438s | OK | gate oracle=0 unittest=4 (ceiling 12) PASS | 0 |
| B | test_console_panel_sentences | optional | Python 3.12.14 | 2026-10-26T00:35:27Z | 2026-10-26T00:35:32Z | 0 | Ran 16 tests in 0.110s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| B | test_journey_1_member_reports | optional | Python 3.12.14 | 2026-10-26T00:35:32Z | 2026-10-26T00:35:57Z | 0 | Ran 1 test in 23.519s | OK | gate oracle=0 unittest=2 (ceiling 12) PASS | 0 |
| B | test_terminal_organ | optional | Python 3.12.14 | 2026-10-26T00:35:57Z | 2026-10-26T00:36:27Z | 0 | Ran 28 tests in 26.369s | OK | gate oracle=0 unittest=3 (ceiling 12) PASS | 0 |
| B | test_console_text_boundary | optional | Python 3.12.14 | 2026-10-26T00:36:28Z | 2026-10-26T00:36:48Z | 0 | Ran 8 tests in 18.601s | OK | gate oracle=0 unittest=2 (ceiling 12) PASS | 0 |
| B | test_console_route_guard | optional | Python 3.12.14 | 2026-10-26T00:36:48Z | 2026-10-26T00:36:53Z | 0 | Ran 9 tests in 0.032s | OK | gate oracle=0 unittest=1 (ceiling 12) PASS | 0 |
| B | test_console_dispatch | optional | Python 3.12.14 | 2026-10-26T00:36:53Z | 2026-10-26T00:37:18Z | 0 | Ran 23 tests in 20.126s | OK | gate oracle=0 unittest=1 (ceiling 12) PASS | 0 |

## Check 11 — clean up your own things only: PASS
Capture `evidence/cleanup.txt`, from `python3 -I W/6480/cleanup.py` (rc=0), 00:43:39Z–00:43:48Z. My copy of W/6467/cleanup.py (`evidence/cleanup.diff`). Re-pointed: paths, ids and refs. Changed because this brief requires it: no git command in MT (6467's copy ran `git status` and `rev-parse` in its maker's worktree); MT is read from `git -C H worktree list --porcelain`, its own block only; P is shown and removed before T; no venv removal (W/6403/venv312 was used read-only and never touched; no W/6480/venv312 exists).
- Both runners had already run `docker rm -f -v` on their own container after their last module (`runner-A.log` 00:42:52Z, `runner-B.log` 00:37:18Z). Then `docker rm -f -v spine-intake-test-pg-6480` → `[exit 0]`, and `docker ps -a --filter name=^spine-intake-test-pg-6480$ --format {{.Names}}` → empty (absent). The same pair for `16480` → `[exit 0]`, empty (absent).
- `shasum -a 256 P/packages/spine/triage/handoff.py` → `54bf4d6feb1f7ab84e91dd5867d22c5326de69862cb956c20c458c56673cb566`; `git -C P status --porcelain` → empty; `git -C H worktree remove --force P` → `[exit 0]`; `git -C T status --porcelain` → empty; `git -C H worktree remove T` → `[exit 0]`; `exists T: False  exists P: False`.
- `git -C H rev-parse refs/heads/claude/j6-recut-6474 refs/heads/claude/j6-recut-6452 refs/heads/claude/em1-recut-6400` → `2b06689978ed6869ff5279600ebecf7914f01a2f` / `166227031df6e158277dd5669d4193586e1b0436` / `2a20100d9bd7d918e98b77990eaef601019e6a22` (unchanged).
- `git -C H worktree list --porcelain`, MT's block: `worktree MT` / `HEAD 2b06689978ed6869ff5279600ebecf7914f01a2f` / `branch refs/heads/claude/j6-recut-6474`. My own worktrees still listed: `[]`.
- Main at the end: `git -C H ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` (unmoved).
- No other container or worktree was listed, inspected or touched. Captures redacted for home, scratch and temp paths: `captures redacted: 35`.

## BLOCKING
**None.**

## KNOWN-ROOT (neither blocking nor advisory)
- Check 6: `evals/check_landing.py` check 3 refuses all six commits (`2b06689`, `671c451`, `7533def`, `2a20100`, `e965c3f`, `feeac09`) with the single reason `no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session`; closing line `check_landing: ✗ REFUSED — check(s) 3`; exit 1. Root's decision of 2026-10-26 (W/STREAMS/DECISIONS.md §1) and the test rule: the landing writes that trailer.

## Advisory
- **A1. The inherited instrument prints a first-40 field on hits this brief would not print** (W/6467/r241.py, the `quoted hit` and `run at char` print lines).
  - It prints the first 40 characters of every classed hit, whatever its residue, so a classed hit on settings :206 and a residue-PROSE hit print part of their span. My copy suppresses both (check 8(a), change (3)).
  - Outside this subject, named for root by path and line only, never quoted: W/6467/evidence/check8.txt:20, :21, :26 and :27 (settings :206 hits) and :106 (the T3b residue-PROSE run); W/6452/FINAL.md:321 quotes a span of settings :206 in full.
- **A2. The residue rule's "a letter, a digit or a space" leaves whitespace other than a space undefined.**
  - My copy keeps every whitespace character as a space, then collapses. A strict reading would delete a newline inside a quoted span and join the words on either side, so a residue could be shorter by one per newline.
  - No verdict here depends on it: every T1 and T2 hit has residue 0, and the T3 residue rows are 45, 45 and 12 (the 12 is a window run from whitespace-collapsed text, which has no newline). Not measured under the strict reading.
- **A3. check67.py's shard line still matches by substring** (inherited from W/6467/check67.py). It printed `[2, 3]` for `test_governed_handoff`. The exact-name value `[2]` comes from `W/6480/shards.py`. A later copy should match by exact name.


## Could not verify
- CI's six-shard Linux Python 3.12 run, the gate of record (A26). Locally: macOS Python 3.14.3 and a macOS Python 3.12.14 venv only. The local Linux image was not used.
- Whether any settings :206 span, or any T3 prose hit, is the founder's own words in ruling 241's sense: root's to decide. Not decided here.
- `git -C P status --porcelain` was read once, after both restores (00:13:44Z), not between the two sabotages. Between them, the restored file's sha256 was read after each restore (`equals C2 blob: True` each). The sabotage script touches only `handoff.py`.
- Check 2(d)'s "no walled location" is a path-pattern test over the 30 names. No walled file was opened.
- The 3.12 archmap comparison was a byte comparison in Python, not the `cmp` binary.
- The residue rule is my implementation from this brief's text. Maker 6474's implementation was not run (barred). The two agree on every T1/T2 row and on the T3 residue-only count (check 8(a), "Compare, last"), and that agreement is all that is established.


## Slips, disclosed
1. Between 23:55:24Z and 23:56:43Z, in a call reading 6467's scripts, I ran `echo =====` in zsh, a line beginning with `=`, which the brief bars. zsh printed `(eval):1: ===== not found` and the call exited 1. It wrote nothing, and I re-read the scripts in the next call with `printf` separators.
2. My first run of `r241.py` (00:00:30Z) stopped on my own assertion about how T1 joins its messages (rc=1; it had printed only the corpus count). I corrected the join (`git log --format=%B` already ends each message with its separator) and re-ran.
3. My first red and green runs (00:00:47Z and 00:01:46Z) printed a first-40 field on five classed hits: four on settings :206 (two quoted hits and two window runs, class path and class citation, two of them span 2) and the T3b residue-PROSE run. This brief says those are never printed. They went to my session output and to two captures. Neither capture is a report, and neither was sent anywhere. I added the suppression (check 8(a), change (3)) and re-ran both (00:06:55Z–00:08:18Z), overwriting the two captures. I also regenerated `evidence/check8-red-noresidue.txt`, which had been derived from the first capture. A `grep -l` over `evidence/` for an unsuppressed row of those shapes then returned rc=1 (no file). The T1/T2 rows, the counts and every verdict are the same in both runs.
4. At 00:08Z a `diff` of my T3 rows against W/6467/evidence/check8.txt printed 6467's rows into my session output, including the first-40 fields of A1 above. It went into no file.
5. My first extraction of the note's cited line numbers (00:03Z) matched only the `:3` beside each door file. A second pass listed every `:N` token. Both outputs are in `evidence/check8x.txt`, and the range check uses the full list.
6. At about 00:11Z, a review command ran `head -0`, which BSD `head` refuses (`head: illegal line count -- 0`). It printed nothing else and changed nothing.
7. The long runs and the web suite were launched with `nohup …` under the Bash tool's background mode, not with a trailing `&`. My operating rules bar `&` in a command chain. The effect is the same: one detached process per lane, whose output files I polled.
8. While I was working, the harness saved one long tool output (the 8(b)-(e) rows of my first green run: file:line lists, first-16 and context fields, no span) to its own tool-results folder outside W/6480. I did not write it, and I did not open it.
9. My first assembly of this report (00:44:20Z) said 21 optional modules and a gate unittest count of 3 to 5. Both figures were typed, not measured. Counted by command at 00:44Z, they are 22 optional rows (22 `OK`) and 1 to 6. Both were corrected before this file was final, and the corrected sentences cite the commands.
10. I read `exchange/THE_HANDOFF.md` §8 (at `7d9185ace`) in part: its opening, the procedural and measurement errors, and the curated index table E-1 to E-12. I did not read every paragraph of the counting, relay and design errors.

SAFE
