*Saved verbatim by the orchestrating hand from door 5115's round-2 SubagentHandback message (DOOR-RULINGS1-banner round 2 under §4.8b over RULINGS-1's re-cut package — REFUSED on one new finding: the basis departs from the one written into ruling 275's selected option; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:22 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5115, round 2 (§4.8b): RULINGS-1's package re-cut to the 61-line file

- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. The run's effort level is not visible to me.
- **Clock:** every time here was read from `date` (IST). Start 18:16:28. Checks at 18:20:07. Dry run and controls at 18:20:22. Close 18:21:04.
- **What I wrote:** report-only. Nothing in H or the clone, no fetch, no `gh` write. The window's dry run made its one `gh pr list` read. My scratch files are under `<scratchpad>/5115/r2/`.

**My round-1 B1–B3 are cured. A new blocking finding comes from the basis change itself.**

## The mandate, item by item

**Shape.** Holds.
- HEAD is `659efeedd`. Porcelain `--ignored` is exactly `A  exchange/RULINGS_2026-10-13.md`.
- The file: numstat `61 0`, 61 lines, 22,582 bytes, sha256 `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` on disk and in the index blob.
- `cmp` against H's file → 0 at 18:16 and again at 18:21.
- H's `eb596eb42` (18:11:23) holds exactly these bytes. `diff e30ee3934 → eb596eb42` gives only `21c21` and `59a60,61`.
- SEALED and walled: none touched; the one staged path is unchanged from round 1.

**(1) Ruling 241: every quoted span.**
- There are 89 double-quoted spans: round 1's 84, less the goal-statement span at line 21, plus 6 at line 61.
- **All six at line 61 are the file quoting its own hand-written lines.** Each is verbatim against its source: lines 45, 57, 3, 59, 3 and 25.
- **Only one span of his words remains:** line 21's reply, the operative clause, as judged in round 1.
- **Other checks on the payload:**
  - `Settle ordinary` 0;
  - the continuation word's phrases 0;
  - curly quotes 0;
  - `@` 0;
  - `pii` `[]`.
- **Line 21 now cites the goal-statement sentence by reference,** in a paraphrase with no quotation marks. That is the mode ruling 241 selected; A4 notes how close the paraphrase runs.

**(2) Rule 36 over the basis as now written: satisfied.**
- **Every cited ruling is prior and on main at `659efeedd`:**
  - 19 at `STANDING_AUTHORITY.md:53`, 27 at `:58` and 33 at `:114`, each "RULED 2026-09-13";
  - PR-2 at `PRESUMED_RULINGS.md:61`;
  - 13 at `RULINGS_2026-09-12.md:262`.
- **The quoted precedent is verbatim.** `a7faaeeea`'s basis, as quoted in msg:5, equals the parsed trailer: 250 characters, compared by script. It is on main (`merge-base --is-ancestor` exit 0), with author date 2026-09-24.
- **Naming without relying is not citing.** The landing names 259–277 as content and 275 as "why it lands now", and relies on none of them.
- **Ruling 27's floor: your reading is right, with one addition.**
  - Two checkers that built none of it must sign. The banner door (me, on these exact bytes) and the PR's records door are two such checkers.
  - Ruling 27 also requires that "no checker that actually judged has refused", and ruling 28 says a refusal "always blocks". So the repository door's verdict on the PR binds if it judges and refuses.
  - No checker change is involved, so 27's exception does not apply.

**(3) Counts and claims.**
- **Counts:** 19 rulings, with 18 "Selected" and 265 the exception; 5 batches holding 4, 4, 4, 4 and 3; `*Dated` paragraphs at exactly 57, 59 and 61.
- **Local commits:** `583c3e2f7` (57 lines), `e30ee3934` (59) and `eb596eb42` (61). None is in the 17:36 clone of origin.
- **Line 61's claims:**
  - (1)'s history is right: `35ffbfaad` at 03:14:58 has 33 lines and no "untracked"; `36d6b11c8` at 12:28:45 carries it at line 45. One wording slip: A1.
  - (4) is right: a walls-excluded `git grep -F 'ruling 265'` on main → exit 1.
