*Saved verbatim by the orchestrating hand from investigator 5151's SubagentHandback message (docket CI-DOOR-1: why the CI door libration-door judged no pull request after 10:47Z on 2026-10-15; report-only; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:42 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: four P2 findings and three P3; the first recommendation (cure A, a checker change) is the founder's merge under ruling 27; the second (a re-run of #337's door job) spends his budget and waits on his word.*

# INV-CI-DOOR-5151.md — docket CI-DOOR-1: why `libration-door` judged no pull request after 10:47Z today

Investigator 5151. This is report-only: I made nothing and changed nothing. H is the checkout, at tip `12b3bc797`. S is the scratchpad.

## Summary

- **The three failures are two different things.**
  - **#335 reached the model.** It ran for 876,033 API ms and the model then stopped with `"stop_reason":"refusal"`. The API's own docs define that as a safety-classifier stop. The size of the diff is not established as the cause.
  - **#336 and #337 never produced any model work.** Every counter is zero (API ms, tokens, cost). #337's brief was only 57,259 bytes, so prompt size is ruled out for that failure.
- **Nothing in our configuration changed between the last verdict (#334, APPROVED 10:47:32Z) and the failures.** door.yml, door.py, the variables, the secret's timestamp, the harness version (2.1.296) and the model id (`claude-opus-5-5`) are all identical.
- **This zero-token failure has happened before and cleared by itself.** 6 of the 24 door reviews on PRs 318–337 have this shape. On 10-11 and 10-13 the next door run, started about 2h28m and about 5h07m later, gave a verdict with no change anywhere.
- **The harness's own reason was printed and then thrown away.** door.py:553 keeps only the first 300 characters of the harness output. In 2.1.296's output that cut falls inside the `usage` block, before the `result` field that carries the reason. So the logs do not say why it failed.

## STATE
- **Clock:** opened Thu 15 Oct 20:28:34 IST (14:58:34Z); closed 20:41:02 IST (15:11:02Z).
- **What I read (in H):**
  - `.github/workflows/door.yml` and `tools/door.py`, whole.
  - `exchange/THE_HANDOFF.md` §8 and §8.8.
  - The `SEALED` list in `tools/session.py` (lines 108–121).
- **What I read on GitHub (`gh` reads only):**
  - Run metadata, jobs and steps.
  - The door-job logs for runs 38721206957, 38728507762, 38746040973 and 38754837055, plus 38430121092 and 38472406456 from 10-13.
  - The `libration-door` reviews on PRs 318–337.
  - The four `door-<PR>-1` artifacts.
  - Repository variables (values) and Actions secrets (names and timestamps only, no values).
- **Docs:** code.claude.com `errors` and `headless`, and the platform.claude.com page on stop reasons.
- **What I wrote, all under `<S>/5151/`, now deleted:**
  - The job logs, the review JSON, and the artifacts (each in its own directory, never executed).
  - A `--no-checkout` clone of the repo, with refs/pull/334–337/head fetched into that clone only. Nothing was fetched into H.
  - The harness also saved one oversized WebFetch result in its own tool-results directory under `<HOME>/.claude/projects/…`. That one is not mine to delete.
- **H at close: not clean, and not by me.**
  - `git status --porcelain` shows one change: `M exchange/digests/cost-ledger-2026-10-11.md`.
  - Its mtime is 20:28:42 IST, 8 seconds after I opened. The diff is one added row, `| 5151 (investigator) | INV-CI-DOOR …`, which is the hand's dispatch row for me.
  - No command of mine names that file.

## 1. The three runs
The index is `gh run list --workflow=door.yml --limit 30 --json …`. Today's runs are 210 (38721206957), 211, 212 and 213. Steps came from `gh api …/runs/<id>/jobs` and log lines from `gh run view --job <id> --log`.

**Where it fails:**
- In every run, the job **`the door (libration-door)`** fails at **step 11, "The job is green only on SAFE"**, by design.
- The real failure is inside **step 7, "Judge"**. That step shows `success` because of `set +e` (door.yml:294) and records code=2.

| | #335 (head 81c81be3d) | #336 (head 3ac619b57) | #337 (head 9077b640c) |
|---|---|---|---|
| run / job | 38728507762 / 116400179662 | 38746040973 / 116459838829 | 38754837055 / 116490404106 |
| run created → updated | 11:36:13Z → 11:51:27Z (17:06:13 → 17:21:27 IST) | 13:49:49Z → 13:50:24Z (19:19:49 → 19:20:24 IST) | 14:49:27Z → 14:50:01Z (20:19:27 → 20:20:01 IST) |
| Judge step | 11:36:41 → 11:51:20Z (17:06:41 → 17:21:20 IST), 14m39s | 13:50:16 → 13:50:18Z (19:20:16 → 19:20:18 IST); 2.45 s by log stamps | 14:49:54 → 14:49:56Z (20:19:54 → 20:19:56 IST); 1.63 s by log stamps |
| step 11 failed at | 11:51:23Z (17:21:23 IST) | 13:50:21Z (19:20:21 IST) | 14:49:58Z (20:19:58 IST) |
| review (state COMMENTED) | 5532631521 at 11:51:23Z | 5534192432 at 13:50:20Z | 5535084182 at 14:49:57Z |
| user-turn bytes (door's log line) | 798,624 | 803,176 | 57,259 |
| inlined diff bytes | 761,033 | 754,142 | 43,353 |

**Configuration, the same in all three logs:**
```
HARNESS_VERSION: 2.1.296   ·   2.1.296 (Claude Code)   ·   install.sh: OK
CLAUDE_CODE_OAUTH_TOKEN: ***      (masked by Actions)
DOOR_MODEL: claude-opus-5-5   ·   DOOR_EFFORT: xhigh   ·   DOOR_HARD_TIMEOUT: 2800
```

- **Max tokens:** the log does not state it, and door.py passes no max-tokens flag (argv at door.py:521–530).
- **System turn:** 1,787 bytes in all four runs. I measured this from each artifact's transcript; it is not logged.
- **Diff size:** door.py logs no diff-size line. The figures in the table were measured two ways and both agree:
  - from the ```` ```diff ```` block inside each CI transcript artifact;
  - from `git diff <base>...<head> -- . ':(exclude)evidence/captures/' | wc -c` in the scratch clone.
- **Base shas from the logs:** #335 and #336 used `35ce008d8`; #337 used `f3ed1644b`.

**Exit lines, verbatim.** door.py cut each one at 300 characters; the same text is the whole Reason in each review.
```
#335 11:51:20Z -- could not judge: the harness exited 1: {"duration_api_ms":876033,"stop_reason":"refusal","session_id":"b1a64c23-074b-41a1-ae4a-4383b702974b","total_cost_usd":7.3159516,"usage":{"input_tokens":4,"cache_creation_input_tokens":678263,"cache_read_input_tokens":658,"output_tokens":94485,"output_tokens_details":{"thinking_tokens":94485},"serve
#336 13:50:18Z -- could not judge: the harness exited 1: {"duration_api_ms":0,"stop_reason":"stop_sequence","session_id":"7775df95-597e-494f-afc0-2ab83bda6c24","total_cost_usd":0,"usage":{"output_tokens_details":{"thinking_tokens":0},"input_tokens":0,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"output_tokens":0,"server_tool_use":{"web_sear
#337 14:49:56Z -- could not judge: the harness exited 1: {"duration_api_ms":0,"stop_reason":"stop_sequence","session_id":"36f52b79-9a30-486c-96e0-d49bcf2a2ebf","total_cost_usd":0,"usage":{"output_tokens_details":{"thinking_tokens":0},"input_tokens":0,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"output_tokens":0,"server_tool_use":{"web_sear
```

**Correction to the brief's figure for #335.** The brief says #335's review gave a diff of "about 761,123 bytes". The review carries no diff size at all (body is 571 bytes, printed whole). The door's own brief carried **761,033** bytes of diff, 90 bytes fewer. Where 761,123 came from is not established.

## 2. The last judged run
**Run 38721206957 (run 210), PR #334 (STAGING-1):**
- base `4de20a160`, head `c0029f0de`; it checked out `refs/remotes/pull/334/merge`.
- Judge step: 10:34:41 → 10:47:30Z (16:04:41 → 16:17:30 IST), 12m49s.
- Log: `-- verdict: SAFE`, then `posted review 5531906957 as libration-door[bot]: APPROVED` at 10:47:32Z (16:17:32 IST).
- Configuration lines identical to the table above (2.1.296, claude-opus-5-5, xhigh, 2800).
- User turn 451,454 bytes; diff 415,211 bytes; system turn 1,787 bytes.
- Review meta: `model served: claude-opus-5-5; effort requested: xhigh; tokens in/out: 198812/91652; notional API cost as the harness reports it: $3.423528`.

**Configuration difference from today's three: none that I could find.**
- **door.yml and door.py.** The newest commit touching either is `187deac9c` of 2026-09-24 (`git log --oneline -- .github/workflows/door.yml tools/door.py` in H). The blobs are identical at every base and head of all four runs, at origin/main (`f3ed1644b`), and at H's HEAD: door.yml `a708b3c772f5`, door.py `5cabdec6e25d`, and the rubric source `exchange/THE_HANDOFF.md` `127cf16ebc21` (`git rev-parse <rev>:<path>`). So there is no `git show … | diff` to show; the diff is empty.
- **Variables** (`gh api …/actions/variables`): DOOR_EFFORT=xhigh and DOOR_HARD_TIMEOUT=2800 (both last updated 2026-09-10); DOOR_MODEL=claude-opus-5-5 (2026-10-12T21:14:48Z); DOOR_HARNESS_VERSION=2.1.296 (created 2026-10-13T01:53:09Z, never updated since).
- **Secrets** (`gh api …/actions/secrets`, metadata only): CLAUDE_CODE_OAUTH_TOKEN was last updated 2026-09-13T04:25:06Z. Both App secrets were last updated by 2026-09-10.

## 3. What the three have in common, and what they don't
**In common:**
- `claude -p` exited 1, which goes down door.py:547–554 and becomes exit 2 (could-not-judge).
- Same harness, model, effort, timeout, code and secret.
- stderr was empty in all three. door.py prints stderr when it has any, so the detail shown came from stdout.

**The difference:**

| | #335 | #336 and #337 |
|---|---|---|
| reached the model | yes | no model work recorded |
| API time | 876,033 ms | 0 |
| input tokens | 678,925 (4 + 678,263 cache-creation + 658 cache-read) | 0 |
| output tokens | 94,485 (all thinking) | 0 |
| notional cost | $7.3159516 | 0 |
| stop | the model's `refusal` | `stop_sequence` |

**What `refusal` means.** Anthropic's stop-reason page: "Claude declined to generate a response. Safety classifiers return this stop reason as a normal HTTP 200 response, not an error."
- That is a content stop, not a size stop. Per Claude Code's errors page, a size failure reads `Prompt is too long` in `-p` output.
- Larger inputs have been judged before: #326 had 939,460 tokens in, #322 had 633,893.
- What tripped the classifier is not in the logs, because `stop_details` was not captured.

**What a zero-input, zero-cost exit tells us, from the evidence only:**
- The harness accounted no API time and no tokens at all. So the failure sits at or before the first model request.
- The `stop_sequence` is not a model stop: door.py passes no stop sequence (door.py:521–530) and nothing was generated. It is a value the harness wrote on a result that has no model output.
- Whether a request was sent and rejected (auth, usage limit, model, invalid request) or never sent: **the logs do not say.**

**The line that would say.** Claude Code's headless docs: "When a failure happens inside the run, such as missing authentication, Claude Code prints the failure as the result on stdout."
- That `result` field — and `is_error`, `subtype` and the `modelUsage` keys — sits beyond character 300.
- door.py:553 (`detail = (p.stderr.strip() or p.stdout.strip())[:300]`) drops it. In 2.1.296's key order the cut ends at `"server_tool_use":{"web_sear`.
- The artifact's `door-report.md` (514 bytes) and the review carry the same 300 characters, so the reason is recorded nowhere.

**What the evidence rules out:**
- *A harness version change:* 2.1.296 in all four runs, and the same shape also appeared on 10-05 and 10-11, before the variable existed, when door.yml's 2.1.263 default applied.
- *A model id error in the form seen before:* on 10-13 at 01:46Z #327's review read `[claude-code:unrecognized_model] {"model":"claude-opus-5-5",…}`, a different shape.
- *Prompt size, for #337:* 57,259 bytes. The 10-13 zero-token run (job 115414523381) was 104,877 bytes.
- *A permanent token failure, for the earlier episodes:* the secret has not changed since 2026-09-13, yet runs after both earlier episodes judged. A revoked or expired token does not recover on its own.

**How often it has happened.** I classified all 24 `libration-door` reviews on PRs 318–337 (`gh api repos/…/pulls/<n>/reviews` for n=318..337, classified by body text):

| class | count |
|---|---|
| APPROVED | 8 |
| CHANGES_REQUESTED | 5 |
| **zero-token exit 1** | **6** — #323 10-05 04:07Z; #325 10-11 13:20Z; #329 10-13 16:24Z and 16:34Z; #336; #337 |
| refusal (#335) | 1 |
| other exit 1 (#325, 12:01Z, 784 s of API time) | 1 |
| unrecognized model (#327) | 1 |
| diff cap (#332) | 1 |
| hard timeout (#318) | 1 |
| usage cap (the exit-4 branch) | **0** |

The 10-13 episode ran on today's exact configuration (2.1.296, claude-opus-5-5, xhigh, 2800, image 20261004.327.1, per job 115414523381's log). The next run, 38472406456, started 21:40:51Z with identical config lines and posted CHANGES_REQUESTED at 21:53:06Z.

## 4. Anything outside the repository that changed
- **Harness:** 2.1.296 in all runs, installer hash OK in all.
- **Model id:** unchanged, and served on #334.
- **Runner:** version 2.337.0 in all.
- **Runner image:** #334 and #337 ran on `ubuntu-24.04 Version: 20261004.327.1` (provisioner 20261002.596). #335 and #336 ran on `20261012.334.1` (provisioner 20261012.601). #337 failed on the same image #334 passed on, so the image does not explain it.
- **Rate-limit, overloaded, 401/403/429, auth, quota or credit lines:** none in any of the four logs (case-insensitive grep). The only secret-related lines are the masked `CLAUDE_CODE_OAUTH_TOKEN: ***`, and "Mint the door's token" succeeded in every run.
- **What I cannot see from here:** the subscription's usage state and the token's server-side state.
- **Spend before each zero-token episode:**
  - Today the door spent a notional $3.423528 (#334) plus $7.3159516 (#335) before #336.
  - On 10-13 it spent only $1.11988 (#328) before #329.
  - door.yml:115–119 says the door "shares one budget with his own sessions", so the door's own spend cannot settle whether a usage limit was hit.

## 5. Options to cure (no fix made)
**The hand can change these in the repository.** All of them are checker changes; door.yml:93–94 says ruling 27 reserves checker-changing merges to him.
- **A.** In door.py's non-zero-exit path, when stdout parses as a JSON object, report the fields that carry the reason (`result` capped, `is_error`, `subtype`, `stop_reason`, the `modelUsage` keys, and any error code). Today it keeps 300 raw characters.
  - The witness, red first: a fake `claude` on PATH that prints 2.1.296's key order with `result` past character 300 and exits 1. Today's code loses `result`; the cure must show it.
- **B.** Read the harness version from `claude --version`. door.py:620 reads `payload["version"]`, which 2.1.296 does not emit, so every judged review in the window says `_harness: claude;` with no version.
- **C.** Correct the usage-cap claim (door.py:44 and 178–181, door.yml:115–119), or make it detect a cap from the reported reason. Exit 4 never fired in the 24 reviews. The errors page it cites did not name exit 4 anywhere I read it (see Could not verify).
- **D.** For refusals like #335's: retry once, or split the landing. The API page says to "retry on a fallback model", but door.py:607–615 and ruling 7 constrain fallbacks, so that is his.

**Only the founder can do these:**
- Re-mint or replace CLAUDE_CODE_OAUTH_TOKEN.
- Read his subscription's usage page and limit state for 13:50–14:50Z today.
- Change DOOR_MODEL, DOOR_EFFORT or DOOR_HARNESS_VERSION (repository settings, under ruling 7's model rule).
- Merge A, B or C.

## FINDINGS
- **P2: the door throws away the reason.** door.py:553's 300-character cut drops the harness's `result`. All 6 zero-token could-not-judge reviews since 10-05 carry no reason, and every cure is a guess until this changes.
- **P2: the zero-token exit is a recurring outside condition that clears by itself; it is not today's regression.** There was no repository, variable, secret or harness change between #334's APPROVE and the failures. The two earlier episodes cleared without any change; the next run started about 2h28m later on 10-11 and about 5h07m later on 10-13. The cause (a usage window, an auth rejection or a service-side condition) is **not established**.
- **P2: #335's stop is a content refusal, not a size stop** (from the API's own definition; the diff of 761,033 bytes is under the 800,000 cap). The brief's framing, "a refusal stop on a large diff", invites a size cure that may not touch the cause.
- **P2: door.py's usage-cap branch rests on an exit code that has never been seen.** door.py:178–181 and 541–546 expect exit 4. Every observed failure in 24 reviews exited 1, and the cited page named no exit 4 where I read it. If these are caps, the door mislabels them.
- **P3: a relayed figure.** "About 761,123 bytes" is not in #335's review; the measured figure is 761,033.
- **P3: the harness version never reaches a review.** door.py:620 looks for a field 2.1.296 does not emit.
- **P3: log order misleads.** `-- could not judge` (stderr, unbuffered) prints before `-- brief written` (stdout, buffered), although the brief was written first.

## RECOMMENDATION
**First: land cure A**, with its red-first witness, as a checker change for his merge.
- It is the only way the next failure names its own cause.
- The condition has struck 6 runs on 4 days, and today it is unreadable.
- It is small and in-repo, the review stays capped, and the CLI does not echo the credential (door.py:548–552).

**Second: tell the transient case from the permanent one now.**
- The orchestrator re-runs #337's door job once. That is not mine to do, and it spends his budget.
- At the same time, the founder checks his subscription's usage state and the token for 13:50–14:50Z today.
- If the re-run judges, today's failure is the same self-clearing class as 10-11 and 10-13.
- If it still fails well beyond those intervals, the token or the account is the lead, and both are his.

## Could not verify
- **The harness's error text for #336 and #337**, and whether a request reached the API. It is recorded nowhere: not in the log, the review or the artifact.
- **Why the classifier refused #335.** `stop_details` was not captured.
- **The subscription's usage, and whether the token is revoked.** This session ran on claude-opus-5-5 from 14:58Z without a limit message, but whether this machine's login and the CI token share one subscription is not established. So that neither confirms nor rules out a usage limit.
- **The merge-commit blobs, read directly.** I inferred them from identical base and head blobs.
- **Run 38430121092 attempt 1's own log.** `gh run view --job 115409793298` returned attempt 2's log; I used attempt 1's review body (5506718646) instead.
- **Exit 4 on the errors page.** I read it through a summarising fetch for characters 0–450,000 and by grep for 450,000 to the end (500,143). No exit 4 was found, which is not proof it is absent.
- **Whether a later ruling narrows ruling 27 for door.py.**
- **#336 merged at 14:19:55Z with only a could-not-judge from the CI door.** Whether ruling 28's conditions were met I did not examine.

---
Only deliverable: the report text above, for the hand to save as `INV-CI-DOOR-5151.md`. Nothing was written into H, and `<S>/5151/` is deleted.
