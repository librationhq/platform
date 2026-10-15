*Saved verbatim by the orchestrating hand from door 5150's SubagentHandback message (the records door on pull request #337, RULINGS-2, head 9077b640c on base f3ed1644b: SAFE, BLOCKING none, seven advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:45 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5150, records door on PR #337 (RULINGS-2): head `9077b640c`, base `f3ed1644b`

Report-only. I built none of this. Everything I wrote went under `<S>/5150/`, and I deleted that directory at close (`test -e` gives exit 1). Nothing was written in H or in the clone. I made no fetch, no gh write and no review. Paths: `<H>` is the hand's checkout, `<S>` the scratchpad, `<C>` = `<S>/rulings2-land/clone`.

## STATE
- **Clock (IST, `date`):** opened Thu Oct 15 20:22:32, closed 20:43:13.
- **Clone `<C>`:** HEAD is `9077b640c` on `records-the-rulings-of-2026-10-14-join-main-rulings-2-rule-3` (the brief said `land-…`; this is the real name). Its parent is `f3ed1644b` = `main` = `origin/main`. Porcelain: 0 lines at open and at close.
- **H:** `e3bbb1de8` at session start, `12b3bc797` at close. Three commits by the hand in between, all under `exchange/`. Porcelain at close is two lines, both the hand's: ` M exchange/digests/cost-ledger-2026-10-11.md` and `?? exchange/session-2026-10-11-claude/INV-CI-DOOR-5151.md`.
- **Package pins** (`shasum -a 256`), each equal to the brief and to SUMS:
  - window `323e3254b351b8e7` (228 lines)
  - banner `104551d6f44b2539`
  - message `ce64247bcb033aa3` (33 lines)
  - entry `32670b8f5f8ac6b2`
  - README `e9930096659c6534`
  - SUMS `69d8048f4e2ca156`
  - filled message `7388568dce1bbacc`
- **The window:** read whole.
- **The gate capture:**
  - One run: `grep -c '^== land: THE LANDING CONTROL'` gives 1, `^== RESULT:` gives 1.
  - `== RESULT: GREEN ✅ ==` at :605.
  - `BINDING HOLDS` twice (:12, :606).
  - `pr https://github.com/librationhq/platform/pull/337` at :621.
  - "This gate ran Python 3.14.3".
  - Index tree `1ab835c7897fd45bc0ad04fa64a2a6fd3e505be2` equals `git rev-parse 9077b640c^{tree}`.

## 1. The commit's content: PASS
- `git diff --name-status f3ed1644b 9077b640c` lists exactly five paths:
  - `A evidence/doors/rulings-2-2026-10-14/DOOR-RULINGS2-banner-5149.md`
  - `A evidence/doors/rulings-2-2026-10-14/README.md`
  - `A exchange/RULINGS_2026-10-14.md`
  - `M fix_plan.md`
  - `M session/HANDOFF_LOG.md`
- numstat is 161/21/51/37/6 added, 0 deleted on all five. There is one parent, `f3ed1644b`.
- **fix_plan.md:** +37 −0, which is 36 banner lines plus 1 blank. They sit directly under `## Now (top unchecked item = next pass's work)` and its blank, above the block that was there: MB-1's banner `> **⟢ 2026-10-15 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING ELSE (MB-1).**`.
- **session/HANDOFF_LOG.md:** +6 −0, appended after line 1645.
- **Sealed set:** main's `tools/session.py` `SEALED`, read by ast, has 12 entries. Intersection with the five paths: `[]`.
- **Walled paths:** `[]`. No capture file is carried.

## 2. The doored bytes: PASS
- **Payload:** `git show 9077b640c:exchange/RULINGS_2026-10-14.md | cmp - <H>/…` gives exit 0. Its sha256 is `15b93064f4453e35623eb22cb82deca08f441698e475008f21e96e2d687ea46a`, which is `PIN_PAY`.
- **Carried report:** `cmp` against `<H>/exchange/session-2026-10-11-claude/DOOR-RULINGS2-banner-5149.md` gives exit 0. sha256/16 `b9534b5ae34b2ad0`, 161 lines.
- **README** (sha16 `13f0043eb7fca4ab`):
  - `diff` against the template differs only on line 9.
  - Heading cell == the report's first `# ` line (its :3): True.
  - sha16 cell == the report's sha: True.
  - With the three fills reverted, its sha256 starts `e9930096659c6534`, which is `PIN_README`: True.
