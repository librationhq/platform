*Saved verbatim by the orchestrating hand from door 5128's round-1 SubagentHandback message (the fresh banner door under ruling 237 on AC-10's ninth cut, maker 5021's rounds 15 and 15b: SAFE, BLOCKING none, eight advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:00 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand takes A1–A6 and A8 in a text-only round 15c before the window runs, read by this door's round 2 under §4.8b; this report is then carried as a fixed row and round 2's is the window's input.*

# DOOR 5128: the banner door on AC-10's landing package (ninth cut, maker 5021 rounds 15 and 15b)

**Verdict: SAFE.** The ninth cut cures the B1 that records door 5127 and the CI door raised on PR #331. The doors README's line 3 is now true against the window's carry. Every "carried under" and "not on main" statement in the five texts matches `CARRY_FIXED` and the run-time carry. 32 = 24 + 8 holds everywhere it appears. The #331 sentence copies both refusals' headings verbatim. Every fact I checked in the five texts holds against the bytes. I found nothing blocking and record eight advisories.

Fresh door under ruling 237: I built none of AC-10 or its package and had read none of it before. Report-only, worker 5128.

**Path shorthand:**
- `<H>`: the hand's worktree.
- `<W>`: AC-10's worktree (`claude/ac10-crash-5021`).
- `<S>`: the session scratchpad.
- `<L>`: `<S>/5021/land`.
- `<F>`: `<H>/exchange/session-2026-10-11-claude/floors`.

## State

- **Clock** (`TZ=Asia/Kolkata date`): opened Wed Oct 14 08:33:53 IST 2026; closed Wed Oct 14 08:58:28 IST 2026.
- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. I cannot see the run's effort level.
- **`<H>` at open:** HEAD `e7f4fa7b459ad9564909247edbfc01305f04c114`, `status --porcelain` 0 lines.
- **`<H>` at close:** HEAD `d21a1719d`, porcelain 0.
  - It moved only by the hand's nine records commits (`git diff --numstat e7f4fa7b4 536c53990`, then `536c53990 d21a1719d`): the cost ledger, other units' maker reports, J6's door report, and ten lines appended to the state file.
  - None of them touches `<F>`'s AC-10 files.
  - The state file's `:1729`, `:1826`, `:1830` and `:1834` are unchanged. The appended notes do not move the R-1 hold.
  - At close, all 29 carried sources and the eight package files still equal their pins.
- **`<W>`, at open and close:** HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain (`--ignored`) 0.
- **`<L>/clone2`, at open and close:** `main` and HEAD `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`, porcelain (`--ignored`) 0.
- **`<L>/clone`:** I read only its `refs/heads/main` (`89416c7b7`) and one `merge-base --is-ancestor`. Its HEAD is `9e5482f05` and its porcelain (`--ignored`) is 25, the same as maker round 15b reports.
- **GitHub, read with `gh`:**
  - `gh api repos/librationhq/platform/branches/main -q .commit.sha` gives `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`.
  - `gh pr list --state open --json number -q length` gives `0`.
  - PR #331 reads `CLOSED merged=null closed=2026-10-14T02:36:30Z head=9e5482f0512676bfd35d00d8d2f0b510792a6b5e`. Its one review is `libration-door[bot]|CHANGES_REQUESTED|2026-10-14T00:27:56Z|9e5482f05…`.
  - Its check runs: ten `completed|success`, and `the door (libration-door)|completed|failure`.
- **What I ran:** no window run, no module run (no test, no `-m`), no fetch, no `ls-remote`, no `gh` write, no container.
  - I loaded main's `pii.py` (blob `f1fca34e`, the same blob at the tip) and ran `evals/check_landing.py --message` from `<L>/clone2` with `python3 -I -B`. `<L>/clone2` stayed at porcelain 0.
  - Every status read used `--no-optional-locks`. No chain had a `cd`.
  - My scratch was `<S>/5128/`, deleted at close (`rm -rf`, exit 0, confirmed gone).

## The bytes this report judges

Each file's sha256 equals the brief's figure and its pin in the window, at open and again at close:

| file | sha256 (16) |
|---|---|
| `free-tree-window-ac10.sh` (350 lines) | `414a54c4e0a364e1` |
| `banner-ac10.txt` | `5b8f34c438e08018` = `PIN_BANNER` |
| `land-msg-ac10.txt` | `1755034fcc0654fc` = `PIN_MSG` |
| `log-entry-landing-ac10.txt` | `7cb0d226bce9a9c0` = `PIN_LOGENTRY` |
| `README-doors-ac10.md` | `d61c190536d84141` = `PIN_README_DOORS` |
| `README-makers-ac10.md` | `93080d5c750127b2` = `PIN_README_MAKERS` |
| `SUMS-ac10.txt` | `d214b4e6255f0e1f` |
| `dryrun15b/land-msg-ac10.filled-89416c7b7.txt` (the hand's `LANDMSG`) | `b80162ce4e6fd649` |
| `<S>/5021/r6/resolve_5021.py` | `84eeedcfaabfd557` = `PIN_RESOLVER` |

## (1) The cure of #331's B1

**What the window carries.** I parsed `CARRY_FIXED` (window `:50-78`) and recomputed each source in `<F>`, sha256 and `tail -n 1`. Output: `29 rows; 22 doors; 7 makers; all ok: True`.
- The 22 door rows are the code doors' sixteen, door 5120's four, `DOOR-AC10-records-5127.md` (REFUSED) and `DOOR-CI-331-libration-door.md` (last line `RECORDS REFUSED`). The 7 maker rows are rounds 3 to 9.
- At run time the window adds `cp "$H/$BANNER_DOOR" "$WORK/$ED/$BD"` (`:217`) and the filled doors README (`:233`).
- So `evidence/doors/` gets 22 + 1 + README = 24 files, and `evidence/makers/` gets 7 + README = 8.
- `:262` refuses unless `(len(evidence), len(ev_d), len(ev_m)) == (32, 24, 8)`.
- The README tables' sixteen-hex shas and last lines equal my recomputation, row by row.

**Doors README line 3** now reads: "copies this file and twenty-three reports into the landing clone: the two code doors' sixteen, door 5120's four, the two refusals of PR #331, and, at run time, the banner door's report on this cut." 16 + 4 + 2 + 1 = 23. That matches `:214` and `:217`.

Its "Not carried, though the texts cite them" list holds part by part:
- **Door 5075's original round 8:** sha256 `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`, the figure README `:52` cites.
  - It is not in `CARRY_FIXED`.
  - The guard gives raw `['email']` and net `['email']` for it, which is the reason stated.
- **The maker's reports listed as not carried:** all are in `<F>`, and none is carried.
- **The state-note lines:** main's copy of the state file is 427 lines, so `:1729`, `:1826` and `:1834` are not on it.
- The makers README's "the seven reports" matches the 7 maker rows.

**"not on main" and "carried under", across the five texts.** I enumerated every occurrence with a script.
- **"not on main":**
  - door 5075's original round 8 (message);
  - `FLOOR-ENUMERATIONS.md` (message);
  - the maker's uncarried reports (makers README);
  - the state lines, "lines main's copy of that file predates" (banner, message, entry and doors README).
- `git -C <L>/clone2 ls-tree -r --name-only main | grep -c -e AC10 -e FLOOR-ENUMERATIONS -e ac10-2026-10-13 -e mb-1-2026-10-12 -e CODEX-CLAUDE-CLOSEOUT` gives `0`. Every "not on main" is true.
- **"carried under" / "carried at run time":** every subject is a `CARRY_FIXED` row or the run-time carry.
  - Door 5120's four by basename.
  - #331's two.
  - The code doors' sixteen, door 5075's round 8 "as its re-issue 8b".
  - Maker rounds 3 to 9.
  - "the banner door's report on this cut".
- No text still names a `floors/` path for door 5120, and no text says "a file not on main" of any carried report.

**The counts.**
- The message names "twenty-three reports and README.md" for the doors directory and "seven reports and README.md" for the makers directory. It also says "these thirty-two (twenty-three reports and a README in the doors directory, seven reports and a README in the makers directory)".
- The doors README names "twenty-three reports", "the twenty-two pinned reports" and "twenty-one of the twenty-two". The makers README names "the seven reports".
- The window has `(32, 24, 8)` at `:262`, the staged line at `:307`, and its header "(23 -> 29)".
- All agree with the carry above.

**The #331 sentence**, against `sed -n`:
- `DOOR-CI-331-libration-door.md:72` is `**B1, BLOCKING.**`. The banner and the message quote “B1, BLOCKING.”.
- `:74` is `- **Claim:** "The landing carries the reports its words cite."`. They quote “Claim: "The landing carries the reports its words cite."”, the markup stripped.
- `DOOR-AC10-records-5127.md:325` opens `**B1. \`evidence/doors/ac10-2026-10-13/README.md:3\` states something the same commit's bytes contradict: "The landing carries the reports its words cite."**`. The texts quote the bold span whole.
- Beside the two door names there is no count, scope or summary of either refusal: the hand's rule at `STATE-2026-10-11.md:1830`.
- "gate GREEN": `<L>/land-capture-ac10.txt:637` is `== RESULT: GREEN ✅ ==`, and `:677` names `pull/331`.
- "refused by the CI door `libration-door[bot]` … and closed": the review and the PR state are above.

**§4.8b's sentence** (banner, message advisories list, doors README `:15`).
- **Left, each by a verbatim span with nothing beside it:**
  - 5127's “A1. …” (`:329`), “A3. …” (`:340`) and “A6. …” (`:351`), each equal to its line's bold span.
  - The CI door's A4 (`:99`) and A5 (`:102`), each its whole line after the `- **A<n>.** ` label.
  - Its A3 (`:96`) and A6 (`:105`), each the line's first sentence whole (see A1 below).
- **Taken, each checked against the texts' own words:**
  - 5127's A2: the banner and the entry now read "numbered 33 at landing by the hand (batch item 9, `…STATE-2026-10-11.md:1729`…)".
  - 5127's A4: the banner reads "door 5075's round eight as its re-issue 8b" and the entry "door 5075's round 8 as its re-issue 8b".
  - 5127's A5: makers README `:32` names "rounds 1 and 2, and those of rounds 10 to 15, 13b and 14b among them".
  - 5127's A7 SUMS note: SUMS row 61 is the filled `LANDMSG` (`b80162ce…`).
  - The CI door's A1: the same re-issue 8b wording.
- **The CI door's A2** is quoted as “**could not judge.**” and followed by "door 5120's four reports are carried". That is true, and the could-not-judge is restated as one, not promoted (see A2 below).

## (2) The texts, sentence by sentence

- **The net diff.** `git diff --numstat a2eed0dfb dd03c699c` in `<W>` gives 19 files, `19 files changed, 2819 insertions(+), 43 deletions(-)`, 2 `A` and 17 `M`.
  - Each of the message's nineteen per-file figures equals its numstat row.
  - `rev-list --count` gives `37`.
  - The added lines of `test_workorder.py` that are not comments: `0`.
- **The unit in its own words, at the tip:**
  - The witness docstring opens "AC-10 — a worker killed at each of the five kill points, on both governed / wires, and the recovery that must follow." (one line break).
  - 0130's line 1 is `-- 0130 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE (AC-10; §5.6/B-14).`.
  - In `send.py`: `SEND_UNKNOWN_SECONDS = 60` (`:1819`), `RECONCILIATION_WINDOW = timedelta(minutes=15)` (`:1830`), `RESENDS_ON_AMBIGUITY = 1` (`:1841`), `_RESEND_GUARDS = ("delivery_resend_is_live", "delivery_resend_is_once")`, `except (CheckViolation, RaiseException)` with `_LOG.warning` for `refused` and `_LOG.error` for `refused_other`, `FOR SHARE` (`:2023`), and the two ponytail ceilings (`lookup` once per row per beat, `accepted_at` stamped at the reconcile).
  - `worker._dispatch` calls `mark_ambiguous(…, older_than_seconds=SEND_UNKNOWN_SECONDS)`.
  - In 0130: `resend_seal_immutable`; three `ENABLE ALWAYS TRIGGER` (`:315`, `:362`, `:367`); the ceilings at `:112-143` (attempt_count writable, a forged seal, a table owner or superuser).
  - `PROVISIONAL_SETTINGS.md` names PS-104 and PS-105.
  - The witness has `SEED = 20261011` and 17 `def test_` methods.
  - The DESIGN.md diff names A35.
- **Rounds 7 to 9.**
  - `git diff --numstat 436acf0de dd03c699c` gives `2 0 exchange/CHECKER_CHANGES.md` only.
  - 0130 from `\nBEGIN;` to its end is equal at `77b93485c` and `dd03c699c` (`True`).
  - The round tips `09c46cbf5 e4717859e b53f41209 f2ae64dbd b999170f4 77b93485c 436acf0de` are each an ancestor of the tip.
- **Every door account against the door's own text.**
  - `sed -n` gives the headings verbatim: banner r1 `:165`, banner r3 `:126` and `:136`, `a-r7:171`, `b-r2:134`, `b-r8b:7`, `a-5074:5` and `a-r7:5`.
  - The figures at `a-r6:109` and `b-r6:90` are 400 / 301 / 151 / 148.
  - Door 5120's reports judged the fifth to eighth cuts, as their own `:3` lines say. Their verdicts are REFUSED, SAFE, REFUSED and SAFE.
  - Door 5074's round 8 judged `436acf0de..dd03c699c` (`:3`).
- **Every quoted span.** My span script reads every curly and straight span in the five texts and looks for it in the carried reports and the tip's sources.
  - Every span matched except one: the witness's opening, which spans a line break in the docstring. I checked it by eye, as above.
  - Banner: 11 curly, 6 straight and 5 inner spans. Message: 11, 28 and 5. Entry: 1, 0 and 0. Doors README: 8, 8 and 3. Makers README: 2, 0 and 0.
- **The order sentence.**
  - `<H>` state `:1826` opens "- *(04:01 IST) **Added to his next batch — item 13, R-1's third refusal by the fresh door…". `:1834` opens "- *(04:25 IST) **R-1 IS HELD for the founder — item 13, amended a second time.**". `:1729` is item 9, with "AC-10 33". Main's copy is 427 lines.
  - `git -C <S>/r1-5/clone6 diff --cached --name-status` (HEAD `89416c7b7`) gives 11 `A` rows, all under `exchange/`, `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` among them. None is a code, register, map or contract path.
  - No later state line moves the hold.
  - "after RULINGS-1": main's tip is `89416c7b land: the rulings of 2026-10-13 join main — RULINGS-1 … (#329)`.
  - "HARDENER-1 holds 0129 and 32": `659efeed` (#327) is the last commit to touch 0129, and main's register `:727` is `## 32 (provisional) · 2026-10-12 — … 0129's …`. Its `:756` says AC-10 "moves the anchor to 108", which is the message's "had expected 108".
- **The basis line's 17 cites, on main at the base.** I printed each line from `git -C <L>/clone2 show main:<file>`. Each opens as cited:
  - `RULINGS_2026-10-11.md`: `:33` (Ruling 242) and `:5` (Ruling 235).
  - `MERGED_FLOORS_PROPOSAL.md:62`: `| **AC-10** |`.
  - `RULINGS_2026-10-13.md`: `:21` (265), `:51` (276) and `:7` (259).
  - `RULINGS_2026-09-12.md:262`: `## 13.`.
  - `RULINGS_2026-09-30.md`: `:468` (Ruling 200), `:69` (131), `:174` (147) and `:15` (123).
  - `RULINGS_2026-09-24.md`: `:390` (71), `:425` (72), `:78` (64) and `:989` (89).
  - `STANDING_AUTHORITY.md`: `:143` (36) and `:158` (38).
  - The rulings file's sha256 on main is `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
- **Rule 36.** The basis is ruling 242 (2026-10-11), the delegation is rulings 265 and 276, and the conditions are ruling 13's. Ruling 259 appears only for the number (class 7), never as the basis. Every cited file is on main at the base.
- **Ruling 241.** A search for founder-quote markers ("privilege", "Recommended", "selected", "continuation", "his words") finds none. Message `:29`'s "as the ratified floors stand" is an unquoted paraphrase of ruling 242's selected option, the landing's basis.
- **No sealed file.** None of the 19 paths is in main's `tools/session.py` `SEALED` (12 entries).

## (3) The window as code

- **The order of refusals.** Every refusal sits before the first write, which is the merge at `:200`. The order is:
  1. `H_DRY` (`:81-82`: honoured only under `DRY_RUN`; a real run refuses it).
  2. `EXPECT_BASE` and `LANDMSG`.
  3. The `BANNER_DOOR` shape, existence and last line SAFE (`:88-90`).
  4. The unchanged `floors/`-path grep (`:93`).
  5. The new basename collision (`:95-96`, `! grep -qF -- "/$BD " <<< "$CARRY_FIXED"`).
  6. The 29 pins and last lines (`:98-101`).
  7. The five pins and the resolver's.
  8. The placeholder grep over the entry, the message and the makers README (`:109`).
  9. The doors README's two placeholders, exactly once each (`:110`).
  10. The message mapped back to `PIN_MSG` (`:111-119`).
  11. The base: on main, HEAD = `EXPECT_BASE`, origin and push URLs anchored, the remote's main, a clean tree, no merge in progress, the tip and its refs, base0 an ancestor, the tip not on main, last migration 0129, no `## 33`, the `## 32a` guard (`:156`), the R-1 refusal (`:158`), no MB-1 evidence directory, no AC-10 evidence directories, the rulings pin, the 17 cites, `fix_plan` and the log untouched, 0 open PRs.
- **Each refusal binds.** The `!`, `&&` and `||` forms are exempt from `set -e` as intended. The python heredocs refuse by `sys.exit`. The while loops read here-strings, not pipes, so `exit 1` ends the script.
- **The unchanged `:93` grep is now inert for door 5120's reports.** The banner names no `floors/` path. `:96` covers every basename the banner names: I listed them, and each is a `CARRY_FIXED` row.
- **The placeholder greps, run read-only on the pinned bytes.**
  - The doors README gives `[__BANNER_NAME__ __BANNER_SHA16__ ]`, exactly the string `:110` requires.
  - The entry, the filled message and the makers README each give `0`.
  - The banner holds only `__BANNER_DOOR__`, and the message template only `__BASE_SHA__`.
- **The run-time carry and the README fill** (`:215-239`).
  - The fill requires each placeholder once, and the basename and sha16 absent from the template. It maps the filled text back to the template and checks the template against `PIN_README_DOORS`.
  - The banner door's report is then `cmp`'d against `<H>` (`:235`) and its tail checked for SAFE (`:236`).
  - The fixed rows are `cmp`'d too (`:234`), and the READMEs against their filled or pinned bytes (`:237`).
  - All of this happens before `git add` (`:240`).
- **"RECORDS REFUSED" is read whole.** `read -r sha src dir last` puts the rest of the row into `last`. The dry run prints `ends RECORDS REFUSED`, and the CI file's last bytes are `RECORDS REFUSED\n` (`od -c`).
- **The base guards, read in `<L>/clone2`:**
  - main = HEAD = `89416c7b7`;
  - `remote get-url origin` and `get-url --push --all origin` both give `https://github.com/librationhq/platform.git`, with no `url.*` rewrite and no `pushurl`;
  - the tip is a commit, `refs/remotes/origin/claude/ac10-crash-5021` = the tip, and there is no local branch ref;
  - the last migration is `0129`;
  - `^## 32a` or `^## 33[ (]` occurs 0 times;
  - the closeout file, `evidence/doors/mb-1-2026-10-12` and AC-10's two evidence directories are absent (0 above);
  - base0 is an ancestor and the tip is not on main;
  - the rulings file is at `475970897b525c61…`.

## (4) Pins, dry runs, controls, checks

- **Syntax.** `bash -n` on the window gives exit 0.
- **`filled/`.** `cmp` of each of the four `filled/` copies against its template gives 0.
- **SUMS** recomputes:
  - `60 rows {'branch': 19, 'carried': 29, 'abs': 12} mismatches 0`;
  - the branch rows are read from the tip's blobs;
  - the window's row and the `LANDMSG` row are each present once.
- **The message mapping.** The filled copy names "This landing's base is main at 89416c7b7." once, holds no placeholder, and maps back to `1755034fcc0654fc…`.
- **The dry runs,** with banner lines set aside:
  - `diff dryrun15 dryrun15b` shows only the doors README `carried:` sha, the banner count (99 → 114 lines), `fix_plan +100 → +115`, the inserted-bytes line, the index line and the hunk header.
  - `diff round14b/dryrun14b dryrun15b` adds the README fill line, the run-time carry line, the six new carried rows plus the stand-in, the README shas and `staged: 51 paths = 19 branch-side + 32 carried records (24 …; 8 …)`, and moves the counts.
  - The resolver lines (anchor 107), archmap, the 16 "= tip's blob" lines, the register prefix (196398 bytes; 246 lines), "110 … over 130 migrations", "65 keys" and "rule 36: 17 cited lines" are unchanged.
- **The ten controls,** each REFUSE line the window's own string:
  - `dryrun15/`: `## 32a` (`:156`), the 5120 r2 input (`:96`), H_DRY plus one byte (`:99`), H_DRY on a real run (`:82`), the message pin-off (`:118`), the window pin-off (`:104`), pre-RULINGS-1 (`:162`) and R-1 held (`:158`);
  - `dryrun15b/`: the message pin-off (`:118`) and the window pin-off (`:104`).
- **`check_landing.py`.** `python3 -I -B <L>/clone2/evals/check_landing.py --message <the filled copy>` gives exit 0 and prints `founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …`.
- **The trailers.** `git interpret-trailers --parse <the filled copy>` gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The session id matches my attribution instruction.
- **The guard** (main's `pii.py` `non_fictional_pii`; net means with the trailer address set aside):
  - the banner filled with this report's evidence path and wrapped: raw `[]`, net `[]`;
  - the message: raw `['email']`, net `[]`, with the trailer address once;
  - the entry: `[]`, with 6 newlines;
  - the doors README filled with this report's basename and a fictional sha16: `[]`;
  - the makers README: `[]`;
  - the 29 fixed rows: net `[]` for all. Raw is non-empty only for `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md`, each `['email']` from the one trailer address.
  - That matches doors README `:62` and makers README `:37`.
- **The wrap for my fill** (`evidence/doors/ac10-2026-10-13/` plus this report's basename), the window's `textwrap` at 78: `114 lines, longest 78, bad 0, fence-openers 0, fill count 1`.
- **This report's basename:** `grep -c` gives 0 in the banner, the message template, the filled message, the entry and both READMEs.
- **The account-name class** (counted with `grep -o`; the value is not printed):
  - `DOOR-AC10-a-5074.md` 1;
  - maker rounds 3 to 9 give 2, 2, 1, 2, 2, 1 and 1 = 11;
  - every newly carried report gives 0;
  - this matches both READMEs.

## (5) Rule 38

- **Carried in this commit:** every door and maker report the texts cite by name, line or verdict (the 22 door rows, the 7 maker rows, and this report at run time).
- **On main:** every cited ruling, `STANDING_AUTHORITY.md` and `MERGED_FLOORS_PROPOSAL.md`.
- **Cited, neither carried nor on main, and said so:**
  - door 5075's original round 8 (message `:45`, doors README `:3` and `:52`);
  - the state lines `:1826` and `:1834` (inline in all four texts);
  - `:1729` (doors README `:3` only);
  - the maker's reports of rounds 1, 2, 10 to 14b (makers README `:32`);
  - `FLOOR-ENUMERATIONS.md` (message `:59`).
- **Cited, neither carried nor on main, and not said:**
  - "batch item 50" (message `:76`). It is in `<H>`'s `FOUNDER-BATCH-2026-10-11.md` at its `### 50 —` heading. Main's copy has 200 lines and no item 50: it has no `### ` heading, and its three lines holding "50" are other text.
  - "the package's SUMS file" (named as the cure of 5127's A7), a scratch file.
  - Neither is a door or maker report (see A4).

## BLOCKING

**None.**

## Advisory

- **A1. The CI door's A3 and A6 are quoted by their first sentence, not by the whole line the brief names.**
  - Each quoted span is verbatim, and the full report is carried in the same commit.
  - A3 drops "This is stated unconditionally, but the code is narrower:".
  - A6 drops "The commit date was not supplied, and today is 2026-10-14. Could not judge.". A reader sees the A6 span without its could-not-judge.
  - The hand decides whether to extend the spans. Nothing stated is false.
- **A2. §4.8b, completeness of the taken/left sentence.**
  - The CI door's A2 is labelled neither taken nor left. Its stated cure ("door 5120's four reports are carried") is true, and the could-not-judge stays one.
  - 5127's A7 holds four other notes that are not named: "37 commits by maker 5021" rests on the branch, not the commit author; the account-name class; the eleven check runs against §4.5's ten; the brief's size.
  - Door 5120's round-4 A1 and A2 are not named. A1 restates choices already named as left, and A2 (no banner-door row) is answered by the new row.
  - §4.8b's "and why" is absent for each left finding, by the brief's "nothing beside it".
- **A3. Makers README `:32` names "13b and 14b among them" but not 15b.**
  - `M-AC10-5021-round15b-report.md` is in `<F>` and is neither carried nor on main.
  - "rounds 10 to 15" can be read to include it, so the line is not false. But it repeats the incompleteness 5127's A5 named.
- **A4. Doors README `:3`'s not-carried list is complete for reports but not for every cited record.**
  - "batch item 50" and the package's SUMS file (see item 5) fall outside its three classes and are not said to be off main.
  - The banner cites `:1729` without the inline note it gives `:1826` and `:1834` in the same sentence.
- **A5. "refuses to stage" (doors README `:62`, makers README `:37`) is looser than the window's order.**
  - `git add` runs at `:240`, and the guard refuses at `:300-306`.
  - No such file reaches the gate's commit, because the window stops before READY. But in the real clone it would already be in the index.
  - These words stood in the eighth cut.
- **A6. Doors README table: "PR #331: the eighth cut landed as `9e5482f05`".**
  - That commit is not on main: `merge-base --is-ancestor 9e5482f05 main` in `<L>/clone` exits 1, and the PR is CLOSED with `mergedAt` null.
  - The README's `:55` ("that closed PR's commit") and the campaign's own use of "landing" for the gate's commit make the row readable. This is wording only.
- **A7. The window's `BANNER_DOOR` pattern admits a path outside `floors/` (`(floors/)?`).**
  - Both READMEs and the message say each copy equals the file of the same name "saved at `exchange/session-2026-10-11-claude/floors/`".
  - The brief fixes this run's input under `floors/`, so the statement holds for this run.
- **A8. No control exercises the doors README's placeholder refusal (`:110`) or its fill-and-map refusals (`:225-229`).**
  - I read the logic and ran the `:110` grep on the pinned bytes. It yields exactly the required string.
  - A refusal control would make those refusals witnessed rather than read.

## Could not verify

- **The real window run, the gate and CI** in `<L>/clone2`. I read its state, refs and remotes, not a run.
  - I used `gh` for the remote's main and the open-PR count, not the window's `ls-remote`.
  - The records door and the merge are outside this report.
- **This report as the hand saves it.**
  - Before handing it back, I ran main's guard on its text: raw `[]`.
  - It contains no email-shaped string, no home-directory or scratchpad path, no account name, and not its own basename.
  - Its last line is `SAFE`. The window will check that, its `cmp` and its guard result at run time.
- **Hold-close paraphrase inside the six newly carried reports,** beyond name scans. Walled-path names appear as names only: banner r2 `:63` and `:65`, 5127 `:49`, the CI door `:24`, `:116` and `:120`.
  - The CI door's `:120` records a could-not-judge on founder-lane floor words in two test files. That is a code-door and disclosure question, not one I judged.
- **The code's behaviour.** No module was run. The floor-table figures are as the door reports print them, and the code doors signed the code.
- **The run's effort level.**

SAFE
