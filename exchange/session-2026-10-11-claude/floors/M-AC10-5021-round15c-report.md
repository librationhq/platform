*Saved verbatim by the orchestrating hand from maker 5021's round-15c SubagentHandback message (AC-10's ninth cut, the advisory round: door 5128's A1–A6 and A8 taken, A7 left and named; door 5128's round 1 carried as the thirtieth fixed row; the carry 33 = 25 + 8; the wrap 126 lines; the dry run exit 0 on a fresh shared clone of the fresh GitHub clone; the two pin-offs and the new README-placeholder control refusing; one partial write restored and disclosed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:12 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand verified the eight package shas against this report before door 5128's round 2 was briefed.*

MAKER 5021 — AC-10 round 15c: door 5128's A1–A6 and A8 taken, A7 left; its round 1 carried as the thirtieth fixed row

Done. All seven taken advisories are applied and A7 is named as left. Door 5128's round 1 is carried as a fixed row, so `CARRY_FIXED` goes from 29 to 30 and the carried total from 32 to 33 (25 under doors, 8 under makers).
- **Wrap:** 126 lines, longest 78, `bad 0`, for both the `DOOR-AC10-banner-r2-5128.md` fill and the stand-in fill.
- **Dry run:** on a fresh `-b main` shared clone of `<L>/clone2` it exits 0 with the real `gh`.
- **Controls:** both pin-offs and the new A8 control refuse.
- **Checks:** `check_landing.py` exits 0, `interpret-trailers --parse` finds the three trailers, the guard returns net `[]` on the five texts and the 30 fixed rows, and every new quoted span is verbatim.

Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch did not move.

Clock: 09:01:59 to 09:10:27 IST, 2026-10-14, by `date`.
Abbreviations: `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.

## Kept, and state
- `<L>/round15b/` holds the five texts, the window, SUMS, `filled/` and `dryrun15b/`.
- **Door 5128's round 1** (`<F>/DOOR-AC10-banner-5128.md`): 297 lines, last line `SAFE`, sha256 `cdc0d8863cbdcb7ea5b0ecbbd2510f2f0f5e747cf36b04e02294f2153ced11e3`. Main's guard gives raw `[]` and net `[]`, and the account-name count is 0.
- **`<L>/clone2`:** `main` = HEAD = `89416c7b7`, origin `https://github.com/librationhq/platform.git`, tip `commit`, porcelain (`--ignored`) 0 before and after.
- **The branch:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0.

## Source lines, pasted (`sed -n` / `grep -n`)
**`DOOR-AC10-banner-5128.md`**, its advisories:
```
253:- **A1. The CI door's A3 and A6 are quoted by their first sentence, not by the whole line the brief names.**
258:- **A2. §4.8b, completeness of the taken/left sentence.**
263:- **A3. Makers README `:32` names "13b and 14b among them" but not 15b.**
266:- **A4. Doors README `:3`'s not-carried list is complete for reports but not for every cited record.**
269:- **A5. "refuses to stage" (doors README `:62`, makers README `:37`) is looser than the window's order.**
273:- **A6. Doors README table: "PR #331: the eighth cut landed as `9e5482f05`".**
276:- **A7. The window's `BANNER_DOOR` pattern admits a path outside `floors/` (`(floors/)?`).**
279:- **A8. No control exercises the doors README's placeholder refusal (`:110`) or its fill-and-map refusals (`:225-229`).**
```

**`grep -n '^- \*\*A[12]\.' floors/DOOR-AC10-banner-r4-5120.md`:**
```
153:- **A1. The two choices this door left, now said in the texts, stand on the hand's word.**
157:- **A2. The doors README has no banner-door row.** That is the hand's decision, and the shape round 2 signed. The banner and the message carry this door's reports by path as files not on main.
```

