*Saved verbatim by the orchestrating hand from worker 5019's SubagentHandback message (DOOR-R2-records-325, the §4.7 records door over pull request #325; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:59 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5019: records door over pull request #325 (R-2, third freeze), THE_HANDOFF §4.7

**Who and when.** I am worker 5019, a read-only records door. I built nothing in R-2 and reviewed none of its texts before this. I started at 17:19:20 IST. The session limit stopped me at about 17:25, and I resumed at 18:49:24 IST. I finished at 18:55:58 IST. All times come from `date`. My system context names the model as Opus 5.5 (`claude-opus-5-5`); I cannot read back my effort setting.

**What I measured first.**
- On resume, the clone's HEAD is still `e4933797ea32b331caf8c912261355b48586a41c`, with `git status --porcelain` empty.
- At the moment I stopped, facts 1, 2, 4, 5 and 6 were complete. Fact 3 was partly done, and facts 7 and 8 were still open.
- Remote main is `a2eed0dfb42a3416b5ef437168285d245d555c81`.
- #325 head is `e4933797e`, its only parent is `a2eed0dfb`, and `rev-list --count` gives 1.

**What I did and did not do.**
- I edited nothing, ran no window or gate, and made no git write, fetch or push in any checkout.
- I read the remote only through `gh api`, `gh pr view`, `gh run view --log` and one `gh run download` of the door's artifact into my own scratch.
- I re-ran door 4960's scan script. It writes only to its own `mktemp` directory.
- My scratch at `/private/tmp/claude-501/5019/` was deleted at 18:55:58 IST.

## The eight facts

**1. Shape: holds.**
- `gh pr diff 325 --name-only` and `git diff --name-only a2eed0dfb e4933797e` list the same eight paths: the six payload files, `fix_plan.md` and `session/HANDOFF_LOG.md`.
- `--numstat` shows 0 deletions on every path. `fix_plan.md` is +28 −0 and the log is +20 −0, out of 1384 insertions in total.
- **fix_plan.md.** The base equals the landed file with lines 19–46 removed (`cmp` exit 0), so every base line is present, in order.
  - Line 17 is `## Now (top unchecked item = next pass's work)` (the only match) and line 18 is blank.
  - Lines 19–45 are one contiguous blockquote (0 lines without `>`), followed by one blank line, directly above the 2026-10-04 banner.
  - The block equals the window's `textwrap.fill` of `banner-r2-3.txt` (True).
- **The log.** The base plus `\n`, then `r1/log-entry-resume.txt`, then `log-entry-landing-r2-3.txt`, equals the landed log (`cmp` exit 0). The resume entry comes first and the landing entry second.

**2. The doored bytes: holds.**
- For all six files, `git show e4933797e:<path> | shasum -a 256` and `wc -c` equal `PAYLOAD-SHAS.txt`, the frozen copies and the message table (message:7–12). Each sha appears once in the message.
  - STATE `cbffb159…` 111580
  - BATCH `7a378340…` 39279
  - REFUSALS `f9f34cd0…` 9567
  - register `def08419…` 286355
  - RULINGS `ac0f7516…` 24814
  - labelled copy `3e12ea7c…` 19018
- The five texts door 4999 pinned in its A5 still hash as it read them:
  - window `321ff27b…`
  - message `41a194f5…`
  - banner `22dc0a57…`
  - landing entry `b341564f…`
  - resume entry `b8c3d8df…`
- The landed log and banner are rebuilt from exactly those files (fact 1).

**3. Banner and message facts: one false fact (B1). Everything else I checked holds.**
- **Freeze clock.** 15:14:20 matches `FREEZE-TIME.txt`.
- **The batch.** "Items 1–16 … closed … 14:46" matches BATCH:194.
- **The rulings.** The file carries 22 headings, 235–256. RULINGS:3 records "twenty-two questions in six rounds" at 14:45:31.
- **The in-flight count.** By my own count, 26 register rows have a cell reading exactly "in flight". The 7 continued rounds are at rows 224, 242–246 and 248; the other 19 are dispatches, and row 251 (4983) is among them. The table's last column names 16, and message:44 names 10.
- **#324.** It is CLOSED with `mergedAt` null and was closed at 04:44:32Z. Its door review, 5481880587, is CHANGES_REQUESTED at 04:22:45Z.
  - The scratch copy `S/r2/libration-door-review-324.md` is byte-identical to GitHub's review body (`cmp` exit 0).
  - The meta line at :7 names claude-haiku-4-5-20251001 and claude-opus-5, with effort xhigh. Message:20 relays it correctly.
  - The headings `Ground 3-A …` and `Ground 3-B …` are quoted verbatim in message:20, with "(BLOCKING)" rendered as "each marked BLOCKING".