- **Banner:**
  - `head == base[:i]+ins+base[i:]`: True.
  - `ins == textwrap.fill(banner with __DATE__=2026-10-15 and the door path, 78, "> ")+"\n\n"`: True.
  - The unwrapped lines == the filled banner: True.
  - Inserted sha16 `d9fa8a827d3a7da0`, the same as the window's real-run line.
  - `2026-10-15` is the commit's IST date: `TZ=Asia/Kolkata git log --date=iso-local` gives `2026-10-15 20:19:18 +0530`.
- **Log:** the appended 6 lines == the entry file with `__DATE__`=2026-10-15: True.
- **Message:**
  - `git cat-file commit` body == `land-msg-rulings2.filled.txt`: True (4262 == 4262 chars).
  - Fill counts are 1 and 1. With `f3ed1644b` and the door path reverted, the sha256 equals `PIN_MSG`: True.

## 3. The texts, sentence by sentence: PASS (advisories A2–A5)
- **The sixteen rulings.**
  - `grep -c -E '^\*\*[0-9]+ — '` on the payload gives 16, numbered 278 through 293.
  - I read each of the message's sixteen lines and each clause of the banner's list against its paragraph. Each states the selected option in the hand's words, and none is false.
  - Ruling 284's selected option was the non-recommended "The hand paces under the limit", and the texts say exactly that.
  - Ruling 290's line is incomplete (A4).
