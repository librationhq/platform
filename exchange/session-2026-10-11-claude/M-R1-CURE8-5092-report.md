*Saved verbatim by the orchestrating hand from maker 5092's round-19 SubagentHandback message (R-1 cure8: the #330 sentence in the hand's rule's form — each refusal by its heading, the cure named whole; door 5026's round-7 heading copied; the hand's rule applied to four existing phrases by removal; A1–A6 taken; the three texts re-pinned; EXPECT unchanged; the dry run on clone6 green; nine controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:18 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's answer to the maker's question: counts of refusals by round ('three times', 'its fourth refusal') are facts shown by the copied headings and stay. Door 5026's round 8 reads next; a refusal holds R-1 for the founder.*

# Maker 5092, round 19: R-1 cure8 is ready for door 5026's round 8

Cure8 copies door 5026's round-7 heading, rewrites the #330 sentence in your words, and takes A1–A6. On clone6 (GitHub main `89416c7b7`) the dry run passes and all nine controls refuse with exit 1; `check_landing.py` and the trailer parse pass.

One change goes beyond the brief's list. I applied your new rule to three existing phrases that sit beside door 5026's copied headings (items 5–8 below). They are removals only: no new words.

The new files sit beside cure7's in `<S>/r1-5/`; cure7's are untouched. Clock read from `date` (IST): 04:13:58 to 04:16:52, 2026-10-14.

**Not done:** nothing pushed, no `gh` writes (reads only), nothing in H, no `cd` in a chain, no shell variable named `path`. clone6 was never written: porcelain 11, `fix_plan`/log diff 0, origin GitHub, 0 `pushurl`, 0 `url.*` rules.

## Files
| file | lines | bytes | sha256 |
|---|---|---|---|
| `banner-r1-5.cure8.txt` | 1 | 4668 | `937385d83adb9079ecfef58ad55beb1c181cc2c90fd0409a8ae4de06d3860f7c` |
| `log-entry-landing-r1-5.cure8.txt` | 6 | 6281 | `cf7e64297d9774801efa9a4df75fcc1a88ff00fed92b337a92e404ea84c8abcd` |
| `land-msg-r1-5.cure8.txt` (one `__BASE_SHA__`, one `__RULINGS_SHA__`) | 34 | 22684 | `412a1ed45a6f54c61d7a15cfa8e5b9545704909db3da19c959622c0a6fa21e37` |
| `free-tree-window-r1-5.cure8.sh` | 101 | 14440 | `6ff26c3031fab65bcbda576f0e0f81904451dc11d1db96aa9639451372ed8532` |
| `SENTENCE-RECORD-TABLE-r1-5.cure8.tsv` | 91 | 37851 | `08e6c641193fdb67…` |
| `CUT-DIFF-cure8-vs-cure7.txt` | 140 | 84216 | `f7d4b658401bba00…` |

**cure7, unchanged:** banner `08c2803c…`, entry `3fb78b1f…`, message `0a907b80…`, window `837bf083…`, table `1e42ebc7…`.