- **Other claims checked:**
  - "its B1, one of four" (door 5113's line 13: "REFUSED, on four blocking findings");
  - the line numbers 21, 45, 47, 49, 51, 57, 59, 61;
  - "a file not on main";
  - "what follows".
- **One sentence fails: B1.**
- **The 14 re-mapped rows of the sentence table hold.** Its B14 and M19 support the trailer but do not reconcile it with line 49.

**(4) Checker, trailers, placeholders, pii.**
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone/evals/check_landing.py --message …` → exit 0. The output went to scratch and is not printed.
- `interpret-trailers --parse` → `Landing-Basis`, `Claude-Session`, `Co-Authored-By`, contiguous (the last blank line is 16 of 19).
- Placeholders: banner `__BANNER_DOOR__` once; message 0; log 0.
- `pii`: banner `[]` and log `[]`. The message gives `['email']` only through its `Co-Authored-By` line, and `[]` without it.

**(5) The window.**
- **Only the pins changed.** Its diff against the round-1 window I read whole (`15075a2c…`) is the SUMS line and the three text pins, all equal to the current texts. `bash -n` → 0.
- **Dry run (18:20:22), with the stand-in:** "DRY RUN — nothing written. Would insert 39 banner lines + 1 blank (+40 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; … Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621 … DRY RUN — every refusal passed; the window was not opened" — exit 0.
- **My controls, on stream-edited copies piped to `bash`:**
  - wrong SHA → `REFUSE: HEAD 659efeedd != e397136c5`, exit 1;
  - previous digest → `REFUSE: … is not the packaged file (b3483eb55ae9513c)`, exit 1;
  - `DOOR-MB1-banner-5113.md` → `REFUSE: the banner door's report does not end SAFE: …`, exit 1.
- **Afterwards:** `fix_plan.md` and the log equal their HEAD blobs, and the porcelain is unchanged.
- **The wrapped banner** has 39 lines, the longest 78, and no line opening a list, heading or quote.

## BLOCKING

**B1. The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected.**
- **What line 49 says.** Ruling 275's option (1), the one he selected, names RULINGS-1's basis as his dated word given then plus ruling 13. Line 49's "Meaning" restates it: "this file lands first in its own records landing (RULINGS-1), whose basis is his dated word given now and ruling 13 — never a ruling this file records".
- **What the landing says.** The commit's `Landing-Basis` (msg:17) now rests on rulings 19, 27, 33, PR-2 and 13. The banner, msg:5 and log:6 say the basis "rests on prior rulings only … it rests on none of the rulings this file records", with his 17:31–17:32 word reduced to "why it lands now".
- **The contradiction.** Once this lands, main carries line 49 stating RULINGS-1's basis, and RULINGS-1's own commit declaring a different one. Line 61 does not reach it, and no text discloses the change. That is §5.1's class: his ruling changed, and nobody said so.
- **My share.** My round-1 A1 offered `a7faaeeea`'s shape without naming that it departs from option (1)'s stated basis. That omission is mine.
- **Cure (the hand's choice):**
  - (a) **Disclose the change.** One dated note saying that RULINGS-1's basis, as landed, rests on prior rulings only and not on line 49's stated basis; why (rule 36 bars resting on a word this file records); and that his word remains the reason it lands now. Add one clause in the banner, message and log saying the same. Bring the change to him in the next batch: read strictly, the basis written into his selected option is his to change.
  - (b) **Restore the basis he selected:** his word plus ruling 13. I did not refuse that basis in round 1; my A1 there stands as advisory only.
  - Either way the counts, shas and pins move again.

## Advisory
- **A1. Line 61 (1)'s attribution sentence is imprecise.**
  - "The 03:13/03:14 times in the 17:33 note belong to MB-1's labelled copies …, not to this file": the 17:33 note carries no 03:13, only 03:14 and 03:14:58.
  - 03:14:58 is the commit time of `35ffbfaad`, which does hold this file. Item (1) itself relies on it.
  - The operative correction (written between 12:20 and 12:28:45, false when written) is right.
  - Suggest: "the 17:33 note's 'true when written at 03:14' borrowed the frame of door 5113's A6 for MB-1's labelled copies (made 03:13:30)". Fold it into B1's cure.
- **A2. Ruling 27's second signature is not named as a merge condition.**
  - The trailer's ruling-13 clause names one signer, the banner door.
  - The texts say a records door "reads" the PR, but not that the merge waits on its signature, which ruling 27 (now cited) requires.
  - One clause would close the gap.
- **A3. The basis class differs from §4.7(8)'s framing.**
  - §4.7(8) frames action under ruling 19 as `unattended`. The trailer says `founder 2026-09-13`, which is `a7faaeeea`'s shape.
  - `check_landing` accepts it, and the records door can verify it against rulings 19, 27 and 33, dated 2026-09-13, on main. Noted only.
- **A4. Line 21's reference paraphrases his sentence closely.**
  - It follows both of his sentence's clauses.
  - A terser reference would carry less of his sentence. Optional.
- **A5. Line 61 (2) names one commit where four carry the quoted form.**
  - It says "the local commit `e30ee3934` carries the quoted form".
  - By count-only greps, `35ffbfaad`, `36d6b11c8` and `583c3e2f7` carry it too, and `583c3e2f7` also carries the continuation word.
  - Pushing H's branch history would publish both spans. This landing does not push them.

## Could not verify
- **Rulings 259–277 as his word.** They exist only in the hand's record, and I read no GitHub artifact.
- **Line 61 (5)'s "batch 1's recording clock" for 02:07.** No artifact times the recording of batches 1 and 2 separately. I established only that all three batches were in `35ffbfaad` at 03:14:58.
- **Main after the 17:36 clone.** I did not fetch. The dry run's `gh pr list` read 0 open PRs at 18:20:22.
- **Out of my lane:** the gate, CI, the real window and the merge.

## Disclosures
- **One pipe.** The `git show | grep -c` count loop printed grep's counts; its exit status was not used.
- **Scratch.** I deleted my copy of `e30ee3934`'s text, which carries the quoted span, at 18:21. What remains in `<scratchpad>/5115/r2/` is the `a7faaeeea` message and basis, `check_landing.out`, the index blob and `eb5.md` (the 61-line text).

REFUSED
