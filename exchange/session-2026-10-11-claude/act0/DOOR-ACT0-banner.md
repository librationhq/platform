*Saved verbatim by the orchestrating hand from worker 4924's SubagentHandback message (round 1; the harness refuses sub-agent report writes); extracted from the task transcript at 08:42:52 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

## BANNER DOOR 4924 — code landing ACT-0 (`claude/act0-product-4870` at `8e4aaed7c` over `a2eed0dfb`)

I wrote none of the texts. Scratch: `scratchpad/4924/`. I wrote nothing in any worktree, fetched nothing, pushed nothing, and ran neither the window nor the gate. Python 3.14.3.

**What holds up.**
- **The eight commits and their subjects** match `git log --oneline a2eed0dfb..8e4aaed7c`. There are no merges.
- **Numstat and shortstat** match: `6 files changed, 738 insertions(+), 18 deletions(-)`.
- **The SEALED list** is 12 entries, parsed with `ast` from `tools/session.py` at the tip. Its intersection with the six paths is empty.
- **stranger_sources.json:** the diff stat prints nothing.
- **Test files:** the only `-` lines under `packages/spine/tests/` are the two `---` headers. `test_terminal_organ.py` has one hunk (`@@ -1649,4 +1649,81 @@`), which adds new methods only.
- **The witness** is 25999 B, sha `32163f196525d504…`, at both 150d47a78 and 8e4aaed7c (`diff --quiet` exit 0).
- **Every code quotation** matches the bytes at 8e4aaed7c, including `enclosure.py:1, :3-5, :24-27, :44-46` and `worker.py:1613-1617`.
- **The cited worker lines** carry what the message says: `worker.py:1527-1534, 1569, 1681, 1654-1661`.
- **Door and maker citations:** every one listed in the brief is verbatim at its line, except those in B2.
- **The seven copies:** each original's sha matches the header's. The replacement counts match. After applying the substitutions and dropping the two header lines, every copy is byte-equal to its original. All seven match `PAYLOAD-SHAS.txt` (script `4924/copies.py`, "ALL OK").
- **pii.py over the texts:** the only hit is the commit trailer, land-msg :45. The banner and the log entry are clean. None of the three texts holds a `/Users/` or scratchpad path.
- **Trailers:** `git interpret-trailers --parse` returns all three.

**Run (a): `8e4aaed7c` changes comments and docstrings only.** I stripped docstrings and compared `ast.dump` (`4924/ast_eq.py`):
```
EQUAL 8e4aaed7c-parent-enclosure.py 8e4aaed7c-enclosure.py  exit=0
EQUAL 8e4aaed7c-parent-worker.py 8e4aaed7c-worker.py        exit=0
```
a9294a148 gives EQUAL for both files too. The self-test on f2cabc3a3's `worker.py` gives `DIFFERS`, exit=1.

**Run (b): the person-data tests over a tree holding the copies.** I used a `git archive a2eed0dfb` export, removed `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/` without opening them (no `*DOSSIER*`, `ANSWERS*` or `.env` was present), added the seven copies, then ran `git init` and `git add -A`.
- `test_fictional_register test_pii`: `Ran 31 tests in 32.151s` / `OK`, exit=0.
- Sabotage check: I appended the attribution address to one copy. `FAILED (failures=1)`, exit=1. The copy was then restored (`cmp` 0).
- With the tip's six paths overlaid: `Ran 31 tests in 32.312s` / `OK`, exit=0.

## BLOCKING

**B1. The deadlock limit drops the doors' hedges (§3.17).** land-msg :25 says "Two processes on one campus and one card can deadlock, and nothing enforces one campus per process (-b:105-111; -c:173)". The banner :1 says "can deadlock across two processes on one card". The doors were more careful:
- Door 4881: "I found nothing that enforces it" (DOOR-ACT0-b:107).
- Door 4894, under **Could not verify**: "Whether two processes per campus is a supported deployment shape: not established, and nothing I found enforces "one campus per process"" (-c:173).
- Door 4881's own could-not-verify: "The real performer `_intent` was not driven end to end; I reproduced its lock order in raw SQL…" Whether the preconditions arise in real flows "is not established", and so is "Whether two workers per campus is a supported deployment shape" (-b:143-144).

All of these are dropped.