**The table:**
- **3 rows rewritten:** B10c (the #330 sentence), M30k (line 24) and M34b (line 26).
- **1 row added:** M30h2 (the extended scope clause).
- **Key line:** CURE1 to CURE5 are now each marked "an estimate", CURE6 keeps its file time (03:41:07), and a CURE8 note is added.

## Sources, pasted
- **Round 7's heading.** `sed -n 79p DOOR-R1-fresh-r7-5026.md` gives `**B1. The new #330 sentence in the banner and the entry retells the two doors' refusals in the hand's words, and the retelling contradicts the heading it copies.** The sentence reads: …`. I copied the bold heading up to its closing `**`.
- **Your rule.** `STATE-2026-10-11.md:1830` in H begins `- *(04:13 IST) **Item 13, amended — a fourth refusal.** … **The hand's rule from here, for every landing text:** beside a door's name and its report's path, the only words about a refusal are its heading verbatim; …`. Main's copy of that file is 427 lines.
- **Class 1,** `RULINGS_2026-10-13.md:7` on main: “a fresh door's refusal confined to a landing text, after it signed the cut itself and every fact is verified, is §4.8b's loop; a refusal on a fact, a count, a file or a claim pages the founder”. This was already quoted earlier in line 24; it is now quoted whole where the shorthand stood.
- **The CI door,** `DOOR-CI-330-libration-door.md:72`: `### B1 (BLOCKING): a door's refusal is retold, not copied`.
- **Door 5125,** `DOOR-R1-records-5125.md:163`: its B1 heading, verbatim as below.
- **#330's close,** from `gh pr view 330`: `CLOSED 2026-10-13T22:04:03Z`, which is 03:34:03 IST; `mergedAt` null.

## Every changed sentence, before → after (16 replacements; `cure8work/build_cure8.py`, each asserted once)
**1–2. B1, the #330 sentence in the banner and in the entry.**
- Before: `The previous cut's bytes (cure5c) went through the gate as pull request #330, which two records doors refused on one retold sentence: the CI door `libration-door`, under the heading "B1 (BLOCKING): …", and door 5125, under the heading “B1. …”; the hand closed #330 unmerged at 03:34 IST on 2026-10-14, and this cut copies door 5026's round-2 heading above.`
- After (your text; the paths are in backticks, as elsewhere in these two texts):
  > The previous cut's bytes (cure5c) went through the gate as pull request #330, which two records doors refused, each under its heading: the CI door `libration-door`, "B1 (BLOCKING): a door's refusal is retold, not copied" (`exchange/session-2026-10-11-claude/DOOR-CI-330-libration-door.md:72`, a file not on main), and door 5125, “B1. The banner and the log entry retell door 5026's round-2 refusal in the hand's words, and in the same texts keep the class-1 claim that refusal faulted, without the condition (§4.7(3), §3.5, §8 "a refusal described in my words instead of that door's").” (`DOOR-R1-records-5125.md:163`, a file not on main); the hand closed #330 unmerged at 03:34 IST on 2026-10-14; this cut copies door 5026's round-2 heading above and carries class 1's condition and the hand's over-reading beside "under class 1".

**3–4 and 7. A1, the scope clause, in the banner, the entry and line 24.**
- Before: `door 5026's rounds 2 to 5c, the founder's re-ask of 12:20 IST and his rulings 272 and 275, are each read from the file it names,`
- After: `door 5026's rounds 2 to 7, the founder's re-ask of 12:20 IST, his rulings 272 and 275, #330's two refusals, the hand's rule of 2026-10-13 and its batch item 13, are each read from the file it names, #330's close is read from GitHub's record of the pull request,`
- **One wording of mine.** #330's close comes from `gh`, not from a file, so I gave it its own clause rather than include it under "read from the file it names".

**5–6, 8, 9. Your rule applied to existing phrases beside a copied heading.** These remove a count or summary and add nothing:
- banner and entry: `refused on one item, in its own heading` → `refused, in its own heading` (door 5026's round 2);
- line 24: `refused the third cut on one blocking item, in its own heading` → `refused the third cut, in its own heading` (round 1);
- line 24: `refused on one item, in its own heading` → `refused, in its own heading` (round 2);
- line 24: `refused the cure6 texts on one clause's mood, in its own heading` → `refused the cure6 texts, in its own heading` (round 6; I wrote this phrase in cure7).

The counts of rounds stay: door 4844's "three times", and "its third refusal" and "its fourth refusal". They count refusals, not findings, and each is shown by its copied headings. If your rule also reaches those, say so.

**10. A2, line 24.**
- Before: `ruling 259's class 1 puts a refusal confined to a landing text, after the fresh door signed the cut, in §4.8b's loop`
- After: `ruling 259's class 1 reads, as quoted above, “a fresh door's refusal confined to a landing text, after it signed the cut itself and every fact is verified, is §4.8b's loop; a refusal on a fact, a count, a file or a claim pages the founder”`

**11. A3, line 24.**
- Before: `and continued the loop under ruling 259's class 1 on ruling 272's road`
- After: `…on ruling 272's road, departing from its own rule of 2026-10-13, which holds the landing on a third refusal, and disclosing the departure (batch item 13)`

**12. A6, line 24.** `which he endorsed with ruling 272,` → `which he endorsed with ruling 272 (exchange/RULINGS_2026-10-13.md:39),`

**13. A4, line 24.**
- Before: `and A6, a clock by estimate in the package's table, is cured in this cut's table;`
- After: `and A6, a clock by estimate in the package's table: CURE6's estimated clock is replaced by its file time in this cut's table; the table's CURE1 to CURE5 notes keep their estimated clocks, each marked as an estimate; the table does not land;`
- The cure8 table now carries that marking.

**14. B1's cure, line 24.** Inserted before `Of round 4's advisories, A1 is applied`:
> Door 5026's round 7 (exchange/session-2026-10-11-claude/DOOR-R1-fresh-r7-5026.md, a file not on main) refused the cure7 texts, in its own heading: “B1. The new #330 sentence in the banner and the entry retells the two doors' refusals in the hand's words, and the retelling contradicts the heading it copies.”, its fourth refusal of R-1, cured here for its round 8 under the hand's rule that, beside a door's name and its report's path, the only words about a refusal are its heading verbatim (item 13's amendment, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1830, a line main's copy of that file predates).

**15. A5, line 26.**
- Before: `The commit's co-author is the landing hand, Claude Fable 5.1, the orchestrator the closeout requests at its line 129, which runs the window and the gate.`
- After: `The hand attests that the landing hand, which runs the window and the gate, is Claude Fable 5.1, the orchestrator the closeout requests at its line 129.`

## The window (cure7 → cure8)
- **The diff:** `5c5 34c34 42c42 44,46c44,46 62c62 77c77 82c82`. That is the usage line, the file names `cure7` → `cure8`, and the three pins: banner `937385d8…0f7c`, entry `cf7e6429…abcd`, message `412a1ed4…1e37`.
- **The self-check's EXPECT** was recomputed against the third cut's window and is unchanged: `2,3c2,6 6c9 8,14c11,31 16,22c33,36 24,32c38,48 34,48c50,74 50,51c76,77 54c80,92 56,73c94 75,80c96,101`.
- **The origin block is unchanged.** `bash -n` exits 0.

## Runs
**The dry run** (04:15:48, load 4.17; real `gh`, 0 open PRs). `DRY_RUN=1 EXPECT_BASE=89416c7b7 RULINGS_SHA=89416c7b7 LANDMSG=<dryrun-cure8/…filled-89416c7b7.txt> bash free-tree-window-r1-5.cure8.sh <S>/r1-5/clone6`, run as the file, exited 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 64 banner lines + 1 blank (+65 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > under Q93, is planned to follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**The controls** (04:16:01; the inputs were made from the cure8 message; each exit 1). I re-ran O1–O3 as well, rather than citing cure7's run:

| control | refusal |
|---|---|
| P1, one placeholder left | `REFUSE: placeholder left` |
| P2, one word tampered | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3, `EXPECT_BASE=659efeedd` | `REFUSE: HEAD 89416c7b7 != 659efeedd` |
| P4, `d6962e99…` planted in line 59, piped | `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (…)` |
| P5, `b3483eb5…` planted the same way | the same refusal |
| P6, one line added, run as a file | `REFUSE: this window differs from the third cut's beyond the named hunks (…)` |
| O1, a `pushurl` mirror | `REFUSE: a configured push URL of origin is not the GitHub remote: …` |
| O2, a `pushInsteadOf` rule | `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere` |
| O3, a local-path origin | `REFUSE: origin's configured URL is not exactly one GitHub remote: …` |

After the controls: `ctl deleted`; clone6 was as above.

**Text checks:**
- **`check_landing.py --message`** (clone6's `evals/`, on the filled copy): exit 0.
- **`interpret-trailers --parse`:** exit 0. It gives Landing-Basis, Claude-Session (the session URL) and Co-Authored-By. The last blank line is 31 of 34, so the three are contiguous.
- **The guard:**
  - banner and entry: raw `[]`, net `[]`, 0 at-signs;
  - message: raw `['email']` (the trailer only), net `[]`.
- **The wrap at 78:** 64 lines plus a blank, longest 78, 4797 bytes. The only line opening with a digit is the admitted "> 35, re-asked at 12:20 IST …". No new line opens with a digit, list marker, heading, quote or fence.
- **Quotes** (`cure8work/quotes_cure8.py`): every curly span is verbatim in its source, including the new round-7 heading, both copies of class 1, the CI heading and 5125's heading. The not-found spans are cure5's unchanged straight-quoted phrases, which come from the freeze, plus two command placeholders.

**Revert:** `rm <S>/r1-5/*cure8* <S>/r1-5/CUT-DIFF-cure8-vs-cure7.txt; rm -rf <S>/r1-5/dryrun-cure8 <S>/r1-5/cure8work`.

**Branch pushed:** none.