- **"CI's ten checks went green" on #324.** #324 had eleven check runs: ten `completed|success` and the door `completed|failure`. The count of green runs is true.
- **Door 4923.**
  - Round 1 REFUSED on nine items (B1–B9), round 2 SAFE, round 3 REFUSED. Register row 141 calls round 3 "the door's second refusal of this banner".
  - Round 3's headings B1–B4 are verbatim in message:20.
  - Its could-not-verify list of four is carried in full.
- **Door 4960.**
  - Copies made at 15:03 (its report, line 5).
  - Scan figures: `hits 59; unlisted 6` as measured and `hits 53; unlisted 0` after redaction (report lines 26 and 29). The six unlisted hits are five lines, with REFUSALS:60 under two classes.
  - Its condition quoted at message:16 is verbatim from report line 182, and its span-list clause from line 210.
  - Its advisories A2–A4 are relayed accurately.
- **The 49 changed lines.** I re-derived them myself with `difflib` against `S/4960/payload`: 49 changed or added lines, 0 deleted.
  - Register: 8 rows replaced (206–208, 211–212, 218, 220, 223) and 28 added (226–253).
  - BATCH: 52, 70 and 92 replaced, plus 197–200 added.
  - STATE: 49 replaced, plus 426–427 added.
  - REFUSALS: 60 replaced, plus 2 lines added.
  - So 36 + 5 + 8 = 49. The "2 in the batch, 34 in the register" split holds.
- **The seven redactions.** I classified them without printing any span.
  - STATE:49, BATCH:52, :70 and :92, and register:237 and :241 replace option-text spans and cite rulings.
  - REFUSALS:60 replaces an account path with `/Users/<account>`. That makes six and one, as the message says.
  - The four end-of-file notes give counts 1, 3, 1 and 2, and name the original shas.
- **The scan, re-run by me.** `sh S/r2/scan-r2-3.sh <clone> H` (script sha `21ad0d29…`) printed `hits 53; unlisted 0` with exit 0 over the landed clone.
- **"Read by the fresh door before the gate."** Door 4999 finished at 16:39:44. The commit is dated 17:17:25 IST, and #325 was created at 11:47:30Z.
- **Door 4920.**
  - Its register rows are 121, 122, 124, 126, 128 and 140: a reading and five scans. No row comes after 140, so "has not read this one" is true at the freeze.
  - The labelled copy says "Finished … 08:05:44" and carries eight advisories in its reading, six could-not-verify items (the 107 reports among them) and a last line `REFUSED`. All of these match message:18.
- **The register's model column.** It records Opus 5.5 xhigh for doors 4920, 4923, 4925 and 4960.
- **Log clocks.** I sampled 08:09, 08:30, 08:49, 08:52, 09:16, 09:28, 10:23, 10:56, 11:12 and 14:57:07. Each matches a dated section of the frozen state notes or ledger.
- **Wave-table shas.** All 40 hex ids in message:24–46 resolve as commits in the local repository. 14 of the 15 unit tips are ancestors of the branch the table names. **STORE's is not (B1).**

**4. Commit = PR: holds.**
- `git log -1 --format=%B` differs from `land-msg-r2-3.txt` only by the newline that `%B` itself appends. The raw commit object's message equals the file byte for byte (`cmp` exit 0); `git cat-file commit a2eed0dfb` shows the same pattern.
- The PR title equals the subject (`cmp` exit 0).
- The PR body equals message lines 3–50 apart from trailing newlines. That is the body plus the trailers, because `land.sh:585` pipes `%b` into `gh pr create`.

**5. Nothing of his: holds.**
- The diff has 0 `-` lines and 0 lines carrying ⌁ or ⚑ (none added either).
- No path is under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and none matches `DOSSIER`, `crucible/ANSWERS` or `.env`.
- None of the eight paths is in `tools/session.py`'s SEALED list (lines 108–121).
- No existing line changed, so no blank is filled.

**6. The capture: holds.**
- `land-capture-r2-3.txt` is 627 lines with one `== land: THE LANDING CONTROL` header.
- It has one `== RESULT: GREEN ✅ ==`, at line 596.
- `BINDING HOLDS` appears exactly twice, at lines 12 and 597.
- `pull/325` is at line 615.
- `-- 4 · verifying · index tree dcd198fe80a5c9ccc68fae75e4e6f5233746077b` equals `git rev-parse e4933797e^{tree}`.
- Line 618 reads "This gate ran Python 3.14.3".
- vitest: 371 of 371 passed. Every oracle gate shows ✓, with two waivers marked "WAIVED … NOT REMOVED".

