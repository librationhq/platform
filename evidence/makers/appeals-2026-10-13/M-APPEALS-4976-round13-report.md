*Saved verbatim by the orchestrating hand from maker 4976's round-13 SubagentHandback message (the appeals' landing package under `<S>/4976/land/`, entry 36 after MB-1; one records-only branch commit `9d049f2f6`, not pushed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:24 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: the merge-tree design with MB-1's tip as the base stands for the doors to judge; the note commit stays unpushed until a door reads it; the lost round-3 report of door 5064 is restored from the transcript next session. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 2 times, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 13 (with the hand's addendum): the appeals' landing package

The package is built under `<S>/4976/land/` on AC-10's model. Door 5075's round-7 A1–A3 are taken. The addendum is applied: the unit reads as entry 36, and the round-13 note is on the branch.

On this round's stand-ins the pinned window does what the brief asks:
- **(a)** refuses on 659efeedd (no 0131);
- **(b)** refuses on the brief's stand-in, because MB-1's ledger rows are absent;
- **(b) with `SKIP_LEDGER=1`** proves the rest and prints the ledger red;
- **a second stand-in with MB-1 landed** passes in full, with `test_capability_ledger` green on the merged tree.

Nothing is pushed. There was no fetch and no `gh` write, and nothing was written in H. `<S>` = `/private/tmp/claude-501/<HOME>-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

## State
- **Opened** 21:17:52 IST: W at `edc2b102a94e9041dbf7a6d5182f474402f7fb09`, porcelain 0, 0 containers named 4976.
- **Closed** 22:22:46 IST: W at `9d049f2f6b686cd5b13730629a3b6f7eb94cc283` (`claude/appeals-recut-4976`), porcelain 0 (`--ignored` included), 0 containers. W's local `origin/claude/appeals-recut-4976` still reads `edc2b102a`.
- **Built on:** `edc2b102a`, fully doored (5063 and 5064, round 9).

## The one branch commit (the addendum asked for it)
- `9d049f2f6`, "records: entry 33's round-13 note — the landing number read as 36, MB-1 landing first".
  - It touches `exchange/CHECKER_CHANGES.md` only, +8 −0. `edc2b102a`'s register is a byte-prefix of the new one (`cmp`).
  - The person-data guard over the 8 added lines: `line hits 0`, joined `[]`, no "@".
- **Not pushed.** The round-13 brief says nothing pushed, and the addendum did not lift that. **The landing clone must hold this commit**, so the push (a backup push of the same branch) is your word.
- **Doors 5063 and 5064 signed `edc2b102a`. Neither has read this note.** Whether a door reads it is your call.

## Package files (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| `free-tree-window-appeals.sh` (full `5bef2aafeb8d3c55410098616aa4b705eb1261649a75f2cc58b6426652293541`) | 399 | 37053 | `5bef2aafeb8d3c55` |
| `resolve_4976_r13.py` | 162 | 8292 | `11cf170e54ebcc3f` |
| `land-msg-appeals.txt` (3 placeholders) | 71 | 20199 | `5c210cf53b153f61` |
| `banner-appeals.txt` (1 placeholder) | 1 | 4947 | `f37c704752cb318f` |
| `log-entry-landing-appeals.txt` | 6 | 2939 | `fba33a2231845c97` |
| `README-doors-appeals.md` | 36 | 5815 | `c7af4d2e7946d77d` |
| `README-makers-appeals.md` | 26 | 2700 | `c411d3b45f900fc8` |
| helper `pin_4976.py` | 14 | 723 | `6b6e75659a03033b` |
| helper `fill_4976.py` | 10 | 619 | `ddf303fbafe98dad` |
| helper `wrapcheck_4976.py` | 16 | 918 | `512ca4622f264fa6` |
| helper `derive_4976.py` | 24 | 2297 | `f56f201988835996` |
| helper `sums_4976.py` | 14 | 900 | `165f7895beb7d077` |
| helper `edit_r13b.py` | 10 | 522 | `aaddbdcd081c733a` |
| control script `controls/control_resolver.py` | 38 | 2786 | `0d27c70ce78e6a5f` |
| test copy `harness/free-tree-window-appeals.realrun.sh` | 399 | 37068 | `cf95112daa5a3520` |
| test copy `controls/window-sabotage-damper.sh` | 400 | 37271 | `50dfd14d42e70d3b` |

- `SUMS-appeals.txt` lists all 16 (sha256/16 `88ad28d5a9dd6650`).
- The window pins the six texts and the resolver by full sha256, and the 8 fixed carried records.
- `fill_4976.py <base9> <banner-door basename> <r13 basename> <out>` fills a copy of the message.

**The hand's run, once the base is the main of its turn:**
`EXPECT_BASE=<9-hex main> LANDMSG=<filled copy> BANNER_DOOR=<the banner door's path under exchange/session-2026-10-11-claude/> MAKER_R13=exchange/session-2026-10-11-claude/appeals/M-APPEALS-4976-round13-report.md bash <S>/4976/land/free-tree-window-appeals.sh <clone>`

