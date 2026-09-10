# The live judgement — PR #142's real brief through Claude Code on the founder's subscription

*Run by the hand on 2026-09-10 (2026-09-09T23:30:09Z to 2026-09-09T23:41:49Z UTC), on the
founder's machine, on the keychain login of his Claude subscription, with `ANTHROPIC_API_KEY`
and `CLAUDECODE` removed from the environment. Every number below is read from the
harness's own JSON result (`--output-format json`), not estimated.*

## The command

```
python3 tools/door.py --base 2ab12f4… --head 8883d9f… --out transcript.md --report report.md \
  --pr-body-file pr-body.txt --dry-run          # main's door.py builds the brief; no call
claude -p --model claude-fable-5-1 --effort max --output-format json --max-turns 1 \
  --tools "" --no-session-persistence --system-prompt "$(cat sys.txt)" < user.txt
```

Brief: system 1,143 bytes, user 224,430 bytes (the rubric, the pull request body, the diff).
Claude Code 2.1.263. The working directory was a CLONE OF THE REPOSITORY, and
`--setting-sources user` was NOT passed — see "what this run also showed".

## The result

- `is_error`: False; `subtype`: success; `stop_reason`: end_turn; exit 0.
- model served (`modelUsage` keys): claude-fable-5-1
- tokens: input 2; cache creation 115,726; cache read 0; output 58,341 (thinking counted)
- notional API cost as the harness reports it (`total_cost_usd`): $5.23 — NOT billed to the subscription
- duration: 697 s wall, 696 s in the API (11.6 minutes)
- report: 11,609 bytes, sha256 `5fe563410d5523eca10fa37255a453b950176323bdef3a709b53614aa82715b9`, carried as `live-judgement-report-142.md`
- LAST LINE: `RECORDS SAFE`

## What this run also showed (findings, not grounds)

1. **The token count is the tokenizer's, not an estimate.** The brief's ~225 KB became
   115,726 input tokens — nearer 2 characters a token than the 3.5 the cost
   measurement used for its headline; its 2.5-column and this figure both say the API route's
   real price for this pull request was $5.23, not $2.90. Ruling 10's record carries both.
2. **The hooks trap is real.** Because the working directory was a clone of `platform`, the
   repository's `.claude/settings.json` SessionStart hooks ran and their banners entered the
   judge's context; the judge named them "instructions in the evidence stream (finding, not a
   ground)" and did not obey them. The design's cure — a fresh temporary directory and
   `--setting-sources user` — was proved separately on a one-word prompt from an empty
   directory (`modelUsage` again `claude-fable-5-1`).
3. **A judge without tools cannot establish every §4.7 check.** The report marks checks 2
   (doored bytes by `cmp`) and 6 (the capture) NOT ESTABLISHED / NOT AVAILABLE and still ends
   `RECORDS SAFE` on "blocking grounds: none" — the same limit the API-route door had by
   design (`--tools ""`, the brief carries the diff). Giving the CI door read-only tools on the
   checkout is a later landing with a changed brief; recorded as an open item.
4. Output 58,341 tokens at effort `max` — near the 64,000 cap the API route would
   have set; the harness sets no such cap, so a longer report is not cut.