**The CI door's lines, quoted whole after the label:**
```
93:- **A2.** Door 5120's refusal headings and its round-4 signature: **could not judge.**
96:- **A3.** Banner, message and log: "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`." This is stated unconditionally, but the code is narrower:
105:- **A6.** The banner, the log and the evidence directories are dated 2026-10-13. The commit date was not supplied, and today is 2026-10-14. Could not judge.
```

**Records door 5127:** `356:- **A7. Small notes on the record.**`

**The founder batch:**
- H's `FOUNDER-BATCH-2026-10-11.md:355` is `### 50 — AC-10 round 2: one DRAFT word to seat, two provisional numbers for your weekly batch (06:53 IST, 2026-10-12)`.
- `git -C <L>/clone2 show main:exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md | wc -l` gives `200`.
- Piped into `grep -c '^### '`, it gives `0`.

## Each change, before → after
The edit is `<L>/edit_r15c.py` (104 lines, sha16 `4e0456c79fe50945`). It reads every quoted line from its file at runtime and asserts the expected text.

**A1: the CI door's A3 and A6 quoted as whole lines** (banner, message bullets, doors README).
- A3:
  - Before: “Banner, message and log: "a row still ambiguous … `outcome_unknown`."”
  - After: “Banner, message and log: "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`." This is stated unconditionally, but the code is narrower:”
- A6:
  - Before: “The banner, the log and the evidence directories are dated 2026-10-13.”
  - After: “The banner, the log and the evidence directories are dated 2026-10-13. The commit date was not supplied, and today is 2026-10-14. Could not judge.”

**A2: §4.8b's sentence completed.** In the banner it reads:
- "Of their advisories, records door 5127's A2, A4 and A5 are taken, and its “A7. Small notes on the record.” is taken in its SUMS note and otherwise left: … ; the CI door's A1 is taken by the same re-issue 8b; its A2, “**could not judge.**”, is left, and door 5120's four reports are carried; and its A3, “…narrower:”, its A4, …, its A5, …, and its A6, “…Could not judge.”, are left. Of banner door 5128's round-one advisories, A1 to A6 and A8 are taken in this cut, and its “A7. The window's `BANNER_DOOR` pattern admits a path outside `floors/` (`(floors/)?`).” is left."
- **Door 5120's round 4.** The banner's 5120 paragraph gains "; round four's “A1. The two choices this door left, now said in the texts, stand on the hand's word.” is left, and its “A2. The doors README has no banner-door row.” is answered by the doors README's banner-door row."
- **Door 5128's round 1, named in the banner.** After "the banner door's report on this cut is `__BANNER_DOOR__`, carried at run time" it adds "; that door, door 5128, was SAFE in its round one (`DOOR-AC10-banner-5128.md`, carried under `evidence/doors/ac10-2026-10-13/`) on this cut as maker 5021's rounds fifteen and 15b cut it."
  - I named it by its carried basename, as door 5120's reports are named, not by its `floors/` path.
- **Door 5128's round 1, named in the message, line 45:** "That door, door 5128, was SAFE in its round 1 (DOOR-AC10-banner-5128.md, carried under evidence/doors/ac10-2026-10-13/) on this cut as maker 5021's rounds 15 and 15b cut it."
- **The message's advisories list.** Each change is a bullet:
  - its “A7. Small notes on the record.” is taken in its SUMS note, where the package's SUMS file lists the filled message, and otherwise left;
  - its A2, “**could not judge.**”, is left, and door 5120's four reports are carried;
  - the A3 and A6 bullets now carry the whole lines;
  - new: banner door 5120's round-4 “A1. …” is left;
  - new: its round-4 “A2. The doors README has no banner-door row.” is answered by the doors README's banner-door row;
  - new: seven bullets, banner door 5128's round-1 “A1. …” through “A6. …” and “A8. …”, each is taken;
  - new: its “A7. The window's `BANNER_DOOR` pattern admits a path outside `floors/` (`(floors/)?`).” is left.
- **The doors README's #331 bullet** carries the same completed sentence in its own register, with the 5128 and 5120 round-4 sentences after it.

**A3: makers README `:32`.**
- Before: "rounds 10 to 15, 13b and 14b among them"
- After: "rounds 10 to 15, 13b, 14b, 15b and 15c among them"

**A4: the uncarried records.**
- **Message `:76`.**
  - Before: "…is the founder's, batch item 50."
  - After: "…is the founder's, batch item 50 (exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md:355, a line main's copy of that file predates — main's copy is 200 lines and holds no item 50)."
  - The path is plain, the message's register.