Cure for the message: "The terminal takes the campus row before the card row, the reverse of the handoff performer's `_intent`. Door 4881 reproduced `_intent`'s lock order in raw SQL and saw PostgreSQL abort either side (X1, X5; -b:36-40, :108). It did not drive `_intent` end to end, and whether the cycle's preconditions arise in real flows is not established (-b:143). Neither door found anything that enforces one campus per process, and whether two processes per campus is a supported shape is not established (-b:107, :144; -c:173)."

Cure for the banner: "…is the reverse of the handoff performer's, and a reproduction showed it can deadlock across two processes on one card; whether that arises in real flows is not established".

**B2. A finding no door made is credited to the doors, and the line count is wrong.** Under "Limits the doors and makers named", land-msg :30 cites "(-a:141; -b:86-93)" for `test_activation_enclosure.py:1` saying "all native behavior is UNRUN". Those report lines cover only :322-323. A grep for `UNRUN` over all seven reports finds nothing. The investigator's draft says "No door flagged it" (INV-ACT0-landing-draft.md:128). Also, "Two lines" is :1 plus :322-323, which is three lines in two places; the banner repeats "two lines".

Cure: "Three lines of the accepted witness are stale and stay as accepted, because the witness lands byte for byte. :322-323 describe the witness inaccurately (-a:141; -b:86-93). :1 says "all native behavior is UNRUN"; no door flagged it, and the hand found it. A dated correction record beside the file is owed, not an edit." In the banner, "two lines" becomes "three lines".

**B3. Door 4920's refusal is left out.** land-msg :17 says "disclosure door 4920 scanned the copies in two rounds, the second after that third replacement". The log :4 says "scanned twice by disclosure door 4920". The second round's own words are "**None.** B1 from scan 3 is cured." (DOOR-R2-restore-point-disclosure.md:356). So the first round carried a blocking item, and the M-ACT0-2 copy headers cite "disclosure door 4920's B1". Leaving out a door's refusal is what the R-2 banner door refused.

The record itself is also incomplete. The note at :334 says "Scans 3 and 4 appended", but only "# Scan 4" follows (:336-364). Scan 3's text appears in no file I read.

Cure for the message: "Disclosure door 4920's first scan of the copies refused on one blocking item: the attribution address quoted in the three maker copies, outside `evidence/` (its B1). Its second scan, after the third replacement, found B1 cured and returned SAFE. It lists the hand's `test_fictional_register`/`test_pii` run as could-not-verify (:362)." The log gets the same correction. Separately, the hand should append scan 3's text to that file, append-only.

