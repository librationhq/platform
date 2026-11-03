*Saved verbatim from the report of door 6568 on EM-1-J6; nothing below this line is added or removed.*

#6568 — precheck (door), EM-1+J6 ruling-241 cure at `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` (item em1-j6-cure, maker 6527)

Worker 6568, Opus 5.5 at extra-high, stream L. Started 2026-10-27T17:18:02.720812+00:00 (W/6568/STARTED); mandatory stop 18:48:02Z, hard stop 18:58:02Z. Names: H is the hand's checkout `<HOME>/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`, read through git objects only; T and P are my two detached worktrees at the head; MT is the maker's worktree, never touched; the instrument is `W/6509/scripts/r241_6509.py`; S is the lead's scoping folder `W/STREAMS/L/drafts/em1-j6-cure-r1-scoping/`. Every command's verbatim output is kept under W/6568/evidence/, W/6568/screen/ and W/6568/runs/; the scripts are under W/6568/scripts/.

**Headline, as measured.** Every check 0 to 14 ran. Every check passed except check 9(i): two hex tokens in this round's new text name no object in the repository's object store and are not the leading part of a whole 64-hex digest on their own line (B1 below). Check 3 of `evals/check_landing.py` refused on the trailer reason alone, on all eleven commits (KNOWN-ROOT). The long runs the maker did not do are green at this head: `test_overlay_release` (33 tests) on macOS 3.14.3 and in the Linux 3.12.15 image, `test_governed_handoff` (91 tests) on both, and door 5041's two sabotages turned their witnesses red with assertions and were restored by hash (module table, check 13). Verdict REFUSED, on check 9(i) only.

## 0. The subject, pinned — PASS

| command | verbatim result |
|---|---|
| `git -C "$H" rev-parse refs/heads/claude/em1-j6-r241-6527` | `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` (exit 0) |
| `git -C "$H" rev-parse refs/heads/claude/j6-recut-6491 refs/heads/claude/em1-recut-6400` | `561c7cec83791e53e443b8e992aafd88047548f3` / `2a20100d9bd7d918e98b77990eaef601019e6a22` (exit 0) |
| `git -C "$H" rev-parse --verify --quiet refs/heads/claude/em1-j6-r241-6527-b` | nothing printed, `exit=1` |
| `git -C "$H" branch --list 'claude/em1-j6-r241-*'` | `+ claude/em1-j6-r241-6527` (the `+` marks a branch checked out in another worktree, MT) |
| `git -C "$H" ls-remote origin refs/heads/main` | `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` — main has not moved |
| `git -C "$H" worktree list --porcelain`, MT's block only (read by script) | `HEAD 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` / `branch refs/heads/claude/em1-j6-r241-6527` |
| `shasum -a 256 W/6509/scripts/r241_6509.py` | `afeb9cab67ed7a908f7b8a27b5d5118d574ef3330d7a87db10f0bd13b04604f0` |
| `ls W/6319/FOUNDER-*.md \| wc -l` | `11` |
| `tail -1` of W/6494/FINAL.md, W/6498/FINAL.md, W/6499/FINAL.md | `SAFE`, `SAFE`, `SAFE` |

Also read at the start: W/STREAMS/GATE-ACTIVE absent (`No such file or directory`); the oracle count (`ps -axo args= | awk … | wc -l`) printed `0`.

## 1. Own trees — PASS