- **Doors README `:3`.** The not-carried list gains "; the founder-batch line the message cites, and the package's SUMS file, a scratch file not on main". Its "twenty-three reports" becomes "twenty-four", and "door 5128's round 1" joins the split.
- **The banner's `:1729` cite.**
  - Before: "(batch item 9, `…STATE-2026-10-11.md:1729`), because"
  - After: "(batch item 9, a line main's copy of that file predates, `…STATE-2026-10-11.md:1729`), because"
  - **The order is changed on purpose.** I placed the note before the path. With the note after the path, every variant I tried wrapped with a line opening "> 5074 in `…`": 108 of 108 variants failed. The long path resets the wrap, so only the text after it moves later lines. With the note before the path, the text after the path is round 15b's, and the wrap holds.
- **The entry's `:1729` cite** gains the same note, after its path, since the entry is not wrapped: "…:1729`, a line main's copy of that file predates; HARDENER-1 holds 32)".
  - This goes beyond "the banner's" in the brief; I made it for consistency between the two texts.

**A5: the guard sentence in both READMEs.**
- Before: "The window asks the same guard of every carried file[, the banner door's report among them,] and refuses to stage one that returns anything once that address is set aside."
- After (doors): "The window stages every carried file and then asks the same guard of each, the banner door's report among them; if one returns anything once that address is set aside, it refuses before READY."
- The makers README reads the same without the banner clause.
- This matches the window's order: `git add` at `:242`, the guard at `:303–306`, `READY` at `:352`.

**A6: the PR #331 wording in the doors README.**
- The table cell, before: "PR #331: the eighth cut landed as `9e5482f05`". After: "PR #331: the eighth cut's gate commit `9e5482f05`, closed unmerged".
- `:55`, before: "…read that closed PR's commit, `9e5482f05`." After: "…read the eighth cut's gate commit, `9e5482f05`, closed unmerged."

**The counts, re-derived** (now 30 fixed rows = 16 + 4 + 2 + 1 + 7):
- **Message.**
  - "twenty-three reports and README.md" becomes "twenty-four reports and README.md", with "door 5128's round 1 (DOOR-AC10-banner-5128.md)" added to the list.
  - "these thirty-two (twenty-three reports …)" becomes "these thirty-three (twenty-four reports and a README in the doors directory, seven reports and a README in the makers directory)".
- **Doors README.**
  - "the twenty-two pinned reports" becomes "the twenty-three pinned reports".
  - The guard sentence becomes "twenty-two of the twenty-three pinned reports (the code doors' sixteen, door 5120's four, PR #331's two and door 5128's round 1)".
  - The table gains `| \`DOOR-AC10-banner-5128.md\` | banner door 5128, round 1 | the ninth cut, as rounds 15 and 15b cut it | SAFE | \`cdc0d8863cbdcb7e\` |`.
- **Entry:** "door 5128's round 1" is added to the carried list.
- **Banner:** `DOOR-AC10-banner-r2-5128.md` appears 0 times. Neither does any of the other four texts name it.

**A8:** the control below.

## The window diff (round 15b → 15c; the file goes from 350 to 352 lines)
```
@@ -3,8 +3,8 @@  (header: the carried set names door 5128's round 1)
+# two refusals, door 5128's round 1, the maker's reports of rounds 3 to 9 and, at run time, the banner door's report on
+# this cut, each directory with its README) — …
@@ -16,6 +16,7 @@
+# Round 15c (banner door 5128's round 1, SAFE on the ninth cut): that report carried as a fixed row (29 -> 30).
@@ -36,11 +37,11 @@
+PIN_BANNER=edc11266eaa2731fda33ae94b81dba84f21160806106ebe5c0b3713629bd64d2
+PIN_LOGENTRY=03f78a5f19e41799c4d1bcfa86930f1079529382fec06456603f50f9bf5d88db
+PIN_MSG=d4032b7e1a50515d3ca28fc96c3ae2f65b24d88bbd919e943ea6a68632b46fa9
+PIN_README_DOORS=3e61a717f24c2580285f7e96593652e13de4313858712bd16aabdd5974a64a41
+PIN_README_MAKERS=b8492eee4af0d720e96947a0d064df4e21d43710d5d57f83673600a91b2f5837
@@ -69,6 +70,7 @@
+cdc0d8863cbdcb7ea5b0ecbbd2510f2f0f5e747cf36b04e02294f2153ced11e3 $F/DOOR-AC10-banner-5128.md $ED SAFE
@@ -259,7 +261,7 @@
-if (…) != (32, 24, 8): refuse(… not 32 (24 + 8) …)
+if (…) != (33, 25, 8): refuse(… not 33 (25 + 8) …)
@@ -304,7 +306,7 @@
-… 22 fixed reports, the banner door's and the README …
+… 23 fixed reports, the banner door's and the README …
```
- `bash -n` exits 0.
- No other window line changed. The early refusals, the R-1 refusal and the run-time carry are unchanged.
- Saved at `<L>/dryrun15c/free-tree-window-ac10.sh.r15b-to-r15c.diff`, beside the five text diffs.

