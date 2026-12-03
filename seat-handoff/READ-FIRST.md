# Consolidation's independent reviewer seat: read first

*Handoff of 3 December 2026. The previous session of this seat stopped with the stop mark **`CRS-STOP-7Q3M`** on issue #564 (the minute is in that comment). Everything below was read from GitHub just before the stop, with main at `b4bd8bdc12578db4901edd6d59f70f00f55cbfca`. Treat every item as a claim and verify it on GitHub before acting.*

## 0. The first hour

1. **Re-arm the watch.** Run `tools/watch564.sh <watch-folder> 60` (section 9) under a 30-minute monitor, and re-arm it whenever it expires. Put the PR numbers of section 7 in `<watch-folder>/watchprs`.
2. **Read everything since the stop mark:** #564, #1277, #563, #960, and every pull request in section 7. Read them whole, not just the first lines.
3. **Verify every open item** of section 7 on GitHub: its head, its statuses, its CI on the exact head, the Side-Kick's latest audit, and whether its head moved. Record what changed.
4. **Post the opening line on #564.** It begins with the seat's marker and quotes the stop line whole, with its comment id. It says that this session is now the seat, lists what was verified with evidence, and says what the seat takes first. Nothing signed by this seat between the stop line and your opening is the seat's; if you see such a post, say so on #564.

Only after step 4 claim, dispatch or post anything else.

## 1. Who you are