**B4. The witness's bounds are miscounted, and the competing precedent is dropped.** land-msg :39 lists "(10 s at :319; 30 s at :329, :343)". Running `git show 8e4aaed7c:…test_activation_enclosure.py | grep -nE 'wait\(|timeout|monotonic|sleep'` finds:
- 10 s at :293, :316, :318 and :319;
- 0.02 s at :327;
- 30 s at :329 and :343.

The investigator named PS-102 as the precedent (INV:127). `exchange/PROVISIONAL_SETTINGS.md:192` registers a witness's "Post-acquisition barrier10 seconds; future-result wait30 seconds".

Cure: "…the witness's test-only bounds (10 s at :293, :316, :318, :319; 0.02 s at :327; 30 s at :329, :343) are not registered under ruling 209. That is the hand's reading, that the ruling covers product numbers. PS-102 registered a witness's 10 s and 30 s bounds, which reads the other way; a records door reading otherwise makes a row follow."

**B5. The window can silently revert main.** free-tree-window-act0.sh takes `SHA` from the environment (:9) and checks only that HEAD equals it (:11), which is whatever the operator types. At :23 it overwrites the six paths with the tip's blobs, and at :26 it checks them against the tip. It never checks that main left those paths alone since a2eed0dfb. If any landing in between touched one of them, the window reverts it silently and the blob check still passes. R-2's payload (`r2/PAYLOAD-SHAS.txt`: five `exchange/` files) touches none of the six, so the planned order is safe today. The script, though, does not know that. Taking the SHA from the environment is honest (the usage line :3 says so), but not safe as written.

Cure, inserted before :23:
```
git -C "$D" merge-base --is-ancestor a2eed0dfb HEAD || { echo "REFUSE: main does not descend from a2eed0dfb"; exit 1; }
git -C "$D" diff --quiet a2eed0dfb HEAD -- $PATHS || { echo "REFUSE: main changed one of the six paths since a2eed0dfb"; exit 1; }
```

## Advisory

- **A1. The 250 ms comment does not cite `handoff.py:212`.** worker.py:1627-1630 cites `handoff._isolated`; "212" appears 0 times in worker.py at any of the commits. The value itself is handoff.py:212's at a2eed0dfb.
  - Cure: "the 250 ms in the worker is a comment (worker.py:1627) naming the handoff writer's `lock_timeout`, which `handoff.py:212` sets".
- **A2. The fix_plan check runs after the writes.** Lines :32-43 run after :23, :28 and :30. The R-2 window checked first (r2 script :22-32).
  - I judge it not blocking. On post-R-2 main, R-2's banner starts "> **⟢ 2026-10-11", which passes :38. A failure would leave only uncommitted changes.
  - It does contradict the script's own header (:2, "Refuses before any write"). Cure: move the anchor and banner-head asserts before :23.
- **A3. The copies are not hash-checked.** The window counts them (:18) and greps them (:19) but never checks them against `PAYLOAD-SHAS.txt`.
  - Cure: copy R-2's loop (r2 :16-20).
- **A4. The read-back expects 15 lines but will print 9.** Without `-uall`, the new `act0/` directory collapses to one line, giving 4 modified + 2 untracked files + 1 directory + fix_plan + log.
  - Cure: `git -C "$D" status --porcelain -uall | sort`.
- **A5. The gate instruction chains a `cd`.** :47 prints `cd "$D" && nohup … &`, which is a `cd` in a command chain (§3.20, E-3) plus a background job.
  - Cure: R-2's :53 shape, two lines run as two shell calls: `(1) in the main checkout: scripts/land.sh $A/land-msg-act0.txt > $A/land-capture-act0.txt 2>&1` and `(2) read: tail -3 $A/land-capture-act0.txt`.
- **A6. The placeholder grep (:17) skips the log entry.** R-2's (r2 :14) included it.
- **A7. "Read-only" overstates slightly.** Doors 4880 and 4894 each removed 13 ignored `__pycache__/` directories from W (-a:142; -c:163).
  - Cure: "read-only on the tracked tree".
- **A8. Which tree the hand's run covered is unclear.** :17 says "main's tree holding the seven"; :35 says "at 8e4aaed7c" and talks about the witness's lines, which main's tree does not hold.
  - Name the tree. This door's re-run covers both (pasted above).
- **A9. The limits leave out the operator-facing 503.** :5 says "No words a reporter or an operator reads change", but both doors name a 503 risk (-a:134; -b:119-123).
  - Add: "During a close, an operator's ratify or revoke that waits past 250 ms gets the console's existing replayable 503 (-a:134; -b:119-123)."
- **A10. Two of the investigator's items are dropped without a reason.**
  - The new module shifts the statespec shard partition (INV:125).
  - "the ACT-0 plan's §B", cited at enclosure.py:13 and :18, matches no file on main (`git grep` at a2eed0dfb printed none).
  - Add them, or say why not.
- **A11. Log entry.**
  - "three mechanical replacements, named in each header": the door copies' headers name two. Say "up to three".
  - "Unfinished" leaves out the contention-set gap (-c:148-150) and the unestablished production role (-b:142).
- **A12. "Two independent syntax-tree comparisons" is not a checker's work.** Neither comparison was made by a checker. This door's re-run (run (a)) may be cited instead.
- **A13. Only some intermediate commits are shown red.** "The intermediate commits are red" is the doors' wording. a9294a14 and cbf3fcd89 were doored green (-a:29; -c:94-104).
  - Suggest "some intermediate commits".

## Could not verify

- The founder's continuation command. It exists only in session, as the message's own attestation says (:41).
- The hand's own run: its tree and its 28.603 s.
- Scan 3's text and verdict word. That B1 existed rests on :356 and the copy headers only.
- `evals/check_landing.py --message`: I did not re-run it. Only `git interpret-trailers --parse` was run, and it returned the three trailers.
- CI, Python 3.12, the full oracle, and the window and gate themselves. None was run.
- Whether R-2 has merged, and main's SHA at window time.

REFUSED


---
*Round 2 appended by the orchestrating hand at 08:49 IST, 2026-10-11, from worker 4924's second SubagentHandback message; extracted by scratchpad/handback.py. Disclosure: the text below is the door's own; nothing added or removed.*

## BANNER DOOR 4924, round 2: ACT-0 texts and window, re-judged as changed and as a whole

**Verdict: REFUSED, on one false sentence the cures added (B1); every round-1 blocking item is cured.** Under §4.8b a second refusal of the same banner is a HOLD; that call is yours, not mine.

**What is cured.** I re-read the four texts and the window, and checked the bytes again.
- **B1 (the deadlock hedges):** land-msg :25 carries the hedges in the doors' words, and every citation resolves (-b:36-40, :107, :108, :143, :144; -c:173). The banner says "a reproduction showed … whether that arises in real flows is not established".
- **B2 (the stale witness lines):** :30 now says three lines, and credits the line-1 finding to the hand. The banner also says three.
- **B3 (door 4920's refusal):** message :17, banner and log :4 all state the first scan refused (B1) and the second returned SAFE. Scan 3's text is now in DOOR-R2-restore-point-disclosure.md :368-433, verdict "REFUSED" (:433), under a correcting header that leaves the 08:29 note standing. The relay matches the scan's B1 (:401-417).
- **B4 (the witness's bounds):** :41 lists all seven bounds and names PS-102.
- **B5 (the window):** the window now checks that main descends from a2eed0dfb (:27) and runs `diff --quiet a2eed0dfb HEAD -- $PATHS` (:42), both before the first write (:43).
- **Window advisories (A2-A6):** the fix_plan pre-check runs at :29-38, before any write. The copies are hash-checked (:21-25). The read-back uses `-uall` (:66). The gate instruction is two lines (:67). The placeholder grep covers the log entry (:17).
- **Checks re-run:** the seven copies still match `PAYLOAD-SHAS.txt`. pii.py flags only the commit trailer (msg :47); the banner and log are clean. None of the three texts holds a `/Users/`, `claude-501` or `/private/tmp` path. All three trailers parse.

## BLOCKING

**B1. The new limit at land-msg :33 says where the plan is, and gets it wrong.** It reads "`enclosure.py:13` and `:18` cite "the ACT-0 plan's §B", which matches no file on main; the plan is a local record of this session."
- The first half is true: `git ls-tree main -- exchange/session-prepared-2026-09-25/investigations/CODEX-ACT0-PLAN-2026-10-01.md` prints nothing.
- The second half is false. The plan is Codex's record of 2026-10-01 (INV-G-act0-retention-qg.md:9, :26).
- That file exists at `e884b36e9` on `claude/checkpoint-continuation-20260923`. Its "## B. Separate implementation plan — enclosure and flip inventory" is at :122, and §1 is at :144.
- A reader who follows this limit would search the wrong records.

Cure: "…which matches no file on main; it is §B of `exchange/session-prepared-2026-09-25/investigations/CODEX-ACT0-PLAN-2026-10-01.md` on branch `claude/checkpoint-continuation-20260923` (`e884b36e9`)."

## Advisory

- **A1. The text gives two descriptions of the hand's run without saying whether they are one run or two.**
  - :17 says "the hand's run was `test_fictional_register` and `test_pii` over a `git archive` of main a2eed0dfb holding the seven copies".
  - :37 says "By the hand on the branch worktree at 8e4aaed7c: … "Ran 31 tests in 28.603s"". In round 1 the branch worktree was clean, so it held no copies.
  - If these are one run, one sentence is false. If they are two, say "two runs" and give each its tree.
- **A2. The shard sentence (:32) leaves out half the rule.** `partition` deals "heavy modules first (largest first, name as the tie-break), then the rest alphabetically, dealt round-robin" (main:evals/statespec_shards.py:269-270).
  - Cure: "deals the heavy modules first, then the rest alphabetically, round-robin".
- **A3. :21 cites "(DOOR-ACT0-banner round 1)", which does not travel with the landing.** It is `exchange/session-2026-10-11-claude/act0/DOOR-ACT0-banner.md`, local only.
  - Say so, as :33 does for the plan.
- **A4. The banner still says "read-only"; the message says "read-only on the tracked tree".**
  - Cure: "read-only on the tracked tree".
- **A5. Optional: carry scan 3's own qualifier.** Scan 3 said "This is not a disclosure fault" (:414) and "Disclosure did not refuse any of the seven" (:421).
  - Adding "on placement, not disclosure" after "refused" would carry those words.

## Could not verify

- The founder's continuation command (only in session).
- The hand's 28.603 s run and which tree it used.
- The text of scan 3 as door 4920 gave it. The appended text is "recovered from the task transcript" (:368), and I compared it only for consistency with scan 4's :351, :356 and with the copy headers.
- `check_landing.py --message`: I did not run it.
- CI, Python 3.12, the full oracle, and the window and gate themselves. None was run.

REFUSED