## The dry run (`<L>/dryrun15c/dry-run-89416c7b7.txt`)
- **Setup.** `git clone -q --shared -b main <L>/clone2 <L>/dry15c`: HEAD `89416c7b7`, `ls-remote origin` main `89416c7b7`, porcelain 0.
- **The banner input** is the stand-in `exchange/session-2026-10-11-claude/floors/DOOR-AC2-a-r4-5058.md`. It ends SAFE, the banner names it 0 times, and no fixed row holds it (`grep` 0).
- **Result:** `window exit 0`, 217 lines. The open-PR read with the real `gh` passed silently, which means 0 open PRs.
- **Diff against round 15b's dry run**, with the banner's `+> ` lines left out:
```
1,2c1,2   origin/push: <S>/5021/land/clone → <S>/5021/land/clone2 (each "a real run would REFUSE it"; the throwaway's origin is local)
50a51
>   carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-banner-5128.md  cdc0d8863cbdcb7e  pii []  ends SAFE
57c58    doors README  c6072581d9cad4c9 → c347f976648d08a2 (the filled copy)
65,67c66,68
>   carried: evidence/makers/ac10-2026-10-13/README.md  b8492eee4af0d720  pii []
>   staged: 52 paths = 19 branch-side + 33 carried records (25 under evidence/doors/ac10-2026-10-13: 23 fixed reports, the banner door's and the README; 8 under evidence/makers/ac10-2026-10-13: 7 reports and the README); the working tree equals the index
>   banner inserted … (126 lines + 1 blank, longest 78; …)
70,72c71,73
>   fix_plan: +127 -0   log: +6 -0   (removed must be 0)
>   residue: 54 lines (…), as expected
>   inserted bytes: fix_plan.md block sha256 2d9eb4b16f36208e, log entry sha256 18af7bf9c036854a
74c75, 77c78 (@@ -18,0 +19,127 @@), 194c207 (index lines), 201c214 and 203c216 (the entry's two paragraphs)
```
- Every other line equals round 15b's: rule 36's 17 cites, the resolver's 1/1/4, archmap, 16 "= tip's blob", the register prefix, "110 over 130", "65 keys", the doors README fill, the run-time carry, and the other 30 carried lines.
- **Cleanup.** The throwaway showed porcelain (`--ignored`) 0 and was deleted with `rm -rf`, exit 0. No `dry.*` or `readme-doors-filled.*` file is left.