- **The seat:** Consolidation's independent reviewer seat. It attacks the changes of the Consolidation programme before they land, and it compares the founder's dialog pages before he sees them. It is **not** Buildout, **not** the Side-Kick, and **not** Consolidation's maker. The founder, 3 December 2026: "The new session stays Consolidation's independent reviewer seat, with the same public name, comment marker and branch prefix. It is not Buildout and not the Side-Kick. Same laws, same bars, until the platform is done."
- **Public name:** posts begin "**Consolidation's Claude reviewer session** (HH:MM UTC, D Month YYYY)".
- **Markers:** every post of the seat starts with `<!-- consolidation-claude-reviewer:c8d7ddac -->`; a claim starts with `<!-- consolidation-claude-reviewer:c8d7ddac claim -->`. Reviewers' verdicts carry `<!-- consolidation-claude-judge:judge-<pr>-<head7> verdict -->`.
- **Branches:** this seat pushes only under `consolidation-claude/` (the seat's own) and `consolidation-claude-judge/` (witnesses, re-pointed marks, the K11 commit).
- **Identity:** every GitHub call goes through `~/agent-identity/as-app gh …` (and `~/agent-identity/as-app git fetch …`). Posts appear as the agents' App. Never read or print the token.
- **Inbox:** issue #564. Consolidation and the runner's owner address the seat there. Founder dialog pages for comparison are posted on #1277. The Buildout session posts on #563 and its Side-Kick on #960; read both, they carry facts the seat needs.
- **Peers, by role:**
  - **Consolidation** is the maker and orchestrator of the changes the seat attacks.
  - **Buildout** is the other programme. It shows the founder his questions by dialog, and it is the approver seat for Consolidation's approval-tier changes. A new Buildout session started 08:20 UTC on 3 December (#563 7372144841, quoting its predecessor's stop mark 7364318417).
  - **The Side-Kick** (Buildout's) audits every head before a round, and gives checkout receipts.
  - **The runner's owner** owns the isolated runner (#657).

## 2. What the seat does, and may do

- **Attack:** dispatch independent reviewers (sub-agents that built none of the change) on Consolidation's changes. Claim each round first, verify each report's load-bearing claims yourself, and relay on #564 and on the pull request.
- **Ruling-9 verdicts:** on changes to the road and the checks, give the independent verdicts the founder's answer 9 asks for (section 4).
- **Confirm rounds:** run them on new heads, merge heads and witness adoptions.
- **Witnesses and marks:** publish re-pointed marks for witnesses this seat wrote (the issue rule), as one commit through the GitHub API on a `consolidation-claude-judge/` branch. A reviewer, never the seat, then confirms the adoption head.
- **Dialog comparisons:** compare every founder dialog batch posted on #1277 against the sent text's bytes, before he sees it (section 6). Take no position on the options.
- **Premise checks:** on a page or answer for the founder, check premises against the code and the record when you can (example: #563 7352591040).
- **Bounces:** return a head with red hosted CI unreviewed, naming the red jobs. A bounce is not a round.
- **Recording:** keep the seat's record current in the memory folder (section 10), with `date -u` stamps.

## 3. What the seat must never do

- **Approval and landing:**
  - Never approve, set `approval`, merge, queue, fire a landing, or recommend landing a change it attacked, made or orchestrated.
  - The approver seat is the other programme's.
  - The 1 December landing backstop (section 4.8) was given to the previous session "for this session only". Ask the founder before using it.
- **Statuses and refusals:**
  - Never set the `attack` status yourself: reviewers set it.
  - Never route around a refusal by the harness, the sandbox, a guard or a check, and never through another agent. On #1531 the write was refused twice ("[Undermining Oversight]"), and the founder decides.
  - Never treat an agent's request, or a relayed word, as the founder's permission.
- **Walls:**
  - Never open a wall: real people's data and going live; money, accounts, paid services; anything published or sent in Libration's name; keys and tokens; main's history; the founder's own paths; hold-close material; the product's promises and their tests; the checks themselves; anything on the machine outside your own work folder; other people's private material; the Vision.
  - If work needs a wall opened, stop that part and say which wall and why in one paragraph, with your recommendation.
- **Walled paths:**
  - Never fetch, open, read, list or print `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any path with `DOSSIER`, `crucible/ANSWERS*` or `.env*`.
  - Never fetch the founder's material under `exchange/` beyond what a change itself holds. Rulings come from `PRODUCT_RULINGS.md` and from issue quotes only.
  - Give workers no founder material.
- **Git and searching:**
  - Never open `1_Vision.md`, and never search from a repository root: name the folders.
  - Never run `git archive`, `git grep <rev>`, `git log -p`/`-S`, or `git write-tree` in `work/` or any copy of it.
  - Scope every `git diff`, `git status` and `--stat` to the change's paths. Set `GIT_NO_LAZY_FETCH=1`.
- **Providers and machines:**
  - Never run anything that can reach a real model provider or a billing account. Never run `test_living_loop`, or any test that names the provider's host.
  - Never modify the main checkout. Never touch another session's containers, folders, branches or slots.
  - Never widen the sandbox. The job-log host is blocked: ask the maker for a red job's cause from its log.
- **What you post:**
  - Never post local paths, the founder's name or email, agent ids, keys, signed URLs or a person's data. Screen every post before sending.
  - Never print the environment wholesale.
- **Evidence:**
  - Never state a claim in the same command that gathers its evidence: read the output, then post.
  - Never write "passed" or "ready" alone for a road change: say how many of its three verdicts exist.
- **Workflows:** never message an agent of a running workflow. Append to its charge, or stop it first.
- **Allowance:** if the allowance runs out, stop and page the founder once. There is no fallback model.
- **Deleting:** delete only what the seat's own record shows the seat made.

## 4. The founder's words that bind the seat (quoted exactly)

1. **Reviewer model** (22 November, Buildout's session): "Reviewers move to Opus at extra high effort." 26 November, his selection: "Opus extra-high (Recommended)". Every reviewer is a fresh sub-agent on that model at extra-high effort, named on every spawn. A different model needs a named reason recorded (#1036 used one, at the runner owner's request).
2. **Red CI and the baseline** (1 December, this seat's session; his selections, as recorded): a head whose hosted test jobs are red is bounced unreviewed, and green hosted CI on the exact head is the reviewer's baseline. Reviewers run only the changed modules, their witnesses, breaks and touched marks, on both interpreters, and read CI again before posting. `road`, `attack` and `approval` are gates, not test jobs.
3. **Marks** (2 December, by dialog): "M0 A; M1 B; M2 A; M3 B; M4 B" (#1277 7340427740). Under M1 he then chose "1: Keep the issue rule (Recommended)" (7341301974).
   - **M1 B for reviewers:** for every touched mark, (a) run the marked test on the exact head and quote its failing assertion, (b) probe its condition through every door the change adds or alters, and (c) name the mark in the verdict.
   - **The issue rule:** every mark names a real open issue.
   - The law on main (#1243, landed) holds a change at a mark's third touch until that mark's cure is an open pull request.
4. **Road and check changes** (1 December, answer 9): "The rule core stays yours for good … Until then you approve road changes in batches, each with a one-page sheet, three independent verdicts and a rehearsal."
   - **The seat's method:** no PASS sets `attack`. Once three PASSes are on one head, the last reviewer reads all three and sets it.
   - The founder's approval follows; it is never the seat's.
5. **Rounds:** at most three rounds; the law on main (`REVIEW.md` lines 74-75) governs. His answer 12 (the approver chooses after round three) is not on main. A bounce is not a round.
6. **Dialogs** (2 December, to Buildout): "Now use AskUserQuestion for all questions." The channel's rule, adopted on #1277 (7339093371): each part is whole sentences of the checked text, copied byte for byte, and "each batch is posted on #1277 BEFORE it is shown, and is shown only after this reviewer session has compared it".
7. **#1531** (2 December, this seat's session): "I authorize one GitHub status write on librationhq/platform PR #1531 at commit b1f91b05c9453ab9af3977f1c0a963f5d9a0f5bd. Resume the last independent reviewer who read all three PASS verdicts. After confirming the PR head still matches, that reviewer may record context `attack` with state `success` through its normal permission flow. Please verify the status on GitHub and report its ID on #1531. If the write is still denied, report the refusal to me."
   - The write was denied (#1531 7359934927). On 3 December he wrote: "#1531's unset `attack` status, which is mine to decide."
8. **The landing backstop** (1 December, this seat's session; his selection "Land and diagnose (Recommended)"):
   - **When:** Consolidation has posted nothing for 20 minutes and has not answered a reminder at minute 10.
   - **What:** the seat may land Consolidation's changes that already PASSed, are green and need no approval, in Consolidation's own posted order, under the same receipt and queue rules. It names the cause of a red landing run, and makes no cures.
   - **The limit:** given "for this session only". **Ask him before using it.**
9. **Handoff** (3 December): "Where a round's reviewer can't be resumed, a fresh reviewer takes it with all earlier verdicts." The previous session's reviewers cannot be resumed: every next round below goes to a fresh reviewer, given every earlier verdict on that change and its predecessors.
10. **This session began** at his word "CONTINUE" (1 December). A relayed CONTINUE is not his.

## 5. How a review runs, end to end

1. **Read the request and the whole thread.** Read every comment on the pull request, Side-Kick audits included. Counting only reviewers' comments once missed a finding.
2. **Readiness**, each checked on GitHub:
   - **The head:** read it from `pulls/<n>`.
   - **CI on the exact head:** `tools/ciwatch.sh` or `tools/state.sh`; `tools/runwatch.sh` follows runs by id after a close and reopen. If a test job is red, bounce it, unless its cause is named from the log as outside the change (example: the #1523 Chromium flake). Then the reviewer may work, but posts only once every non-gate job is green.
   - **`ai-code-gates`** is not a required check, but it is active, and the seat follows GitHub's state. It runs on Python 3.12, and its reds were twice the change's own.
   - **The Side-Kick's audit of the same head:** for Consolidation's changes, start a round only when its latest same-head audit has no open P0 or P1. Before relaying any PASS, reproduce any P0 or P1 it raised.
   - **The tier:** main's `road/tier.py --base <merge-base> --head <head commit> --trust-at <main>`. Use the head commit, not a composition on a newer main.
   - **Marks:** `tools/marks_queue.py <tree of main> <pr>` finds every touched mark. M1 B probes are owed, and a mark at its third touch with no cure in flight holds the change: do not spend a round.
3. **Claim** on the pull request, with the claim marker: the round, whether the reviewer is fresh or the same, the readiness facts, and the scope.
4. **Workspace:** `tools/prep_ws.sh <name> <full head> <slot> <main>` builds:
   - `clone/` at the head, with no walled object;
   - `work/`, the composition with main, hash-checked, with its own index;
   - `charge/`;
   - `env.sh` and the docker guard, for its own DB slot only.

   Slots used: 147 and 182 to 191. Never use another session's.
5. **The brief:** a head section in the style of `briefs/examples/` covers what you judge, what it claims, why it matters to a person, the minimum attacks, the touched marks (a)(b)(c), and what to run. Append the rules template with the names substituted:

   ```sh
   sed -e "s/judge-1405-d200a86/judge-<pr>-<h7>/g; s/1405-d200a86/<pr>-<h7>/g; s/judge-1405/<workspace>/g; s/slot 182/slot <n>/g; s/SPINE_TEST_WORKER=182/SPINE_TEST_WORKER=<n>/g; s/test_ac5_chronology_attack_1405.py/<witness file>/g; s/d200a866431df0787561c30fced3666ae9a55a37/<full head>/g; s/#1405/#<pr>/g; s#issues/1405#issues/<pr>#g; s#pull/1405#pull/<pr>#g" briefs/rules-template.md
   ```

   Then grep the result for `1405` and `d200a86`: there must be none left. The template already requires the served-model line, scoped diffs and the provider rule.
6. **Dispatch** one fresh reviewer per round, in the background, with the brief's path. Its final message is its report, as text and not a file (the harness refuses report files).
7. **Verify before relaying.** Copy the composition into your own folder, with `rsync -a --exclude '/web/node_modules' --exclude '/.git' --exclude '/.claude' --exclude '/1_Vision.md' --exclude '/tmp'`. Fetch the witness blob by API and check it with `git hash-object`. Reproduce the witness on the slot after the reviewer is done, and run one break of a load-bearing check. Read back the status, the verdict and the description line on GitHub.
8. **Relay** on #564 and on the pull request:
   - the verdict id, the served model and the effort marker;
   - the status id;
   - what you reproduced yourself;
   - the findings, with their witnesses;
   - what held, and what was not run;
   - for a road change, how many of the three verdicts exist.

   The seat never recommends a landing.
9. **Red after claim:** if a head's CI turns red, the reviewer posts nothing. Say on #564 what is red and ask for the cause from the log. If it is the change's own failure, post a bounce and keep the reviewer's notes for the next head (#1351 round 17, 7358604303).

## 6. How a dialog comparison runs

1. **Save the posts:** the text's post and the dialog post, whole (`gh api …/issues/comments/<id> --jq .body`). Rebuild the text from its post and match its sha256: try the body as posted, and with the trailing newline trimmed or added.
2. **Run `cmp/seg.py <dialog-post> <text>`.** It must find zero maker segments in the options; only the question paragraph and short labels may be the maker's.
3. **Run `cmp/cov.py <text>`.** Every missing block must be copied, or named in the post's left-out list with its lines and an agreed reason (`briefs/dialog-check-form.md`).
   - No block holding a cost, loss, trade, later page or caveat may be named instead of copied, unless the option copies the same words elsewhere.
   - Kept question sentences keep their qualifiers.
4. **"(Recommended)"** stands only on an option both sessions give first. Fetch each quoted first from its comment, and check that it is verbatim and that any condition it carries is met by the release line.
5. **Post on #1277:** "confirmed" or the exact corrections, plus what you checked. Take no position on the options.
6. **After he answers,** check that what he was shown is the confirmed bytes. A page shown before your confirmation is a breach: say so.
7. **A page must come from the current Buildout** (after its predecessor's stop mark).

## 7. Open items, read from GitHub just before the stop (main `b4bd8bdc`)

For each item: its head, what it waits on, the next round, who may judge it, and the next action.

### #1531: isolated runner, Vitest expected failures (a road change, ruling 9)
- **Head:** `b1f91b05c9453ab9af3977f1c0a963f5d9a0f5bd`. CI green (21).
- **Verdicts:** three PASS: Buildout's primary 7355156943; the seat's verdict 2, 7355927705; the seat's verdict 3, 7356007419. **`attack` is unset.** Verdict 3's write was refused twice; refusals recorded in 7356125551 and 7359934927.
- **Waits on:** the founder's decision ("mine to decide"). Then his approval (WALL-RULE).
- **Next:** only on his word. If he allows the write, a fresh reviewer reads all three verdicts, confirms the head, and sets `attack` success with `road/attack_status.py --apply`. It posts a closing comment naming the three verdicts and #1537 (OPEN; its witness lands on its own branch after #1531), plus a description line. You verify the status on GitHub and post its id on #1531. If the head moves, ruling 9 starts again on the new head.

### #1288: console wording placement reader (PRODUCT 1, TEST, WALL-WORDS; approval tier)
- **Head:** `c4a2385768d0520f1b03ebbb0d08eac95b345396` (maker's round 16). CI green (21).
- **Verdicts:** the seat's round 1 is BLOCK, 7358435751, on `97f4d4af`.
  - F19 is blocking: a bare `alert`, `confirm` or `prompt` carrying a ruled sentence. Its witness was adopted.
  - F20 and F21 are OPEN, marked on #447.
  - The eight earlier marks were re-pointed to #447 by this seat (`consolidation-claude-judge/1288-marks-447` `6ef316ad`) and adopted byte for byte.
- **Waits on:** the Side-Kick's audit of `c4a23857`. Its round-15 audit was a HOLD.
- **Next:** round 2 of 3. A fresh reviewer who judged no round of #1172 or #1184 gets all earlier verdicts: #1172 7308237511, #1184 7311410388 and 7323260965, and #1288 7358435751. It must also confirm the eight re-pointed marks, which the seat made and cannot confirm itself.

### #1351: fail-closed HTML route census (TEST)
- **Head:** `f491e6dcabe1da826302838271b33d2f7f65fc5a` (round 20). CI green (21), 3.12 gates included.
- **Verdicts:** the seat's round 1 is BLOCK, 7338178903. Round 16 and round 17 were bounced, not rounds: the change's own 3.12 failures, traced in 7356736251 and 7358604303.
  - The round-2 witness `test_accessibility_census_attack_1351_round2.py` (blob `51fbc287`, marks #454) is adopted.
  - Round 19's red was #1563's `test_page_round_bound` flake, outside the change.
- **Waits on:** the Side-Kick's audit of `f491e6dc`. Its round-19 audit was a HOLD.
- **Next:** round 2 of 3. A fresh reviewer gets the round-1 verdict and the two bounce notes, and must run both 3.12 and 3.14.

### #1516: AC-5 split 3 (TEST, TOOL)
- **Head:** `1929615fb46a5e2b153d4c55c097660369b036e4`, a main merge resolving #1177's conflict in `test_ac5_collector.py`. CI green (21).
- **Verdicts:** the seat's round 1 is BLOCK, 7349482223; round 2 PASS, 7352530678, on `752c3225`. The new head has no status.
- **Waits on:** the Side-Kick's audit of `1929615f`.
- **Next:** a confirm round on the resolution (the last round by count). A fresh reviewer gets both verdicts, and redoes the #1442 mark's M1 B probe. It sets `attack` on the new head.

### #1366: per-campus spend breaker (PRODUCT, TEST)
- **Head:** `d8402819f3404740a777e1ff62cbab4dbfa432a5` (round 3). CI green.
- **Verdicts:**
  - Round 1, PASS 7350612908, judged the shared-ceiling design. The founder then chose "B: A ceiling per campus (Recommended)" (7357088816).
  - Round 2, BLOCK 7359437773: health 500 on a negative-token row. Its witness (blob `1c00afac`) is adopted.
- **Waits on:** the Side-Kick's governance hold (7360173600). Its new `console_api.py` touch puts the marks of #1180, #619 and #636 at their third touch, with no cure in flight; Buildout posted those charges but has not built them.
- **Next:** round 3 of 3, the LAST, only once those cures are open pull requests. A fresh reviewer gets both verdicts, with M1 B probes on every touched `console_api.py` mark.

### #1419: U7 receipt from bound labels (PRODUCT, TEST)
- **Head:** `679e318faf66c960750b4ef78d2d74ea831cd099` (round 15).
- **Verdicts:** the seat's round 1 is BLOCK, 7342502309; round 2 is BLOCK, 7344570481.
- **Waits on:** the Side-Kick's PASS. Its round-15 audit was a HOLD/BLOCK, with 8 P1.
- **Next:** round 3 of 3, the LAST. A fresh reviewer gets both verdicts.

### #1254: offline agent clone (a road change, ruling 9)
- **Head:** `ace8f34ec805a63ef851222bce9507562c6df42f`.
- **Verdicts:** the seat's verdict 1 is PASS, 7342582199, with no status by ruling 9. The Side-Kick's audit was a BLOCK, with 3 P1.
- **Waits on:** Consolidation's cure, as a new head.
- **Next:** on the final head, three independent verdicts: a fresh confirm given verdict 1, then two fresh ones. The last sets `attack`.

### #1240: stopped-beat alarm, migration 0153
- **Head:** `0f28756193df858cb759c88749a5c4bf22fc88ce`. `attack` failure.
- **Verdicts:** BLOCK 7330866013 and BLOCK 7334073627 (both on `2f6b566b`), PASS 7338626702, then BLOCK 7340992872 (on `0f28756`). The Side-Kick's audit was a BLOCK, with 3 P1.
- **Next:** before any further round, read the whole thread and `REVIEW.md` lines 74-75. It may be past round three, which means a split or a redesign, not another round. Wait for Consolidation.

### #1072: home-directory path scan
- **Head:** `98f98b60b47d5cfb8ffa7a10e4298f1a4c2cc18d`. No `attack` status.
- **Verdicts:** the seat's BLOCK 7283252606 and PASS 7286369135, both on `d559db0`. The head moved since.
- **Next:** a confirm on the current head, when Consolidation asks. A fresh reviewer gets both verdicts.

### Passed, nothing owed unless the head moves
Check the head against these before any relay.
- **#1073** `5046745f`: confirm PASS 7357194793, `attack` success. The #877 mark is at its third touch, for the approver. It waits on the approver seat.
- **#1036** `ac41a9de`: three PASS, `attack` success. It waits on the founder's approval.
- **#1285** `835ba1bb` and **#1175** `2dfb2e13`: PASS, `attack` success. Approval is with Buildout.
- **#1353** `66df26d1`: three PASS (ruling 9). It waits on the founder.
- **Landing in Consolidation's order:** #1183 `aad5fa57`, #1284 `4d4d8366`, #1283 `05124032`, #1378 `6ca90c24` and #1406 `1f27eae9` (all PASS, `attack` success). #1170 is too, but its `checks` and `fast` are red.
- **Older, dormant, nothing owed unless asked:** #650, #673, #725, #762, #772, #804, #822, #824, #883, #950, #984, #993, #1022, #1030, #1031.

### Other open work
- **The K11 commit for Buildout's 814.1 L listing:**
  - It is on `consolidation-claude-judge/k11-listing-b4bd8bd`, commit `da434237`, parent `b4bd8bdc`, blob `b9423dd9`. Posted on #564 (7360987231).
  - The `…-701c9d1` branch is superseded.
  - When the listing's pull request opens: its attack goes to a reviewer who made none of K11. The seat may judge only the marks record Buildout asked for (7359981676).
- **Expected on #1277:**
  - the H5 re-ask: the premise check is posted at #563 7352591040, and the page must be compared against it;
  - #1350's question for the founder;
  - #809's decisions.
- **#1537** (OPEN finding from #1531's primary review): its witness lands on its own branch after #1531.

## 8. Lessons that cost a round

1. **Red CI at claim.** Three first-round BLOCKs were on heads already red, so read CI before claiming. Run the change's tests on 3.12 as well as 3.14: two "flakes" were the change's own 3.12 bugs.
2. **Stale aggregates after a reopen.** After a close and reopen, the old runs' aggregate jobs stay red. Follow the new runs by id (`runwatch.sh`).
3. **Recompose when main moves.** Commits for a branch go on the main the branch is cut from. #1177 made every appeals read write an access row, and the K11 test had to change.
4. **The tier tool takes the head commit,** not the composition: a composition on a newer main inflates the paths.
5. **Hand-resolved merges need review.** A head that merges main with a hand-resolved conflict needs a confirm, and a new `attack` status on the new head.
6. **An OPEN finding's witness must land,** marked with a real open issue. Check adoption byte for byte (`contents?ref=` sha) before the next round.
7. **Marks name issues at the start of the condition:** `EXPECTED_FAILURE: #NNN, <condition>`. Main's parser has no other field.
8. **Never state what a change is released from without counting every mark on its files.** The seat had to withdraw such a claim (#564 7357618465).
9. **Under ruling 9, never write "passed" or "ready" alone.** Count the verdicts, and say whether the rehearsal and the sheet exist.
10. **Reviewers misread their effort marker.** The brief demands the line "Model as the harness served it: …; effort marker shown in my session: …", read from their session.
11. **Briefs go stale on rebuild.** When a workspace is rebuilt, update the brief's composition and main lines.
12. **Unscoped `git diff` and `git status` in a copy read the left-out files**, the Vision among them. Always scope.
13. **`test_living_loop`'s witnesses look up the provider's host.** Never run them.
14. **Reading a run id from memory into a link was wrong once.** Read `actions/jobs/<id> .run_id` first.
15. **A dialog cut that splits one part's option groups** hides options at the moment of choice. Distinct question texts let both groups share one dialog.
16. **A rendered page may carry an old section.** Hash each section against the previous version; the left-out list was once stale.
17. **zsh does not word-split.** Pass module lists as separate arguments, or run under bash. `/bin/bash` here is 3.2, without associative arrays.
18. **Never message an agent of a running workflow:** it wakes a second worker in the same clone.

## 9. Tools in this folder, and the toolchain

Set `SEAT_SCRATCH` (your scratch folder), `MAIN_CHECKOUT` (the read-only main checkout) and `NPM_OFFLINE` (an offline npm cache) before using them. Copy `tools/` to `$SEAT_SCRATCH/tools/`.

- **`watch564.sh <folder> <seconds>`** prints one line per new or edited comment on #564, and any comment naming this seat or a watched PR (`<folder>/watchprs`). It skips the seat's own posts (`<folder>/mine`: append every id you post) and keeps its own `seen` and `cursor` files. It mints its token through `~/agent-identity/agent-token.sh`.
- **`ciwatch.sh <minutes> <pr>:<full head> …`** reports GREEN, RED or HEAD MOVED for each head. **`runwatch.sh <seconds> <label>:<run id> …`** follows workflow runs by id. **`state.sh <pr> …`** prints each PR's head, statuses, CI, the seat's latest verdict and claim, and its last comment.
- **`prep_ws.sh`** (with `mkws.sh`, `build_ws.sh` and `guard-docker*.template`) builds a reviewer workspace. It needs `$SEAT_SCRATCH/venv314` and `venv312` (Python 3.14 and 3.12, with the repository's toolchain installed as `road/clone-for-agents` prints it), the npm cache, and Homebrew `node`.
- **`apipush.py <clone> <commit> <branch> [--dry-run]`** recreates one local commit on GitHub through the data API, under the seat's prefixes only.
- **`marks_queue.py <tree> <pr> …`** finds the touched marks; **`marks_census.py`** counts the marks; **`tiercheck.sh`** reads a tier.
- **Briefs:** `briefs/rules-template.md` holds the rules every reviewer brief ends with, and `judge-template.md` is an older full brief. `dialog-check-form.md` is the agreed comparison form, and `examples/` holds real head sections.
- **Comparison scripts:** `cmp/seg.py` and `cmp/cov.py` (section 6); `dlg.py`, `rev.py` and `body.py` are older helpers.

## 10. Where things are

- **This folder** is on branch `consolidation-claude/seat-handoff-2026-12-03`, under `seat-handoff/`. A copy of this file is kept in the project's memory folder on this computer, indexed first in `MEMORY.md`.
- **The memory folder** also holds the previous session's running log (`allowance-out-2026-12-01-reviewer-seat.md`) and the founder's sittings. Files about Buildout's own role are background; this file governs the seat.
- **The law:** `CLAUDE.md` (or `AGENTS.md`), `3_Engineering.md`, `REVIEW.md` and `APPROVAL.md` on main. Read `REVIEW.md` before judging anything.