- `git -C "$H" worktree add --detach T 81b5ad5d2…` → `HEAD is now at 81b5ad5d2 register: dated cure note appended after J6's re-cut addendum` (exitT=0); the same for P (exitP=0). Neither path existed before (`ls` → `No such file or directory` for both). `git -C <tree> rev-parse HEAD` → `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` for T and for P.
- `python3 --version` → `Python 3.14.3`; `node --version` → `v26.0.0`; `npm --version` → `11.12.1`; `docker info --format '{{.ServerVersion}}'` → `29.9.2` (exit 0).
- `docker image inspect --format '{{.Architecture}} {{.Id}}' "${IMG}:${TAG}"` (the brief's Linux image and tag) → `amd64 sha256:4473831befec8d175cf2045823a2b5b04c82e5cfa512c23e347709959a964b5c` (exit 0); `pgvector/pgvector:pg18` → `arm64 sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` (exit 0). Nothing pulled.
- `docker ps -a --filter name=pg-6568|pg-16568|pg-26568 --format '{{.Names}}'` printed nothing before the lanes; no clash with any retired worker's path or container.
- macOS runs: cwd = tree, `PYTHONPATH=<tree>`, `SPINE_TEST_WORKER=<lane id>`, `PYTHONDONTWRITEBYTECODE=1`, `python3 -P -m unittest -v packages.spine.tests.<m>`.

## 2. Shape and scope — PASS

- (a) `git -C "$H" rev-list --parents 7d9185ace..81b5ad5d2` printed eleven rows forming the single line X3 `81b5ad5d2…` → X2 `3bcaec32f…` → X1 `ccb430ab9…` → J5' `34b5a1800…` → J4' `638847eae…` → J3' `172509250…` → J2' `7bc5048e4…` → J1' `40a3927c3…` → E3' `ede9de1ae…` → E2 `e965c3fc1…` → E1 `feeac099a…` → `7d9185acef112b0da5b3123350f9de6e9428066c`, every id the full one in the brief's table (exit 0). `git -C "$H" merge-base 7d9185ace 81b5ad5d2` → `7d9185acef112b0da5b3123350f9de6e9428066c`. Head tree `git rev-parse 81b5ad5d2^{tree}` → `270f0c6de9e5cedc9f424a865a6f010ef93caca6`.
- (b) The six pairs, `rev-parse <orig>^{tree} <rebuilt>^{tree}`, each printed one tree twice: `33b41f4a61689bc96ac0a784d49c4131b4b943f9`, `93dd6f6dd4dabe68ba2234f6adce0b42c680f5a5`, `af7131b1f9d9689b012ea7883739e18403b00841`, `7fc8e8772db4b9f5f3c1323171002cd47384a100`, `09f08b3796c993374ce2a6172582cacde4269f96`, `6a7f801702ac25859d3c46ee6a91a3a4567de8a4`.
- (c) `scripts/check2cd.py` (evidence/check2cd.txt): `msg 2a20100d9->ede9de1ae: digests dc4a6f77ddc80c42 41aa65f9e3a62874 equal False lines 32 32 differing-lines [9]`; J1'..J5' each `equal True` with digests `c735a6bb1c9be13f`, `9d8d2520aeca9d4e`, `326c76f7561360a0`, `6d16ad81f7b640a7`, `0362c539ac381841` and `differing-lines []`; `e3-line9.txt lines(non-empty) 1 ends-LF True; E3' line9 digest de6f94a96e80010e file line digest de6f94a96e80010e equal True`. The line count: both messages hold 32 LF-terminated lines (`newlines 32 split-elements 33 splitlines 32`, both sides); the brief's and the maker's "33" is the element count of a split on LF, which includes the empty piece after the final LF. Equal on both sides either way.
- (d) Same file, digests only: for all six pairs `author name+email equal True author date equal True committer name+email equal True` (digest `4fddd1325fdffc02` both sides); X1, X2, X3 each `author name+email == 561c7cec8's True; committer name+email == 561c7cec8's True`.
- (e) `git -C "$H" diff --name-status 561c7cec8 81b5ad5d2` → 13 `D` (the six under `evidence/doors/em1-texted-end-2026-10-01/` and the seven under `evidence/makers/em1-texted-end-2026-10-01/`) and 11 `M` (`ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `exchange/PROVISIONAL_SETTINGS.md`, `packages/spine/api/console_api.py`, `packages/spine/console/holds.py`, `packages/spine/tests/test_human_act_actor.py`, `packages/spine/tests/test_overlay_release.py`, `packages/spine/triage/handoff.py`, `packages/spine/triage/release.py`, `web/src/console/Holds.test.tsx`, `web/src/console/Holds.tsx`). `--numstat` on the 11: `1 1`, `38 25`, `4 4`, `7 7`, `3 3`, `1 1`, `14 14`, `1 1`, `6 6`, `2 2`, `10 10`. Non-`D` rows under `evidence/`: `0`. `scripts/check2ef.py`: `S rows 13 matched 13 total bytes 283152`; `D paths == S paths: True D count 13`.
- (f) Same script: `ccb430ab9: status counts {'D': 13}`, `X1 D set == S set: True`; `3bcaec32f: status counts {'M': 11} added 74 removed 74 added==removed per path True`; `81b5ad5d2: status counts {'M': 1} added 13 removed 0`, `X3 rows: ['M\texchange/CHECKER_CHANGES.md'] ['13\t0\texchange/CHECKER_CHANGES.md']`. `git -C "$H" diff -U0 3bcaec32f 81b5ad5d2 | grep '^@@' | cut -d' ' -f1-4` → `@@ -3049,0 +3050,13 @@` (one hunk).
- (g) `scripts/check2g.py` over `git diff -U0 34b5a1800 3bcaec32f`, the 11 `M` paths (evidence/check2g.txt): on every path the old-side and new-side changed line numbers are equal, the line count is equal at J5' and X2, and the list equals the maker's section 7 list; `TOTAL changed 74; every path old==new, line counts equal, == maker's list: True; outside allowed: {}`; `register lines outside 2201-3049: []; settings outside 203-218: []; handoff.py lines [891]`. My lists, per path: register `[2230, 2242, 2255, 2257, 2272, 2342, 2348, 2356, 2395, 2396, 2435, 2454, 2455, 2645, 2655, 2728, 2761, 3009, 3011, 3012, 3013, 3015, 3016, 3032, 3043]`; settings `[210, 212, 214, 218]`; console_api `[154, 155, 1029, 1030, 1157, 1158, 1161]`; holds `[267, 284, 289]`; test_human_act_actor `[167]`; test_overlay_release `[242, 615, 650, 651, 652, 653, 792, 993, 994, 1160, 1161, 1188, 1347, 1914]`; handoff `[891]`; release `[32, 33, 34, 140, 187, 269]`; Holds.test.tsx `[564, 752]`; Holds.tsx `[104, 107, 170, 178, 181, 183, 398, 482, 483, 497]`; map `[832]`. The allowed set was built from S/kinds_561c7cec8.txt (51 rows, each line plus its spanned rows), S/ps106_561c7cec8.txt (20 rows; six of them are written as ranges such as `1187-1195`, which I took whole) and the map's line 832.
- (h) `git -C "$H" diff --shortstat 7d9185ace 81b5ad5d2` → ` 17 files changed, 3869 insertions(+), 60 deletions(-)`; `--name-status` → `17 M`; the stack's 30 paths minus the 13 equal this set (`stack paths 30 minus 13 -> 17 equal to main..head set True`). A grep of the 17 rows for `db/migrations/`, the walled locations, `.github/workflows/ai-code-gates.yml`, `evals/check_pins.py`, `3_Engineering.md`, `Dockerfile` and `pyproject.toml` → `0`. `git -C "$H" diff 7d9185ace 81b5ad5d2 -- . ':(exclude)evidence/captures/' | wc -c` → `366067`; `git -C "$H" diff --binary 7d9185ace 81b5ad5d2 | wc -c` → `366067`.
- (i) `rev-parse` at `561c7cec8` and at the head: `b99df52b9ed4dcb44bfda2c44e908602ceca3430` / `bfe456dae26d2b078de28ef7d6a27d6f91f71f3b` both times; `git show 81b5ad5d2:packages/spine/tests/test_journey_1_member_reports.py | shasum -a 256` → `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947`; that digest occurs `1` time in the head's `tools/stranger_sources.json`.
- (j) Conflict-marker regex over the 17 paths at the head → `paths 17 conflict markers 0`.

## 3. No code token changed, no assertion weakened — PASS (3(e) REPORTED)

- (a) `scripts/astcmp.py` (docstrings of module, classes and functions removed; my own, modelled on W/6452/astcmp.py), head against `561c7cec8`: console_api stripped-equal True, unstripped-equal False; holds True and True; test_human_act_actor True and True; test_overlay_release True and False; handoff True and True; release True and False (unstripped-equal True means a comment-only change). Sensitivity: `console_api.py 7d9185ace vs head: stripped-equal False`.
- (b) `node scripts/tsx.js` (copy of W/6494/scripts/tsprint.js, re-pointed to P and this round's pairs; P's `typescript` after `npm ci`): `typescript 5.9.3`; `web/src/console/Holds.tsx 561c7cec8 vs 81b5ad5d2: printed-equal true bytes 17828 17828 sha256-16 00243969d654830e 00243969d654830e`; `web/src/console/Holds.test.tsx 561c7cec8 vs 81b5ad5d2: printed-equal false bytes 34492 34496 sha256-16 29cff9b0ab5d20b5 d7b816a3c56f590e`; sensitivity `web/src/console/Holds.tsx 7d9185ace vs 81b5ad5d2: printed-equal false bytes 14515 17828`.
- (c) Same script; tokenization = the parser's leaf tokens (every node without children under `getChildren`, end-of-file token excluded), compared by kind and by text in memory, printed as kind and position only: `Holds.test.tsx 561c7cec8 vs 81b5ad5d2: tokens 6185 6185 differing tokens 1 token 3594: StringLiteral 564:10 | StringLiteral 564:10 enclosing-call describe arg-index 0`; `Holds.tsx …: tokens 3266 3266 differing tokens 0`; sensitivity `Holds.test.tsx 7d9185ace vs 81b5ad5d2: tokens 3541 6185 differing tokens 4428`. Same counts as the maker's (`6185 6185`, token 3594).
- (d) `scripts/check3d.py`: `+ lines 87; matching weakening pattern: 0`; assert / `expect(` counts equal at both revisions: test_human_act_actor `50 / 0` and `50 / 0`; test_overlay_release `346 / 0` and `346 / 0`; Holds.test.tsx `2 / 138` and `2 / 138`. From 2(g)'s kind classing, the only line classed code is `Holds.test.tsx:564` (old and new).
- (e) REPORTED, kinds of the 74 lines (old = new kind on every path): console_api `{'docstring': 5, 'comment': 2}`; test_overlay_release `{'comment': 11, 'docstring': 3}`; release `{'docstring': 4, 'comment': 2}`; holds `{'comment': 3}`; test_human_act_actor `{'comment': 1}`; handoff `{'comment': 1}`; Holds.tsx `{'comment': 10}` (comment-trivia lines from the parser's leading and trailing comment ranges); Holds.test.tsx `{'code': 1, 'comment': 1}` (564, the describe title, and 752); register `{'record-prose': 25}`; settings `{'record-prose': 4}`; map `{'map-row': 1}`. Each equals X2's message.

## 4. The registers and the settings file — PASS

`scripts/check4.py` (evidence/check4.txt), bytes from `git show`:
- (a) `exchange/CHECKER_CHANGES.md: prefix True main lines 2200 bytes 421501; head lines 3062 bytes 563929 sha256 7b222f74e84eccd15612962252365fcd16f291ef16544579324fe5c3fc9a533d; appended bytes 142428 appended lines 862`; `exchange/PROVISIONAL_SETTINGS.md: prefix True main lines 202 bytes 44443; head lines 218 bytes 48824 sha256 b4f855ec0c57b1f68028011f3bd72d766fa6556d1e8abf888c8aaf158f3612ad; appended bytes 4381 appended lines 16`.
- (b) `J5' lines 3049 X2 lines 3049 differing lines [2230, …, 3043] count 25` (the 2(g) register list); `X2 prefix of head True; addition lines 13 begins-LF True lines-beginning-# 0 U+00E2 0 file ends LF True`.
- (c) `minus lines other than --- a/ headers: 0`.
- (d) Engine head `26d0dc4bf`, `tools/landing/checks.py:17` read and compiled: `regex line 17 compiled: ^\| PS-(\d+)(?![0-9]) flags M True`; `head PS rows 106 1..105 contiguous True after [108] dups 0`; `J5' PS-106 rows 1; head PS-108 rows 1 at line [210]; cells 6 6 equal-count True; differing cell indexes [1]; value cell holds UNRENDERED_MINUTES = 2 at both True`.
- (e) Over the 17 paths' whole files: `561c7cec8 PS-106: occurrences 27 lines 20`; `3bcaec32f PS-106: occurrences 0 lines 0`; `3bcaec32f PS-108: occurrences 27 lines 20`; `X2 PS-108 lines and per-line counts == J5' PS-106's: True`; `81b5ad5d2 PS-106: occurrences 2 lines 1` at register 3058 (2); `81b5ad5d2 PS-108: occurrences 30 lines 22` at register 3009 (1), 3011 (1), 3012 (2), 3013 (2), 3015 (1), 3016 (1), 3032 (3), 3043 (1), 3058 (2), 3060 (1); settings 210 (1), 212 (2), 214 (2), 218 (2); Holds.tsx 183, 497; handoff.py 891; holds.py 289; release.py 140; test_overlay_release.py 1161, 1188, 1347 (1 each).
- (f) My copy of S/reghead.py (one change: the entry heading is printed as a digest, never as text; evidence/diff-reghead.txt): at `561c7cec8` → `heads 28 numbered 4 nums [32] dups 0`, `entry heading sha256-16: 6c13e8fdca5aad1e`; at the head → the same two lines. S/reghead_561c7cec8.txt's first line reads `heads 28 numbered 4 nums [32] dups 0`. The heading regex read at `tools/landing/facts.py:20` (`^## (\d+)([a-z]?)( \(provisional[^)]*\))? · `, multi-line) finds the same four numbered headings in lines 2201 onward at both revisions, `[(2204, '6c13e8fdca5aad1e'), (2235, 'b15bf18f6f969f20'), (2260, '0c07bc5f4ddd8921'), (2447, 'a1faa74e4f46fd5b')]` (line, digest); `lines X2 or X3 wrote beginning '#': []`.

## 5. The commits' form — PASS

`scripts/check5.py` (evidence/check5.txt). The link W/6527/BRIEF.md names: `https://claude.ai/code/session_013hT7QSmRx1EjyvFXrpi2Rm`.
- For all eleven, the last two lines of `git cat-file -p <c>` are the `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` line and a `Claude-Session:` line; X1, X2 and X3 carry the brief's link (`session == brief link True`; `git -C "$H" cat-file -p 81b5ad5d2 | tail -2` printed the two lines); E3' and J1'..J5' are `trailers byte-identical to <original> True` (E1, E2, E3', J1', J2' carry `session_011GsLFeMFuHemv6dAD1YiUM`, J3'..J5' `session_01HrjN6CPAsWWjUPuqZg7YFv`, as their originals do).
- `git log -1 --format=%B <c> | git interpret-trailers --parse`: `parsed keys ['Co-Authored-By', 'Claude-Session']` and `Landing-Basis rows 0` for all eleven.
- X1, X2, X3: `blank before trailers True; nothing after True; line before blank begins 'Revert: git revert' True`.
- `cherry picked from, over the eleven messages: 0`.

## 6. Ruling 16's landing checker and the pins — PASS, with check 3 KNOWN-ROOT

In T, `python3 -I -B evals/check_landing.py --base 7d9185acef112b0da5b3123350f9de6e9428066c --head 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` → `== check_landing exit=1`; every line (runs/check_landing.log):

```
check_landing: base 7d9185acef11  head 81b5ad5d23b5  11 commit(s)  17 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✗ REFUSED 11 commit(s), parsed by `git interpret-trailers --parse`
  ✗ 81b5ad5:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 3bcaec3:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ ccb430a:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 34b5a18:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 638847e:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 1725092:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 7bc5048:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ 40a3927:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ ede9de1:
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
• person-data: ✓ clean over 3869 added line(s) in 17 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✗ REFUSED — check(s) 3
```

Checks 1, 2, 4 and 5 printed `✓` and judged; check 3 names exactly the eleven 7-hex prefixes, each with one reason, the trailer reason: KNOWN-ROOT. The final line names check 3 only.

In T, `python3 -I -B evals/check_pins.py` → `== check_pins exit=0`: `• vision pin: ✓ intact` / `• contract pin: ✓ intact` / `• floors pin: ✓ intact` / `• §22 seal: ✓ intact (5 blocks)` / `• canonical set: ✓ all present`.

## 7. The map, the partition and the import — PASS (shard numbers REPORTED)

- In T, `python3 -I -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (`== archmap_check exit=0`). `git -C "$H" diff -U0 561c7cec8 81b5ad5d2 -- ARCHITECTURE_MAP.md | grep '^@@' | cut -d' ' -f1-4` → `@@ -832 +832 @@` (one hunk). The map was not regenerated.
- In T, my copy of W/6494/scripts/shards.py (imports the shard runner's functions, never runs it by name): `len(discover()): 159`; `check_complete(modules, partition(modules, 6)): []`. REPORTED: `exact shard of test_overlay_release -> [3]`, `exact shard of test_governed_handoff -> [2]`.
- App import: macOS 3.14 in T, `python3 -P -c 'import packages.spine.api.app'` → `== app_import_macos exit=0`; Linux image, lane C's form: `Python 3.12.15` / `== exit=0`.

## 8. Ruling 241's screen with the instrument — PASS

Run in place, `python3 -I -B`, read-only; outputs in W/6568/screen/.
- (a) Every run's first line: `corpus: rulings blobs 18 founder files 11 normalized chars 1366929 distinct windows 1293038` (four whole/map runs, the ten file-mode runs of 8(e) and 8(g), the thirteen of check 10 and the in-memory run of 8(f)).
- (b) The red at `561c7cec8`: whole → `FAILING HITS: 551 | by class: {'BRANCH-MESSAGE': 3, 'NEW': 122, 'PRIOR': 426} | T1 3 T2 548 | messages 8 | peak RSS bytes 415301632 | seconds 18.0`; map → `FAILING HITS: 5 | by class: {'BRANCH-MESSAGE': 3, 'NEW': 1, 'PRIOR': 1} | T1 3 T2 2 | messages 8 | peak RSS bytes 391823360 | seconds 4.5`, its NEW row `('ARCHITECTURE_MAP.md:832', 32)`. `scripts/check8.py`: `mine NEW rows 123 lead rows 123 equal True mine-minus-lead {} lead-minus-mine {}`. T1 rows (same in both runs): `message 3 (2a20100d9) line 9` length 27 underlying NEW; `message 3 (2a20100d9) line 15` length 25 underlying PRIOR; `message 7 (3824b76c4) line 7` length 28 underlying PRIOR. The red is reproduced.
- (c) The green at the head: whole → `FAILING HITS: 174 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 172} | T1 2 T2 172 | messages 11 | peak RSS bytes 424542208 | seconds 8.3`; map → `FAILING HITS: 3 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 1} | T1 2 T2 1 | messages 11 | peak RSS bytes 426917888 | seconds 4.3`. `whole_head NEW rows: []`, `map_head NEW rows: []`; T1 rows `message 3 (ede9de1ae) line 15` length 25 underlying PRIOR and `message 7 (638847eae) line 7` length 28 underlying PRIOR; E3' line 9's row is gone. Identical to the maker's rows (check 14(b)). The PRIOR rows at the head (172 whole, 1 map) are tabled after check 15, with location, length, rows spanned and `m_files`.
- (d) Per location, the 123 NEW rows at `561c7cec8` against the head's rows: `per-location: {'file removed': 71, 'no failing row': 47, 'no NEW row': 5}; NEW at any of the 123: []`. The five `no NEW row` locations and the PRIOR lengths standing there: register 2242 (37), 2255 (47, 34), 2455 (31, 32, 37), 2728 (26), `packages/spine/tests/test_overlay_release.py:242` (26).
- (e) File mode, each piped from git through `/dev/stdin` with its own `--json` (`scripts/fileshots.py`): X1 message `FAILING HITS: 0 | by class: {}`; X2 message `FAILING HITS: 0 | by class: {}`; X3 message `FAILING HITS: 0 | by class: {}`; E3' line 9 `FAILING HITS: 0 | by class: {}`; the note, register 3050-3062 at the head, `FAILING HITS: 0 | by class: {}`.
- (f) The `+` lines of `git diff -U0 561c7cec8 81b5ad5d2` (87 lines, 85 non-empty), joined and fed to the instrument through a pipe (`/dev/fd/N`, never a file), the instrument run in memory with `runpy` so its own window, normalization and hit texts are the ones used (`scripts/carried.py`): `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0 | peak RSS bytes 418709504 | seconds 4.4`. Each row mapped to its path:line, and its matched text tested in memory against the READY head's version of the same line(s), normalized the instrument's way:

  | path:line | length | class | m_files | carried whole, same line at `561c7cec8` |
  |---|---|---|---|---|
  | `exchange/CHECKER_CHANGES.md:2242` | 37 | PRIOR | 2 | True |
  | `exchange/CHECKER_CHANGES.md:2255` | 47 | PRIOR | 3 | True |
  | `exchange/CHECKER_CHANGES.md:2255` | 34 | PRIOR | 2 | True |
  | `exchange/CHECKER_CHANGES.md:2455` | 31 | PRIOR | 44 | True |
  | `exchange/CHECKER_CHANGES.md:2455` | 32 | PRIOR | 9 | True |
  | `exchange/CHECKER_CHANGES.md:2455` | 37 | PRIOR | 5 | True |
  | `exchange/CHECKER_CHANGES.md:2728` | 26 | PRIOR | 7 | True |
  | `exchange/PROVISIONAL_SETTINGS.md:210` | 24 | PRIOR | 7 | True |

  `all rows PRIOR and carried unchanged: True`. The whole screen's row at `test_overlay_release.py:242`: at `561c7cec8` `(…:242, 25, 1, 0, 'NEW')` and `(…:242, 26, 2, 1, 'PRIOR')` (length, rows spanned, `m_files`, class); at the head `(…:242, 26, 2, 1, 'PRIOR')` only. The PRIOR row stands with the same length, rows spanned and `m_files`; the NEW row at the same line is gone.
- (g) The maker's text, file mode, each with its own `--json`: W/6527/FINAL.md → `FAILING HITS: 16 | by class: {'PRIOR': 16}`, rows (location, length, class): `FINAL.md:5` 15 PRIOR, `:5` 24 PRIOR, `:32` 18 PRIOR, `:66` 24 PRIOR, `:87` 27 PRIOR, `:113` 37 PRIOR, `:114` 38 PRIOR, `:295` 27 PRIOR, `:390` 10 PRIOR, `:422` 31 PRIOR, `:431` 24 PRIOR, `:502` 28 PRIOR, `:531` 24 PRIOR, `:591` 24 PRIOR, `:722` 31 PRIOR, `:850` 24 PRIOR; W/6527/evidence/not-carried-rows.md → `FAILING HITS: 1 | by class: {'PRIOR': 1}`, `not-carried-rows.md:5` 24 PRIOR; W/6527/evidence/split-reason.toml → `FAILING HITS: 0 | by class: {}`; W/6527/msgs/ holds two files, `e3-line9.txt` → `FAILING HITS: 0` and `note.md` → `FAILING HITS: 0`. No NEW row.

## 9. The laws on this round's new text, mechanically — FAIL on 9(i)

`scripts/check9.py` (evidence/check9.txt); the new text is X1's, X2's and X3's messages, E3' line 9, the note (register 3050-3062) and the 87 `+` lines of `561c7cec8..head`.
- (a) `7+ digit runs outside whole 40/64-hex tokens: 0 []` — PASS.
- (b) `standalone 6300-6999 in messages/E3 line/note: 0 []; in + lines (for the doors): 0 at []` — PASS.
- (c) `forbidden tokens in messages/E3/note: 0 []` (W/ as a token, codex-reviews, libration-campaign, scratchpad, FINAL.md, landing-basis, case-insensitive; A-series labels) — PASS.
- (d) `note lines beginning '#': []; names split across lines: []; U+00E2 over all new text: 0` — PASS. (My first version flagged X3's five `old -> new` lines because each ends with a 40-hex id and the next begins with one; each id is whole on its line, so the heuristic was narrowed to partial hex tokens; slip 2.)
- (e) `e-mail shapes outside Co-Authored-By: []; phone shapes: []` — PASS.
- (f) `door read/signed pattern: 0 []` — PASS. For the doors: `revert-ran pattern (for the doors): 1 [('register:3060', 'were')]`, the note's revert bullet, the case the maker judged in its section 11.
- (g) `'<64-hex>  <path>' lines: []` — PASS.
- (h) The four RULINGS files cited all exist at main's `exchange/` (`RULINGS_2026-09-30.md`, `-10-11`, `-10-13`, `-10-14`: `True` each). Each `ruling N` with a citation after it in the same sentence (before any other ruling is named), the first digit run on the cited line at main, and the match: 123 → `RULINGS_2026-09-30.md:15` → 123 True (register 2435); 235 → `RULINGS_2026-10-11.md:5` → 235 True (X3 message, note 3051); 241 → `RULINGS_2026-10-11.md:29` → 241 True (X1, X2 messages; register 3043; note 3053); 267 → `RULINGS_2026-10-13.md:27` → 267 True (register 2342); 279 → `RULINGS_2026-10-14.md:9` → 279 True (X1; note 3053); 286 → `RULINGS_2026-10-14.md:31` → 286 True (note 3051); 287 → `RULINGS_2026-10-14.md:33` → 287 True (X1; note 3053). Informational, from E3''s message read from line 9 onward (carried lines 10 onward included): 235, 241 and 292 → `RULINGS_2026-10-14.md:47` → 292, all True. `ruling/citation mismatches: 0` — PASS. Other file:line citations in the `+` lines, for the doors: `DOOR-EM1-ordinary-5192.md:54` and `DOOR-EM1-ordinary-r2-5192.md:7` (register 2435; neither file is in the tree), `Holds.test.tsx:752`, `Holds.tsx:482-483`, `exchange/PROVISIONAL_SETTINGS.md:201`, `exchange/RULINGS_2026-09-30.md:15-17` and `:37`, `holds.py:289`, `test_overlay_release.py:1347` and `:1914`, `handoff.py:891`, `release.py:140`, `:187`, `:269`, `Holds.tsx:183`.
- (i) **FAIL.** `hex tokens 7-40 with a digit: 29; types [None, 'commit']`; `naming no object and not a 64-hex prefix: [('242f9825', 'E3-line9:9'), ('fce046d0a14bb75f673381a3939e04f559ae0a05', 'exchange/CHECKER_CHANGES.md:2435')]`. Each by its own command: `git -C "$H" cat-file -t 242f9825` → `fatal: Not a valid object name 242f9825`, `exit=128`; `git -C "$H" cat-file -t fce046d0a14bb75f673381a3939e04f559ae0a05` → `fatal: git cat-file: could not get object info`, `exit=128`; `git rev-list --all --objects | grep -c '^fce046d0a'` → `0`. Details in B1. The 27 other tokens all name commits. Whole 64-hex digests in the new text: one, `242f9825a3b384fc…` at register 2435, equal to the journey-1 test's sha256 I measured in 2(i). The note's hex tokens: `['2a20100d9', '671c451f5', '7533defd5']`, each named in the entry above it (`True` ×3); the note names no other commit id.
- (j) `file:line citations out of range: []` over the messages and the note. Bare line numbers (100 or more, outside dates, rulings, PS ids and hex tokens) checked against their file: 159; my script's context guess left five unresolved: `E3-line9:9` 5192 (it is `door 5192`, a unit number, not a line number) and four numbers on note line 3058 (3009, 3016, 3032, 3043), which my script attributed to `Holds.tsx` because that path is the last one named before them on the line; the bullet's sentence about them speaks of the dated notes above it in this register, and each is at most 3062, the register's line count. Every line number the note and the messages name lies within its file — PASS.
- (k) P-PRIV, located only: `P-PRIV locate over 2446 added test/web lines: 0 hits []`. Nothing to list for the doors.

## 10. Typed counts against measurement — PASS (two items REPORTED)

`scripts/check10.py` (evidence/check10.txt) and `scripts/x1files.py` (screen/x1files.out):

| claim | where | typed | measured | match |
|---|---|---|---|---|
| files removed | X1 msg; note | 13 | 13 | True |
| bytes removed | X1 msg | 283152 | 283152 | True |
| under the doors folder / the makers folder | X1 msg | 6 / 7 | 6 / 7 | True |
| files with NEW rows when screened alone (file mode, piped from `git show 561c7cec8:<p>`) | X1 msg; note | 10 | 10 | True |
| NEW rows in those 10 | X1 msg; note | 71 | 71 | True |
| files with none | X1 msg | 3 | 3 | True |
| X2 lines changed | X2 msg | 74 | 74 | True |
| per-path counts and kinds | X2 msg | check 3(e) | check 3(e) | True |
| PS-108 occurrences / lines at X2 | X2 msg; note | 27 / 20 | 27 / 20 | True |
| register / settings / code comments and docstrings | X2 msg | 12 on 8 / 7 on 4 / 8 on 8 | (12, 8) / (7, 4) / (8, 8) | True |
| NEW rows outside `evidence/` / in the map (red json) | X2 msg | 51 / 1 | 51 / 1 | True |
| lines appended after line N | X3 msg | 13 after 3049 | (13, 3049) | True |
| reports left out | X3 msg; note | 13 | 13 | True |
| distinct file names named in the note (12: the two READMEs share a name) / both folders | note | 12 / 2 | 12 / 2 | True |
| citing lines in the addition (`git grep -n -o -F`, walls excluded, at J5', lines 2201-3049) | note | 2202, 2220, 2221, 2224, 2227, 2231, 2247, 2248, 2250, 2253, 2254, 2274, 2277, 2278 | the same 14 | True |
| the same 14, as the note's bullet lists them | note | the 14 | the 14 (2202 named twice in the bullet) | True |
| re-worded lines per path (bullet 3) | note | register 18, console_api 7, holds 2, test_human_act_actor 1, test_overlay_release 12, release 5, Holds.test.tsx 2, Holds.tsx 8 | equal per path (2(g)'s lists minus the PS lines, 3043 and 1161 kept) | True |
| renumbered lines (bullet 6) | note | the 20 lines | the 20 lines of 4(e) | True |
| renumber places / lines | note | 27 / 20 | 27 / 20 | True |
| lines of the addition before the note naming a revert (case-insensitive) | X3 msg; note | 27 | 27 | True |
| the 6 / 21 split | note | 6 without a command / 21 with a `git revert` order | 6 / 21 by the literal proxy `git revert`, but the membership differs on two lines — REPORTED, see below | counts True |
| hex tokens on the 21 listed lines naming a commit; ancestors of main | note | all; none | 112 of 112; 0 (`merge-base --is-ancestor … 7d9185ace` exit 1 for each) | True |

REPORTED, not refused: (1) the 6/21 split. My mechanical proxy (does the line hold the literal `git revert`?) gives the same counts, but its membership differs from the note's lists on two lines: register 2431 (in the note's "no command" six) holds one literal `git revert` with hex tokens within 200 characters after it (12 hex tokens on the line), and register 3047 (in the note's 21 "orders") holds no literal `git revert` and no hex token. Whether a line reports a revert or orders one is a reading of the sentence, which this precheck does not make; the doors judge it. (2) The maker's token count: on the brief's 21 lines I count 112 tokens of 7 to 40 hex characters with repeats, 101 distinct, every one a commit, none an ancestor of main (three token definitions gave the same numbers); the maker read 99 (W/6527/evidence/revert_ids.txt: `hex tokens in the 21 revert lines 99 ancestors of 7d9185acef112b0da5b3123350f9de6e9428066c [] not resolvable as a commit here 0`). The note types no token count, so this is a difference from the maker's evidence, not from the landed text. (3) The listing bullet's 217 / 13: not reproduced; the maker's method (W/6527/scripts/, which I may not run) is not something I re-derived in the clock, so the figures stand as the maker's measurement only.

## 11. Person data, the fictional-data suites and the walls — PASS

- `test_fictional_register` and `test_pii` green in lane A (macOS 3.14.3: `Ran 13 tests in 13.382s` `OK`; `Ran 18 tests in 19.045s` `OK`) and lane C (Linux 3.12.15: `Ran 13 tests in 34.366s` `OK`; `Ran 18 tests in 42.515s` `OK`).
- The shape screen (case-insensitive `555-|@[a-z0-9-]+\.[a-z]|[0-9]{3}-[0-9]{3}-[0-9]{4}`) over the 87 `+` lines and the three messages, trailer lines left out: `[]` — no hit to judge.
- No walled path in any diff (2(h): 0 rows).

## 12. The flow and the witnesses, for real — PASS

- (a) `scripts/check12a.py` (evidence/check12a.txt), at the head. W-J6-1 is `packages/spine/tests/test_overlay_release.py:1252-1374`. Its body calls, directly or through a helper in the same file: `POST /api/reports` via `_web` (calls at :1293, :1294; the route string at :1211); `GET /api/console/emergency-handoffs` at :1301; the claim `POST /api/console/emergency-handoffs/{…}/claim` via `_claim` (call :1319; route string :1245); `POST /api/console/cards/{…}/contact-attempted` via `_attempt` (calls :1325, :1351; route string :704); `GET /api/console/cards/{…}/holds` at :1338; the handoff confirmation `POST /api/console/cards/{…}/handoff-confirmed` at :1355; the stranger's verification via `_skeptic` (call :1367), defined at `packages/spine/tests/test_living_loop.py:2597-2634`, which fetches `/api/console/cards/{…}/export` (:2615) and runs a subprocess (:2624). Route declarations at the head: `packages/spine/api/app.py:769 POST /api/reports`; `packages/spine/api/console_api.py:3777 GET /emergency-handoffs`; `:3802 POST /emergency-handoffs/{episode_id}/claim`; `:1149 POST /cards/{card_id}/contact-attempted`; `:1112 POST /cards/{card_id}/handoff-confirmed`; `:1605 GET /cards/{card_id}/export`. From the `-v` logs (`scripts/wj61.py`): lane A `A-test_overlay_release.log | verdict: ok | docstring first line length: 64`; lane B `B-test_overlay_release.log | … verdict: ok | docstring first line length: 64`, the id line reading `test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT (packages.spine.tests.test_overlay_release.NeverRenderedWebCardIsOwnedAndEnds.test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT)`.
- (b) Door 5041's sabotages, in P, worker 6568, macOS 3.14.3, run by lane A after P-READY (written 2026-10-27T17:24:34Z, after the web suite and the TypeScript proofs had finished). Pre-check of the target: P's `handoff.py` sha256 `ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c`; each needle found once (`1 1602`, `1 1604`). 
  - `green-WJ61` (end 2026-10-27T17:54:26Z, exit 0): `Ran 1 test in 19.320s`; `OK`
  - `green-appeals` (end 2026-10-27T17:54:51Z, exit 0): `Ran 1 test in 19.567s`; `OK`
  - `sabotage-1c` (end 2026-10-27T17:55:17Z, exit 0): `sabotage 1c: deleting 2 line(s), 198 chars, needle found once`; `sabotaged sha256: dc86bfaae7c279937e8c6f7fde468e712add9a071f7af5e269df40d68abc9e77`; `FAIL: test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT (packages.spine.tests.test_overlay_release.NeverRenderedWebCardIsOwnedAndEnds.test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT)`; `AssertionError: Lists differ: [] != [<38 chars>]`; `Ran 1 test in 19.778s`; `FAILED (failures=1)`; `unittest exit: 1`; `restored sha256: ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c equals C2 blob: True`
  - `sabotage-1d` (end 2026-10-27T17:55:37Z, exit 0): `sabotage 1d: deleting 2 line(s), 174 chars, needle found once`; `sabotaged sha256: de1250531bb3bd2085699667ece3a3fac9aab0f99e1496b32a0c1aa6b1c9db3c`; `FAIL: test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine (packages.spine.tests.test_appeals.Appeals.test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine)`; `AssertionError: Lists differ: [] != [<66 chars>]`; `Ran 1 test in 19.071s`; `FAILED (failures=1)`; `unittest exit: 1`; `restored sha256: ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c equals C2 blob: True`
  After both restores (read at 2026-10-27T17:56:09Z): `shasum -a 256 P/packages/spine/triage/handoff.py` → `ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c`; `git -C P status --porcelain --untracked-files=no` → nothing (exit 0). Both reds are `FAIL` lines with an `AssertionError` (no `ERROR:` line in either log); the restore line's label "C2 blob" is inherited from the copied script and means the head's `handoff.py` bytes passed as argv. PASS.
- (c) The web suite in P (`scripts/web.py`): `npm --prefix P/web ci` → `web-ci exit 0`; `npm --prefix P/web test` → ` Test Files  12 passed (12)`, `      Tests  395 passed (395)`, `Errors` lines `0`, `web-test exit 0`; the 12 files include `src/console/Holds.test.tsx`. One run; no earlier run to compare.

## 13. The modules, in three lanes — PASS

PASS. 43 rows: lane B 4 (1 required, 3 optional), lane C 12 (11 required modules and the Linux app import), lane A 27 (12 required modules, the 4 P runs of check 12(b), 11 optional). Every required and optional module exited 0 with `OK`; every `Ran` count equals the count the brief gives where it gives one (a script check over the table printed `rows 43 anomalies []`); 0 skips in every log; no gate wait, no NOT RUN, no kill (`grep -c` of those words in the three runner logs: 0, 0, 0).

Runner: `scripts/runner.py`, my copy of W/6494/scripts/runner.py (diff in evidence/diff-runner.txt). Changed: T, P, W/6568 and the worker ids; module lists per this brief; MAND and HARD read from W/6568/STARTED plus 90 and 100 minutes; optional cut 15 minutes before MAND; a GATE-ACTIVE test added to the gate; 60-second waits with the wait's start and end logged; a Linux mode that builds the brief's docker form (the common git directory read by `git -C T rev-parse --path-format=absolute --git-common-dir`, mounted read-only); `date -u` for start and end; lane A's P runs wait for P-READY; the run logs go to W/6568/runs/. One process per lane, launched with `nohup … &` (B at 17:20:29Z, C at 17:20:31Z, A at 17:20:33Z). Every gate line read `oracle=0`, `unittest` 2 to 4 (other workers'), `gate_active=False`; no wait occurred. Skips are counted as lines matching `... skipped` or `skipped=`.

| lane | module | req/opt | interpreter | start (date -u) | end (date -u) | exit | Ran line | result line | gate line read before it | skips | expected Ran |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | test_overlay_release | required | Python 3.12.15 | 2026-10-27T17:20:29Z | 2026-10-27T17:40:55Z | 0 (inner 0) | Ran 33 tests in 1220.721s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 | 33 |
| B | test_console_holds | optional | Python 3.12.15 | 2026-10-27T17:40:55Z | 2026-10-27T17:41:45Z | 0 (inner 0) | Ran 25 tests in 45.664s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 25 |
| B | test_appeals | optional | Python 3.12.15 | 2026-10-27T17:41:46Z | 2026-10-27T17:43:01Z | 0 (inner 0) | Ran 42 tests in 71.680s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 | 42 |
| B | test_journey_1_member_reports | optional | Python 3.12.15 | 2026-10-27T17:43:01Z | 2026-10-27T17:43:56Z | 0 (inner 0) | Ran 1 test in 51.299s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 | 1 |
| C | test_fictional_register | required | Python 3.12.15 | 2026-10-27T17:20:31Z | 2026-10-27T17:21:11Z | 0 (inner 0) | Ran 13 tests in 34.366s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 | 13 |
| C | test_pii | required | Python 3.12.15 | 2026-10-27T17:21:11Z | 2026-10-27T17:21:56Z | 0 (inner 0) | Ran 18 tests in 42.515s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 18 |
| C | test_tenancy_guard | required | Python 3.12.15 | 2026-10-27T17:21:56Z | 2026-10-27T17:22:47Z | 0 (inner 0) | Ran 11 tests in 44.782s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 11 |
| C | test_suite_integrity | required | Python 3.12.15 | 2026-10-27T17:22:47Z | 2026-10-27T17:24:22Z | 0 (inner 0) | Ran 6 tests in 89.656s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 6 |
| C | test_archmap | required | Python 3.12.15 | 2026-10-27T17:24:22Z | 2026-10-27T17:24:37Z | 0 (inner 0) | Ran 13 tests in 11.666s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 13 |
| C | test_capability_ledger | required | Python 3.12.15 | 2026-10-27T17:24:37Z | 2026-10-27T17:24:42Z | 0 (inner 0) | Ran 3 tests in 1.327s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 3 |
| C | test_stranger | required | Python 3.12.15 | 2026-10-27T17:24:42Z | 2026-10-27T17:24:52Z | 0 (inner 0) | Ran 34 tests in 7.290s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 34 |
| C | test_human_act_actor | required | Python 3.12.15 | 2026-10-27T17:24:52Z | 2026-10-27T17:25:37Z | 0 (inner 0) | Ran 10 tests in 41.678s | OK | gate oracle=0 unittest=4 (ceiling 12) gate_active=False PASS | 0 | 10 |
| C | test_console_panel_sentences | required | Python 3.12.15 | 2026-10-27T17:25:37Z | 2026-10-27T17:25:42Z | 0 (inner 0) | Ran 16 tests in 0.333s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 16 |
| C | test_api | required | Python 3.12.15 | 2026-10-27T17:25:42Z | 2026-10-27T17:27:12Z | 0 (inner 0) | Ran 23 tests in 84.863s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 23 |
| C | test_governed_handoff | required | Python 3.12.15 | 2026-10-27T17:27:12Z | 2026-10-27T17:44:03Z | 0 (inner 0) | Ran 91 tests in 1008.659s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 91 |
| C | app-import | required | Python 3.12.15 | 2026-10-27T17:44:04Z | 2026-10-27T17:44:09Z | 0 |  | == exit=0 | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_fictional_register | required | Python 3.14.3 | 2026-10-27T17:20:33Z | 2026-10-27T17:20:48Z | 0 | Ran 13 tests in 13.382s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 | 13 |
| A | test_pii | required | Python 3.14.3 | 2026-10-27T17:20:48Z | 2026-10-27T17:21:08Z | 0 | Ran 18 tests in 19.045s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 18 |
| A | test_tenancy_guard | required | Python 3.14.3 | 2026-10-27T17:21:08Z | 2026-10-27T17:21:33Z | 0 | Ran 11 tests in 21.818s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 11 |
| A | test_suite_integrity | required | Python 3.14.3 | 2026-10-27T17:21:33Z | 2026-10-27T17:22:23Z | 0 | Ran 6 tests in 45.354s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 6 |
| A | test_archmap | required | Python 3.14.3 | 2026-10-27T17:22:23Z | 2026-10-27T17:22:33Z | 0 | Ran 13 tests in 5.883s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 13 |
| A | test_capability_ledger | required | Python 3.14.3 | 2026-10-27T17:22:34Z | 2026-10-27T17:22:39Z | 0 | Ran 3 tests in 0.800s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 3 |
| A | test_stranger | required | Python 3.14.3 | 2026-10-27T17:22:39Z | 2026-10-27T17:22:49Z | 0 | Ran 34 tests in 5.224s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 34 |
| A | test_human_act_actor | required | Python 3.14.3 | 2026-10-27T17:22:49Z | 2026-10-27T17:23:14Z | 0 | Ran 10 tests in 23.325s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 10 |
| A | test_console_panel_sentences | required | Python 3.14.3 | 2026-10-27T17:23:14Z | 2026-10-27T17:23:19Z | 0 | Ran 16 tests in 0.114s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 16 |
| A | test_api | required | Python 3.14.3 | 2026-10-27T17:23:19Z | 2026-10-27T17:24:04Z | 0 | Ran 23 tests in 43.436s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 23 |
| A | test_overlay_release | required | Python 3.14.3 | 2026-10-27T17:24:04Z | 2026-10-27T17:42:50Z | 0 | Ran 33 tests in 1124.023s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 33 |
| A | test_governed_handoff | required | Python 3.14.3 | 2026-10-27T17:42:50Z | 2026-10-27T17:54:01Z | 0 | Ran 91 tests in 669.705s | OK | gate oracle=0 unittest=1 (ceiling 12) gate_active=False PASS | 0 | 91 |
| A | green-WJ61 | required | Python 3.14.3 | 2026-10-27T17:54:01Z | 2026-10-27T17:54:26Z | 0 | Ran 1 test in 19.320s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | green-appeals | required | Python 3.14.3 | 2026-10-27T17:54:26Z | 2026-10-27T17:54:51Z | 0 | Ran 1 test in 19.567s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | sabotage-1c | required | Python 3.14.3 | 2026-10-27T17:54:52Z | 2026-10-27T17:55:17Z | 0 | Ran 1 test in 19.778s | AssertionError: Lists differ: [] != [<38 chars>]; unittest exit: 1; restored sha256: ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c equals C2 blob: True | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 |  |
| A | sabotage-1d | required | Python 3.14.3 | 2026-10-27T17:55:17Z | 2026-10-27T17:55:37Z | 0 | Ran 1 test in 19.071s | AssertionError: Lists differ: [] != [<66 chars>]; unittest exit: 1; restored sha256: ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c equals C2 blob: True | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_approve | optional | Python 3.14.3 | 2026-10-27T17:55:37Z | 2026-10-27T17:55:57Z | 0 | Ran 11 tests in 18.707s | OK | gate oracle=0 unittest=1 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_escalations | optional | Python 3.14.3 | 2026-10-27T17:55:57Z | 2026-10-27T17:56:17Z | 0 | Ran 16 tests in 18.746s | OK | gate oracle=0 unittest=1 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_freeze | optional | Python 3.14.3 | 2026-10-27T17:56:17Z | 2026-10-27T17:56:42Z | 0 | Ran 15 tests in 20.367s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_instruction | optional | Python 3.14.3 | 2026-10-27T17:56:42Z | 2026-10-27T17:57:02Z | 0 | Ran 12 tests in 18.717s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_quarantine | optional | Python 3.14.3 | 2026-10-27T17:57:02Z | 2026-10-27T17:57:27Z | 0 | Ran 25 tests in 22.012s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_console_reject | optional | Python 3.14.3 | 2026-10-27T17:57:27Z | 2026-10-27T17:57:53Z | 0 | Ran 14 tests in 21.920s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_health_seam | optional | Python 3.14.3 | 2026-10-27T17:57:53Z | 2026-10-27T17:58:18Z | 0 | Ran 31 tests in 20.698s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_model_routing | optional | Python 3.14.3 | 2026-10-27T17:58:18Z | 2026-10-27T17:58:58Z | 0 | Ran 17 tests in 36.698s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_reason_visible | optional | Python 3.14.3 | 2026-10-27T17:58:58Z | 2026-10-27T17:59:38Z | 0 | Ran 22 tests in 38.367s | OK | gate oracle=0 unittest=2 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_store_hold_api | optional | Python 3.14.3 | 2026-10-27T17:59:38Z | 2026-10-27T17:59:58Z | 0 | Ran 4 tests in 18.261s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 |  |
| A | test_governed_handoff_races | optional | Python 3.14.3 | 2026-10-27T17:59:58Z | 2026-10-27T18:06:53Z | 0 | Ran 57 tests in 414.434s | OK | gate oracle=0 unittest=3 (ceiling 12) gate_active=False PASS | 0 | 57 |

## 14. The maker's evidence and ruling 290's split reason — PASS (14(b), 14(c) counts REPORTED)

- (a) W/6527/INDEX.json, by script (evidence/check14a.txt): `files listed 163 · matched 163 · mismatched 0 []`; its own entry `bytes listed 43982 on disk 43982 equal True`. `FINAL.md sha256 877a6c15c2ccd272c0446257afce9d2d5186739ec1cd89a94081b427e7a12bbf bytes 110921 lines 1033 INDEX entry equal: True`. W/6527/runs/table.md exists; `table rows 16 each with a run output file: 16 {}`. COMPLETION.json: `status COMPLETE pushed False abandoned ['629fd844fd721c5c9695279c2f6b7a376ea5054d', '847a688699d2f3c64f9dadc10ba373a468b04d1d'] has final_sha256 False`. W/6527/BRIEF.md sha256 `56773d8b997152c8287b268218cc193d13d45af948a4c4791a730c38e56fc8b9`.
- (b) Compared last (evidence/check14b.txt): `whole_561.json … rows equal True`, `map_561.json … rows equal True`, `whole_head.json … rows equal True`, `map_head.json … rows equal True`, `plus_head.json … rows equal True` (compared on kind, T, length, stripped length, rows spanned, class, underlying and `m_files`; for the `+` lines the location is left out because the two runs name the piped input differently); mine-only and maker-only 0 each. My 2(g) lists equal the maker's section 7 per path (2(g)); `files-changed.md rows parsed 24; mine 24; equal True; diffs []`. No difference.
- (c) `git -C "$H" show 81b5ad5d2:tools/door.py | grep -n …` → `167:MAX_DIFF_BYTES = 800_000` and `177:MANIFEST_PREFIXES = ("evidence/captures/",)`. D = `366067` (2(h)). REC banner reports, names and sizes only: `find "$REC" -name 'DOOR-*banner*' -type f | wc -l` → `59`; at REC's top level → `34`; the largest by `stat` is `DOOR-MB1-banner-5126.md` at `37765` bytes; the newest large one, `DOOR-ENGINE-banner-r3-6557.md`, is `36405` bytes (stat time 2026-10-27T19:24:24 local, UTC+05:30, i.e. 13:54:24Z), smaller. The history's five makers' FINAL.md by `wc -c`: 6340 `27764`, 6400 `34222`, 6452 `39381`, 6474 `61917`, 6491 `114133`. A = 37765 + 114133 = 151898; D + A = 517965; split_bytes = 550000, at or below 761123 and below 800000. Equal to W/6527/evidence/split-reason.toml (`split_bytes = 550_000`) and the maker's section 16. REPORTED: the banner counts are 59 and 34 now, against the maker's 57 and 32; no banner larger than 37,765 bytes has reached REC, so A and split_bytes do not move.

## 15. Clean-up of my own things, and the self-screen — done (all six containers absent, both trees removed clean, refs and main unmoved; self-screen NEW 0, in the last section)

- `date -u` → 2026-10-27T18:07:50Z
- `docker rm -f -v spine-intake-test-pg-6568` → `(nothing)` (exit 0)
- `docker rm -f -v spine-intake-test-pg-16568` → `(nothing)` (exit 0)
- `docker rm -f -v spine-intake-test-pg-26568` → `(nothing)` (exit 0)
- `docker rm -f -v spine-scratch-pg-6568` → `(nothing)` (exit 0)
- `docker rm -f -v spine-scratch-pg-16568` → `(nothing)` (exit 0)
- `docker rm -f -v spine-scratch-pg-26568` → `(nothing)` (exit 0)
- `docker ps -a --filter name=pg-6568 --format {{.Names}}` → `(nothing)` (exit 0)
- `docker ps -a --filter name=pg-16568 --format {{.Names}}` → `(nothing)` (exit 0)
- `docker ps -a --filter name=pg-26568 --format {{.Names}}` → `(nothing)` (exit 0)
- `shasum -a 256 P/packages/spine/triage/handoff.py` → `ac2d1c8e43f75d0df622ed008a126953c5755af4ddbf11ab72413759ebda431c  P/packages/spine/triage/handoff.py` (exit 0)
- `git -C P status --porcelain --untracked-files=no` → `(nothing)` (exit 0)
- `git -C P status --porcelain --untracked-files=no (gate for removal)` → `(nothing)` (exit 0)
- `git -C H worktree remove --force P` → `(nothing)` (exit 0)
- `git -C T status --porcelain --untracked-files=no` → `(nothing)` (exit 0)
- `git -C H worktree remove --force T` → `(nothing)` (exit 0)
- exists T: False · exists P: False
- `git -C H rev-parse refs/heads/claude/em1-j6-r241-6527 refs/heads/claude/j6-recut-6491 refs/heads/claude/em1-recut-6400` → `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c
561c7cec83791e53e443b8e992aafd88047548f3
2a20100d9bd7d918e98b77990eaef601019e6a22` (exit 0)
- `git -C "$H" worktree list --porcelain`, MT's block only (exit 0) → `worktree MT` / `HEAD 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` / `branch refs/heads/claude/em1-j6-r241-6527`
- own worktrees still listed: []
- `git -C H ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` (exit 0)
- captures redacted to the <HOME>/W/T/P/MT/H form: 25
- `date -u` → 2026-10-27T18:08:00Z

## BLOCKING

**B1. Check 9(i) does not hold: two hex tokens in this round's new text name no object and are not the leading part of a whole 64-hex digest on their own line.** (1) `242f9825` at E3' message line 9 (`ede9de1ae`; E3' line 9 is this round's re-worded line): 8 hex characters with digits; `git -C "$H" cat-file -t 242f9825` → `fatal: Not a valid object name 242f9825`, exit 128; the whole E3' message holds no 64-hex token (`whole 64-hex on any line: []`). It is a truncated digest: its first eight characters equal the journey-1 test's sha256 `242f9825a3b3…` that I measured in 2(i), and the doored original `2a20100d9` carried the same token on its line 9 (`lines with 242f9825: [9]` for both messages). (2) `fce046d0a14bb75f673381a3939e04f559ae0a05` at `exchange/CHECKER_CHANGES.md:2435`, one of the 25 register lines X2 re-wrote, so a `+` line of `561c7cec8..head`: `git -C "$H" cat-file -t fce046d0a14bb75f673381a3939e04f559ae0a05` → `fatal: git cat-file: could not get object info`, exit 128; `git rev-list --all --objects | grep -c '^fce046d0a'` → `0`; no ref on origin's advertised list names it; the only whole 64-hex digest on that line begins `242f9825`, so it is not that digest's leading part. The token was carried: it stands on line 2435 at `561c7cec8` and at `3824b76c4`, and not on main. Measured context only, never the line: the word "tree" occurs within 80 characters before it. The rule's two exits (names an object, or leads a whole 64-hex digest on the same line) cover neither token, so check 9 fails. What the tokens should be, or whether the rule should widen its exits, is not mine to decide: the maker's cure or a ruling on the rule's scope is for the orchestrator.

## KNOWN-ROOT

- `evals/check_landing.py` check 3 refused all eleven commits (`81b5ad5`, `3bcaec3`, `ccb430a`, `34b5a18`, `638847e`, `1725092`, `7bc5048`, `40a3927`, `ede9de1`, `e965c3f`, `feeac09`), each with the single reason `no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session`. Checks 1, 2, 4 and 5 judged and passed. This refusal alone refuses nothing.

## Advisory

- **A1. The E3' message line count is 32, not 33.**
  - Both `2a20100d9` and `ede9de1ae` hold 32 LF-terminated lines. The "33" in the brief and the maker's report counts the empty piece left after the final LF by `split`.
  - Equal on both sides, so nothing changes.
- **A2. S/ps106_561c7cec8.txt writes six rows as ranges.**
  - One of them, `test_overlay_release.py:1187-1195`, spans a nine-line docstring, of which only 1188 holds the id.
  - I took each range whole for the allowed set. Taking only the line holding the id gives the same result, because X2 changed only 1188 there.
- **A3. The note's 6/21 revert split differs from a literal-text proxy on two lines (2431, 3047).**
  - The counts agree. Details are in check 10; the doors judge which reading holds.
- **A4. The maker's revert-token count (99) differs from mine.**
  - Mine is 112 with repeats and 101 distinct, on the brief's 21 lines.
  - None is an ancestor of main, and every one is a commit. The note types no count.
- **A5. The maker's report names msgs files that are absent.**
  - Its section 23 names `msgs/x1.txt` as the source of X1's message, but W/6527/msgs/ holds only `e3-line9.txt` and `note.md`.
  - The messages are readable from the commits, and the maker's INDEX matches its disk (163/163), so nothing listed is missing.

## For the doors

- E3' line 9, the three new messages and the note: truth, completeness and wording beyond checks 5, 9 and 10. Measured for you: the revert-pattern hit at the note's line 3060 (`were`, the maker's section 11 case), and the 6/21 split question (A3).
- The 13 not-carried reasons (W/6527/evidence/not-carried-rows.md screens `FAILING HITS: 1 | by class: {'PRIOR': 1}`, line 5, length 24). The note calls all 13 files review reports, though two of them are folder READMEs.
- Decision 9's advisories, carried and not re-judged: door 6498's A1 (its two remaining sites, settings `:206` and `release.py:45`), A2 (the def-label lines 2490, 2551, 2734), A3-A6; door 6499's A1-A6; precheck 6494's A1-A4.
- J4''s message keeps `3824b76c4`'s sentence about PS-106's cells byte for byte (2(c): digest `6d16ad81f7b640a7` both sides). It is branch-only.
- Private unit numbers already in the added text (standalone groups 6300-6999 over the `+` lines of `7d9185ace..head`, counted by script, never printed): 11 groups on 6 lines, register `:2431` (2), `:2433` (2), `:3025` (2), `:3027` (2), `:3041` (2) and `packages/spine/api/console_api.py:123` (1), the locations the brief lists. My 9(b) screen covers the three messages, E3' line 9 and the note (0) and the `+` lines of `561c7cec8..head` (0). The listed lines are not among those `+` lines.
- PRIOR rows: 172 in the whole screen and 1 in the map at the head, tabled below. The two BRANCH-MESSAGE rows are E3' line 15 (length 25) and J4' line 7 (length 28), both PRIOR underneath.
- The maker's listing figures (217 and 13) and the line-3023 expectation: not reproduced (check 10).
- The maker's Linux runner variant (the read-only `.git` mount; its first launch's environmental reds are in W/6527/runs-first-launch-abandoned/): I used the same form. Without it I measured nothing, so the variant's necessity rests on the maker's evidence.
- Whether to push the branch so that commit ids resolve on origin. Related: B1's 40-hex token resolves nowhere here, and E3''s 8-hex digest prefix is not an object.
- Check 9(h), for the doors: register 2435 cites two door-report file:lines (`DOOR-EM1-ordinary-5192.md:54`, `DOOR-EM1-ordinary-r2-5192.md:7`) whose files are not in the tree. It is a carried line that X2 re-wrote.

## Could not verify

- CI's six Linux shards on the pull request. The binding result is CI's, and everything here is local evidence (macOS 3.14.3 and the local Linux 3.12.15 image).
- The 217 / 13 listing measurement (check 10). I did not re-derive the maker's method.
- What `fce046d0a14bb75f673381a3939e04f559ae0a05` was meant to name. It is not an object here, and fetching is barred.
- Whether the note's 6/21 split is a true reading of lines 2431 and 3047 (a clause-truth question).

## Slips, disclosed

1. My first 2(g) parse of `git diff -U0 34b5a1800 3bcaec32f` let X1's thirteen deletions (`+++ /dev/null`) attach to the previous path and printed `ARCHITECTURE_MAP.md … old==new False`. Cause: the J5'..X2 range includes X1. The parser now resets on each `diff --git`, and the re-run is the one reported. No conclusion was drawn from the first run.
2. My first check 9 run flagged three heuristic false positives, fixed and re-run. (d) X3's whole 40-hex ids at line ends were flagged. (h) A sentence search ran across the boundary between E3' line 9 and the next text, and then attached ruling 123 to a citation that belongs to ruling 292. (j) A file context carried over between lines. Each fix is in `scripts/check9.py`. Only the last run is reported, and the unresolved (j) numbers are explained in place.
3. My first check 10 run read the note's bullets one line too early, which gave empty lists. I fixed the index (note line k is register line 3050+k) and re-ran.
4. My sed copy of sabotage.py briefly rewrote the historical worker id in its docstring. I restored it before any run; the diff is in evidence/diff-sabotage.txt.
5. `git branch --list` prints a `+` before the head's branch because MT has it checked out. It is still the only branch listed.
6. The THE_HANDOFF §8 read was skimmed at main's index rows and §3.17-3.19. It was not read whole.
7. Of the runners the brief named for copying, runner.py, sabotage.py, shards.py, cleanup.py, index.py and S/reghead.py are copies re-pointed as described (diffs under evidence/diff-*.txt). tsx.js extends tsprint.js with the token diff and the comment-line map. table.py is my own rewrite for this brief's columns, not a copy (evidence/diff-table.txt shows the difference). No logic of the measured checks came from the maker's scripts.
8. The runner logs record start and end from `date -u`, one call per event. The `wall` of each module is the difference between them, not a separate measurement.

## Wall time of each step

Start 17:18:02Z. Checks 0-1 and the lane launch by 17:20:33Z. Web suite 17:20:50Z-17:21:41Z. TS proofs and P-READY 17:24:34Z. Static checks 2-11 and 14 ran between 17:21Z and 17:47:07Z (the `date -u` read after the last of them). The four whole and map screens of check 8 took 18.0 s, 4.5 s, 8.3 s and 4.3 s by the instrument's own `seconds` field, and the 26 file-mode and in-memory runs 3.7 s to 5.7 s (min and max of the `seconds` field over their json). Lane times are in the table. Lane B ran 17:20:29Z-17:43:56Z, lane C 17:20:31Z-17:44:09Z and lane A 17:20:33Z-18:06:53Z (the `runner done` lines). Clean-up and the self-screen follow in check 15.

## PRIOR rows at the head (whole screen 172, map 1; location, length, rows spanned, m_files)

| screen | location | length | rows spanned | m_files |
|---|---|---|---|---|
| whole | `exchange/CHECKER_CHANGES.md:2202` | 47 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2214` | 14 | 1 | 83 |
| whole | `exchange/CHECKER_CHANGES.md:2214` | 16 | 1 | 39 |
| whole | `exchange/CHECKER_CHANGES.md:2277` | 16 | 1 | 38 |
| whole | `exchange/CHECKER_CHANGES.md:2290` | 57 | 1 | 11 |
| whole | `exchange/CHECKER_CHANGES.md:2292` | 14 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2377` | 11 | 1 | 29 |
| whole | `exchange/CHECKER_CHANGES.md:2429` | 11 | 1 | 29 |
| whole | `exchange/CHECKER_CHANGES.md:2664` | 10 | 1 | 286 |
| whole | `exchange/CHECKER_CHANGES.md:2966` | 12 | 1 | 31 |
| whole | `packages/spine/tests/test_overlay_release.py:732` | 3 | 2 | 1837 |
| whole | `packages/spine/tests/test_overlay_release.py:1181` | 15 | 1 | 75 |
| whole | `packages/spine/tests/test_overlay_release.py:1638` | 19 | 1 | 10 |
| whole | `packages/spine/tests/test_overlay_release.py:1838` | 15 | 1 | 1 |
| whole | `web/src/console/Holds.tsx:397` | 15 | 1 | 11 |
| whole | `exchange/CHECKER_CHANGES.md:2202` | 49 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2202` | 24 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2202` | 25 | 1 | 41 |
| whole | `exchange/CHECKER_CHANGES.md:2204` | 24 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2206` | 31 | 1 | 23 |
| whole | `exchange/CHECKER_CHANGES.md:2218` | 25 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2218` | 25 | 1 | 18 |
| whole | `exchange/CHECKER_CHANGES.md:2222` | 24 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2224` | 30 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2241` | 26 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2241` | 43 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2242` | 37 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2244` | 67 | 1 | 28 |
| whole | `exchange/CHECKER_CHANGES.md:2247` | 42 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2247` | 32 | 1 | 5 |
| whole | `exchange/CHECKER_CHANGES.md:2247` | 27 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2248` | 32 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:2248` | 57 | 1 | 11 |
| whole | `exchange/CHECKER_CHANGES.md:2250` | 25 | 1 | 17 |
| whole | `exchange/CHECKER_CHANGES.md:2251` | 35 | 1 | 5 |
| whole | `exchange/CHECKER_CHANGES.md:2253` | 30 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:2254` | 24 | 1 | 7 |
| whole | `exchange/CHECKER_CHANGES.md:2255` | 47 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:2255` | 34 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2262` | 31 | 1 | 23 |
| whole | `exchange/CHECKER_CHANGES.md:2273` | 28 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2274` | 58 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2274` | 26 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2280` | 26 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2284` | 25 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2290` | 57 | 1 | 11 |
| whole | `exchange/CHECKER_CHANGES.md:2291` | 67 | 1 | 28 |
| whole | `exchange/CHECKER_CHANGES.md:2306` | 24 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2325` | 38 | 1 | 5 |
| whole | `exchange/CHECKER_CHANGES.md:2329` | 25 | 1 | 15 |
| whole | `exchange/CHECKER_CHANGES.md:2329` | 24 | 1 | 8 |
| whole | `exchange/CHECKER_CHANGES.md:2340` | 25 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2346` | 31 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2374` | 35 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:2392` | 25 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2400` | 25 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2401` | 50 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2401` | 31 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2402` | 57 | 1 | 11 |
| whole | `exchange/CHECKER_CHANGES.md:2403` | 24 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2427` | 35 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:2433` | 25 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2444` | 38 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2444` | 38 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2449` | 49 | 1 | 2 |
| whole | `exchange/CHECKER_CHANGES.md:2455` | 31 | 1 | 44 |
| whole | `exchange/CHECKER_CHANGES.md:2455` | 32 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2455` | 37 | 1 | 5 |
| whole | `exchange/CHECKER_CHANGES.md:2457` | 25 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:2457` | 42 | 1 | 10 |
| whole | `exchange/CHECKER_CHANGES.md:2466` | 24 | 1 | 7 |
| whole | `exchange/CHECKER_CHANGES.md:2468` | 31 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2468` | 31 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2493` | 28 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2660` | 27 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2660` | 24 | 1 | 63 |
| whole | `exchange/CHECKER_CHANGES.md:2706` | 40 | 1 | 5 |
| whole | `exchange/CHECKER_CHANGES.md:2710` | 25 | 1 | 10 |
| whole | `exchange/CHECKER_CHANGES.md:2711` | 24 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:2711` | 24 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2715` | 24 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2726` | 25 | 1 | 6 |
| whole | `exchange/CHECKER_CHANGES.md:2728` | 26 | 1 | 7 |
| whole | `exchange/CHECKER_CHANGES.md:2729` | 24 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:2771` | 25 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:2778` | 26 | 1 | 7 |
| whole | `exchange/CHECKER_CHANGES.md:2790` | 28 | 1 | 1 |
| whole | `exchange/CHECKER_CHANGES.md:2832` | 24 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2840` | 26 | 1 | 7 |
| whole | `exchange/CHECKER_CHANGES.md:2887` | 29 | 1 | 8 |
| whole | `exchange/CHECKER_CHANGES.md:2922` | 32 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2922` | 30 | 1 | 49 |
| whole | `exchange/CHECKER_CHANGES.md:2922` | 30 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2924` | 26 | 1 | 15 |
| whole | `exchange/CHECKER_CHANGES.md:2943` | 25 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:2971` | 25 | 1 | 9 |
| whole | `exchange/CHECKER_CHANGES.md:2984` | 25 | 1 | 22 |
| whole | `exchange/CHECKER_CHANGES.md:2996` | 25 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:3003` | 39 | 1 | 3 |
| whole | `exchange/CHECKER_CHANGES.md:3003` | 29 | 1 | 8 |
| whole | `exchange/CHECKER_CHANGES.md:3019` | 25 | 1 | 4 |
| whole | `exchange/CHECKER_CHANGES.md:3037` | 29 | 1 | 8 |
| whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 25 | 1 | 12 |
| whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 28 | 1 | 10 |
| whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 28 | 1 | 10 |
| whole | `exchange/PROVISIONAL_SETTINGS.md:210` | 24 | 1 | 7 |
| whole | `packages/spine/api/console_api.py:1028` | 24 | 2 | 1 |
| whole | `packages/spine/api/console_api.py:1035` | 34 | 1 | 1 |
| whole | `packages/spine/api/console_api.py:1132` | 24 | 1 | 1 |
| whole | `packages/spine/api/console_api.py:1154` | 26 | 1 | 1 |
| whole | `packages/spine/api/console_api.py:1155` | 33 | 1 | 1 |
| whole | `packages/spine/console/holds.py:243` | 24 | 1 | 1 |
| whole | `packages/spine/escalation.py:118` | 28 | 1 | 10 |
| whole | `packages/spine/escalation.py:342` | 27 | 1 | 5 |
| whole | `packages/spine/store/fold.py:38` | 25 | 1 | 1 |
| whole | `packages/spine/store/fold.py:150` | 24 | 1 | 1 |
| whole | `packages/spine/tests/test_human_act_actor.py:165` | 24 | 1 | 1 |
| whole | `packages/spine/tests/test_human_act_actor.py:282` | 24 | 1 | 1 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:126` | 24 | 1 | 8 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:128` | 34 | 2 | 1 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:140` | 26 | 2 | 1 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:141` | 38 | 2 | 2 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:145` | 38 | 1 | 1 |
| whole | `packages/spine/tests/test_journey_1_member_reports.py:146` | 24 | 1 | 7 |
| whole | `packages/spine/tests/test_overlay_release.py:241` | 24 | 1 | 13 |
| whole | `packages/spine/tests/test_overlay_release.py:242` | 26 | 2 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:442` | 24 | 1 | 13 |
| whole | `packages/spine/tests/test_overlay_release.py:538` | 31 | 2 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:649` | 26 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:658` | 35 | 1 | 9 |
| whole | `packages/spine/tests/test_overlay_release.py:676` | 28 | 1 | 2 |
| whole | `packages/spine/tests/test_overlay_release.py:680` | 49 | 2 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:717` | 35 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:735` | 35 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:838` | 27 | 1 | 2 |
| whole | `packages/spine/tests/test_overlay_release.py:878` | 28 | 2 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:896` | 24 | 1 | 2 |
| whole | `packages/spine/tests/test_overlay_release.py:1257` | 31 | 1 | 2 |
| whole | `packages/spine/tests/test_overlay_release.py:1275` | 31 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1305` | 28 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1354` | 36 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1458` | 27 | 1 | 3 |
| whole | `packages/spine/tests/test_overlay_release.py:1685` | 32 | 1 | 66 |
| whole | `packages/spine/tests/test_overlay_release.py:1723` | 28 | 2 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1804` | 27 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1855` | 33 | 1 | 1 |
| whole | `packages/spine/tests/test_overlay_release.py:1857` | 25 | 1 | 3 |
| whole | `packages/spine/triage/handoff.py:857` | 25 | 1 | 2 |
| whole | `packages/spine/triage/handoff.py:858` | 26 | 1 | 1 |
| whole | `packages/spine/triage/handoff.py:860` | 28 | 1 | 2 |
| whole | `packages/spine/triage/handoff.py:861` | 30 | 1 | 3 |
| whole | `packages/spine/triage/handoff.py:870` | 33 | 1 | 1 |
| whole | `packages/spine/triage/release.py:27` | 26 | 1 | 1 |
| whole | `packages/spine/triage/release.py:248` | 28 | 1 | 1 |
| whole | `packages/spine/triage/release.py:282` | 32 | 1 | 66 |
| whole | `verifier/EXPORT_FORMAT.md:590` | 24 | 1 | 1 |
| whole | `web/src/console/Holds.test.tsx:21` | 24 | 1 | 1 |
| whole | `web/src/console/Holds.test.tsx:345` | 30 | 1 | 1 |
| whole | `web/src/console/Holds.test.tsx:549` | 24 | 1 | 1 |
| whole | `web/src/console/Holds.test.tsx:556` | 45 | 2 | 1 |
| whole | `web/src/console/Holds.test.tsx:594` | 24 | 1 | 9 |
| whole | `web/src/console/Holds.test.tsx:648` | 24 | 1 | 9 |
| whole | `web/src/console/Holds.test.tsx:684` | 24 | 2 | 2 |
| whole | `web/src/console/Holds.test.tsx:698` | 33 | 1 | 1 |
| whole | `web/src/console/Holds.test.tsx:857` | 25 | 1 | 3 |
| whole | `web/src/console/Holds.test.tsx:969` | 24 | 1 | 9 |
| whole | `web/src/console/Holds.tsx:84` | 24 | 1 | 1 |
| whole | `web/src/console/Holds.tsx:102` | 29 | 1 | 1 |
| whole | `web/src/console/Holds.tsx:109` | 31 | 2 | 1 |
| whole | `web/src/console/Holds.tsx:389` | 24 | 1 | 1 |
| whole | `web/src/console/Holds.tsx:392` | 27 | 1 | 2 |
| whole | `web/src/console/Holds.tsx:746` | 25 | 1 | 3 |
| map | `ARCHITECTURE_MAP.md:104` | 26 | 1 | 1 |

## Self-screen of this report

`python3 -I -B W/6509/scripts/r241_6509.py "$H" 7d9185ace --textfile W/6568/FINAL.md --json W/6568/screen/final.json` → `FAILING HITS: 14 | by class: {'PRIOR': 14} | T1 0 T2 14 | messages 0` (exit 0). NEW rows: 0. Every row, by location, length and class:

| location | length | class |
|---|---|---|
| `FINAL.md:5` | 29 | PRIOR |
| `FINAL.md:41` | 31 | PRIOR |
| `FINAL.md:66` | 24 | PRIOR |
| `FINAL.md:80` | 34 | PRIOR |
| `FINAL.md:133` | 27 | PRIOR |
| `FINAL.md:157` | 25 | PRIOR |
| `FINAL.md:157` | 24 | PRIOR |
| `FINAL.md:166` | 27 | PRIOR |
| `FINAL.md:201` | 26 | PRIOR |
| `FINAL.md:201` | 26 | PRIOR |
| `FINAL.md:201` | 30 | PRIOR |
| `FINAL.md:216` | 24 | PRIOR |
| `FINAL.md:217` | 24 | PRIOR |
| `FINAL.md:358` | 27 | PRIOR |

The PRIOR rows are, as far as I can tell, verbatim tool output and repository paths or ids I quote; none is NEW. This section was written from the screen of the file that contains it, re-assembled until the rows stopped changing.

REFUSED