## Controls (`<L>/dryrun15c/`)
1. **Round 15b's window against the 15c texts:** exit 1, `REFUSE: the banner is not the pinned bytes`.
2. **Round 15b's filled message against the 15c window:** exit 1, `REFUSE: the message differs from the pinned bytes beyond its base sha`.
3. **The new A8 control.**
   - Setup: an H_DRY-independent copy of the package at `<S>/5021/r15c/pkg`. The doors README's run-time row has `__BANNER_SHA16__` twice (`| SAFE | \`__BANNER_SHA16__\` \`__BANNER_SHA16__\` |`), giving sha16 `6ac57fccf66d4351`.
   - The window copy differs from the window in exactly two lines: `L="$S/5021/r15c/pkg"` and `PIN_README_DOORS=6ac57fccf66d4351…`. `bash -n` exits 0.
   - Result: `c3 exit 1`, and its only output line is `REFUSE: the doors README's placeholders are not __BANNER_NAME__ and __BANNER_SHA16__, once each`. That is the placeholder check at the window's `:112`, `:110` in 15b's numbering.
   - The clone stayed at porcelain 0, and no temp file was left. The copy was deleted after.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry15c>/evals/check_landing.py --message <L>/dryrun15c/land-msg-ac10.filled-89416c7b7.txt` uses main's bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10…".
- **`git interpret-trailers --parse`**, run unpiped, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The message is 97 lines and its last blank line is 94.
- **The guard** (main's `pii.py`):
  - banner with the `DOOR-AC10-banner-r2-5128.md` fill and with the stand-in fill: raw [] net [];
  - message: raw `['email']`, net [];
  - entry, doors README and makers README: [];
  - the 30 fixed rows: net [] for all 30. Raw is non-empty only for `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md`, the trailer address.
- **Wrap:** "126 lines, longest 78, bad 0" for both fills.
- **New quoted spans,** each a substring of its pasted source line:
  - **banner:** 6 new spans; 2 removed, the old first-sentence quotes of CI A3 and A6. The new ones are `banner-r4-5120:153`, `:157`; `records-5127:356`; `CI:96`, `CI:105`; `banner-5128:276`.
  - **message:** 13 new spans; the same 2 removed. They are the six above plus `banner-5128:253`, `:258`, `:263`, `:266`, `:269`, `:273` and `:279`.
  - **doors README:** 6 new spans; the same 2 removed.
  - The entry and the makers README gain no spans.

## Files (in `<L>`): sha256, lines and bytes
| file | sha256 | lines | bytes |
|---|---|---|---|
| `land-msg-ac10.txt` = `filled/` | `d4032b7e1a50515d3ca28fc96c3ae2f65b24d88bbd919e943ea6a68632b46fa9` | 97 | 20934 |
| `banner-ac10.txt` = `filled/` | `edc11266eaa2731fda33ae94b81dba84f21160806106ebe5c0b3713629bd64d2` | 1 | 9058 |
| `log-entry-landing-ac10.txt` | `03f78a5f19e41799c4d1bcfa86930f1079529382fec06456603f50f9bf5d88db` | 6 | 3418 |
| `README-doors-ac10.md` = `filled/` | `3e61a717f24c2580285f7e96593652e13de4313858712bd16aabdd5974a64a41` | 63 | 11737 |
| `README-makers-ac10.md` = `filled/` | `b8492eee4af0d720e96947a0d064df4e21d43710d5d57f83673600a91b2f5837` | 37 | 5018 |
| `free-tree-window-ac10.sh` | `fe8fc111395bebe70575507ff8a8b124565aaa212d69e15da0200b76f70e9091` | 352 | 33208 |
| `SUMS-ac10.txt` | `6288ac3602523e86ed397efe7ef641216f3bcb7b2bc5e7b52847d27607fd8459` | 62 | 9989 |
| `dryrun15c/land-msg-ac10.filled-89416c7b7.txt` (the hand's `LANDMSG`) | `b47ee0a4f52f752c46136a5481129c5d4ccb5c3975301398b3c3cc7b5f6425d2` | 97 | 20931 |

- **Filled copies.** `cmp` of each `filled/` copy against its template gives 0.
- **SUMS.**
  - The header now reads "rounds 15, 15b and 15c" and "thirty fixed records".
  - It has 61 rows: 19 branch, 30 carried, 7 package and 5 filled.
  - The one new carried row is `DOOR-AC10-banner-5128.md`. No branch row or earlier carried row moved.
  - The window's row and the `LANDMSG` row each appear once.

## Disclosed
- **A partial write, restored.** My first run of `edit_r15c.py` stopped on the doors README: two of its replacements overlapped. The banner, message and entry had already been written. I restored all five texts from `round15b/` (`cmp` 0), merged the two replacements in the script, and re-ran it whole.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- `cp -p <L>/round15b/{banner-ac10.txt,land-msg-ac10.txt,log-entry-landing-ac10.txt,README-doors-ac10.md,README-makers-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/`
- `cp -p <L>/round15b/filled/* <L>/filled/`
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
