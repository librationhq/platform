*Saved verbatim by the orchestrating hand from maker 5100's round-9 SubagentHandback message (STAGING-1's landing package: door 5121's round-2 A1 — the STATE-file guard, the door's two lines, placed after the clone's HEAD check — A3 and A4 taken; the message, the makers README and the window re-pinned; dry run (b), the real run into a throwaway, the pin-off and STATE controls; the branch untouched at fcffe8192; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:42 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Door 5121's round 3 reads next; its carried report must read rounds 8 and 9 both, as the README's new phrase says.*

MAKER 5100, STAGING-1, maker round 9: three of banner door 5121's door-round-2 advisories taken (A1, A3, A4). Every item in the brief is done; nothing was left undone.

**Starting point.**
- Door 5121's round-2 report (DOOR-STAGING1-banner-r2-5121.md, 243 lines, last line SAFE) was read whole.
- The branch is untouched: claude/staging1-5100 stays at fcffe81928e499c6b5470d91c9d5baca1af05ab2, and W's `--ignored` porcelain is 0.
- Round 8's seven package files are kept byte for byte under <S>/5100/land/round8/: 04b029f8, abe88889, da5eecee, b28ef226, 36745fab, 364217c4, 9bfff67e.

**Walls kept.** Nothing pushed, no fetch, no `gh` writes, nothing written in H, no module run, no container (0 named 5100), no `cd` in a chain.

**Clock** (local system clock, `date`): 02:36:49 to 02:40:02 IST, 2026-10-14. That ends before R-1's gate window closes at about 02:45. The only load on this host was git and the window's checks.

## Files changed (all in <S>/5100/land/)

| file | lines r8 → r9 | bytes r8 → r9 | sha256 (16 hex) |
|---|---|---|---|
| land-msg-staging1.txt | 62 → 63 | 11900 → 12268 | 55dfeac33709485f |
| README-makers-staging1.md | 27 → 27 | 3358 → 3462 | d7db33212555db77 |
| free-tree-window-staging1.sh | 311 → 316 | 29413 → 30011 | 6f609f8b33b35db5 |
| SUMS-staging1.txt | 32 → 32 | 3067 → 3067 | cb57453eb210c17b |

These are unchanged: the banner (04b029f8aff82656), the entry (b28ef22625df2403), the doors README (36745fab572ffa98), the resolver (a304b044a5b7cf35) and all seven fixed records.

## Each change, before → after

**(3) A4 — the message's "Advisories, taken or left:" list (lines 51 and 52).**
- Before, line 51: "- door 5102's door-round-5 A1 is answered by landing the merged state, never the tip alone."
- After, line 51: "- door 5102's door-round-5 A1 is answered by landing the merged state, never the tip alone;"
- Added as line 52: "- banner door 5121's door-round-1 A1 to A9 were taken in maker round 8, and its two notes left: the header's cite of item 52 (the batch file goes to the next records landing) and the maker-round-7 report's :58 (append-only); its door-round-2 A1, A3 and A4 are taken in maker round 9, its A2 is taken by the hand for the next records landing, and its A5 is the hand's."

**(2) A3 — the makers README, line 5.**
- Before: "…and the reports of maker 5100, who built STAGING-1 on `claude/staging1-5100`, for its last three maker rounds:"
- After: "…and the reports of maker 5100, who built STAGING-1 on `claude/staging1-5100`, for maker rounds 5 to 7 (maker rounds 8 and 9 changed only these texts and the window, and the banner door's carried report reads them):"
- One condition: "reads them" is true only if the banner door's round 3, the report that will be carried, reads round 8's changes as well as round 9's. Its round-2 report read round 8 change by change, but that report is not the one carried.

**(1) A1 — the window.** The door's two lines are byte for byte as it wrote them.
- **`$X` needed no adjustment.** It is already the window's own variable for the directory: line 52 reads `X=exchange/session-2026-10-11-claude`.
- **Where the lines sit.** They are right after the `HEAD == EXPECT_BASE` check, after `cd "$D"`, not literally beside the FOLD-ROLE-1 check at :79.
  - That check reads H's file before `cd "$D"`. There, `git show HEAD:` would read whatever repository the shell sits in, not the landing clone.
  - Here, HEAD has just been verified as EXPECT_BASE.