`DRY_RUN=1` first. The clone must hold `9d049f2f6` and `db89321a7`.

## Decisions for you

**1. The merge is not `git merge --no-commit … merge --quit`.** It is `git merge-tree --merge-base=db89321a7 HEAD <tip>`, read into the index with `read-tree -m -u`; no merge state is left.
- MB-1's landing applies `db89321a7` as one change, so main does not hold it as an ancestor. A plain merge then uses base `a2eed0dfb`.
- On my stand-in of that base it **conflicts in 8 files**: the three, plus `api/app.py`, `api/receipt_door.py`, journey 1, `test_member_door.py` and `web/src/ReportPage.tsx`. That is resolver control c15, and the first `merge-tree` preview.
- With `db89321a7` as the base, only the three conflict. For those five files, main's blob equals `db89321a7`'s and the tip's differs (measured on SB: "main==MB-1 tip: yes / tip!=MB-1 tip: yes" for each). So the appeals' side lands with no conflict.
- This is the addendum's "your resolver takes the appeals' side", reached without a hunk to resolve. The window header, the message, the banner, the entry, the README and the branch note all say so.
- MB-1's staged package (`<S>/mb1-land/probe`, read-only) holds its code files at exactly `db89321a7`'s blobs. Nine checked: `same` for each, and 19 of its evidence files are the same too.
- **I recommend keeping this.** The alternative is a plain merge with five more "take the tip" resolutions, which would merge to the same bytes.

**2. Trailers.** I copied the hand's from RULINGS-1's message: `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3` and `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`, in §4.9's order. Please confirm.

**3. Figures.** The brief's "+9,862" is `a2eed0dfb..051965c62` (numstat; door 5064's guard count). The texts give both, each defined:
- the tip: 48 files, 26 added and 22 modified, **+9,947 −221**;
- what this commit carries over `db89321a7`: **27 files (5 added, 22 modified), +4,342 −102**;
- the 85 lines between are the round-12 and round-13 notes (77 and 8);
- the commit count is 105: MB-1's 23 and maker 4976's 82.

## The window
- **Inputs:** `EXPECT_BASE`, `LANDMSG`, `BANNER_DOOR`, `MAKER_R13`. There is no `ANCHOR`; setting one refuses.

**Refusals, in order:**
- `SKIP_LEDGER` set without `DRY_RUN`.
- Input shape. Banner door present and ending SAFE. Basename collisions. The 8 fixed records at their pinned sha256. The four verdict reports end SAFE.
- Text and resolver pins. Placeholders. The message equals its pin modulo its three fills, each present once.
- On main; HEAD = `EXPECT_BASE`.
- **The origin, anchored on real runs:**
  - exactly one `remote.origin.url`, matching `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`;
  - `git ls-remote --get-url origin` must still match that pattern (a rewrite to GitHub's other form of the same repository passes);
  - every `git remote get-url --push --all origin` must match too. This takes AC-10's doors' round-8 push-URL finding (5074's A-r8-1, 5075's A2).
  - Under `DRY_RUN` only, a `url.<base>.insteadOf` stand-in is admitted and printed.
- Remote main = `EXPECT_BASE`. Porcelain clean. No merge state. No open PR.
- Tip and `db89321a7` present. `a2eed0dfb` is an ancestor of main. `db89321a7` is an ancestor of the tip. The tip is not on main.
- Last migration 0131. STAGING-1's entry heading once (the exact line from `fcffe8192`, "## 32 (provisional) · 2026-10-12 — every staged event is kept: …"). No `## 36`. No evidence directories yet.
- The rulings file at `475970897b525c61…`, and rule 36 over 22 cites (listed under Facts).
- **The ledger condition on the base, defined by the bytes:**
  - MB-1's 203-line register addition (`db89321a7` over `a2eed0dfb`) stands once;
  - its five headings (`## 32a` … `## 32e`, read from `claude/mb1-recut-5080` at `db89321a7`) stand once each;
  - main's `exchange/CAPABILITY_LEDGER.md` holds no `route:GET /api/reports/{report_id}`.

**Then the build:**
- `merge-tree` (the conflicted set must be exactly the three), `read-tree`, the resolver, `git add`, `archmap --check`.
- **The resolver asserts each hunk's drop** (door 5075's A1), and refuses any conflict outside the three:
  - the register: HEAD's side whole; the tip's addition over the merge base whole, up to its own joining blank line; MB-1's 203 lines once;
  - the map: HEAD's side, then regenerated; every dropped line must be a count or Total line, and every migration row is kept;
  - the contract: per key, the side that moved it; a dropped line carries the base's digest; a key both sides moved refuses.
