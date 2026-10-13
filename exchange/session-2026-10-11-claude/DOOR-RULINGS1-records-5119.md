*Saved verbatim by the orchestrating hand from door 5119's SubagentHandback message (DOOR-RULINGS1-records: the records door on PR #328, head `f2e2bda73`, read after the CI door's refusal; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:29 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5119: records door on PR #328 (RULINGS-1), head `f2e2bda73`, base `659efeedd`

## Summary

I agree with the CI door's B2. Door 5115 refused this landing's texts twice. The banner and the log entry pass on its round-1 A1 ("judged it not a block"), its round-2 A1, A4 and A5, and the result of the 18:22 HOLD. They never say that door 5115 refused. The CI door's B1 is half right: door 5113's refusal is retold, not copied, but the ground it calls "substituted" does appear in that door's own B1 text at `:122`. Every byte check holds: the shape, the doored files, the trailers, the checker, rule 36 on its face, ruling 241 and the person-data scan. #328 was **CLOSED** at my close.

## STATE

- **Clock (IST, from `date`):** opened 19:13:16; check runs first read 19:20:42; closed 19:25:53.
- **Clone** (`<S>/rulings1-land/clone`):
  - HEAD is `f2e2bda73fddceeafdccd3a26d4fa30a7cf5daf8`; its parent is `659efeedd75dd62cc3b7788e26a494ca2550ed14` (#327).
  - `status --porcelain --untracked-files=all` printed nothing at open and nothing at close.
  - `find -newer land-capture-rulings1.txt` finds only the `.git` directory itself, so I wrote no working-tree file.
  - `--ignored` lists only the gate's `__pycache__` files. Every Python run of mine had `PYTHONDONTWRITEBYTECODE=1`.
- **What I wrote:** nothing in H, the clone or `gh`, and no fetch. My scratch is `<S>/5119/` only:
  - the scripts `banner_cmp.py`, `log_msg_cmp.py`, `counts.py`, `quotes.py`, `selfq.py`, `body_cmp.py`, `pii_scan.py`;
  - the outputs `check_landing.out`, `pr-body.txt`, `review-328-from-gh.md`.
- **The capture** (`land-capture-rulings1.txt`, 622 lines, sha256 `21d84711…`):
  - one run: `grep -c '^== land: THE LANDING CONTROL\|^== RESULT'` → 2, one header and one result;
  - `== RESULT: GREEN ✅ ==` at :595;
  - `BINDING HOLDS` at :11 and :596;
  - the PR URL `…/pull/328` at :609;
  - index tree `f79c4c2b1d248bf736d5ba9b70f63bdd18fd0ab8` at :15, equal to `git rev-parse 'f2e2bda73^{tree}'` → `f79c4c2b1d248bf736d5ba9b70f63bdd18fd0ab8`;
  - "This gate ran Python 3.14.3" at :612, while CI pins 3.12;
  - `gate exit 0 at 19:07:37`.
- **PR #328 at close:**
  - `gh pr view 328 --json state,mergeStateStatus,headRefOid` → `CLOSED BLOCKED f2e2bda73…`.
  - One review, by `libration-door`: `CHANGES_REQUESTED` at 13:45:23Z (19:15:23 IST), "RECORDS REFUSED".

## The eleven items

**1. The commit's content: HOLDS.**
- `git show --stat HEAD`:
  ```
  exchange/RULINGS_2026-10-13.md | 61 +++
  fix_plan.md                    | 49 +++
  session/HANDOFF_LOG.md         |  6 +
  3 files changed, 116 insertions(+)
  ```
- `git diff --name-status 659efeedd HEAD` → `A exchange/RULINGS_2026-10-13.md`, `M fix_plan.md`, `M session/HANDOFF_LOG.md`.
- `--numstat` → `61 0`, `49 0`, `6 0`. There are no deletions.
- No path is walled or in the SEALED set.
- `fix_plan.md`: `-U0` gives `@@ -18,0 +19,49 @@`. That is 48 lines opening `> ` plus one blank, inserted directly under `## Now (top unchecked item = next pass's work)` and its blank line, above HARDENER-1's banner. My script confirms that the base's prefix and suffix are kept intact around the insertion (`True`).
- `HANDOFF_LOG.md` is the base plus the entry, appended at end of file.

**2. The doored files are the doored bytes: HOLDS.**
- **Rulings file:** `git show HEAD:exchange/RULINGS_2026-10-13.md | shasum -a 256` → `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`. This equals the payload sha in r3b's table and H's own file. It has 61 lines and 22,582 bytes.
- **Package files, matched by sha:**
  - `banner-rulings1.txt` = `dec084382bb6fde2d3f20e5dc7238042478ec5ad2fb9c836ca4e33676ae66ab8` (as does `.round11`);
  - `land-msg-rulings1.txt` = `6553b32caa065129babdcc034ba69c8ef09ef169d439711aacb10217123e2882`;
  - `log-entry-landing-rulings1.txt` = `0c9bee68bcce8ed77912adf5d84f2b884deb043caf3246d6ece5a61f3cfb6d03`;
  - `free-tree-window-rulings1.sh` = `347487205e882d7d07e6775767241c8df88f6e7f573450795ea1178373a9716f`.
  - All four equal r3b's table.
- **Banner:** the file is one line with `__BANNER_DOOR__` once. I rebuilt the window's own insertion: `textwrap.fill(width=78, "> ")` over the text, with the fill `exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r3b-5115.md`, inserted under the anchor. The result reads "HEAD fix_plan == base with re-wrapped filled banner inserted under anchor: True": 48 lines, the longest 78. Independently, "unwrapped inserted text == banner file text with fill: True".
- **Log:** "HEAD log == base + entry file: True". The entry is 6 newlines.
- **Message:** "raw commit message == message file: True" (6,317 bytes). `git log -1 --format=%B` is 6,318 bytes, which is the file plus one newline. `%B` appends that newline; the commit object does not. It does not matter.

**3. The banner, sentence by sentence.** Every count, sha, line number, ruling number, date and path holds against the bytes, except where B1 and the advisories below say otherwise. The table below is reusable for the re-cut. "NE" means not established beyond the hand's record.

| # | Claim | Evidence | Result |
|---|---|---|---|
| 1 | one file, 61 lines, sha `475970897b525c61…` | `wc -l` 61; full sha above | ✓ |
| 2 | rulings 259–277, nineteen, five batches | `counts.py`: 19 at lines 7,9,11,13,17,19,21,23,27,29,31,33,37,39,41,43,49,51,53, contiguous; batch headings at :5, :15, :25, :35, :47 holding 4, 4, 4, 4, 3 | ✓ |
| 3 | given in session through the question tool | the file's line 1 | NE |
| 4 | eighteen record question and option selected | 19 carry `Question:`, 18 carry `Selected`; the one missing is `['265']` | ✓ count; "as asked/as offered" NE |
| 5 | ruling 265 (its line 21), item 42, own words, recorded as a ruling on delegation | line 21 | ✓ |
| 6 | ruling 276 (its line 51) settles the reach | line 51 | ✓ |
| 7 | three dated notes, defined as paragraphs opening `*Dated` | `*Dated` at exactly [57, 59, 61] | ✓ |
| 8 | line 57 (17:33) corrects line 45 … and the reach recorded for 265 at line 21 | line 57's first clause ✓; its second says the reach "is settled by his ruling 276 above" | ✓ / over-read (A3) |
| 9 | line 59 (17:44): batch 5's heading re-worded under 241 | line 59; `git -C H diff -U0 583c3e2f7 e30ee3934` → `@@ -47 +47 @@`, `@@ -57,0 +58,2 @@` | ✓ |
| 10 | line 61 (18:12) corrects the history of line 45, line 3's claim for 265, and line 21's quote | items (1), (3), (2) of line 61; `diff e30ee3934 eb596eb42` → `@@ -21 +21 @@`, `@@ -59,0 +60,2 @@`. Items (4) and (5) are unmentioned; the banner does not claim to be exhaustive | ✓ |
| 11 | rule 36 quotation at `STANDING_AUTHORITY.md:143-146` | `659efeedd` lines 144–146, verbatim with the wraps joined | ✓ |
| 12 | door 5113 refused on that rule (its B1, one of four; path; not on main) | B1 at :122; B-headings at :122, :131, :133, :141; :13 "REFUSED, on four blocking findings"; last line `REFUSED`; absent from `ls-tree HEAD` | facts ✓; account paraphrased (A1) |
| 13 | his word recorded as ruling 275 (its line 49) | line 49 | ✓ |
| 14 | the basis rests on that word and ruling 13 (`RULINGS_2026-09-12.md:262`), not on 275 | trailer; `:262` = `## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER`, on main | ✓ |
| 15 | door 5115 round-1 A1: strict reading; not a block because 275's option names the basis | r1 :42–49 and :112–115 | ✓ |
| 16 | the hand put the choice to him at 18:22; he kept his basis (state-notes heading quoted; not on main) | heading verbatim at `STATE-2026-10-11.md:1543`; the 18:22 section at :1537; `git grep` at `659efeedd` → no hit | ✓ as the hand's record; his word NE; omits the cause at :1537 (B1) |
| 17 | round-2 A1, A4, A5 not applied; payload frozen at the bytes R-1's window pins | r2 :87–105 match; `free-tree-window-r1-5.cure5c.sh` (sha `a5612d08…`) line 49 pins the full payload sha | ✓ |
| 18 | no code, migration, sealed source or activation; one file plus banner plus one log entry | item 1 | ✓ |
| 19 | fresh banner door; report r3b path; not on main | exists in H; last line `SAFE`; absent from the commit tree; names the landed shas | ✓ |
| 20 | the records door's signature; two checkers; ruling 27 at `:58` | :58–61 "**at least two** checkers that built none of it have signed" | ✓ (A4) |
| 21 | R-1's texts and MB-1's package cite this file; neither has landed | `grep -l RULINGS_2026-10-13` hits R-1's message, log and banner files; `git log --grep='MB-1\|R-1\|closeout' 659efeedd` → no such landing; one open PR at 19:20 | ✓ (no fetch) |

**Message-only facts, all ✓:**
- 22,582 bytes; `cmp` equals H's file (equal sha).
- Not pushed: `git -C H branch -r --contains 35ffbfaad` printed nothing, and `cat-file -e` of `35ffbfaad`, `36d6b11c8`, `583c3e2f7`, `e30ee3934` and `eb596eb42` in the clone of origin each gave exit 128.
- The local commits:
  - `583c3e2f7` has 57 lines;
  - `e30ee3934` has 59;
  - `35ffbfaad` (03:14:58) has 33 lines and 0 "untracked";
  - `36d6b11c8` (12:28:45) has 45 lines with "untracked" at :45.
- The base is `659efeedd`.
- The banner is one line with one placeholder, and the log entry is six lines.
- Three paths.

**4. Accounts of other doors' refusals: FAILS for the banner and the log entry; holds for the message.**
- `sed -n 76p DOOR-RULINGS1-banner-r2-5115.md | grep -c -F 'The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected.'` → `1`. Message line 5 carries that heading verbatim.
- Door 5113's heading, `grep -n -F` → `:122`, is also carried verbatim in message line 5.
- **The brief's premise does not hold for the banner.** It says "the banner and the message describe door 5115's round-2 refusal by its heading". `grep -o -i -E 'refus[a-z]*|round…'` over the banner gives `refused` (door 5113 only), `round-1` (A1) and `round-2` (the advisories). Over the log entry it gives `refused` (door 5113 only). Neither text carries any account of door 5115's refusals. See B1.
- The round-2 advisories sentence is true against r2's own list:
  - A1 at :87 ("03:13/03:14");
  - A4 at :99 (the close paraphrase);
  - A5 at :102 (four commits carry the quoted form).
  - The other two were A2, applied ("the merge waits on its signature"), and A3, "Noted only", moot.

**5. The trailers: HOLD.**
- In the message file, line 16 is the last blank line; lines 17–19 are the trailers.
- `git interpret-trailers --parse < land-msg-rulings1.txt | cut -d: -f1` → `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The same parse over `git log -1 --format=%B HEAD` gives the same three.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <clone>/evals/check_landing.py --message <msg>` → `exit=0`. Its output is the parsed basis value: "founder 2026-10-13 · his word given in session at 17:31–17:32 IST … and the basis declared here".

**6. Rule 36 and the basis: HOLDS on its face.**
- `ls-tree 659efeedd` lists `RULINGS_2026-09-12.md`, `RULINGS_2026-10-11.md` and `STANDING_AUTHORITY.md`, and not `RULINGS_2026-10-13.md`.
- **Every ruling-number mention in the three texts:**
  - 13, 27 and 241 are cited as authority, and all three are on main;
  - 259–277, 265, 276 and 275 are named as content;
  - 275 is "not cited as a ruling here" / "not on ruling 275".
  - No text cites a ruling numbered 259 or higher as a basis.
- **Line 49, read directly:** option (1) reads "its basis your dated word given now plus ruling 13 (on main)". Its Meaning reads "whose basis is his dated word given now and ruling 13 — never a ruling this file records". This matches the trailer.
- Batch 5's heading gives "asked 17:31 IST … the answers returned by 17:32 IST", which matches 17:31–17:32.
- Door 5115's strict reading of rule 36's first sentence (r1 A1) stands, and the texts disclose it. Contesting it collides with ruling 275 and with his 18:24 answer (STATE :1545), so it is his fork, not a door's block. His words themselves are NOT ESTABLISHED beyond the hand's record.

**7. Ruling 241: HOLDS.** I ran `quotes.py` over the four texts.
- **Payload:** 89 straight double-quoted spans and 0 curly ones.
  - Line 21 has exactly 2: the question, and his reply after "not with an option:". The reply is the operative clause.
  - Line 27's spans 4–6 are TERM-1's sentences.
  - Line 57's one span and line 61's six spans are each found verbatim in the file's own lines (`selfq.py`: lines 45, 57, 3, 59, 3 and 25).
  - The rest are the hand-written question and option texts, as under #326's precedent.
  - Lines 57, 59 and 61 cite by reference.
- **Banner:** 3 spans — rule 36's text, the 18:24 heading (the hand's words) and "03:13/03:14" (the file's words).
- **Message:** 6 spans — those three, the two door headings and "@".
- **Log:** 0 spans.
- `grep -c -i -F 'my word plus ruling 13'` over the four texts → 0, 0, 0, 0.

**8. One PR open; body; status.**
- At 19:20: `gh pr list --state open` → `[{"number":328,…}]` only.
- The PR body against the message (`body_cmp.py`): "body == message minus subject+blank … with trailing-newline normalised: True", trailers included.
- The title equals the subject.
- `mergeStateStatus` `BLOCKED`; one review, by `libration-door`, `CHANGES_REQUESTED`.
- At 19:25 the PR is `CLOSED`.

**9. Check runs by the raw API, at close (`gh api …/check-runs --paginate`):**
```
the door (libration-door) | completed | failure | 13:45:26Z
the deterministic checker | completed | success | 13:37:58Z
console witnesses (vitest) | completed | success | 13:39:35Z
shard 2 of 6 | completed | success | 13:51:16Z
shard 3 of 6 | completed | success | 13:53:56Z
shard 4 of 6 | completed | success | 13:52:15Z
shard 5 of 6 | completed | success | 13:51:11Z
shard 1 of 6 | in_progress | null
shard 6 of 6 | in_progress | null
```
- That is nine runs, of which two are still `in_progress`, and the door is a `failure`.
- `success-condition (the oracle)` and `AI code review (advisory)` were not present.
- The count of eleven expected comes from HARDENER-1's records door, which saw 11 including the deterministic checker. §4.5's list of "ten" does not name the deterministic checker.

**10. Fictional data: HOLDS.** `pii_scan.py`, which imports `non_fictional_pii` from the clone's `packages/spine/pii.py`, run with `-P`:
- **Added lines:** RULINGS 61 lines `[]`; `fix_plan.md` 49 lines `[]`; `HANDOFF_LOG.md` 6 lines `[]`. 116 lines in all, 0 hit lines.
- **The message:** `['email']`, and `[]` once the `Co-Authored-By` line is removed. That address is the known exemption.
- **The payload:** 0 `@` characters.

**11. Left as found.** The clone's porcelain is empty and its HEAD is unchanged. I deleted nothing of the hand's and wrote nothing in H.

## The CI door's six findings, judged against the files it could not read

**Its B1 (door 5113 retold, with a "substituted ground"): half right.**
- **"Retold, not copied" is right.** The banner and the log say "because the package carried this file and its basis cited ruling 265 from it". Those are the hand's words, and they drop the heading's second clause.
- **"Substituted ground" is wrong.** Door 5113's B1 body at :122 says: "Yet the `Landing-Basis:` cites "ruling 265 (exchange/RULINGS_2026-10-13.md, carried by this landing)": a ruling that this landing itself records, which the rule's last sentence forbids."
- No fact is false, so on its own I hold this advisory (A1). The cure text is in A1.

**Its B2 (door 5115's round-2 refusal omitted while its aftermath is kept): right.** My B1 below.

**Its A1 (line 57 over-read): right in wording.** Line 57 says: "And under ruling 265 (line 21): the reach the hand recorded as its reading is settled by his ruling 276 above." Line 51 says the hand's reading "is confirmed by his own selection here". See my A3.

**Its A2 ("under ruling 275" against "not on ruling 275", undisclosed): the measurement is right.**
- Line 57 reads: "it stays local until RULINGS-1 lands it on main under ruling 275."
- Line 61's five items, (1)–(5), do not reach this clause.
- It is a difference of form, not of substance: the act 275 records is "his dated word given now" (line 49). Door 5115 r1 :45 named it ("true only in form, for 275").
- I do not find a contradiction that blocks. One disclosure clause is owed (A2).

**Its A3 (it says the two signatures are only a could-not-judge proviso): wrong on the text.**
- Ruling 27, `STANDING_AUTHORITY.md:58–61`: "The hand runs `gh pr merge --squash --delete-branch` when the oracle is green, the basis is declared and retrievable, no checker that actually judged has refused, and **at least two** checkers that built none of it have signed."
- Ruling 28, :68–73: "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed. A checker that **does** judge and refuses **always blocks**, with no override below him."
- The banner's sentence is true of the §4.6(1)/§4.7 records door. It is ambiguous, because the CI door names itself "records door". See A4.
- Ruling 27's "no checker that actually judged has refused" is now unmet by the CI door's own refusal.

**Its A4 (the banner is not "one line"): partly right.**
- The file is one line: 1 newline, 3,510 bytes.
- The window wraps it, and I measured it equal (item 2).
- The message does not say it is wrapped (A5).

## BLOCKING

**B1. The banner and the log entry relay door 5115's non-blocking judgments and advisories but drop both of its refusals of these texts, including the one that caused the 18:22 HOLD; a door's refusal is not copied from its own text (§4.7(3), §3.5, §8 "a ground dropped from another door's list").**
- **What the texts relay:**
  - the banner: "door 5115, in its round-1 A1, … judged it not a block …; the hand put the choice to him at 18:22 IST and he kept the basis he had selected", and its round-2 A1, A4 and A5;
  - the log entry: "door 5115 read rule 36's first sentence strictly against this basis, and he kept it when the hand put the choice to him at 18:22 IST".
- **What they leave out:**
  - Round 1 ended `REFUSED` (`DOOR-RULINGS1-banner-5115.md`: B1 :92, B2 :100, B3 :109).
  - Round 2 ended `REFUSED` (`DOOR-RULINGS1-banner-r2-5115.md:76`).
  - The hand's own record ties the 18:22 choice to the second refusal: `STATE-2026-10-11.md:1537`, "18:22 IST, 2026-10-13 — A HOLD on RULINGS-1's banner: door 5115's second refusal; the founder paged with both reports".
- **Why it matters:** the round-2 ground is the hand's undisclosed departure from his selected option, which is §5.1's class. Only the commit message carries it. In the banner, the 18:22 choice's only stated antecedent is a judgment that did not block.
- **Honest scope:** no single sentence is false word by word. I hold this blocking on §4.7(3)'s fact, which the brief made item 4, and on the relay doctrine, not on a contradicted sentence. It binds in any case through the CI door's refusal under ruling 28.
- **Cure** (the payload frozen; the banner, log, message and window pins move; then re-door and re-gate), in the same position in the banner and log:
  - Round 2: "its round 2 refused, under the heading "The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected." (exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r2-5115.md:76, a file not on main)". This is already message line 5's text.
  - Round 1: "its round 1 refused on three findings (DOOR-RULINGS1-banner-5115.md:92, :100, :109), which line 61 cures". Optionally quote the headings, e.g. :109 "**B3. The payload's header (line 3) is false for ruling 265, and no dated note corrects it.**".
  - The HOLD: the state-notes heading at :1537, quoted as the hand's words, not on main.

## Advisory

- **A1. Door 5113's refusal is paraphrased in the banner and log (the CI door's B1); copy it, as the message does.**
  - Cure: "Door 5113 refused MB-1's landing package under the heading "Carrying `exchange/RULINGS_2026-10-13.md` in this landing does not satisfy rule 36, and both texts give rule 36 as the reason for doing exactly that." (its B1, one of four; exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md:122, a file not on main)".
  - To keep the 265 ground, copy :122's body sentence quoted in my judgment of the CI door's B1 above.
- **A2. Payload line 57's "lands it on main under ruling 275" stands against the texts' "not on ruling 275", and neither line 61 nor the texts disclose it (the CI door's A2).**
  - It is the same act in substance. One clause cures it, e.g. "line 57's "under ruling 275" names the act this landing's basis cites as his dated word, not as ruling 275 (rule 36)".
- **A3. "Corrects … the reach the hand had recorded for ruling 265" (banner, message line 3, log) over-reads line 57, whose own word is "settled" (the CI door's A1).**
  - Cure: "and says that the reach the hand recorded for ruling 265 (line 21) "is settled by his ruling 276 above"".
- **A4. "A records door reads the landing at its pull request, and the merge waits on its signature too" is true of the §4.7 records door but ambiguous.** The CI door names its own run "records door" and read the sentence as about itself (the CI door's A3).
  - Suggest "the hand's records door (§4.7, a sub-agent)", and carry ruling 27's "no checker that actually judged has refused" beside "at least two".
- **A5. Message line 7 calls the banner "one line" and does not say the window wraps it (the CI door's A4).**
  - Suggest "(one line; the window wraps it at 78 columns as a blockquote)".
- **A6. Where the brief differs from the bytes.**
  - Item 4's premise: the banner carries no round-2 heading; only the message does.
  - The check-run count: nine visible, with the oracle and AI-review runs absent.
  - #328 is now CLOSED.
  - Round-3 A4, his 18:24 word given no ruling number yet, is not among the banner's lesser findings not applied. The state notes defer it to a later batch.

## Could not verify

- **His words.** Rulings 259–277, his 17:31–17:32 word and his 18:22/18:24 answer exist only in the hand's record. Under §4.7(8), they are NOT ESTABLISHED beyond it. I read no GitHub artifact by his account.
- **"Questions as asked / options as offered."** The question tool's returns are in no artifact.
- **Maker 5092's pre-gate runs** (message line 13). I reproduced the outcomes (pii `[]`, no `@`, `check_landing` exit 0), not the maker's runs.
- **§4.7(7):** the CI door's meta line reads "model served: claude-opus-5-5; effort requested: xhigh". `gh variable list` was outside my allowed reads. Whether that model was the most capable available is not established.
- **Main after `659efeedd`:** I did not fetch.
- **The final check runs:** shards 1 and 6 were still in progress, and the oracle and AI-review runs had not appeared, at 19:25:53.
- **Disclosures:**
  - **Slip:** my first `git show` format printed the commit author's non-fictional account email to my console. It is not reproduced here.
  - **Pipes:** two display pipes (`git log … | git interpret-trailers`, `… | cut`, `… | sed`). No exit status of theirs was used; each parse was repeated by redirect.
  - **Reading:** reading `STATE-2026-10-11.md:1537–1550` and payload line 21 put his words into my context. They are not reproduced here.

REFUSED