**7. The model that judged: CI is not all green, and the door could not judge, twice.**
- **CI.** Readings at 17:22:51, 17:24:19 and 17:25:30 showed the shards and the door in progress. Then I was cut off.
  - At 18:49:36, using `gh api …/commits/e4933797e…/check-runs`, there were **eleven** runs, not ten. Ten read `completed|success`: AI code review (advisory), console witnesses (vitest), shards 1–6, success-condition (the oracle), and `the deterministic checker`. The last of these is `door.yml:155-156` and is not in §4.5's list.
  - **`the door (libration-door)|completed|failure`.**
- **Reviews.** There are two, both by `libration-door[bot]` and both `COMMENTED`.
  - **5483217868**, run 38136856192 attempt 1, at 12:01:03Z.
  - **5483455921**, attempt 2, at 13:20:44Z. Attempt 2's job ran from 18:50:10 to 18:50:47 IST, after the hand's 18:47 reading.
  - Both carry the heading `## THE DOOR COULD NOT JUDGE` and the door's own statement: "exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES."
  - Attempt 1's reason: "the harness exited 1", with `output_tokens` 64000, all of them `thinking_tokens`, and a log line saying "brief written to door-transcript.md (544,368 bytes of user turn)".
  - Attempt 2's reason: "the harness exited 1", with `duration_api_ms` 0 and every token count 0. No model call was made.
  - The hand's saved copy of review 5483217868 equals GitHub's apart from a trailing newline.
- **The meta line.** Neither review carries a `model served:` line. The artifact `door-report.md` carries none either. The log's could-not-judge line is cut by the program before any usage-by-model field. The artifact's brief records only the request: `model: opus; effort: xhigh`. **The served model for #325 is NOT ESTABLISHED.**
- **The variables** (`gh variable list`): `DOOR_MODEL opus`, set 2026-09-12T11:36:08Z, and `DOOR_EFFORT xhigh`, set 2026-09-10T06:02:33Z. Both job logs show these values. `opus` is an alias. On #324 it served claude-opus-5, with claude-haiku-4-5-20251001 alongside.
- **Most capable?** I cannot establish whether the served model is the most capable the harness could reach on that path. Nothing from #325 names what served.

**8. The declared basis: what the repository can show holds; the continuation command is NOT ESTABLISHED.**
- `git interpret-trailers --parse` returns exactly `Landing-Basis`, `Claude-Session` and `Co-Authored-By`, from message lines 48–50. Line 47 is the only blank line above them.
- `python3 -I clone/evals/check_landing.py --message land-msg-r2-3.txt` printed the founder 2026-10-11 basis and exited 0. CI's `the deterministic checker` is success.
- **The rulings half** can be verified from the repository. The rulings file lands in this commit, with 22 headings, 235–256, recorded by the hand "given in session through the question tool" at 14:45:31. Ruling 237 is at RULINGS:13 and ruling 241 at :29. I cite their option texts by reference only.
- **The trailer's quoted clause** appears in full only at BATCH:163, the hand's own record. RULINGS:29 carries only its opening words, inside the selected option.
- **The continuation command and its section 8: NOT ESTABLISHED.** The command exists only in the session, and message:22 says that the hand attests it.
- No sealed path moves. #325 has no comment or review by any person.

## §4.6, as it reads now (18:54:21 IST)

1. **This door: REFUSED** (B1).
2. **Not met as written.** There are eleven runs: ten `completed|success` and the door `completed|failure`. §4.5 requires all of its named runs to be `completed|success`, and the door is one of them.
3. **Not met as written.**
   - `gh pr view 325` reads `OPEN · UNSTABLE`.
   - Every review is by libration-door, but the most recent is `COMMENTED` (a could-not-judge), not `APPROVE`.
   - The protection carries `required_pull_request_reviews` with `required_approving_review_count: 0`. Its required checks are `success-condition (the oracle)` and `the deterministic checker` (strict, both success). `enforce_admins` and linear history are both true. So GitHub requires no approval, and the door's failure is a non-required check, which is why the state reads UNSTABLE.
- **Ruling 28** (`exchange/STANDING_AUTHORITY.md:68–73` on main) records a could-not-judge as could-not-judge, and it may never be written as an approval. It does not block, provided the oracle is green and at least two checkers that built none of it signed. A checker that judges and refuses always blocks.
- This door judged and refused. So #325 does not merge as it stands, however §4.6(3)'s COMMENT clause and ruling 28 are reconciled.