- **The carry** of 12 records: 6 fixed door files (5063 and 5064, rounds 8 and 9, and both round-9 reads), the banner door's report, and the doors README; then rounds 11 and 12, `MAKER_R13`, and the makers README. Each is `cmp`-equal. The READMEs' placeholders are filled.
- **The verification:**
  - the tip's blob for every file only the appeals changed;
  - for files both sides changed, the clean merge carries both patches (added and removed line multisets, both directions);
  - the staged set exact; the working tree equals the index; no SEALED path;
  - the register byte-prefixed, its tail the tip's addition, MB-1's lines once;
  - **one ALWAYS assertion whose literal = measured = main's corpus count (112)**;
  - contiguity 0001–0132;
  - L6: no `0132` key, `_WEAKENING` finds `[]` in 0132, and `.get(version, [])` is in the source;
  - `check_source` PASS;
  - the person-data guard, a receipt-shape scan and a digest-claim-line scan over every carried file.
- **The ledger test:** `test_capability_ledger` runs in a `checkout-index` copy of the index, with the walled paths excluded. Red refuses; under `DRY_RUN SKIP_LEDGER` it prints.
- The banner goes directly under the Now anchor, insertion-only, wrapped to 78, no "@". The six-line entry is append-only. Then the read-back and residue.
- An EXIT trap removes every temporary directory.

## Facts, verified from the bytes
**Ruling 252** is at `exchange/RULINGS_2026-10-11.md:73` and is dated 2026-10-11. Its option label "Yes: the minimal appeals path in Phase 1" is in the basis.

**Rule-36 cites (22):**

| file | lines and rulings |
|---|---|
| `RULINGS_2026-10-11.md` | :73 (252), :5 (235), :9 (236), :49 (246) |
| `RULINGS_2026-10-13.md` | :21 (265), :51 (276), :7 (259), :11 (261), :17 (263), :27 (267) |
| `RULINGS_2026-09-12.md` | :262 (13) |
| `RULINGS_2026-09-30.md` | :27 (125), :154 (144), :174 (147), :464 (198), :15 (123) |
| `RULINGS_2026-09-24.md` | :305 (69), :78 (64), :989 (89) |
| `RULINGS_2026-09-25.md` | :8 (101) |
| `STANDING_AUTHORITY.md` | :143 (rule 36), :158 (rule 38) |

- Each opens as cited on main at `659efeedd`; the 10-13 lines are from the pinned file in H.
- Rulings 125 and 267 are added beyond the brief's list: the texts and the register cite them.

**Quotes:** 20 door quotes and 6 code-docstring quotes in the texts were checked present verbatim in their sources (`failures: []`).

**Appeals tests:** test_appeals holds 42 tests.