- **Counts.** "sixteen" is the only count of rulings. The other number words:
  - "three conditions" (ruling 13's, all three listed in the trailer);
  - the README's "three placeholders" (true against the template, A5);
  - "two lanes" and "both" (279's and 293's own options);
  - "one" used as an article.
- **Typed values.**
  - The only sha in the texts is the filled base `f3ed1644b`, plus the README's filled sha16.
  - Dates appear only in file names and titles, in the Landing-Basis date, and in the clock-filled `__DATE__`.
  - The one typed time is "11:33" in the trailer (A2).
  - No round number, `-rN` or cut descriptor (regex scan; the only "cut" hit is the verb "cuts").
- **Quotes.** There are 0 quote characters in the banner, entry and README. The message has 2, forming 1 span. That span is verbatim at `RULINGS_2026-10-13.md:49` on main: `q in L[48]` is True, and the lines containing it are `[49]`.
- **Ruling 241** (`RULINGS_2026-10-11.md:29` on main opens `**Ruling 241 — what the public records may carry…`): the texts carry none of his words beyond that span. Ruling 13's conditions are paraphrased, not quoted.
- **The base sentence** "This landing's base is main at f3ed1644b." appears once, and it is true (HEAD^).
- **"No landing before RULINGS-1 cited the 2026-10-13 file":**
  - `git log --first-parent -S RULINGS_2026-10-13 89416c7b7^` prints nothing.
  - `--grep` prints nothing.
  - `git grep -c RULINGS_2026-10-13 89416c7b7^ -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` gives exit 1.
- **"Main carries no cite of the 2026-10-14 file":**
  - `git grep -c -E 'RULINGS_2026-10-14|rulings of 2026-10-14' f3ed1644b …` gives exit 1.
  - `log --first-parent -S` and `--grep` print nothing.
  - `git grep -c -i -E '\brulings? (27[89]|28[0-9]|29[0-3])\b' f3ed1644b …` gives exit 1.
- **Sealed-set sentence:** true (item 1). There is no code and no migration path.
- **Revert sentence:** true. The commit is purely additive (276 lines added, 0 removed), so `git revert` removes exactly the three files, the banner and the entry.

## 4. No account of another door's refusal: PASS
- I scanned the four texts with Python for `refus|reject`. The hits are ruling 280's "count of refusals" and the README's "the window refuses" ×4.
- The only door named is DOOR 5149, in the README heading cell, with SAFE.
- The payload's own question texts (pinned, as asked) mention door 5026's refusals (ruling 289) and door 5120's catch (ruling 286). Those belong to the record of the question, not to an account written by this landing.

## 5. The trailers (§4.9): PASS
- The message's last paragraph has 3 lines: `['Landing-Basis', 'Claude-Session', 'Co-Authored-By']`. They are contiguous and last, and the message ends with a newline.
- `git interpret-trailers --parse` returns all three. The basis opens `founder 2026-10-14 · his word in session from 11:33 IST through the question tool, recorded in the file this landing carries`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <filled>` gives exit 0 and prints the full basis.
- `--base f3ed1644b --head 9077b640c` prints:
  - `sealed set: ✓ none of the 12 sealed paths touched`
  - `append-only: ✓ … fix_plan.md +37 -0 · session/HANDOFF_LOG.md +6 -0`
  - `trailers: ✓`
  - `digests: ✓ 0 claim(s)`
  - `person-data: ✓ clean over 276 added line(s) in 5 file(s)`
  - `check_landing: ✓ all five checks clean`
  - `pipestatus[1]` 0.
- `evals/check_landing.py` itself is unchanged by the commit (`diff --quiet` gives exit 0).

## 6. Rules 36 and 38: PASS
- On main at `f3ed1644b`, each cited line opens as cited:
  - `RULINGS_2026-09-12.md:262` opens `## 13. THE AUTHORITY THAT REPLACES IT…`
  - `RULINGS_2026-10-13.md:49` opens `**275 — The rule-36 road…`
  - `STANDING_AUTHORITY.md:143` opens `**36 · A RULING IS CITABLE ONLY FROM…`
  - `:158` opens `**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE…`
- The texts cite only those four `file:line`s, plus unlined file names.
- The one report the texts rest on is the banner door's, and it is carried. `M-RULINGS2-5148-report.md` is neither carried nor cited; the README names maker 5148 only as the author of the README.
- The payload's own pointer to the hand's state notes is not on main (A3). The landing does not rest on it.

## 7. §3.20, one PR open: PASS
- `gh pr list --state open` gives `[337]`.
- The PR title equals the commit subject.
- The PR body == the message minus its subject, modulo trailing whitespace: True. Not exact: 4176 vs 4174 chars, a trailing-newline difference.
- At my close: `state OPEN`, `mergeStateStatus UNSTABLE` (it was BLOCKED while CI ran).
- `reviews` holds one, by `libration-door`, `COMMENTED`.
- Branch protection: required checks are `success-condition (the oracle)` and `the deterministic checker`; `required_approving_review_count` 0.

## 8. Check runs by the raw API: the oracle green; the CI door could not judge
- At 20:42:50 IST, `gh api repos/librationhq/platform/commits/9077b640c…/check-runs` returned 11 runs. That is the same set of names #336's head carries, and it matches the jobs of `ai-code-gates.yml` and `door.yml` on main.
  - `AI code review (advisory)|completed|success`
  - `console witnesses (vitest)|completed|success`
  - `shard 1 of 6` through `shard 6 of 6`: each `completed|success`
  - `success-condition (the oracle)|completed|success`
  - `the deterministic checker|completed|success`
  - `the door (libration-door)|completed|failure`
  - `uniq -c`: 10 `completed|success`, 1 `completed|failure`.
- I used `gh run watch` only as a wait. Its exit was discarded, and the verdict above comes from the raw API.
- **Diff size:** `gh pr diff 337 | wc -c` gives 43353 bytes, far below the 800,000-byte cap.
- **The CI door's review, verbatim** (id 5535084182, 2026-10-15T14:49:57Z, on `9077b640c…`; 563 chars; it ends cut off as the door posted it):

  > **libration-door — records door, exit 2 → COMMENT** / # Records door — f3ed164..9077b64 / ## THE DOOR COULD NOT JUDGE / exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES. / **Reason:** the harness exited 1: {"duration_api_ms":0,"stop_reason":"stop_sequence","session_id":"36f52b79-9a30-486c-96e0-d49bcf2a2ebf","total_cost_usd":0,"usage":{"output_tokens_details":{"thinking_tokens":0},"input_tokens":0,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"output_tokens":0,"server_tool_use":{"web_sear

- Under ruling 28 this is a could-not-judge, not a refusal and not an approval. The run used zero tokens, so the cap is not the cause.

## 9. Fictional data and the guard: PASS
Main's `packages/spine/pii.py`, loaded with `-I`:
- **Added lines (276):** per-line kinds `[]`; whole-text kinds `[]`, the same with the trailer address set aside.
- **The message:** `['email']`, which is the trailer's no-reply address and the known exemption; with it set aside, `[]`. Net non-fictional kinds: 0.
- **SSH-remote spellings:** 0 in added lines, 0 in the message.
- **The account name** (`id -un`, never printed): 0 added lines, 0 in the message. A case-insensitive check for the account name, `/Users/` and `/private/tmp` over the diff, the message and the PR body gives 0, 0 and 0.
- **At-signs** in added lines: 0 in every one of the five files.
- **His marks:** `⌁` or `⚑` occur 0 times in the diff.

## 10. The clone and the host left as found: PASS
- The clone's porcelain is 0 at close, and HEAD is still `9077b640c`.
- I deleted nothing of the hand's. I deleted only `<S>/5150/`.
- H's two dirty lines are the hand's own (STATE above).

## The reading (door 5149's A1): judged not a rule-36 collision; recorded as advisory A1
**Against the lines:**
- **Rule 36's last sentence** ("A landing that **records** a ruling cites only **prior** rulings", `STANDING_AUTHORITY.md:146`) is met by number. The trailer cites only rulings 275 and 13, both on main at the base. No ruling from 278 to 293 is cited as authority, and main carries no cite of them (item 3).
- **The basis's shape is the founder's own.** Ruling 275's selected option (`RULINGS_2026-10-13.md:49` on main) names exactly this shape for a rulings file, "its basis your dated word given now plus ruling 13 (on main)". The same option says the road "leaves rule 36 exactly as you ruled it" (`grep -o` on :49 matches). So the founder has read a rulings-file landing that rests on his dated word plus ruling 13 as consistent with rule 36.
- **RULINGS-1 took the same reading and landed.** Door 5115's A1 made the same strict reading. RULINGS-1's commit message on main (`89416c7b7`) records that, and records that he kept the basis at the 18:24 IST hold on 2026-10-13.
- **The alternative reading has no exit.** Rule 36's first sentence read strictly would let no rulings file ever land on his dated word, because that word is first recorded by the very landing that carries it.

**The distinction a reader should keep:** RULINGS-1's dated word was his direction to land that file. No word of his dated 2026-10-14 directs this landing. Its "first and alone" rests on the hand's extension of ruling 275's road from the 2026-10-13 file to the 2026-10-14 file. The texts disclose that extension: "on ruling 275's road", "walks that road for the file of 2026-10-14". It is a disclosed reading on a ruling he has already applied to the identical case, not a decision of an open fork. So I record it rather than refuse.

## BLOCKING
**None.**

## Advisory
- **A1. Ruling 275's road is extended by the hand, not ruled for every rulings file.**
  - The founder's 2026-10-14 word is established as the payload's record, which is carried, and as H's state notes at 11:39, 11:48 and 12:04 IST, which are not on main.
  - Not established: any 2026-10-14 artifact of his that directs this landing.
  - The road's application here is the hand's extension of ruling 275, disclosed in the texts.
  - Recommendation for the hand: put to him, in a digest, whether ruling 275's road stands for every rulings file. Then the next file does not rest on an extension.
- **A2. "from 11:33 IST" in the trailer drops the payload's "about" (`RULINGS_2026-10-14.md:3`, "present from about 11:33 IST").**
  - The exact minute rests on H's `STATE-2026-10-11.md:1931` ("His word at 11:33"), which is not on main.
  - Door 5149's A4 noted this; the wording is not false.
- **A3. The payload's preamble points the hand's 11:36 diagnosis to `STATE-2026-10-11.md` "under that clock", but main's copy cannot show it.**
  - `git grep -c 'THE FOUNDER IS PRESENT (from about 11:33|11:36 IST' 9077b640c -- …STATE-2026-10-11.md` gives exit 1; main's copy is 427 lines.
  - The landing does not rest on it, so rule 38 is not engaged, but a reader of main cannot retrieve it.
- **A4. Ruling 290's line in the banner and message leaves out the selected option's "ruling 28 for any remainder" (`RULINGS_2026-10-14.md:43`).**
  - Door 5149's A6 noted this; the line is incomplete, not false.
- **A5. Counts and tense.**
  - "three conditions" (trailer and entry) and the README's "three placeholders" are counts beyond "sixteen". Each is true and enumerated.
  - The banner's "the landing engine and every landing it cuts rest their basis on this file" is in the present tense, about a unit that has not landed.
    - It is a real dependency: the clone's `origin/claude/landing-engine-5143` (`3e564e0f3`) cites ruling 278 or the file in `tools/landing/__init__.py`, `carry.py` and two manifests.
    - The tense is prospective.
- **A6. The CI door's run was a zero-token harness exit, not a judgment.**
  - Under ruling 28 a could-not-judge does not block only with the oracle green (it is) and two checkers that built none of it signed: door 5149, and this report.
  - A merge must not record the door's COMMENT as an approval.
- **A7. My own slip, disclosed.**
  - One search piped `git grep` into `cut`, which hid its exit status.
  - I re-ran it without the pipe and it gave exit 1 (0 matches). The figure above is from the re-run.

## Could not verify
- Any founder-authored artifact (a GitHub comment or review) for his 2026-10-14 word. Only the hand's records of it exist.
- His words at 11:33 beyond the hand's state notes.
- The served model of the CI door: there is no meta line, because the harness exited before serving anything.
- The cause of the CI door's harness exit. The hand's `INV-CI-DOOR-5151.md` exists in H; I did not read it.
- Anything after 20:43:13 IST: the merge, and main's later state.

SAFE