## BLOCKING

**B1. The message's wave table names the wrong branch for STORE's tip (§4.7(3)). Records landing in this same commit contradict it, and so does git.**
- **The claim.** Message:32, the STORE row, gives branch `claude/store-gate-cures-4862` and "tip at the freeze" `830c3c157 [112]`. The message is the commit body and the PR body.
- **The landed register.** Row 217 says "on the STORE landing branch `claude/store-gate-cures-4862-r2` at `830c3c157`".
- **The landed state notes.** STATE:210 says the hand verified "tip `315a46e23` on `claude/store-gate-cures-4862-r2`". STATE:234 says "STORE's landing set: `claude/store-gate-cures-4862-r2` at `830c3c157` (fast-forward `claude/store-gate-cures-4862` onto it)". That fast-forward is a plan, and it never ran.
- **Reproduction in H:**
  - `git merge-base --is-ancestor 830c3c157 refs/heads/claude/store-gate-cures-4862` → NOT-ON.
  - That branch is at `758fb6b9e`. Its newest reflog entry is 2026-10-11 04:24:07 +0530, before 830c3c157 existed and long before the 15:14:20 freeze.
  - `git branch -a --contains 830c3c157` → `claude/store-gate-cures-4862-r2` and `claude/store-native56-4965`.
  - The other 14 unit rows all pass the same ancestor test.
- **Why it blocks.** This is a fact in the permanent record, and records landing in the same commit contradict it. That is the class of ground 3-B, on which #324 was refused and closed. §4.6 says a "SAFE with a defect" is not a landing either.
- **The cure is the hand's.** Correct the STORE row's branch to `claude/store-gate-cures-4862-r2`, re-gate and re-cut, then send it to a records door. Fast-forwarding the local branch afterwards would not make "at the freeze" true.

## Advisory

- **A1. §4.5's list of ten check runs is out of date.**
  - Since `187deac9c`, `door.yml` adds `the deterministic checker`, so CI emits eleven runs. Main's protection requires that run alongside the oracle.
  - I read all eleven, and §4.5 should name the eleventh.
  - §4.6(3)'s "once it does [carry `required_pull_request_reviews`], the door's APPROVE is required" does not fit the present rule: the object is present with a count of 0.
- **A2. The repository door could not judge on two consecutive attempts.**
  - Attempt 1 had 64000 output tokens, all thinking, with exit 1 and a 544,368-byte brief. Attempt 2 had zero API time and zero tokens.
  - These fit a cap on output and a run that never reached the model, but **I have not established the cause**.
  - Neither attempt is a refusal. Neither may be written as an approval (ruling 28).
- **A3. The served model is not visible.** A could-not-judge carries no `model served:` line, so ruling 7's check (§4.7(7)) has nothing to read on #325. The register records Opus 5.5 for this session's own doors, while #324's door served claude-opus-5 under the `opus` alias. Whether the CI harness path could reach a more capable model is not established.
- **A4. If the hand re-cuts for B1, door 4999's open advisories could be folded in at no extra cost.**
  - A2: "the second freeze's bytes are a prefix of each" is false for the STATE and BATCH copies, because of the in-line redactions.
  - A3: "twenty-two rulings" will read stale once 257–258 land.
  - Any edit goes back to a door.
- **A5. My slips, on the record.**
  - In one read-only zsh loop I used `path` as a variable name. That clobbered PATH for the loop and printed only "command not found"; I re-ran it with another name.
  - Two `ugrep` patterns hit complexity errors.
  - The door artifact I downloaded (the brief, 546,798 bytes, which includes the PR diff) was read only by `grep`. One printed grep line showed the opening of a rulings-file line that lands in this commit. I reproduce none of it here.
  - My tool output showed the attribution address once, in a PR-body diff, and a review's session id, which I masked. Neither appears in this report.
  - No walled path was opened or printed.

## Could not verify

- **The founder's continuation command and its section 8.** They exist only in the session, so they are NOT ESTABLISHED, as message:22 says.
- **The served model and effort of either door run on #325.** No meta line exists. The request was `opus`/`xhigh`.
- **Why the repository door could not judge** on either attempt.
- **Whether an automatic push reviewer accepts the payload.**
- **The window's network checks at the time it ran.** I read the window but did not run it. The remote's main is `a2eed0dfb` now.
- **Every clock in the log entry and message.** I sampled ten. Door 4999's clock table covers the rest, and I did not re-derive it whole.
- **The live originals of the redacted files.** I verified the redactions against door 4960's copies and the notes' counts, not against the session's live files.

REFUSED