## Runs (the pinned window, after PR #329 closed at 22:21:00)
- **(a)** clone at `659efeedd`: exit 1, "REFUSE: main's last migration is 0129, not 0131, so 0132 is not this landing's number".
- **(b)** SA = STAGING-1's probe `86aa496fb` + the rulings file (`6ce902a62`): exit 1, "REFUSE: MB-1's ledger rows are not on this base (MB-1's register lines 0 times in main's register; ledger rows moved: 0)".
- **(b) `DRY_RUN=1 SKIP_LEDGER=1`:** exit 0.
  - "merge: git merge-tree --merge-base=a2eed0dfb HEAD 9d049f2f6 -> tree 690ebd66d093, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md tools/stranger_sources.json"
  - "branch side over a2eed0dfb: 48 files: 43 at the tip's blob, 2 clean merges, 3 resolved"
  - "test_migrations.py: one ALWAYS assertion, its literal 112 = measured 112 over 132 migrations (0001-0132, contiguous) = main's 112 (0132 adds none)"
  - "check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c"
  - "staged: 60 paths = 48 branch-side + 12 carried records"
  - "DRY RUN, SKIP_LEDGER: test_capability_ledger is RED on the merged tree, and a real run REFUSES here: Ran 3 tests in 0.591s FAILED (failures=1)", with door 5063's own element: "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes".
- **SB** (my addition, a stand-in with MB-1 landed): SA + `6fd0d4339` + `8dbdf4ca3`. Together they hold `db89321a7` applied as one change, the register as main's whole + MB-1's 203 lines + its 19-line integration block, MB-1's staged ledger rows, and its nine package records, copied from `<S>/mb1-land/probe` read-only. Fictional identity `probe-4976@example.edu`; never pushed. `DRY_RUN=1`: exit 0.
  - "MB-1 on the base: its 203 register lines once in main's register with its five entry headings (32a-32e, read as 35a-35e) once each, …"
  - "conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md tools/stranger_sources.json"
  - "branch side over db89321a7: 27 files: 22 at the tip's blob, 2 clean merges, 3 resolved"
  - "register: HEAD's 325080 bytes are a byte-prefix; the tail is the tip's addition over db89321a7 byte for byte (813 lines, 93613 bytes); MB-1's 203 lines once"
  - the ALWAYS line as above
  - "staged: 39 paths = 27 branch-side + 12 carried records; no sealed path"
  - "test_capability_ledger on the merged tree: Ran 3 tests in 0.602s OK"
  - "Would insert 69 banner lines + 1 blank (+70 -0) … longest line 78 chars"
  - "Would append 6 lines (+6 -0)"
- **The real run into a throwaway copy of SB** used `harness/free-tree-window-appeals.realrun.sh`, which differs from the pinned window in exactly the two origin-refusal lines (4 changed lines in `harness/window-to-harness.diff`). A real run refuses any stand-in origin by design (control c3). Exit 0:
  - "fix_plan: +70 -0   log: +6 -0"
  - "residue: 41 lines … as expected"
  - "READY — gate: …"
  - staged: "39 files changed, 5625 insertions(+), 102 deletions(-)", 17 A and 22 M; outside `evidence/`: "27 files changed, 4342 insertions(+), 102 deletions(-)".
  - The throwaway is deleted.
- **Texts as written:**
  - `check_landing.py --message`: exit 0, one line, opening "founder 2026-10-11 · ruling 252".
  - `git interpret-trailers --parse`: "Landing-Basis Claude-Session Co-Authored-By" for both the template and the filled copy.
  - Person data: message `['email']` whole, `[]` without its Co-Authored-By line, "@" on line 71 only; banner as inserted `[]` (69 lines, no "@"); entry `[]` (6 newlines, no "@"); both filled READMEs `[]` with no placeholder left.
  - The wrap check passes for 7 banner-door name lengths.
- **The 8 fixed records** each returned `[]` from the guard, with 0 receipt-shaped strings and 0 digest-claim lines.