- **Same in dry and real runs.** No DRY_RUN branch precedes the lines, and both control runs below refuse.
- **Safe under `set -euo pipefail`.**
  - `$(git show … 2>/dev/null || true)` cannot fail.
  - `! grep -q …` is a negated pipeline, which errexit ignores, so the `||` branch runs when, and only when, the string is found.

The window diff (r9-window.diff, against round8/):
```
@@ -11,6 +11,7 @@
 # anchored. Maker round 8 took banner door 5121's A1 (the push-URL check, as the door measured it), A6 and A9.
+# Maker round 9 took its door-round-2 A1: main's STATE-2026-10-11.md at the base must not yet carry FOLD-ROLE-1.
@@ -42,9 +43,9 @@
-PIN_MSG=da5eecee8bb9c91d5c6d25c47ca58d8275eab4217b7da4727e64a98e0e20a026   # the message with its three placeholders
+PIN_MSG=55dfeac33709485f7775136492621b4241308161d4019ec293e55a9f55deda4e   # the message with its three placeholders
-PIN_README_MAKERS=364217c439e1708a35e011d96f9a80d6f9ba588353c76af3350f71e2c65e8ecf
+PIN_README_MAKERS=d7db33212555db77fa372996d391457b95ef84b8e480a641f911682740983325
@@ -99,6 +100,10 @@
 [ "$(git rev-parse --short=9 HEAD)" = "$EXPECT_BASE" ] || { echo "REFUSE: HEAD $(git rev-parse --short=9 HEAD) != $EXPECT_BASE"; exit 1; }
+# FOLD-ROLE-1 at the base (banner door 5121's door-round-2 A1, its two lines as it wrote them; beside the check of H's
+# line above, here because HEAD must be the clone's): the message says main's copy of that file predates the line
+STATE_HEAD="$(git show "HEAD:$X/STATE-2026-10-11.md" 2>/dev/null || true)"
+! grep -q -F 'FOLD-ROLE-1' <<< "$STATE_HEAD" || { echo "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false"; exit 1; }
```

**Re-pins.**
- PIN_MSG: da5eecee… → 55dfeac33709485f7775136492621b4241308161d4019ec293e55a9f55deda4e.
- PIN_README_MAKERS: 364217c4… → d7db33212555db77fa372996d391457b95ef84b8e480a641f911682740983325.
- PIN_BANNER, PIN_LOGENTRY, PIN_README_DOORS, PIN_RESOLVER and PIN_RULINGS13 are unchanged; the re-pin script printed "(unchanged)" for the first four.
- SUMS lines changed:
  - the header now reads "round 9";
  - land-msg-staging1.txt is 55dfeac3…;
  - README-makers-staging1.md is d7db3321…;
  - free-tree-window-staging1.sh is 6f609f8b33b35db541b58a905438a5cce191735e5d100da7cdba5eef88d83e5c;
  - the 14 branch-side rows and the 7 fixed-record rows are unchanged.

## Runs (captures in <S>/5100/land/dryrun/)

**`bash -n free-tree-window-staging1.sh`** → "bash -n exit 0".