## Controls (all exit 1, on the final pinned window unless named)
- c0, while #329 was open: "REFUSE: a PR is open".
- c1: "REFUSE: HEAD 8dbdf4ca3 != 6ce902a62".
- c2: "REFUSE: the report does not end SAFE: …DOOR-APPEALS-a-r6-5063.md".
- c3, a real run behind insteadOf: "REFUSE: git rewrites origin to <S>/4976/land/sb-remote.git (a url.<base>.insteadOf), which is not the GitHub remote".
- c4, a local path: "REFUSE: origin is not the GitHub remote: <S>/4976/land/sb-remote.git".
- c5a and c5b, look-alikes `https://evil.example.com/github.com/librationhq/platform.git` and `…platform.git.example.com`: "REFUSE: origin is not the GitHub remote: …". These are under `DRY_RUN`, where AC-10's round-8 unanchored regex would have passed the first.
- c6a, a pushurl mirror on a real run: "REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git".
- c6b, pushInsteadOf: same refusal, naming the local path.
- c7: "REFUSE: SKIP_LEDGER is a dry-run switch only".
- c8: "REFUSE: there is no ANCHOR input; the ALWAYS count is measured (door 5075's A2)".
- c9, one word changed: "REFUSE: the message differs from the pinned bytes beyond its three fills".
- c10, the unfilled template: "REFUSE: placeholder left in the entry or the message".
- c11, `MAKER_R13` = the round-12 report: "REFUSE: M-APPEALS-4976-round12-report.md would overwrite a carried file".
- c16, via `controls/window-sabotage-damper.sh` (one added line that puts the tip's `test_damper.py` in the index): "REFUSE: packages/spine/tests/test_damper.py: the clean merge does not carry both sides' patches line for line".

**Resolver bite controls** (`control_resolver.py`, fresh SB clones, merge base `db89321a7`):
- baseline: exit 0;
- c12a, a HEAD line cut from the register hunk: "…would drop a HEAD line";
- c12b, a tip line cut: "…the hunk's tip side is not the tip's addition…";
- c13, a migration row only in a hunk: "…migration rows lost…";
- c14, a journey-3 digest moved on both sides: "both sides moved …test_journey_3_recipient_guided.py";
- c15, merge base `a2eed0dfb` on SB: 8 conflicted, "conflicts outside the three files: ['packages/spine/api/app.py', …]".
- **Not established:** the resolver's "MB-1's lines twice" guard is defence in depth and was not reached by its own control.

## Not done as briefed, and why
- **`merge --no-commit`/`merge --quit`:** replaced by merge-tree, as Decision 1.
- **The real run** used a two-line test copy; a pinned real run must refuse a stand-in origin.
- **I added stand-in SB.** The brief's stand-in has no MB-1, so it can prove only the `a2eed0dfb` path.
  - SB approximates MB-1's landing from MB-1's own staging at `659efeedd`. R-1 is on neither stand-in.
  - MB-1's real landed bytes, its integration block and R-1's files are **not established**. The window refuses on any difference (the conflict set, the register lines, the headings, the patch multisets, the ledger).
  - My first SB lacked MB-1's nine records, and its ledger read red on "J-1.interrupted: evidence `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` is not a tracked file". That was a stand-in gap, cured by adding those records.
- **Module runs:** the only module run was test_capability_ledger. It ran inside the window, and twice by hand on SB's base to diagnose the stand-in.

## For you (findings)
- **Door 5064's own report on the unit's round 3 (REFUSED, B1 and B2) is lost.** It was saved as `appeals/DOOR-APPEALS-b-r3-5064.md` (STATE line 731), and that name now holds its later SAFE round over 5a. It is the same overwrite as door 5063's, which was restored. I found no restored copy. The texts cite 5064's next report, "Both of my round-1 blocking findings are cured". Restoring it from its transcript is the cure.
- **Walled files in scratch checkouts.** The scratch checkouts (SA, SB, ma, and the window's dry clone) contain the tree's 43 walled-path files, counted by name, as AC-10's design does. None was opened; the ledger copy excludes them.

## Slips, disclosed
- One zsh `$c:path` modifier slip, corrected with `"${c}:…"`.
- One `echo ======` rejected by zsh.
- **One `cd "$H"` in a command chain** (a shasum loop on absolute paths; no effect on results).
- The resolver's first cut bound `key` before assignment; dry run (b) caught it, and it is fixed and re-pinned.
- The banner's wrap failed twice on lines opening with a number; both were reworded.
- I read MB-1's and AC-10's scratch packages read-only. I ran `gh pr list` and `gh pr view` reads only.

## Revert
- **The branch:** `git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert 9d049f2f6`. It is a records-only commit, and nothing else changed in W.
- **The package:** scratch files under `<S>/4976/land/` only.

## Branch
- **Pushed:** none this round.
- **Local tip:** `9d049f2f6b686cd5b13730629a3b6f7eb94cc283`.
- **Origin backup:** remains `edc2b102a` (W's local remote-tracking ref).