**Dry run (b)** on probe-b (base 1b983a141) → "window exit 0".
- Inputs: msg-b refilled from the new message; BANNER_DOOR = exchange/session-2026-10-11-claude/DOOR-STAGING1-banner-r2-5121.md, which exists, ends SAFE and is 31 characters like r3; MAKER_R7 = M-STAGING-1-5100-round8-report.md, which exists in H.
- It passed the new STATE check (main's 427-line copy has no FOLD-ROLE-1).
- Lines include:
  - "  rule 36: 11 cited lines open as cited, on main at this base; ruling 262 carries the basis's words";
  - "  test_migrations.py: one ALWAYS assertion, stripped), 112, — measured 112 over 131 migrations (0001–0131)";
  - "  carried: evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-r2-5121.md  b3b78e5529862e17  pii []";
  - "  carried: evidence/makers/staging-1-2026-10-13/M-STAGING-1-5100-round8-report.md  4951620bc7e1cf59  pii []";
  - "  staged: 25 paths = 14 branch-side + 11 carried records; the working tree equals the index";
  - "DRY RUN — nothing written. Would insert 54 banner lines + 1 blank (+55 -0) at fix_plan.md line 19…";
  - "  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no at-sign; person-data [] for the banner and the entry".

**Real run** into a fresh `--shared` throwaway of probe-b (origin set to the GitHub URL, insteadOf pointing at stand-b) → "window exit 0".
- Lines include:
  - "banner inserted directly under the Now anchor (54 lines, longest 78); the entry appended to the log";
  - "  fix_plan: +55 -0   log: +6 -0   (removed must be 0)";
  - "  residue: 27 lines (the staged branch-side files and carried records + fix_plan + log), as expected".
- Captures: staged-numstat 25 lines, evidence-staged 11, residue 27; inserted.diff has 0 removed lines.
- The throwaway is deleted ("present: exit 1 (1 = gone)").

**Pin-off control** ("drive 82 refusals" → "83" in a copy of msg-b) → "exit 1", "REFUSE: the message differs from the pinned bytes beyond its three fills".

**The new STATE control.**
- Setup: a `--shared` clone of probe-b. One scratch commit, 862151c41, appends one line carrying "FOLD-ROLE-1" to exchange/session-2026-10-11-claude/STATE-2026-10-11.md (fictional committer, example.edu; never pushed). `grep -c -F FOLD-ROLE-1` on HEAD's copy gave 1. msg-c is msg-b with the base 862151c41.
- DRY_RUN=1 → "exit 1", "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false". That is the door's string verbatim.
- The same run without DRY_RUN gives the identical "exit 1" and refusal; the clone's porcelain stayed 0.
- The control clone is deleted ("present: exit 1 (1 = gone)").

**The hand's banner-door name, DOOR-STAGING1-banner-r3-5121.md (31 characters).**
- The window's own regex line and overwrite `case` line, extracted verbatim by python into dryrun/r3-name-check.sh → "PASS: regex and overwrite list admit DOOR-STAGING1-banner-r3-5121.md (31 chars)", exit 0.
- The wrap, using the window's fill and bad-line rule → "wrap with DOOR-STAGING1-banner-r3-5121.md: 54 lines, longest 78, bad []".

**`check_landing.py --message`** (the throwaway's evals/, on msg-b) → "check_landing exit 0". It prints "founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …".

**`git interpret-trailers --parse < msg-b.txt > trailers.txt`** → "interpret-trailers exit 0"; three keys: Landing-Basis, Claude-Session, Co-Authored-By.

**pii over the changed texts** (probe-b's packages/spine/pii.py):

| text | sha256 (16 hex) | raw | net | at-signs |
|---|---|---|---|---|
| message | 55dfeac33709485f | ['email'] | [] | 1 (the trailer) |
| makers README | d7db33212555db77 | [] | [] | 0 |
| filled msg-b | e2f3d7fbfc15ab36 | ['email'] | [] | 1 |

**SUMS** is rewritten; its own sha256 is cb57453eb210c17bf2d9efd9c28adc41f1502b7953bbdb75b55ab6f324a0844b.

**End state.**
- probe-a and probe-b porcelain are 0.
- No dry.* directory is left.
- W is at fcffe8192.

## Not done, and why

Nothing in the brief was left undone. Door 5121's door-round-2 A2 (the batch file goes to the next records landing) and A5 (the hand's policy question) are the hand's, as its decision note says. No maker action was owed on either.

## Disclosures

- **Window placement.** The two lines sit after `cd "$D"`, not textually beside the :79 FOLD-ROLE-1 check, for the reason given above. Their comment says so.
- **A scratch file removed.** I deleted one scratch file of my own after reading it: dryrun/ctl-state-file.txt, the control's STATE copy, whose `grep -c` gave 1.
- **The `-S` hint** in the round-2 report was not used.
- **The trailer.** The message's Co-Authored-By trailer (Claude Fable 5.1, for the hand's commit) is unchanged. I made no commit on the branch.

## Revert

`cp -p <S>/5100/land/round8/* <S>/5100/land/` restores round 8's seven files byte for byte.

## Branch

Nothing was pushed. claude/staging1-5100 stays at fcffe81928e499c6b5470d91c9d5baca1af05ab2, pushed in an earlier round. Origin was not re-read, because there was no fetch.

Door 5121's round 3 reads next.
