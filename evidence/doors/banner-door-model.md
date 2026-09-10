# BANNER DOOR — "the door judges through the harness" (L4h)

**Door:** banner door, first on this banner.
**Model:** Claude Opus 5, 1M-context (`claude-opus-5[1m]`).
**Effort:** `xhigh` — read from my own environment (`CLAUDE_EFFORT=xhigh`), not asserted from memory.
**Date:** 2026-09-10.
**Written as I go**, checkpointed after each numbered charge of the brief
(`build/model/briefs/banner-door-model-prompt.md`), per §4.10.

## The object, as I read it

```
$ shasum -a 256 build/banner-model.txt build/land-msg-model.txt
ec4e7d50be274e82bc847600796d567faec4194f79d70f111d8e4039c7b1ef1e  build/banner-model.txt
acb35542a41ec074c98cf9b9bd58ba74530bd6544191d68cd2167a2d64ce4e53  build/land-msg-model.txt
$ wc -c build/banner-model.txt build/land-msg-model.txt
    6149 build/banner-model.txt
    4410 build/land-msg-model.txt
```

Both match the coordinator's dispatch. The banner is 11 lines / 6 paragraphs
(head, THE RULINGS, THE MECHANISM, WHAT IS PROVED AND WHAT IS NOT, THE
WITNESSES, WHAT IS CARRIED).

## My clone and its state

`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/banner-door-model-clone`, found
dirty from the withdrawn API-route dispatch (it carried edits to
`packages/spine/understand/provider.py`, `router.py` and `test_provider.py` that
are **not** in this package). Reset:

```
$ git reset --hard 7f6ec4f && git clean -fdx …
HEAD is now at 7f6ec4f ceremony: §4.6 reads the reviews rule … (#142)
$ git rev-parse HEAD → 7f6ec4fc6a57fb3a4793d82e0312e3a42ae55699
```

The five package files were then copied over it. Resulting `git status`:
3 ` M` (the three edits) + 2 `??` (the two door reports) — nothing else. The
working checkout `/Users/deepankerseth/Work/Libration AI Platform` was read
only (`git show`, `git ls-tree`, `git grep`, `cat`); I wrote nothing to it.
No `__pycache__` under `build/`.

---

# Charge 1 — every number

## 1.1 The head's arithmetic

> "3 tracked files are rewritten (`.github/workflows/door.yml`,
> `packages/spine/tests/test_door_verdict.py`, `tools/door.py`), 2 door reports
> land under `evidence/doors/` (`banner-door-ceremony.md`,
> `records-door-142.md`), `session/HANDOFF_LOG.md` gains an entry,
> `evidence/doors/README.md` is re-derived, and this banner is appended — **8
> paths in all.**"

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C1 | 3 tracked files rewritten | CONFIRMED | the package holds exactly 5 files; `git ls-tree -r --name-only main` contains 3 of them |
| C2 | those three, by name | CONFIRMED | `find build/model/pkg -type f` → `.github/workflows/door.yml`, `evidence/doors/banner-door-ceremony.md`, `evidence/doors/records-door-142.md`, `packages/spine/tests/test_door_verdict.py`, `tools/door.py` |
| C3 | 2 door reports, by name, **new** under `evidence/doors/` | CONFIRMED | neither name is in `ls evidence/doors/` on `main` (39 `.md` there, README excluded); both appear as `??` after the copy |
| C4 | `session/HANDOFF_LOG.md` gains an entry | CONFIRMED | `build/free-tree-window-model.sh:77` — the `PY2` heredoc; `:120` prints "`-- HANDOFF_LOG: one entry appended`" |
| C5 | `evidence/doors/README.md` is re-derived | CONFIRMED | `:142-143` extracts the shared `PYDOORS` block from `free-tree-window-ceremony.sh` and runs it; that block opens `evidence/doors/README.md` and rewrites its counted section |
| C6 | this banner is appended | CONFIRMED | `:123` `PY` heredoc writes into `fix_plan.md`; `:149` refuses if the landing **deletes** any line from `fix_plan.md` |
| C7 | **8 paths in all** | CONFIRMED, and the head enumerates to 8 beneath it | 5 staged + `fix_plan.md` + `HANDOFF_LOG.md` + `doors/README.md` = 8. The window agrees independently: `EXPECTED_DIRTY=$((n + 3))` at `:74`, with `n=5`. The generator agrees a third way: `note("TOTALPATHS", len(_pkg) + 3, …)` → 8. The head's split is 3 + 2 + 1 + 1 + 1 = 8 — no unenumerated remainder. |

The window also **refuses** rather than trusts: `:72` `[ "$nedits" = 3 ]` or
exit 1; `:61` refuses a staged edit byte-identical to the tree; `:64` refuses a
door report that already exists; `:66` refuses any staged path outside the two
allowed shapes. So the 3/2 split is enforced at write time, not only claimed.

## 1.2 Hunks and lines — CONFIRMED for the hunks, ADVISORY on the two line counts

> "In the rewritten files: 20 hunks, 594 lines added, 190 removed."

**Hunks — CONFIRMED and robust.** 20 under every diff engine I tried:

```
$ git diff --diff-algorithm=myers|minimal|patience|histogram … | grep -c '^@@'   → 20, 20, 20, 20
$ diff -u <main:f> <staged f>, summed over the three files                       → 5 + 8 + 7 = 20
```

**594 / 190 — true of the measurement the generator made, and of two of the
four diff engines; not true of `git diff`'s default.** This is not a
mis-statement; it is a number that is a property of the *(change, algorithm)*
pair, and the banner names no algorithm. Measured, all four on the same tree:

| engine | added | removed | hunks |
|---|---|---|---|
| `diff -u` (Apple/FreeBSD diff — what `fill-banner-model.py` runs) | **594** | **190** | 20 |
| `git diff --diff-algorithm=histogram` | **594** | **190** | 20 |
| `git diff` default (myers + indent heuristic) | 597 | 193 | 20 |
| `git diff --diff-algorithm=minimal` / `patience` | 593 | 189 | 20 |

The spread is 593–597 / 189–193: ±0.7%, four standard engines, and every one of
them agrees on 20 hunks.

I also checked the generator's counter for the gap the previous banner door
found in its sibling script. `fill-banner-model.py:57` counts with
`re.findall(r"^\+[^+]", d, re.M)` / `r"^-[^-]"`. In Python a character class
**does** match `\n`, so an added blank line (`+` alone, followed by the newline)
*is* counted — I confirmed by re-running the generator's exact expressions
against its exact `diff -u` output and getting 594/190/20, and by enumerating
every `+`/`-` line the regexes skip: **none** (the only skipped lines are the
three `+++` and three `---` file headers, which are correctly excluded). So the
blank-line gap that bit the ceremony script does **not** bite here, and the
generator faithfully reports its own diff.

**A1 (ADVISORY).** The code door's report on this same package publishes the
other number — `build/model/doors/code-door-harness.md:29` reads "3 files
changed, 597 insertions(+), 193 deletions(-)" and `:44` calls it "the 597/193
figure". After this lands, `git show --stat <sha>` will also print 597/193,
while the banner in `fix_plan.md` says 594/190. Nothing is false, but a later
reader who checks the landed commit the obvious way will find a number that does
not match the banner and has no note telling him why. Two cures, either
sufficient: state the engine ("594 added, 190 removed by `diff -u`"), or re-base
the two numbers on `git diff`'s default so the banner and the commit agree.
Not a refusal: the campaign's own precedent is `diff -u` — the previous banner
door confirmed C16/C17/C18 and C153/C154/C155 against **its own `diff -u`**
(`build/ceremony/doors/banner-door-ceremony.md:72-81`, `:757-761`) — and the
banner's number is reproducible by a named standard command.

## 1.3 The staged door.py's literals

> "Its fallbacks are model `fable` … and effort `max` … the hard timeout is
> 2,400 seconds (`DOOR_HARD_TIMEOUT`)."

| # | Claim | Verdict | Measurement (`build/model/pkg/tools/door.py`) |
|---|---|---|---|
| C8 | model fallback `fable` | CONFIRMED | `:103` `MODEL_DEFAULT = "fable"` |
| C9 | effort fallback `max` | CONFIRMED | `:104` `EFFORT_DEFAULT = "max"` |
| C10 | hard timeout 2,400 seconds | CONFIRMED | `:109` `HARD_TIMEOUT_DEFAULT = 2400.0` |
| C11 | `DOOR_MODEL` / `DOOR_EFFORT` override "without a landing" | CONFIRMED | `:365-366` `default=os.environ.get("DOOR_MODEL") or MODEL_DEFAULT` / `…("DOOR_EFFORT") or EFFORT_DEFAULT`; the workflow exports both from `vars.*` (`door.yml:176-177`), and a repository *variable* is set in the GitHub UI, not in the tree |
| C12 | "an empty variable meaning unset" | CONFIRMED | the `or` idiom above: `""` is falsy, so an empty `DOOR_MODEL` falls back rather than passing `--model ""`. Same for `DOOR_HARD_TIMEOUT` (`:178`) |
| C13 | the name `DOOR_HARD_TIMEOUT` governs the timeout | CONFIRMED | `door.py` raises "the harness did not answer within the %s-second hard timeout (DOOR_HARD_TIMEOUT overrides it)"; `door.yml:178` exports it |
| C14 | "The old `MAX_TOKENS` cap (16,000 on the API route) … [is] gone" | CONFIRMED | `main:tools/door.py:78` `MAX_TOKENS = 16_000`; no `MAX_TOKENS` in the staged file |
| C15 | "the seam import [is] gone" | CONFIRMED | the generator refuses outright if it is not (`fill-banner-model.py`: `if "make_anthropic_call" in door: sys.exit("REFUSE: …")`), and the fill ran clean; `grep` of the staged file confirms 0 |

## 1.4 The staged door.yml's literals

| # | Claim | Verdict | Measurement (`build/model/pkg/.github/workflows/door.yml`) |
|---|---|---|---|
| C16 | harness pinned at `2.1.263` | CONFIRMED | `:149` `HARNESS_VERSION: ${{ vars.DOOR_HARNESS_VERSION \|\| '2.1.263' }}` |
| C17 | `DOOR_HARNESS_VERSION` overrides | CONFIRMED | same line — the variable is read first |
| C18 | "0 references to `secrets.ANTHROPIC_API_KEY` remain" | CONFIRMED | `grep -c "secrets.ANTHROPIC_API_KEY" → 0`; the generator refuses the fill if it is not 0 |
| C19 | "gives the job 50 minutes" | CONFIRMED | `:107` `timeout-minutes: 50` (one occurrence) |
| C20 | three secrets, "all three tested in `DOOR_CONFIGURED`" | CONFIRMED | `:111` `DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.CLAUDE_CODE_OAUTH_TOKEN != '' }}` — exactly those three names, `&&`-joined; the generator asserts the sorted name set and refuses otherwise |
| C21 | "stays silent until all three exist" | CONFIRMED | every substantive step carries `if: env.DOOR_CONFIGURED == 'true'` (`:118, :123, :147, :157, :173, :188, :201, :208, :236`); `:114` is the single `!= 'true'` branch, which only echoes "…is not configured on this repository yet …; no verdict, no review." |
| C22 | "exports `DOOR_MODEL`, `DOOR_EFFORT` and `DOOR_HARD_TIMEOUT` to the judging step" | CONFIRMED | `:176-178`, in the `env:` of the judging step whose `:175` also carries `CLAUDE_CODE_OAUTH_TOKEN` |

The job timeout is also internally coherent with the program's: `door.yml:104`
comments "`door.py`'s own hard timeout (2400 s = 40 minutes, `DOOR_HARD_TIMEOUT`" —
50 > 40, so the program's timeout fires first and produces exit 2 rather than the
runner killing the job. The banner does not claim this; it is a check that the two
numbers it *does* claim are not in conflict.

## 1.5 The test counts

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C23 | "`test_door_verdict.py` goes from 22 to 32 tests" | CONFIRMED | `grep -c "def test_"` → `main`: **22**; staged: **32**. (The generator counts `^\s*def test_` — same answer, and I re-derived it independently.) |

## 1.6 The live judgement's figures — driven twice, from the record and from the harness's own JSON

The banner's figures, and what each source says:

| # | Claim | `live-judgement.md` | `verdict.json` (read directly) | Verdict |
|---|---|---|---|---|
| C24 | answered "from `claude-fable-5-1`" | `:24` "model served (`modelUsage` keys): claude-fable-5-1" | `modelUsage` has exactly one key, `claude-fable-5-1`; `canonicalModel` `claude-fable-5-1`; `provider` `firstParty` | CONFIRMED |
| C25 | at `max` | `:13` argv `--effort max` | (argv not in the JSON) | CONFIRMED from the record's command block |
| C26 | "224,430 bytes of user turn" | `:17` "user 224,430 bytes" | — | CONFIRMED |
| C27 | last line `RECORDS SAFE` | `:29` "LAST LINE: `RECORDS SAFE`" | `result` field's last line is exactly `RECORDS SAFE`; `result` is 11,609 bytes, matching `:28` | CONFIRMED |
| C28 | "in 11.6 minutes" | `:27` "697 s wall, 696 s in the API (11.6 minutes)" | `duration_ms` 696610 → 696.6 s → **11.61 min**; `duration_api_ms` 695870 | CONFIRMED |
| C29 | "a notional API cost of $5.23" | `:26` "(`total_cost_usd`): $5.23" | `total_cost_usd` = **5.23159**; `modelUsage.…costUSD` 5.23159, `costBasis` `list` | CONFIRMED |
| C30 | "that the subscription did not bill" | `:26` "— NOT billed to the subscription" | the JSON reports a list-price figure and does not itself prove non-billing | CONFIRMED **as carried** — the banner asserts exactly what the record asserts, no firmer. See A2. |
| C31 | "exit 0" / a real success (implied by "returned a report") | `:23` "`is_error`: False; `subtype`: success; `stop_reason`: end_turn; exit 0" | `is_error` False, `subtype` success, `num_turns` 1 | CONFIRMED |

Supporting figures I read from the JSON that the banner does **not** claim, and
that contradict nothing: `usage.input_tokens` 2, `cache_creation_input_tokens`
115,726, `cache_read_input_tokens` 0, `output_tokens` 58,341 (of which
`thinking_tokens` 53,568) — matching `live-judgement.md:25` exactly;
`maxOutputTokens` 64,000, `contextWindow` 1,000,000.

**A2 (ADVISORY, small).** "a notional API cost of $5.23 that the subscription
did not bill" is the record's own sentence and no firmer than it — that is the
right calibration. But neither the record nor the JSON is *evidence* of
non-billing; it is an inference from the route (a subscription login, no API key
in the environment) plus the harness's own label of the figure as notional. The
research says "NOT billed to the subscription" flatly, so the banner carrying it
flatly is faithful. I record it only so nobody later reads the banner as a
statement about a bill somebody looked at. Not a refusal.

## 1.7 The cost sentence against `api-cost.md`'s rate

> "$5.23 per judged pull request, roughly $1,062 a month at the repository's
> measured rate (`build/harness/research/live-judgement.md`, `api-cost.md`)."

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C32 | $5.23 per judged pull request | CONFIRMED | `total_cost_usd` 5.23159 for PR #142's real brief |
| C33 | "the repository's measured rate" | CONFIRMED | `api-cost.md:133` measures it rather than assuming: `gh run list --event pull_request --created ">=2026-08-11"` → 153 runs = 149 `ai-code-gates` + 4 `door`, over a 22-day window; `:147` "the measured rate (149 events / 22 days → ~203 per 30 days)"; `:159` "~203 judgements". The word "measured" is earned. |
| C34 | "roughly $1,062 a month" | CONFIRMED | 203 × $5.23 = $1,061.69; 203 × $5.23159 = $1,062.01. Both round to $1,062, and the sentence is hedged "roughly". The generator's own arithmetic is `int(203) * float("5.23")` formatted `{:,.0f}`. |

Cross-check against the founder's own record: ruling 10(v) says "**a month at
the measured landing rate of 149 pull-request events in 22 days, about 203 a
month, roughly $1,060**". The banner says $1,062. Both are hedged ("roughly");
they differ only in where the rounding lands, and the banner's is the arithmetic
one. No contradiction.

**One thing the banner is careful about, and correctly so.** `api-cost.md`'s own
§5 headline gives the *estimated* monthly range as "$188 … to $690 … $504 at the
half-cap point" — those are page-price estimates at 3.5 chars/token. The banner
does **not** quote those. It quotes the number built from the *measured* live
cost ($5.23, which the research's finding 1 shows is 1.8× the $2.90 estimate)
times the measured rate. That is the stronger and more honest of the two, and
the banner says which it is: "priced as the Anthropic API would have billed it"
and "at the repository's measured rate".

## 1.8 "the model and effort the replaced rule named (`claude-fable-5-1`, `max`)" — ADVISORY

> "pull request #142's own brief, judged through the harness at the model and
> effort the replaced rule named (`claude-fable-5-1`, `max`), priced as the
> Anthropic API would have billed it"

I drove "the replaced rule" hard, because on `main` the door's model rule is
**not** `claude-fable-5-1`:

```
$ git show main:tools/door.py | grep -nE '^(MODEL_DEFAULT|EFFORT_DEFAULT|MAX_TOKENS)'
62:MODEL_DEFAULT = "claude-opus-4-8"
78:MAX_TOKENS = 16_000
        (no EFFORT_DEFAULT at all — main's route sends no effort)
```

The sentence is nevertheless **true** on the reading the founder's own record
fixes. Ruling 10(v) prices exactly this: "**at the model rule of item 7 on the
API route (`claude-fable-5-1`, effort `max`, a 64,000-token cap) one judged pull
request would have cost $5.23**". And `api-cost.md:21` states the same
distinction in its own words: "The founder's refusal is about the rule the
campaign built (fable-5-1 / max / 64,000), which is the staged file, NOT what is
on `main`." So "the replaced rule" = item 7's rule as the campaign had built it
for the API route — the rule this landing replaces with a harness rule. Under
that reading the parenthesis is exact, and it is the reading ruling 10(v)
supplies.

**A3 (ADVISORY).** "The replaced rule" is not defined anywhere in the banner,
and the banner's own surrounding vocabulary points the other way: the same
banner calls main's route "the API route" ("The old `MAX_TOKENS` cap (16,000 on
the API route)"). A cold reader of `fix_plan.md` who asks "what rule did this
replace?" will look at `main`, find `claude-opus-4-8` and no effort, and think
the parenthesis wrong. The cure is four words — "the model and effort **item 7's
rule for the API route** named" — which is also the founder's own phrasing.
Not a refusal: a true reading exists, it is the record's, and the banner cites
that record two sentences later.

**Checked and CONFIRMED, not an advisory:** "D-015's pin (`claude-opus-4-8`)
stays the product runtime's own, untouched." D-015 is a *product* decision —
`DECISIONS.md:626` "claude-opus-4-8, pinned" and `ARCHITECTURE.md:268`
"Opus-class escalation (claude-opus-4-8, pinned — D-015)". `main:tools/door.py:59`
merely *cites* it ("tier = claude-opus-4-8, pinned", …). This landing drops the
door's borrowed copy and touches neither `DECISIONS.md` nor `ARCHITECTURE.md`
(the package is five files, neither among them). So the pin does stay, it is the
runtime's, and it is untouched — all three clauses.

**Charge 1 checkpoint: 34 claims driven, 0 refusals, 3 advisories (A1, A2, A3).**

---

# Charge 2 — "the harness's alias for its latest Fable"

> "Its fallbacks are model `fable` (the harness's alias for its latest Fable,
> the least hard-coded name for "the most capable model"; what actually served
> is read from the answer and recorded in the report)"

## 2.1 Against `claude --help` on this machine

```
$ claude --help
  --model <model>       Model for the current session. Provide
                        an alias for the latest model (e.g.
                        'fable', 'opus', or 'sonnet') or a
                        model's full name (e.g.
                        'claude-fable-5').
```

## 2.2 Against research Q5 (`build/harness/research/claude-code-github.md:168-188`)

Quoted from the research, which quotes https://code.claude.com/docs/en/model-config:

> "**`fable`** | Uses the Fable model for your provider for your hardest and
> longest-running tasks"

> "Unless you set `ANTHROPIC_DEFAULT_FABLE_MODEL`, the `fable` alias resolves to
> Fable 5.1, except in Claude apps gateway sessions, where `fable` and `best`
> resolve to Fable 5. Before v2.1.257, `fable` resolved to Fable 5 on every
> provider."

> "Fable 5 requires version 2.1.170 or later and Fable 5.1 requires version
> 2.1.255 or later."

| # | Claim | Verdict |
|---|---|---|
| C35 | `fable` is "the harness's alias" | CONFIRMED — `--help` calls it an alias; the docs table row calls it an alias |
| C36 | …"for its latest Fable" | CONFIRMED **for the shipped configuration**. The two documented exceptions do not reach it: the version floor (`fable` → Fable 5 before v2.1.257) is cleared by the pin, `2.1.263`; and "Claude apps gateway sessions" is not what `claude -p` on a runner is. The third re-pointer, `ANTHROPIC_DEFAULT_FABLE_MODEL`, is not set by the Judge step (the code door's A11 — I re-read `door.yml:173-178` and confirm the step's `env:` sets only `CLAUDE_CODE_OAUTH_TOKEN` and the three `DOOR_*`). |
| C37 | "what actually served is read from the answer and recorded in the report" | CONFIRMED, and this is the sentence that carries the claim's weight | `door.py:334` `served = ", ".join(payload.get("modelUsage") or {}) or model`, with the comment "`modelUsage` is keyed by the model that actually served — the requested name is only what was asked for, and `fable` is an alias that resolves server-side"; printed in the meta line as `model served: %s`; witnessed by the named test `test_the_report_records_the_model_that_actually_served` (see charge 7) |

C37 is the right hedge and it is a *mechanism*, not a promise: whatever the
alias resolves to, the report names it. That is what keeps C36 from needing to
be stronger than it is.

## 2.3 "the least hard-coded name" — the brief's question, answered: **no, the banner does not present it as a judgement**

The brief asks whether the banner presents this as a judgement. It does not. The
clause sits as a bare apposition — "the harness's alias for its latest Fable,
**the least hard-coded name for** "the most capable model"" — with no "we judge",
no "arguably", no hedge of any kind, in a list of otherwise measured facts
(`fable`, `max`, 2,400 seconds). A reader takes it as measured with them.

The phrase is not the banner's invention; it is carried from the maker's own
files — `build/harness/DESIGN.md:120` "the least hard-coded form of "the most
capable model"" and `build/model/pkg/tools/door.py:29` "the least hard-coded
spelling of "the most capable model" available". The banner is faithful to its
source. But the source is a judgement in all three places.

**A4 (ADVISORY) — the superlative is contested by the research the banner rests
on.** The same research paragraph that supplies `fable`'s definition supplies,
one line earlier, a sibling alias that hard-codes strictly less
(`claude-code-github.md:171`):

> "**`best`** | Uses the model the `fable` alias resolves to where Fable is
> available to you, otherwise the same model as `opus`"

`fable` hard-codes a model *family*; `best` hard-codes nothing and encodes the
availability fallback itself. And the research's own answer to ruling 7 is that
same conditional (`:188`): *""Most capable model available for the harness" =
`fable` → Fable 5.1 on a Max subscription (subject to the 50%-of-weekly Fable
cap), else `opus` → Opus 5."* — i.e. the rule's answer is "fable, else opus",
which is `best`'s definition and not `fable`'s. So the superlative "the **least**
hard-coded name" is asserted over a set whose documented members include one
that beats it on the very axis named.

**Why this is an advisory and not a refusal.** (i) Nothing downstream depends on
the superlative: the operative content — that the fallback is an alias and not a
pin, re-pointable by a repository variable, with the served model read back out
of `modelUsage` — is true and witnessed. (ii) On the founder's plan the two
aliases resolve to the same model today: the research records "Claude Fable 5
and Claude Fable 5.1 are available on all paid plans (Pro, Max, Team, and
Enterprise)", so `best`'s "otherwise" branch is not live. (iii) No fetched page
says how `best` behaves once the Max plan's "50% of your weekly usage limits on
Fable models" is spent, so I cannot assert `best` would in fact be better — only
that it is less hard-coded, which is what the sentence claims for `fable`.
**Cure, one word:** drop "least" — "an alias, not a pin" or "the harness's own
alias rather than a model id" says all the sentence needs and is unarguable.
If the superlative is kept, ruling 7's own words make `best` the candidate a
later hand will ask about, and neither the design nor the maker's report
records why it was not taken — I searched all three for `best` and found no
mention.

**Checkpoint: charge 2 adds 3 claims (C35–C37). Running total 37 claims, 0
refusals, 4 advisories.**

---

# Charge 3 — every flag in the argv, every trap sentence against a VERIFIED quote

## 3.1 The argv, read whole

`build/model/pkg/tools/door.py:274-283`, verbatim:

```python
argv = ["claude", "-p",
        "--model", model,
        "--effort", effort,
        "--tools", "",                       # no tools at all
        "--max-turns", "1",
        "--output-format", "json",
        "--no-session-persistence",
        "--setting-sources", "user",         # never the judged branch's settings
        "--strict-mcp-config",               # never the judged branch's MCP servers
        "--system-prompt", system]
```

| # | Flag the banner names | In the argv? | Where |
|---|---|---|---|
| C38 | `--tools ""` | YES | `:277-278`, as the pair `"--tools", ""` |
| C39 | `--setting-sources user` | YES | `:281-282`, as `"--setting-sources", "user"` |
| C40 | `--strict-mcp-config` | YES | `:282` |
| C41 | `--max-turns 1` | YES | `:278-279` |
| C42 | `--no-session-persistence` | YES | `:280` |
| C43 | `--bare` "is not passed" | ABSENT — CONFIRMED | `grep -c '"--bare"'` on the staged file → 0. The docstring `:36` also states the prohibition ("`--bare` is NOT passed, and must never be"). |

The banner's list is introduced as "the harness's documented traps", not as the
whole argv, so `--model`, `--effort`, `--output-format json` and
`--system-prompt` being unlisted is not an omission the banner claims away. The
banner names `--model`/`--effort` separately, in the preceding sentence.

Independently, the generator refuses the fill if two of these are missing:
`note("TOOLSOFF", "present" if re.search(r'"--tools",\s*""', door) …)` and
`note("ISOLATION", … re.search(r'"--setting-sources",\s*"user"', door) and
'"--strict-mcp-config"' in door …)`, and `sys.exit("REFUSE: … the package does
not carry what the banner claims")` when either reads `MISSING`. The fill ran
clean, printing `TOOLSOFF present` and `ISOLATION present`.

## 3.2 Trap sentence 1 — "`--bare` is not passed because bare mode does not read the token"

**The banner:** "`--bare` is not passed because bare mode does not read the token."

**The research, VERIFIED** (`build/harness/research/claude-code-github.md:41`,
repeated `:131`, from https://code.claude.com/docs/en/authentication):

> "Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`. If your script passes
> `--bare`, authenticate with `ANTHROPIC_API_KEY` or an `apiKeyHelper` instead."

and `:131`, from https://code.claude.com/docs/en/headless:

> "In bare mode, Claude Code never reads OAuth credentials or the system
> keychain."

| # | Claim | Verdict |
|---|---|---|
| C44 | "bare mode does not read the token" | CONFIRMED — the banner's clause is the doc sentence with `CLAUDE_CODE_OAUTH_TOKEN` replaced by "the token", which is the same referent in this banner (the token it has just named is `CLAUDE_CODE_OAUTH_TOKEN`). Not firmer: the research's sentence is flat and VERIFIED, and the banner's is no stronger. |

**What the banner correctly does not carry.** The same research line records a
second fact: "`--bare` is the recommended mode for scripted and SDK calls, and
will become the default for `-p` in a future release" — i.e. a future harness
default could break this door silently. The banner does not mention it. That is
not a false sentence; and the risk is bounded by the very pin the banner *does*
name (`2.1.263`, `DOOR_HARNESS_VERSION`), whose stated purpose in `door.yml:142-144`
is exactly this: "an unpinned harness could one day drop the founder's
subscription mid-campaign". So the banner names the mitigation without naming
the threat. Recorded, not charged: a banner is not obliged to enumerate every
future risk, and the pin sentence is true on its own terms.

## 3.3 Trap sentence 2 — "`ANTHROPIC_API_KEY` (which would outrank the token)"

**The research, VERIFIED** (`claude-code-github.md:43`, `:130`, from
https://code.claude.com/docs/en/authentication precedence list, item 3 above
item 5):

> "`ANTHROPIC_API_KEY` environment variable ... In non-interactive mode (`-p`),
> the key is always used when present."

and, from https://code.claude.com/docs/en/env-vars (same line):

> "When set, this key is used instead of your Claude Pro, Max, Team, or
> Enterprise subscription even if you are logged in. In non-interactive mode
> (`-p`), the key is always used when present."

| # | Claim | Verdict |
|---|---|---|
| C45 | `ANTHROPIC_API_KEY` "would outrank the token" | CONFIRMED — "always used when present" in `-p`, against item 5's `CLAUDE_CODE_OAUTH_TOKEN`. "Outrank" is the research's own gloss (`:43` "So an `ANTHROPIC_API_KEY` left in the runner env outranks the subscription token"), carried unchanged. |
| C46 | it "[is] removed" from the child environment | CONFIRMED | `door.py:272` `env.pop("ANTHROPIC_API_KEY", None)`, with the comment "in `-p` a key always outranks the token" |
| C47 | `CLAUDECODE` "[is] removed" | CONFIRMED | `:273` `env.pop("CLAUDECODE", None)` |
| C48 | the banner claims **no stripped environment beyond those two** | CONFIRMED | the banner names an environment three times and never generalises: (i) "environment from which `ANTHROPIC_API_KEY` … and `CLAUDECODE` are removed" — exactly two, both named; (ii) "with no API key in the environment", a claim about the live run, which `live-judgement.md:4-5` states in the same words ("with `ANTHROPIC_API_KEY` and `CLAUDECODE` removed from the environment"); (iii) "the tests witness … the stripped environment", a back-reference to (i). No "sanitized", "clean" or "minimal" environment anywhere. |

C48 is the coordinator's A11 question answered: the code door's A11 is about two
*other* variables (`ANTHROPIC_DEFAULT_FABLE_MODEL`, `CLAUDE_CODE_EFFORT_LEVEL`)
that are not stripped and, as A11 itself says, "**neither is reachable in the
shipped configuration**". The banner never claims they are stripped, never claims
a whitelist, and never claims the child environment is minimal. Nothing to
charge.

## 3.4 Trap sentence 3 — the hooks/MCP sentence, and the coordinator's A2 question

**The banner, as rewritten:**

> "`--setting-sources user` and `--strict-mcp-config` (present) with a fresh
> temporary working directory (never the checkout), so the pull request's own
> `.claude/` settings and `.mcp.json` are neither among the sources loaded nor
> in the directory the harness runs in"

**The trap, VERIFIED** (`claude-code-github.md:142`, from
https://code.claude.com/docs/en/headless):

> "Without `--bare`, a `-p` session runs the hooks in a project's
> `.claude/settings.json` and connects the servers in its `.mcp.json`, even in a
> folder you've never trusted."

**The research's limit, quoted with its own label** (`:225`, Q7):

> "Mitigation documented: `--disallowedTools`/`--tools`, `--permission-mode
> dontAsk`, `--max-turns`; no fetched page documents a flag that skips project
> hooks while keeping OAuth auth. **COULD NOT VERIFY** such a flag exists."

**The two flags' own help text, read on this machine today:**

```
  --setting-sources <sources>   Comma-separated list of setting sources
                                to load (user, project, local).
  --strict-mcp-config           Only use MCP servers from --mcp-config,
                                ignoring all other MCP configurations
```

**The witnesses' measurement:** `door.py:287` `cwd = tempfile.mkdtemp(prefix="door-")`,
passed as `cwd=cwd` to `subprocess.run` at `:289`, with the comment "NOT the
checkout: on a `pull_request` event the checkout is the pull request's own head".

### My judgement on A2: the rewritten sentence is exactly as firm as the help text plus the witnesses, and no firmer. CONFIRMED.

The rewritten sentence makes two claims and no third:

1. **"neither among the sources loaded"** — this is the `--setting-sources` help
   text applied, nothing more. The flag's own description is "list of setting
   sources **to load** (user, project, local)"; passing `user` alone leaves
   `project` unloaded, and the pull request's `.claude/settings.json` is a
   project source. For `.mcp.json`, `--strict-mcp-config`'s own help is "Only
   use MCP servers from `--mcp-config`, ignoring all other MCP configurations",
   and no `--mcp-config` is passed. The sentence restates each flag's documented
   purpose in the vocabulary those flags use.
2. **"nor in the directory the harness runs in"** — measured, not inferred:
   `tempfile.mkdtemp`, and witnessed (charge 7, `test_the_call_runs_in_a_fresh_temporary_directory`).

**What it deliberately does not say, and why that is the whole cure.** It does
not say the hooks do not run. It does not say the settings are "skipped", or the
door "closed", or the trap "shut". Q7's COULD NOT VERIFY is specifically about
"a flag that **skips project hooks**" — a claim about hook *execution*. The
rewritten sentence stays on the side of the line the help text covers (which
sources are *loaded*, which directory is *entered*) and never crosses to the
side Q7 could not verify (what that implies for hooks). That is the exact
distinction the code door's A2 said was missing from the docstring, and the
rewrite makes it.

**And the second clause is the load-bearing one, which is the right architecture
for the sentence.** The primary cure is the empty temporary directory — a
directory with no `.claude/settings.json` and no `.mcp.json` in it has nothing
for any source-loading rule to reach, whatever the flag semantics turn out to
be. The code door said the same ("the PRIMARY cure is the fresh temporary
`cwd`, which has no `.claude/settings.json` to load at all, and that one is
witnessed"). The banner puts both in one sentence joined by "neither … nor", so
if the first clause were ever weakened by a doc change, the second still stands
alone and the sentence's conclusion survives.

| # | Claim | Verdict |
|---|---|---|
| C49 | `.claude/` settings not among the sources loaded | CONFIRMED at the firmness of `--setting-sources`' own help text |
| C50 | `.mcp.json` not among the sources loaded | CONFIRMED at the firmness of `--strict-mcp-config`'s own help text |
| C51 | "a fresh temporary working directory (never the checkout)" | CONFIRMED — `tempfile.mkdtemp(prefix="door-")`, witnessed |
| C52 | the sentence claims nothing about hook execution | CONFIRMED — it does not contain the word "hook" |

**Cross-check, recorded not charged.** The code door's A2 was about
`door.py`'s **docstring**, `:52`: "`--setting-sources user` and
`--strict-mcp-config` close the same door twice." That sentence is still in the
staged file — the cure was applied to the banner and the land message, not to
the module. That is the code door's advisory and its verdict was CODE SAFE with
it open; I do not re-charge it here, and it does not make any banner sentence
false. I name it only so the coordinator knows the two texts now differ in
firmness, with the banner being the more careful of the two.

## 3.5 The `--max-turns` sentence, against the code door's A3

A3 says: "A banner may say the flag was passed on three exit-0 runs; not that
enforcement was observed."

| # | Claim | Verdict |
|---|---|---|
| C53 | the banner claims no `--max-turns` enforcement | CONFIRMED | The banner's only mention is inside the argv list: "`--max-turns 1`, `--no-session-persistence`, and a child environment from which …", under the heading "The call is shaped by the harness's documented traps". There is no verb of observation attached to it — no "enforced", "held", "limited to one turn", "observed". It is named as a flag that is passed, which is exactly what A3 permits. |

**Checkpoint: charge 3 adds 16 claims (C38–C53). Running total 53 claims, 0
refusals, 4 advisories.**

---

# Charge 4 — "the App still posts", and the universal over §4.5–§4.7

> "keeps the two halves separate: the judgement is the harness's, the review is
> posted with the App's own token, so every sentence of §4.5–§4.7 and of the
> ceremony's condition 3 stands as landed."

## 4.1 The posting half, diffed

The three steps the sentence rests on — **Mint the door's token**, **Post the
verdict as the door's review**, **The job is green only on SAFE** — are `main`'s
lines 126-171 and the staged file's lines 199-244:

```
$ diff <(git show main:.github/workflows/door.yml | sed -n '126,171p') \
       <(sed -n '199,244p' .github/workflows/door.yml)
        (no output)
   46 lines each, and both files END there.
```

**Byte-identical, and they are the tail of both files.** Every hunk in the
workflow diff lands at or before `main`'s line 105 — the last hunk header is
`@@ -105,0 +177,2 @@`, inside the Judge step.

The workflow's identity block is identical too — the 21 lines from `name: door`
through `if: github.event.pull_request.draft == false`:

```
$ diff <(main's block) <(staged block)  →  no output
name: door · jobs.door · name: the door (libration-door) · runs-on: ubuntu-latest
```

and both files declare exactly **one** job.

| # | Claim | Verdict |
|---|---|---|
| C54 | "the review is posted with the App's own token" | CONFIRMED — the Mint and Post steps are byte-identical to `main`'s, where this was already landed and doored (#140) |
| C55 | "keeps the two halves separate: the judgement is the harness's" | CONFIRMED — the Judge step is the only step that changed engine; it writes `report.md` and an exit code, and the Post step reads `$CODE`. No step both judges and posts. |

## 4.2 The universal — every sentence of §4.5–§4.7, enumerated

`exchange/THE_HANDOFF.md` on `main`, lines 1072-1143 (§4.5 opens at 1072, §4.8
at 1144). I read all 72 lines and tested each assertion, not a sample.

**First, a population check.** The section contains **zero** engine words:

```
$ git show main:exchange/THE_HANDOFF.md | sed -n '1072,1143p' \
    | grep -icE "anthropic|api key|api_key|opus|fable|MAX_TOKENS|model|subscription|per-token|bill"
0
```

So no sentence of §4.5–§4.7 names the thing this landing replaces. The only way
the section could be falsified is indirectly — through the check-run inventory
or the review-posting behaviour. Both are tested below.

### §4.5 — six assertions

| Assertion | Falsified by the new engine? |
|---|---|
| "`gh pr checks <n> --watch` **exits early**, before pending shards resolve." | No — nothing to do with the door |
| "Its exit code has been trusted once and was wrong." | No — a fact of history |
| the `gh api …/check-runs` verification block | No — unchanged command |
| "**All ten runs must read `completed\|success`.**" | **No — and this is the one that could have been.** The door contributes exactly one check run; the workflow declares one job, and `name: door` / `jobs.door` / `name: the door (libration-door)` are byte-identical to `main`. The count stays ten. |
| the ten names, including "`the door (libration-door)`" | No — that string is the job's `name:`, byte-identical |
| "If `success-condition (the oracle)` is not among them and green, nothing else matters." | No |

### §4.6 — the three conditions and the four sentences after them

| Assertion | Falsified? |
|---|---|
| "All three, re-read at merge time, never from memory" | No |
| 1. "The **records door** has returned `SAFE` (§4.7)." | No — a records door is a dispatched read-only agent; this landing does not change how one is dispatched |
| 2. "The raw API shows **ten check runs, every one `completed\|success`**" | No — see §4.5 |
| 3a. "reads exactly `OPEN` · `CLEAN`" | No |
| 3b. "**every review present is by the GitHub App `libration-door`**" | No — the Post step is byte-identical; the reviewer identity is the minted App token |
| 3c. "`.github/workflows/door.yml` posts one review per run, so a re-run leaves an older one behind" | No — one `gh api …/reviews` call per run, unchanged |
| 3d. "**the door's most recent review is an `APPROVE`**, which it posts on a SAFE verdict" | No — the SAFE→APPROVE mapping lives entirely in the byte-identical Post step |
| 3e. "Whether that approval is also *required* is read from `gh api …/branches/main/protection`" | No |
| 3f. "while it carries no `required_pull_request_reviews`, no review and the door's `APPROVE` both pass (the door posts whenever its secrets exist, rule or no rule)" | No — "**its secrets**" is not enumerated in §4.6. This landing changes the set from two to three (`CLAUDE_CODE_OAUTH_TOKEN` joins `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY` in `DOOR_CONFIGURED`), so "no review" is the state for longer; the sentence already covers "no review" as a pass. |
| 3g. "once it does, the door's `APPROVE` is required" | No |
| 3h. "A review by a human account is a refusal in every state" | No |
| 3i. "a `REQUEST_CHANGES` or `COMMENT` as the door's most recent review is a refusal until a later run approves" | No — **and this is the sentence that absorbs the new engine's new failure modes.** Every one of them (usage cap exit 4, harness error, missing token, timeout, non-verdict last line) maps to exit 2 → COMMENT, which this sentence already governs as a refusal. |
| the `gh pr merge --squash --delete-branch` block | No |
| "**Never `--admin`. Never `--auto`.**" | No |
| "A door verdict of "SAFE with a defect" is not a landing: cure the defect and re-door." | No |

### §4.7 — the lead sentence and the six checks

| Assertion | Falsified? |
|---|---|
| "A read-only agent that made none of it, given the PR and the evidence, verifying:" | No |
| 1. Shape (paths, `fix_plan.md` append-only, one blockquote under `## Now`) | No |
| 2. "The doored files are the doored bytes" | No |
| 3. "Banner facts, sentence by sentence" | No |
| 4. "Commit = PR" | No |
| 5. "Nothing of his" | No |
| 6. "The capture" | No |

**One thing a reader could mistake, recorded so nobody does.**
`research/live-judgement.md` finding 3 reports that a toolless judge "cannot
establish every §4.7 check" — the live run marked checks 2 and 6 NOT ESTABLISHED
/ NOT AVAILABLE. That does **not** falsify any §4.7 sentence, and the banner does
not claim the CI door satisfies all six. Two reasons it is not a charge: (i) the
banner's claim is that the sentences "**stand as landed**", i.e. need no
amendment — which is ruling 10(iii)'s own frame ("the ruled shape of item 2 …
**stands unchanged** if the harness judges and the App still posts, and is
amended by the smallest honest sentence if it cannot"); (ii) the limit is
unchanged by this landing — the research says so in the same sentence: "the same
limit the API-route door had by design (`--tools ""`, the brief carries the
diff)".

| # | Claim | Verdict |
|---|---|---|
| C56 | "**every** sentence of §4.5–§4.7 … stands as landed" | CONFIRMED as a universal — 6 + 16 + 7 = 29 assertions enumerated above, every one tested against the new engine, none falsified, none rewritten by this landing (the package touches no `.md` in `exchange/`) |
| C57 | "…and of the ceremony's condition 3" | CONFIRMED — the ceremony landing (#142) rewrote §4.6 condition 3; that is rows 3a–3i above, all standing |

## 4.3 The wider sweep of `THE_HANDOFF.md`

The brief asks for a grep of the whole file, not only §4.5–§4.7:

```
$ grep -c "ANTHROPIC_API_KEY" exchange/THE_HANDOFF.md   (on main)  → 0
$ grep -n  "door\.py"          exchange/THE_HANDOFF.md   (on main)  → (no hits)
```

Every line that names a "door" together with an engine word (`api`, `key`,
`model`, `token`, `opus`, `fable`, `cost`, `billed`) is at `:624`, `:695`,
`:787`, `:832`, `:1215`, `:1829`, `:2202` — I read each. All seven are about
*dispatched* doors (an agent's refusal, the cost of a refusal) or about the
orchestrator's own rule to name a model when dispatching a sub-agent. **None
describes the CI door's engine.** So the file names neither the API key nor the
program the landing rewrites, and nothing in it is falsified.

| # | Claim | Verdict |
|---|---|---|
| C58 | nothing else in `THE_HANDOFF.md` is falsified by the new engine | CONFIRMED |

**Checkpoint: charge 4 adds 5 claims (C54–C58), of which C56 is a universal
tested over 29 assertions. Running total 58 claims, 0 refusals, 4 advisories.**

---

# Charge 5 — "no API key, ever" and "no per-token billing"

## 5.1 What the staged files CAN show

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C59 | "passes no API key (0 references to `secrets.ANTHROPIC_API_KEY` remain)" | CONFIRMED | `grep -c "secrets.ANTHROPIC_API_KEY" .github/workflows/door.yml` → **0**. The only `API_KEY` string anywhere in the file is `:166`, a comment: "ANTHROPIC_API_KEY IS ABSENT FROM THIS ENV AND MUST STAY ABSENT: in `-p` …". The generator refuses the fill if the count is not 0. |
| C60 | the program removes it too | CONFIRMED | `door.py:272` `env.pop("ANTHROPIC_API_KEY", None)` — so even a key the *runner* carries for another reason cannot reach the judge |
| C61 | the seam is gone | CONFIRMED | no `make_anthropic_call`, no `provider` import; the generator's own refusal guard covers this |
| C62 | "the token's route" | CONFIRMED and traced end to end | `door.yml:175` `CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` in the Judge step's `env:` only → `door.py:264` `os.environ.get("CLAUDE_CODE_OAUTH_TOKEN", "").strip()` → `:271` `env["CLAUDE_CODE_OAUTH_TOKEN"] = token` into the child's environment. It is never an argv item, never echoed, never written to the transcript or the report. |
| C63 | "a missing token … exit 2" | CONFIRMED | `:265-268` raises `CouldNotJudge` on an empty-after-`strip()` token, and the message names the remedy without naming a value |

So the head's "**NO API KEY, EVER**" has a measurable core: this workflow passes
none, this program strips one if present, and the code that used to need one is
gone. Those three are what the staged files can show, and they show them.

## 5.2 What the staged files CANNOT show — the brief's question, answered

**The brief asks: a cap he hits turns into usage credits at API rates only if he
opts in — does the banner say so, or claim more?**

**Answer: the banner does not say so. It never mentions usage credits at all.**

The research is explicit, and it is the research this banner cites. Research Q6
(`build/harness/research/claude-code-github.md:192-206`), **VERIFIED**:

> "Usage credits allow individuals subscribed to paid Claude plans (Pro, Max 5x,
> and Max 20x) to continue using Claude seamlessly after reaching their included
> usage limits."; "**Usage credits are billed at standard API rates**"; "Usage
> credits apply to both Claude conversations and Claude Code terminal usage."

> "Once you use up to 50% of your weekly usage limits on Fable models, you can
> continue in one of two ways: **keep using Fable models with usage credits**, or
> switch to another Claude model."

and Q6's own decisive sentence, which the banner does not carry:

> "**What this decides:** yes, a landing can stall on the founder's own usage …
> and a cap is exit 4 (could-not-judge in door terms, never a verdict). Usage
> credits at API rates are the documented overflow, which is per-token billing
> after the cap — **the founder's "no per-token billing" holds only while the cap
> is not hit.**"

### What the banner says, sentence by sentence

| # | Banner sentence | Verdict |
|---|---|---|
| C64 | "the door must judge through Claude Code or Codex on the subscription he already pays for, **with no per-token billing**, and that harness is what ruling 7 meant" | CONFIRMED **as a report of the ruling, which is what it is.** The clause sits after "the refusal is itself a ruling (item 10):" — everything following the colon is the ruling's content, and ruling 10's own words are "The door must judge through one of those harnesses, on the subscription I already pay for, with no per-token billing." The banner is not asserting that the mechanism guarantees it; it is saying what he ruled. |
| C65 | "A cap he hits stalls a landing as exit 2 until the window resets — the door and his own sessions share one budget." | CONFIRMED on its own terms. Exit 4 → exit 2 is VERIFIED in the research ("For non-interactive use with the `-p` option, Claude Code exits with status code 4 when you hit a usage limit, so scripts can detect the condition and retry later" — https://code.claude.com/docs/en/errors) and is implemented at `door.py:290-295` and witnessed. "the window resets" is the Max article's "Your session-based usage limit will reset every five hours." "share one budget" is Q6's "the caps are per account across all surfaces" plus Q1's "tied to the subscription of the person who ran `claude setup-token`", and it matches `door.py`'s own exit-4 message: "the door shares one budget with the founder's own sessions, and the window resets." |
| C66 | the banner claims **more** than the research on billing | **NO** — but it claims **less than the research says is needed.** See A5. |

### A5 (ADVISORY) — the one hedge the research states and the banner omits

The research's Q6 does not merely record that credits exist; it states in its own
voice that the founder's phrase is conditional: *"the founder's 'no per-token
billing' holds only while the cap is not hit."* The banner carries the phrase and
not the condition. The consequence is concrete and not hypothetical:

- If usage credits are **not** enabled, C65 is the whole truth: the cap is exit
  4, the landing stalls, the window resets.
- If usage credits **are** enabled (Settings → Usage → "Enable", a payment
  method, optional auto-reload), the documented behaviour is that work
  *continues* "seamlessly" and is "billed at standard API rates" — i.e. exactly
  the per-token billing ruling 10 refuses, arriving without a key, without a
  landing, and without anything in this repository changing. The Fable sub-cap
  (50% of the weekly limit) reaches that fork sooner than the plan cap does, and
  the door is pinned to `fable`.

The banner's stall sentence would then be wrong in the one direction that matters
to the founder — it promises a stall where a bill would arrive instead — and
nothing in the eight landed paths would say so.

**Why this is an advisory and not a refusal.** (i) Every banner sentence is
individually true: C64 reports a ruling accurately, and C65 describes what the
program does on exit 4, which is witnessed. (ii) The banner nowhere denies that
credits exist or asserts he can never be billed. (iii) The research's own
statement of the default — "*Digest paraphrase, not a quote*: without credits
enabled, access stops until the five-hour window resets" — is explicitly **not**
a verified quote, so the research cannot establish which side of the fork his
account is on either, and a banner may not be firmer than that. (iv) The banner
is not the only record: ruling 10's own text in `exchange/` lands in phase 4.

**Cure, one clause**, and it costs the banner nothing it claims: after "until the
window resets", add — "*unless usage credits are enabled, which continue past the
cap at standard API rates*". That converts an unconditional promise into the
fork the research measured, and it is the sentence the founder would most want
in front of him, because it is the one route by which the thing he refused
arrives anyway.

**Checkpoint: charge 5 adds 8 claims (C59–C66). Running total 66 claims, 0
refusals, 5 advisories.**

---

# Charge 6 — the "not defended" sentences

> "What the workflow does not defend against is unchanged in class and larger by
> one credential: a pull request from one of this repository's own branches that
> edits the workflow file runs its own copy and can read the token as it can mint
> the App's; the `pull_request_target` cure stays deferred for the reason the
> previous landing gave."

## 6.1 The two texts it is measured against

**The previous landing's paragraph**, `main:.github/workflows/door.yml:25-36`
(landed by #140), verbatim in the relevant part:

> "WHAT THIS DOES NOT DEFEND AGAINST, said here because a workflow reads as more
> than it is. On a `pull_request` event GitHub runs the workflow FROM THE PULL
> REQUEST'S OWN REF, so a pull request that edits this file is judged by its
> edited copy, not by the landed one — a code door corrected an earlier version
> of this comment that claimed the landed door would judge such a proposal. It
> would not. What stands between that and a self-approval is that the edit is in
> the diff for any human to see, and that the App's key never leaves Actions
> secrets."

**DESIGN §7** (`build/harness/DESIGN.md:184-201`):

> "Only pull requests from this repository's own branches: fork pull requests
> receive no secrets … Anyone who can push a branch here can cause a judgement,
> and a branch that edits `door.yml` can read the token — **the same class as the
> App key, now with a second credential in it.**"

## 6.2 Clause by clause

| # | Clause | Verdict | Measurement |
|---|---|---|---|
| C67 | "a pull request from one of this repository's own branches" | CONFIRMED | DESIGN §7's first sentence; the fork case is excluded by GitHub's own rule, quoted VERIFIED in research Q7: "With the exception of `GITHUB_TOKEN`, secrets are not passed to the runner when a workflow is triggered from a forked repository." |
| C68 | "that edits the workflow file runs its own copy" | CONFIRMED | `main`'s paragraph, in its own words: "GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request that edits this file is judged by its edited copy, not by the landed one" |
| C69 | "can read the token as it can mint the App's" | CONFIRMED | DESIGN §7: "a branch that edits `door.yml` can read the token"; the App half is `main`'s paragraph plus the unchanged Mint step |
| C70 | "unchanged in class" | CONFIRMED | DESIGN §7 "the same class as the App key"; ruling 9 in the founder's record puts it the same way — "The threat class — a maker that controls its own source — was already outside the defended set" |
| C71 | "larger by one credential" | CONFIRMED, with the reading named | DESIGN §7's own phrase is "now with a **second** credential in it". Read against the **state**: the credentials that exist on the repository today are the App private key alone (`DOOR_APP_ID` is an identifier, not a credential; `ANTHROPIC_API_KEY` was refused by ruling 10 and, per `api-cost.md:170`, "neither has ever been funded — the 4 `door` runs on GitHub all took the 'not configured' branch"). One → two is larger by one. **Recorded so the reading is not mistaken:** read instead against `main`'s *file*, the count is unchanged — `main:.github/workflows/door.yml:61` tests `DOOR_APP_ID && DOOR_APP_PRIVATE_KEY && ANTHROPIC_API_KEY`, so the file already named two credentials and this landing substitutes one for the other. The banner's sentence is about what a hostile pull request could actually read, which is the state, so the state reading is the right one. |
| C72 | "the `pull_request_target` cure stays deferred **for the reason the previous landing gave**" | **REFUSED — R1** | see below |

## 6.3 R1 — REFUSAL

**The sentence:** "the `pull_request_target` cure stays deferred for the reason
the previous landing gave."

**The measurement that falsifies it.** No previous landing gave that reason. No
previous landing names that cure. Three greps, all wrap-safe (blockquote
prefixes stripped and every line joined, so a span that wrapped cannot hide):

```
$ git grep -l "pull_request_target" main -- | wc -l          → 0
$ git grep -l "workflow_run"        main -- | wc -l          → 0
```

```
fix_plan.md, flattened (all '>' prefixes stripped, whole file joined to one line):
   'pull_request_target'  → 0
   'pull request target'  → 0
   'workflow_run'         → 0
   'not defend'           → 0
   'does not defend'      → 0
   'undefended'           → 0
```

And per-banner, over the three most recent landed banners — #142 (the ceremony,
the actual previous landing), #141 (the vault), #140 (the door identity) — each
flattened and probed for `pull_request_target`, `defend`, `defer`, "edits this
file", "its own copy", "not defended": **zero hits in all three, for every
probe.** The only landed text that touches this threat at all is `main`'s
`door.yml:25-36`, quoted above; it names the threat, names two mitigations
("the edit is in the diff for any human to see", "the App's key never leaves
Actions secrets"), and **names no cure and gives no reason for deferring one.**

**Where the reason actually lives.** In two places, and neither is a previous
landing:

1. **This landing's own staged file** — `build/model/pkg/.github/workflows/door.yml:49-54`:
   "The cure is to run the judgement from main's copy of this file
   (`pull_request_target`, or a `workflow_run` from the default branch); it is
   STILL NOT TAKEN, because those triggers attach the check run to the base
   commit rather than the pull request's head, which the ceremony's §4.5 count
   reads — an experiment on a throwaway must settle that first."
2. **Ruling 9** of `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, which the
   banner itself says lands in **phase 4, not this landing**.

So the banner points a reader backwards at a landed record where the reason is
not, when the reason is in fact stated for the first time by the very package
this banner announces. A reader who follows the pointer finds nothing —
`pull_request_target` does not occur in the repository at all until this landing
puts it there. That is the class §4.7 check 3 governs ("Banner facts, sentence
by sentence — every count, ordinal, PR number, sha, byte count and date, each
against its evidence").

**The cure is one clause, and it makes the sentence stronger, not weaker,**
because it points at a file that lands in the same eight paths:

> "…the `pull_request_target` cure stays deferred, and the workflow's own header
> now says why: those triggers attach the check run to the base commit rather
> than the pull request's head, which the ceremony's §4.5 count reads, and an
> experiment on a throwaway must settle that first."

Nothing else in the paragraph is affected: C67–C71 all stand.

## 6.4 A6 (ADVISORY) — the degree accounting names one of the two changes

Ruling 9 is explicit that the degree of this threat changed, and explicit about
why it is writing it down:

> "The threat class — a maker that controls its own source — was already outside
> the defended set, but **the degree changed with the permission**, and the
> record says so here rather than letting a banner claim less. … with
> `contents: write` and `pull_requests: write` such a pull request could write,
> approve and merge itself, and no key need leak for it."

The banner names one degree change — the second credential — and not the other:
that the App's permission was widened to `contents: write` on 2026-09-10, so the
self-approving pull request can now also **merge itself**. The banner's clause
"can read the token as it can mint the App's" stops at *minting*; what the minted
token can now do is the part ruling 9 asked not be claimed smaller.

**Why advisory, not refusal.** The permission change is not in this landing's
diff — it is a GitHub setting, made under ruling 9, recorded in a file that lands
in phase 4 — and this landing's own staged `door.yml:47-49` does carry it ("a
pull request that edits this file can then, with the token it mints on its own
terms, approve AND merge itself"), so it is not lost, only absent from the
banner. And "unchanged in class and larger by one credential" is, clause by
clause, true. **Cure:** four words — "…as it can mint the App's, which now
carries `contents: write`".

**Checkpoint: charge 6 adds 6 claims (C67–C72). Running total 72 claims, **1
refusal (R1)**, 6 advisories.**

---

# Charge 7 — the witnesses, run and mutated

> "**THE WITNESSES.** `test_door_verdict.py` goes from 22 to 32 tests: a fake
> `claude` on the test's `PATH` records the argv, the working directory, the
> environment's keys and the stdin it receives, and the tests witness the
> fallbacks and the re-pointing, empty-means-unset, the isolation flags, the
> stripped environment, the temporary directory, exit 4 → 2, a harness error →
> 2, a missing token → 2, and the three verdict outcomes."

## 7.1 Green, on my clone, with the package applied

```
$ SPINE_TEST_WORKER=733 PYTHONDONTWRITEBYTECODE=1 \
    python3 packages/spine/tests/test_door_verdict.py -v
  … 32 tests, every one ok …
Ran 32 tests in 11.984s
OK
```

(No pytest in this environment; the file is `unittest` with its own
`if __name__ == "__main__"`. No DB suite was run. `PYTHONDONTWRITEBYTECODE=1`
throughout, and no `__pycache__` was left anywhere.)

**C23 re-confirmed by execution, not only by `grep`:** the runner reports
**32**, and `main`'s file reports 22 the same way.

## 7.2 The fake harness records exactly the four things the banner names

`packages/spine/tests/test_door_verdict.py:119-142`:

```python
record = {
    "argv": sys.argv[1:],
    "cwd": os.getcwd(),
    # PRESENT OR ABSENT, NEVER THE VALUE.
    "env_present": {k: (k in os.environ) for k in %(watched)r},
    "stdin": sys.stdin.read(),
}
```

and `_fake_claude_dir(tmp)` writes it to `<tmp>/bin/claude`, `chmod 0o755`, which
`_judge` prepends to `PATH`.

| Banner's word | Recorded as | Verdict |
|---|---|---|
| "the argv" | `"argv": sys.argv[1:]` | CONFIRMED |
| "the working directory" | `"cwd": os.getcwd()` | CONFIRMED |
| "the environment's **keys**" | `{k: (k in os.environ) …}` — presence only, with the file's own comment "PRESENT OR ABSENT, NEVER THE VALUE." | CONFIRMED, and the banner's word "keys" is the precise one: no value is ever recorded, so no test can leak the token |
| "the stdin it receives" | `"stdin": sys.stdin.read()` | CONFIRMED |

## 7.3 Every property the banner lists is a NAMED test — enumerated, not sampled

| # | Banner property | Named test(s) | Verdict |
|---|---|---|---|
| C73 | the fallbacks | `test_the_fallbacks_are_the_rule_not_a_pin` — asserts `--model`/`--effort` in the argv equal `MODEL_DEFAULT`/`EFFORT_DEFAULT` **and** that those are `("fable", "max")` | CONFIRMED |
| C74 | the re-pointing | `test_the_repository_variables_re_point_model_and_effort` — `DOOR_MODEL=opus`, `DOOR_EFFORT=xhigh` reach the argv | CONFIRMED |
| C75 | empty-means-unset | `test_an_empty_variable_falls_back_and_never_reaches_argv`, and `test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too` | CONFIRMED (two tests) |
| C76 | the isolation flags | `test_every_flag_that_closes_a_trap_is_present` | CONFIRMED |
| C77 | the stripped environment | `test_the_key_that_would_outrank_the_token_is_stripped` — despite the singular name it asserts **all three**: `ANTHROPIC_API_KEY` False, `CLAUDECODE` False, `CLAUDE_CODE_OAUTH_TOKEN` True | CONFIRMED — both variables the banner names are witnessed, not just one |
| C78 | the temporary directory | `test_the_harness_runs_outside_the_checkout` — asserts `cwd != repo`, `cwd != ROOT`, **and** `basename(cwd).startswith("door-")` ("a fresh temporary directory, not somebody's cwd") | CONFIRMED — witnesses both halves of the banner's "a fresh temporary working directory (never the checkout)" |
| C79 | exit 4 → 2 | `test_a_usage_cap_is_could_not_judge_never_a_refusal` | CONFIRMED |
| C80 | a harness error → 2 | `test_an_is_error_result_exits_two` | CONFIRMED |
| C81 | a missing token → 2 | `test_an_absent_token_is_exit_two_and_names_the_variable`, and `test_a_blank_token_is_treated_as_absent` | CONFIRMED (two tests) |
| C82 | the three verdict outcomes | `test_a_safe_last_line_exits_zero_and_posts_the_findings` (0), `test_a_refused_last_line_exits_one` (1), `test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings` (2) | CONFIRMED — three, and exactly three |
| C83 | the stdin recorded is the user turn, whole | `test_the_two_turns_reach_the_harness_unaltered_and_apart` | CONFIRMED |

**No property in the banner's list lacks a named test.** The witness list is a
faithful index of the suite, not a superset of it.

## 7.4 Two mutations, each red on a NAMED test, then restored

**Mutation 1 — restore `--bare` to the argv** (`argv = ["claude", "-p", "--bare",`):

```
FAIL: test_every_flag_that_closes_a_trap_is_present
AssertionError: '--bare' unexpectedly found in [...] : bare mode does not read CLAUDE_CODE_OAUTH_TOKEN
Ran 32 tests … FAILED (failures=1)
```

Exactly one test red, and it is the test C76 maps to. The failure message also
printed the real argv in full, which independently re-confirms C38–C43 from a
second direction — the flags are in the list the subprocess would actually
receive, not merely in the source:

```
['-p', '--model', 'fable', '--effort', 'max', '--tools', '', '--max-turns', '1',
 '--output-format', 'json', '--no-session-persistence', '--setting-sources',
 'user', '--strict-mcp-config', '--system-prompt', …]
```

**Mutation 2 — drop the `CLAUDECODE` stripping**
(`env.pop("CLAUDECODE", None)` → `pass`):

```
FAIL: test_the_key_that_would_outrank_the_token_is_stripped
AssertionError: True != False        (saw["env_present"]["CLAUDECODE"])
Ran 32 tests … FAILED (failures=1)
```

Exactly one test red, and it is the test C77 maps to.

**Restored:**

```
$ cmp -s tools/door.py <the package's tools/door.py>  →  RESTORED: byte-identical to the package
$ SPINE_TEST_WORKER=733 python3 packages/spine/tests/test_door_verdict.py  →  Ran 32 tests … OK
```

**Checkpoint: charge 7 adds 11 claims (C73–C83). Running total 83 claims, 1
refusal (R1), 6 advisories.**

---

# Charge 8 — the revocation sentence, and the "not proved" clause

> "The token is the founder's personal credential and takes the private key's
> laws: minted and set by his hand, never opened, never printed; its revocation
> is not documented on any Anthropic page the research fetched, so rotation is
> "mint again and let the old one expire"."

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C84 | "the founder's personal credential" | CONFIRMED | research Q1, VERIFIED: "an OAuth token is tied to the subscription of the person who ran `claude setup-token`" (https://code.claude.com/docs/en/github-actions) |
| C85 | "takes the private key's laws: minted and set by his hand, never opened, never printed" | CONFIRMED | ruling 10(iv), his words as recorded: "the harness's credential is his personal subscription token and takes the private key's laws — set by his hand, never opened, never printed, never in a transcript"; DESIGN §7 adds the minting: "minted by his hand (`claude setup-token`), set by his hand (`gh secret set …`)" |
| C86 | "its revocation is not documented on any Anthropic page the research fetched" | CONFIRMED in substance — **A7** on the scope of the universal |
| C87 | "so rotation is "mint again and let the old one expire"" | CONFIRMED | research Q1c, labelled "**Rotation (VERIFIED by construction)**": "the documented way to get a new token is to run `claude setup-token` again (one-year token, browser flow) and replace the `CLAUDE_CODE_OAUTH_TOKEN` secret. Nothing documented rotates it unattended." |

## 8.1 The research's own words, quoted

Q1c (`claude-code-github.md:50-54`):

> "**COULD NOT VERIFY from Anthropic docs.** Neither
> https://code.claude.com/docs/en/authentication nor
> https://code.claude.com/docs/en/cli-reference nor
> https://code.claude.com/docs/en/github-actions **names a command or page for
> revoking a `setup-token` token.** The errors reference lists an error titled
> "OAuth token revoked / OAuth token has expired" …, which **proves a revoked
> state exists, not how to reach it.**"

> "**WebSearch (not docs; user-filed issues …, treat as claims):** issue #57400
> "[FEATURE] Revoke Oauth token generated using `claude setup-token`" … the
> search digest says the workaround is to revoke tokens one by one at
> claude.ai/settings/claude-code. I did not fetch those issues' bodies; the
> claude.ai settings page is behind login and was not fetched. **Label:
> UNVERIFIED (search digest only).**"

## 8.2 A7 (ADVISORY) — the universal is scoped wider than the research swept, and one fetched page complicates it

The research's finding is precise in two ways the banner's sentence is not.

**First, the population.** The research says *three named pages* do not name "a
command or page for revoking". The banner says "**any** Anthropic page the
research fetched" — and the research fetched far more than three (pricing,
models, thinking, effort, errors, authentication, cli-reference, github-actions,
headless, and several support articles). The banner asserts a universal over a
population the research never swept as a whole.

**Second, one member of that wider population carries a relevant sentence.** The
research's own Q6 note, quoting https://code.claude.com/docs/en/errors:

> ""OAuth token revoked" / "OAuth token has expired": *"Your OAuth token from
> Claude.ai is no longer valid. This can happen if **you revoked it, logged out
> on claude.ai**, or if it expired after a long period without use."* (Note
> "logged out on claude.ai" **as a revocation path** — the founder logging out of
> claude.ai *may* kill the CI token; the sentence is the only documented
> statement of it.)"

So a fetched Anthropic page does name a route by which the token stops being
valid, and the research itself annotates it "a revocation path". The banner's
flat "revocation is not documented" is firmer than that.

**Why this is an advisory and not a refusal.** The distinction the research draws
holds and the banner's operative conclusion is right: the errors page documents
*causes of invalidity*, not a *revocation procedure for this token*, and the
research says so in terms ("proves a revoked state exists, **not how to reach
it**"). The research hedges its own note with "*may* kill the CI token". And the
consequence the banner draws — rotation is mint-again-and-expire — is the
research's VERIFIED-by-construction finding either way.

**But the failure direction is the unsafe one, which is why it is worth a
clause.** If a leaked token had to be killed today, the banner tells the founder
there is no documented way and the old one simply expires — up to a year. The
research holds two leads it does not: an Anthropic page saying logging out on
claude.ai invalidates it (blunt, and it would take his own sessions with it), and
an UNVERIFIED report of per-token revocation at `claude.ai/settings/claude-code`.
**Cure:** "…no Anthropic page the research fetched documents a way to revoke it —
the errors page names logging out of claude.ai as one route, and an unverified
report names a settings page — so rotation is "mint again and let the old one
expire"."

## 8.3 Recorded, not charged — a gap between this sentence and ruling 10(iv)

Ruling 10(iv) says the token is "**rotated as the App key was**". The App key's
rotation was a true revocation — ruling 11: "the old key is removed from the App
on GitHub, so the `DOOR_APP_PRIVATE_KEY` secret set on 2026-09-09 is dead". The
token's rotation, on this evidence, cannot be that: it is mint-again and let the
old one expire. **The banner states the weaker, true mechanism rather than the
ruling's promise, which is the honest direction**, and it is right to. I record
the gap only because it is the kind of thing the founder would want named beside
his own words when ruling 10 lands in phase 4, and neither the banner nor the
staged files flag that (iv) is met in shape but not in strength.

## 8.4 The "not proved" clause

> "Not proved here: the same call on `ubuntu-latest` under the one-year token —
> that is the first judged pull request, which the flip's pre-flight demands
> before anything flips."

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C88 | the CI run is not proved | CONFIRMED | `live-judgement.md:3` — the run was "on the founder's machine"; nothing in the evidence is a runner execution. `api-cost.md:170`: "the 4 `door` runs on GitHub all took the 'not configured' branch (`success` with no verdict)". |
| C89 | "the one-year token" | CONFIRMED | research Q1b, VERIFIED: "For CI pipelines, scripts, or other environments where interactive browser login isn't available, generate a **one-year** OAuth token with `claude setup-token`" |
| C90 | "the flip's pre-flight demands [it] before anything flips" | CONFIRMED | `build/identity/flip-protection.sh:52-58` refuses unless the App has posted a VERDICT: `[ "$posted" -ge 1 ] \|\| refuse "the App has posted no VERDICT (APPROVED or CHANGES_REQUESTED) on any of the last 30 pull requests …"`, with the comment "A COMMENTED review is the door saying it could not judge (exit 2); it proves posting but not judging … Only a verdict — APPROVED or CHANGES_REQUESTED — counts here." The same pre-flight (`:39-42`) also refuses unless all three secrets, `CLAUDE_CODE_OAUTH_TOKEN` included, are set. |

C90 is stronger than the banner claims: the pre-flight does not merely "demand a
judged pull request", it refuses a COMMENT — so the door's *judging* half, not
only its posting half, must be proven live before the flip. The banner does not
overstate this; it understates it slightly, which is the safe direction.

**Checkpoint: charge 8 adds 7 claims (C84–C90). Running total 90 claims, 1
refusal (R1), 7 advisories.**

---

# Charge 9 — every universal, the strip rule, and the two retired strings

## 9.1 The universals, enumerated

I extracted every universal, negative-universal and superlative token from the
flattened banner (`every`, `all`, `none`, `never`, `only`, `nothing`, `ever`,
`each`, `any`, `whole`, `no`, `not`, `least`, `most`, `first`, `unchanged`) —
**40 occurrences**. Most are driven above; the table below drives the ones that
are not, and points the rest at where they were driven.

| # | Universal | Where driven / verdict |
|---|---|---|
| — | "NO API KEY, EVER" (×2) | C59–C61 |
| — | "THE MODEL IS A RULE, NOT A PIN" | C8, C9, C11 |
| — | "8 paths in all" | C7 (enumerates to 8) |
| C91 | "**First** (ruling 7) … **Then**, asked for a model key … (item 10)" — the ordering | CONFIRMED. The record puts item 7 in Round 6 and item 10 in Round 7; item 10's own text back-references item 7 — "When I ruled on 2026-09-10 that the door uses 'the most capable model available for the harness that we are running', **this is the harness I meant**" — which only reads if 7 preceded 10. Item 10 also opens "After the ceremony landed (#142)", and #142 merged 2026-09-09T23:18Z. |
| C92 | "On 2026-09-10 the founder ruled **twice** on the door" | **A8** — see below |
| C93 | "it judges with the most capable model available to the harness it runs in, at the highest or second-highest reasoning effort, and **no file may hard-code it**" | CONFIRMED. Ruling 7's heading: "THE MOST CAPABLE MODEL AVAILABLE TO THE HARNESS, AT THE HIGHEST OR SECOND-HIGHEST REASONING EFFORT, NEVER HARD-CODED." Its body: "**No file may pin the door's model as a permanent fact.**" |
| C94 | "**no** Anthropic or OpenAI API key, **ever**" | CONFIRMED — ruling 10's traced clause (i): "**no Anthropic or OpenAI API key is ever set on `platform`**" |
| — | "every pull request" (inside his quotation) | quotation verified byte-for-byte, wrap-safe (§0.3 below) |
| — | "with no per-token billing" | C64 + A5 |
| — | "no longer calls the Anthropic API through the spine's provider seam" | C61 |
| — | "the least hard-coded name" / "the most capable model" | A4 |
| C95 | "the judge has **no tools**" | CONFIRMED at the binary's own firmness. `claude --help` on this machine, the `--tools` row: "Specify the list of available tools from the built-in set. **Use "" to disable all tools**, "default" to use all tools, or specify tool names". Corroborated by behaviour: `live-judgement.md` finding 3 — the live judge marked §4.7 checks 2 and 6 NOT ESTABLISHED / NOT AVAILABLE, "which is a judge that had no tools". (The code door's A4 notes the live docs page row did not come back in its fetch; the banner rests on the installed binary and the observed run, and claims nothing about a page.) |
| — | "never the checkout" | C51, witnessed |
| — | "`--bare` is not passed because bare mode does not read the token" | C43, C44 |
| C96 | "A usage cap (exit 4), a harness error, a missing token, a timeout, or a last line that is no verdict **each** exit 2" | CONFIRMED over all five: `door.py:294` (usage cap, `HARNESS_USAGE_CAP_EXIT = 4`), `:300` (any other non-zero return), `:315` (`is_error`), `:291` (`subprocess.TimeoutExpired`), `:417-418` (`if code == COULD_NOT_JUDGE: return could_not_judge("the reply's last line was not RECORDS SAFE or RECORDS REFUSED")`). All five funnel to `COULD_NOT_JUDGE = 2` (`:112`). There are 14 `CouldNotJudge` raise sites in all, plus a catch-all at `:413` and a last wall in `__main__` — so the banner's five are a subset of a larger fail-closed set, never a superset. |
| C97 | "a COMMENT, **never** an APPROVE" | CONFIRMED — `EXIT = {"SAFE": 0, "REFUSED": 1}` and `exit_code()` is "The ONLY mapping from a reading to an exit status", returning `COULD_NOT_JUDGE` for anything else; witnessed by `test_only_safe_is_zero` and `test_nothing_but_the_verdict_maps_to_zero` |
| — | "all three tested" / "until all three exist" | C20, C21 |
| — | "passes no API key (0 references…)" | C59 |
| — | "every sentence of §4.5–§4.7 … stands as landed" | C56, C57 (29 assertions) |
| — | "with no API key in the environment" (the live run) | `live-judgement.md:4-5` states it in the same words |
| — | "Not proved here" / "the first judged pull request" | C88, C90 |
| — | "never opened, never printed" | C85; and `test_the_token_is_in_neither_output_nor_either_stream` witnesses that the token reaches neither output nor either stream |
| — | "not documented on any Anthropic page the research fetched" | A7 |
| — | "unchanged in class" / "does not defend" | C70; and R1 for the clause that follows |
| C98 | "which that landing could not carry itself" | CONFIRMED — both reports are absent from `main` (C3), and both were written by doors dispatched **on** the ceremony landing, after its package was frozen; a landing cannot contain the reports that judge it |
| C99 | "**each** written by its door to the path it was dispatched with" | CONFIRMED over both (a universal of two, both tested). `cmp` against the campaign originals: `build/ceremony/doors/banner-door-ceremony.md` → **byte-identical**; `build/ceremony/doors/records-door-142.md` → **byte-identical**. And those are exactly the paths the two briefs dispatched them to: `build/ceremony/briefs/banner-door-ceremony-prompt.md:100` and `build/ceremony/briefs/records-door-ceremony-prompt.md:27`. Last lines: `BANNER SAFE` and `RECORDS SAFE`. |

### A8 (ADVISORY) — "ruled twice on the door" is true of two, on a day that carried five

The founder made **five** rulings on 2026-09-10. The record says so in its own
closing paragraph: "*items 5 and 6 were made and recorded on 2026-09-09; **items
7 to 11 on 2026-09-10**.*" Their headings:

| item | heading (abbreviated) | on the door? |
|---|---|---|
| 7 | "THE MODEL THE DOOR JUDGES WITH" | yes — named by the banner |
| 8 | "THE PROOF RUN BY THE HAND — DIRECTED, AND THE KEY TO BE ROTATED AFTER" | yes — the door identity's proof |
| 9 | "THE APP'S APPROVAL DID NOT COUNT WITH `contents: read` — RULED: GRANT `contents: write` AND RE-PROVE" | yes — the door's own App |
| 10 | "THE MODEL KEY — DENIED" | yes — named by the banner |
| 11 | "THE APP'S KEY — ROTATED BY HIS HAND" | yes — the door's App key |

The banner names two and enumerates both, so its head does not leave an
unenumerated remainder — the rule a headline count must satisfy is met. But
"ruled twice **on the door**" reads as exhaustive for that day and that subject,
and three further rulings of that day are also about the door. **Cure, two
words:** "ruled twice on **how the door judges**", or "made two of that day's
five rulings on the door's judging engine". Not a refusal: the two the banner
names are the two this landing implements, both are correctly attributed, and
A6 already carries the one consequence of ruling 9 that the banner omits.

## 9.2 The strip rule — CLEAN

| Probe | Count in the banner |
|---|---|
| first person (`\bI\b`, `\bwe\b`, `\bour\b`, `\bmy\b`) | **0** |
| `coordinator`, `the hand`, `this door` | **0** |
| a door's refusal as process (`a door refused`, `the door's refusal`, `advisory`, `withdrawn`, `withdrew`, `banner door`, `code door`) | **0** |
| drafts / rounds / revisions (`draft`, `revision`, `round 2`, `re-doored`, `iteration`, `earlier version`, `rewrote`) | **0** |

Three words survive a naive probe and are not violations, each checked in
context:

- **"cure" ×1** — "the `pull_request_target` **cure** stays deferred". A
  technical cure in the design, not a cure applied to a draft.
- **"dispatched" ×1** — "each written by its door to the path it was
  **dispatched** with". Provenance of a carried artifact, which §4.7 check 3
  requires ("an account of another door's refusal must be copied from that
  door's own text"), not narration of the coordinator's conduct.
- **"brief" ×3** — all three mean the judgement brief the door sends: "pull
  request #142's own **brief**", "the **brief** carries the diff", "#142's real
  **brief** (224,430 bytes of user turn)". A mechanism noun.

| # | Claim | Verdict |
|---|---|---|
| C100 | the banner carries no sentence about drafts, doors' refusals as process, or the coordinator's conduct | CONFIRMED |

## 9.3 The two retired strings — 0 everywhere required

Both strings were read out of the `stale` tuple in
`packages/spine/tests/test_corpus.py` programmatically (never typed here, never
quoted), whitespace-flattened on both sides so a wrapped span cannot hide, and
counted:

| file | per-string counts | total |
|---|---|---|
| `build/banner-model.txt` | [0, 0] | **0** |
| `build/land-msg-model.txt` | [0, 0] | **0** |
| `build/model/pkg/evidence/doors/banner-door-ceremony.md` | [0, 0] | **0** |
| `build/model/pkg/evidence/doors/records-door-142.md` | [0, 0] | **0** |
| `build/model/doors/banner-door-model.md` (this report) | [0, 0] | **0** |

The tuple holds exactly **2** strings, which matches the coordinator's
description.

| # | Claim | Verdict |
|---|---|---|
| C101 | the two retired strings are absent from the banner, the message, the two carried reports and this report | CONFIRMED — 0 in all five |

**Checkpoint: charge 9 adds 11 claims (C91–C101). Running total 101 claims, 1
refusal (R1), 8 advisories.**

---

# The cross-checks

## X.1 R2 — REFUSAL: "the landed argv on a one-word prompt … at `max`"

> "**WHAT IS PROVED, AND WHAT IS NOT.** The route was exercised on the founder's
> machine on 2026-09-10 with no API key in the environment: **the landed argv on
> a one-word prompt answered from `claude-fable-5-1` at `max`**, and the same
> model and effort — before the two isolation flags were added to the argv — on
> pull request #142's real brief …"

This sentence sits under the heading "WHAT IS PROVED", and it claims two things
about that first run that **no record the banner cites establishes**: that the
argv was *the landed argv*, and that the effort was `max`.

**What I could retrieve, in full.**

1. `…/tmp/probe-flags.json`, read directly: `subtype` success, `is_error` False,
   `stop_reason` end_turn, **`num_turns` 1**, `modelUsage` keyed exactly
   `claude-fable-5-1`, `result` `"PONG"`, `duration_ms` 5799. **The JSON carries
   no argv and no effort field** — a result message records neither.
2. `build/harness/research/live-judgement.md:39-42`, finding 2 — the only place
   the research describes this run: *"The design's cure — **a fresh temporary
   directory and `--setting-sources user`** — was proved separately on a one-word
   prompt from an empty directory (`modelUsage` again `claude-fable-5-1`)."* Two
   flags' worth of cure, and **no effort named**.
3. `build/model/doors/code-door-harness.md:180-186` counts `probe-flags.json`
   among "three runs on this machine [that] passed [`--max-turns`] and exited 0
   with a result", so `--max-turns` and `--output-format json` were also present.
4. The maker's own report says of that run only, at §6 item 6: *"The cure this
   package ships — a fresh temporary directory plus `--setting-sources user` —
   was proved by that record **only on a one-word prompt**, not on a real brief."*

So the establishable argv items for run 1 are `--setting-sources user`,
`--max-turns`, `--output-format json`, plus a model that resolved to
`claude-fable-5-1`, run from a fresh empty directory. The landed argv has
**seventeen** items. `--tools ""`, `--strict-mcp-config`, `--no-session-persistence`,
`--system-prompt` and `--effort max` are not established for that run by any
record, and the maker's §6 item 2 says of one of them, in his own words: *"how
the real CLI interprets an empty `--tools` value in 2.1.263. The help text says
`Use "" to disable all tools`; **I did not run it.**"*

**The phrase "the landed argv" occurs in exactly one place in this whole
campaign: the banner draft** (`build/banner-model-draft.md:60`). Not in the
research, not in the maker's report, not in the code door's report.

**What this refusal is, precisely.** I did **not** falsify the sentence — nothing
I measured shows the landed argv was *not* used, and `probe-flags.json` is
consistent with it. The refusal is on **firmness**, which is this door's stated
standard: *a banner sentence may not be firmer than the research it cites*. The
banner cites `live-judgement.md`; `live-judgement.md` describes two flags and no
effort; the banner describes seventeen flags and an effort, under a heading that
says "PROVED". That is the gap, and it is in the paragraph whose whole job is to
separate what was proved from what was not.

**Cure — say what the records say, which is still a real proof:**

> "…a one-word prompt from an empty directory, carrying `--setting-sources user`
> and `--max-turns`, answered from `claude-fable-5-1` in one turn…"

| # | Claim | Verdict |
|---|---|---|
| C102 | "the landed argv on a one-word prompt … at `max`" | **REFUSED — R2** |

## X.2 The banner, the land message and the log-entry template do not contradict each other

Every fact in the banner, counted in both texts after flattening:

| fact | banner | message | fact | banner | message |
|---|---|---|---|---|---|
| `8 paths` | 1 | 1 | `224,430` | 1 | 1 |
| `20 hunks` | 1 | 1 | `11.6` | 1 | 1 |
| `594` / `190` | 1 / 1 | 1 / 1 | `RECORDS SAFE` | 1 | 1 |
| `2,400` | 1 | 1 | `claude-fable-5-1` | 2 | 2 |
| `fable` / `max` | 3 / 4 | 3 / 4 | `16,000` | 1 | 1 |
| `2.1.263` | 1 | 1 | `claude-opus-4-8` | 1 | 1 |
| `0 references` | 1 | 1 | the three secret names | 1 each | 1 each |
| `50 minutes` | 1 | 1 | `--bare` / `--max-turns 1` | 1 / 1 | 1 / 1 |
| `5.23` | 2 | 2 | `--strict-mcp-config` / `--setting-sources` | 1 / 1 | 1 / 1 |
| `1,062` | 1 | 1 | `ANTHROPIC_API_KEY` / `CLAUDECODE` | 2 / 1 | 2 / 1 |
| `exit 2` | 2 | 2 | `ubuntu-latest` / `one-year` | 1 / 1 | 1 / 1 |
| the two carried report names | 2 each | 2 each | `pull_request_target` | 1 | 1 |

The only textual difference is the test-count arrow: the banner writes "22 to
32", the message "22 → 32". Same fact.

**The land message does not carry R1.** Its corresponding clause is
`build/land-msg-model.txt:53-56`: "Not defended, unchanged in class, larger by
one credential: a PR from this repository's own branches that edits the workflow
runs its own copy and can read the token as it can mint the App's;
**pull_request_target stays deferred.**" — full stop, no attribution. So the
message already demonstrates that the sentence works without the false clause,
which is the cure R1 needs.

**The land message does carry R2**, at `:43-45`: "the landed argv answered a
one-word prompt from claude-fable-5-1 at max". Both texts need the same cure.

**The log-entry template** (the `PY2` heredoc, `build/free-tree-window-model.sh:77-121`)
agrees with both and adds nothing they contradict: "no per-token billing (ruling
10)", "under the model rule he had given the same day (ruling 7)", "model
`fable` and effort `max` as fallbacks", "configured by the App's two secrets and
`CLAUDE_CODE_OAUTH_TOKEN`" (= three), "installs Claude Code instead of the
spine's dependencies", "still posts the verdict as the App", "The rulings'
record lands with phase 4".

One pair worth naming because it looks like a contradiction and is not: the log
says "**the seam is untouched**" while the banner says "the seam **import** … [is]
gone". Two different objects, both true — `packages/spine/understand/provider.py`
is not in the package at all (I confirmed: the package's `packages/` tree
contains only `spine/tests/test_door_verdict.py`), and `door.py`'s import of it
is gone.

| # | Claim | Verdict |
|---|---|---|
| C103 | banner and land message do not contradict each other | CONFIRMED |
| C104 | banner and the log-entry template do not contradict each other | CONFIRMED |

## X.3 The rulings land in phase 4, and the banner says so

> "Both rulings are recorded in his words with phase 4 in
> `exchange/RULINGS_2026-09-08.md` (items 7 and 10); this landing is the
> mechanism they name."

| # | Claim | Verdict | Measurement |
|---|---|---|---|
| C105 | the rulings are not in this landing | CONFIRMED | `git cat-file -e main:exchange/RULINGS_2026-09-08.md` → **ABSENT**; and the package's five files contain no `exchange/` path. The banner's "with phase 4" says so on its face, which is what the brief requires. |
| C106 | the founder's quotation matches the record byte-for-byte within the quoted span | CONFIRMED, wrap-safe | I extracted every double-quoted span from the banner and the message and matched each against the flattened ruling record. The banner has two real quoted spans — "Running these models at API cost for every pull request is extremely expensive" and "the most capable model" — and **both are in the record**. (The record wraps the first across a line break, so a line-by-line `grep` returns 0 and would have been wrong; the flattened match returns 1.) The land message carries **no** quoted spans at all, so there is nothing there to mis-quote. |

## X.4 The coordinator's declared items, checked rather than taken

| item | Verdict |
|---|---|
| **The package is unchanged since the code door.** | CONFIRMED — `shasum -a 256`: `tools/door.py` `75ac44acefe7f0ea…`, `.github/workflows/door.yml` `41eea927f373fd78…`, `packages/spine/tests/test_door_verdict.py` `6d6e0fcd257849dd…`. All three match the prefixes declared at dispatch. |
| **A1 — `build/identity/prove-on-throwaway.sh:19` cured.** | CONFIRMED — the line now reads "`#      is. One judgement on the founder's subscription (ruling 10), unbilled. PR A is never merged.`"; `bash -n` → clean; `diff` against the declared before-copy → **exactly 2 changed lines** (one out, one in), i.e. that one comment line and nothing else. The banner does not repeat the retired sentence (the code door's A1 said "a banner may not repeat it" — it does not; the word "billed" appears in the banner only as "did not bill"). |
| **A2 — the rewritten hooks/MCP sentence.** | CONFIRMED as exactly as firm as the help text plus the witnesses, and no firmer — driven in full at §3.4. |
| **A3 — `--max-turns` claimed as a flag, not as observed enforcement.** | CONFIRMED — C53. |
| **A11 — no claim of a stripped environment beyond the two named variables.** | CONFIRMED — C48. |
| **The earlier cure: "itself a ruling (item 10)".** | CONFIRMED — the banner reads "the refusal is itself a ruling (item 10)"; no doubled word, and `ruled twice` / `ruling 7` / `item 10` are each singular in their sentences. |
| **The earlier cure: the cost sentence re-based.** | CONFIRMED — the banner says "priced as the Anthropic API would have billed it — $5.23 per judged pull request", which is `total_cost_usd` 5.23159 from the harness's own JSON, not a cap-based estimate. The retired "64,000-token cap" framing does not appear in the banner (`grep -c "64,000"` → 0). |
| **The earlier cure: "the same model and effort — before the two isolation flags were added to the argv —".** | CONFIRMED against the record's command block. `live-judgement.md:13-14` shows the #142 run's argv: `claude -p --model claude-fable-5-1 --effort max --output-format json --max-turns 1 --tools "" --no-session-persistence --system-prompt …` — **no `--setting-sources user`, no `--strict-mcp-config`**, exactly the two the banner names; and `:18-19` states it in words: "The working directory was a CLONE OF THE REPOSITORY, and `--setting-sources user` was NOT passed". The cure is accurate. |

## X.5 One thing the WITNESSES paragraph gets right by omission

The code door's §4.4 says: "**Not driven**: an unreadable rubric file,
`TimeoutExpired`, a non-4 non-zero exit, unparseable JSON, a non-object JSON, and
a non-string `result`. … A banner may say those paths are *traced*, not that they
are *witnessed*."

| # | Claim | Verdict |
|---|---|---|
| C107 | the banner's witness list claims no timeout witness | CONFIRMED — the MECHANISM paragraph names the timeout among the paths that "each exit 2" (traced, and I traced it at `door.py:291`), and the WITNESSES paragraph's list — fallbacks, re-pointing, empty-means-unset, isolation flags, stripped environment, temporary directory, exit 4 → 2, harness error → 2, missing token → 2, the three verdict outcomes — **does not include it**. The banner keeps the code door's line exactly. |
| C108 | the banner claims no witness the suite lacks | CONFIRMED — every one of the ten listed properties resolved to a named test at §7.3 |
| C109 | the banner claims nothing about the effort that actually served | CONFIRMED — the code door's A11 notes an effort re-point "would be silent, because the meta line records the model that served but not the effort that served". The banner says "what actually served is read from the answer and recorded in the report" of the **model** only, and never says the effort is read back. |

---

# THE CLOSE

## What I drove

**109 claims**, enumerated rather than sampled (C1–C109), across the banner's six
paragraphs, plus the land message and the log-entry template as consistency
checks. The two universals that needed a population were counted over it: §4.5–§4.7
(29 assertions, every one tested) and the banner's 40 universal/superlative
tokens (each driven or pointed at where it was driven).

Everything was measured on my own clone at `main` `7f6ec4f` with the package
applied, or read directly from the campaign tree. The working checkout was
read-only throughout. `SPINE_TEST_WORKER=733`. No DB suite. No `__pycache__`
under `build/`. No secret, token or person's data appears anywhere in this
report — the two retired strings are 0 here as well (§9.3).

## REFUSALS — 2

**R1 — "the `pull_request_target` cure stays deferred for the reason the previous
landing gave."** No previous landing gave that reason and none names that cure.
`git grep -l "pull_request_target" main` → **0**; `git grep -l "workflow_run"
main` → **0**; `fix_plan.md` flattened → **0** for `pull_request_target`,
`workflow_run`, `not defend`, `does not defend`, `undefended`; the three most
recent banners (#142, #141, #140), each flattened → **0** for every probe. The
reason is stated for the first time by **this landing's own** staged
`door.yml:49-54`, and (unlanded) by ruling 9, which the banner itself says lands
in phase 4. Cure at §6.3 — one clause, and it points at a file that lands in the
same eight paths. The land message already reads correctly without it.

**R2 — "the landed argv on a one-word prompt answered from `claude-fable-5-1` at
`max`."** Under a heading that says PROVED, this claims seventeen argv items and
an effort where the cited record (`live-judgement.md` finding 2) describes two
flags and names no effort, and where the result JSON records neither. I could
not falsify it and do not claim it false; the refusal is on firmness — the
banner is firmer than the research it cites. Cure at §X.1; the land message
carries the same sentence and needs the same cure.

## ADVISORIES — 8 (true but improvable; none blocks on its own)

| | |
|---|---|
| **A1** | 594/190 are `diff -u`'s (and `git`'s histogram's) numbers; `git diff`'s default — and the code door's own report, and `git show --stat` after this lands — say 597/193. Name the engine, or re-base. §1.2 |
| **A2** | "a notional API cost of $5.23 that the subscription did not bill" is the record's own flat sentence, carried at the right firmness; but it is an inference from the route, not a bill anyone read. §1.6 |
| **A3** | "the replaced rule" is undefined and the banner's own vocabulary points at `main` (`claude-opus-4-8`, no effort). Ruling 10(v)'s phrasing — "item 7's rule on the API route" — makes it exact. §1.8 |
| **A4** | "the least hard-coded name" is a judgement presented as a fact, and the research quotes a sibling alias, `best`, that hard-codes less; nothing in DESIGN or the maker's report says why it was not taken. §2.3 |
| **A5** | Usage credits — "billed at standard API rates", opt-in — are the documented overflow past a cap, and Q6 says in its own voice that "no per-token billing" holds only while the cap is not hit. The banner never mentions them. One clause fixes it. §5.2 |
| **A6** | The degree accounting names the second credential but not `contents: write`, which ruling 9 wrote down expressly so a banner would not claim less. §6.4 |
| **A7** | "not documented on any Anthropic page the research fetched" is scoped wider than the research swept (three named pages), and one fetched page — the errors reference — names logging out of claude.ai as a route to invalidity, which the research itself calls "a revocation path". §8.2 |
| **A8** | "ruled twice on the door" is true of the two this landing implements, on a day that carried five rulings (items 7–11), of which at least four concern the door. §9.1 |

## What I could not verify

- Whether the one-word probe used the full landed argv (R2). No artifact records
  an argv; I looked in the three probe JSONs, the research, the maker's report
  and the code door's report.
- Whether usage credits are enabled on the founder's account — which decides
  whether A5's fork is live. The research labels its own statement of the
  default "*Digest paraphrase, not a quote*", so it cannot settle it either.
- Anything requiring a GitHub Actions run: the install on `ubuntu-latest`, the
  token in CI, the first judged pull request. The banner says all of this is not
  proved, and says it correctly (C88–C90).

## What stands

Every number in the head and the mechanism paragraph (C1–C23), both live
judgement figures driven twice — once from `live-judgement.md` and once from the
harness's own JSON (C24–C34) — every flag against the staged argv and every trap
sentence against a VERIFIED quote (C38–C53), the universal over §4.5–§4.7 tested
across 29 assertions (C56), the whole witness suite run green at 32, two
mutations each reddening the named test the banner's property maps to, and
restored byte-identical (C73–C83), the two retired strings at 0 in all five
files, and a clean strip rule.

Two sentences must change before this banner lands. Both have one-clause cures,
both cures are already true, and one of them is already written correctly in the
land message.

BANNER REFUSED

---
---

# ROUND 2 — 2026-09-10, on the cured banner

*Same door, same model and effort (Claude Opus 5 1M, `claude-opus-5[1m]`, effort
`xhigh` read from `CLAUDE_EFFORT`). Resumed once by the coordinator. I re-drove
everything my R1, R2 and A1–A8 touched, plus every file declared changed, plus
the sentences the cures introduced. Claim numbering continues: **C110–C140**.*

## R2.0 The object, as I read it

```
$ shasum -a 256 build/banner-model.txt build/land-msg-model.txt
367ce0df9bb7dc3e53fdd733452c7d444d1b9f5ef3c5dd335594d48eff1cea5f  build/banner-model.txt
000731f41dcbe093aaf0fe33a7f92be32b910de3b6e5bef7deb831c96f9c9660  build/land-msg-model.txt
$ wc -c …
    7004 build/banner-model.txt
    5286 build/land-msg-model.txt
```

Both match the coordinator's dispatch. Clone reset to `main` `7f6ec4f`, the
**current** package copied over it; `git status` → 3 ` M` + 2 `??`, nothing else.

**The package changed under my A4 — all three tracked shas are new:**

| file | round 1 | round 2 |
|---|---|---|
| `tools/door.py` | `75ac44acefe7f0ea…` | **`f542308b28521235…`** |
| `.github/workflows/door.yml` | `41eea927f373fd78…` | **`0ee7d78434779eb3…`** |
| `packages/spine/tests/test_door_verdict.py` | `6d6e0fcd257849dd…` | **`bf4baf5e7cd9b400…`** |

## R2.1 ⚠ The code door's ROUND 2 is NOT in — read this before landing

`build/model/doors/code-door-harness.md` is still **843 lines**, and its last
line is still the round-1 `CODE SAFE`. There is no ROUND 2 section in it.

That standing `CODE SAFE` was returned on the round-1 package, whose three shas
are the left-hand column above. **All three changed.** So no code verdict
currently covers the bytes that would land.

This is not a banner defect — the banner makes no claim about any door, and I
have driven every banner sentence against the *current* package myself. I record
it because my verdict below is on the banner and must not be read as covering
the code.

## R2.2 R1 — CURED

**The cured sentence:** "the `pull_request_target` cure stays deferred, and the
workflow's own header now says why: those triggers attach the check run to the
base commit rather than the pull request's head, which the ceremony's §4.5 count
reads, and an experiment on a throwaway must settle that first."

**The header it now points at**, `build/model/pkg/.github/workflows/door.yml:49-54`,
read verbatim (my first `grep` for it returned nothing because the sentence
wraps mid-phrase — I re-read it joined, which is how it must be read):

> "The cure is to run the judgement from main's copy of this file
> (`pull_request_target`, or a `workflow_run` from the default branch); it is
> STILL NOT TAKEN, because those triggers attach the check run to the base commit
> rather than the pull request's head, which the ceremony's §4.5 count reads — an
> experiment on a throwaway must settle that first. Named, not defended, until
> then."

| # | Claim | Verdict |
|---|---|---|
| C113 | "the workflow's own header … says why", and the banner's paraphrase matches it | CONFIRMED — the banner's clause is that sentence with "—" replaced by ", and". Nothing added, nothing strengthened. |
| C114 | the word "**now**" is the right tense | CONFIRMED — `git grep -l "pull_request_target" main` → **0**, re-measured today. The reason enters the repository with this landing, which is exactly what "now" says. The false attribution ("the reason the previous landing gave") is gone from both texts. |

The land message carries the same cure in a parallel parenthesis (`:65-68`).

## R2.3 R2 — CURED, and the new record holds up to four independent checks

**The cured sentence:** "the argv the staged `tools/door.py` builds, derived from
that file and run on a one-word prompt from an empty directory, answered from
`claude-fable-5-1` (`build/harness/research/probe-landed-argv.md`, which records
the argv and the harness's own JSON)".

The claim "the landed argv" is gone. What replaces it is checkable, and I checked
it four ways rather than reading the new record and accepting it.

| # | Check | Result |
|---|---|---|
| C115 | **Was the probe derived from the file that lands?** | CONFIRMED. The record declares `tools/door.py` "staged; sha256 `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`", and `shasum -a 256` of the current package's `tools/door.py` is **exactly that string**. |
| C116 | **Is this the real run, or the stub the coordinator warned about?** | CONFIRMED REAL. The probe script's stub returns `result` `"x\nRECORDS SAFE"` and `modelUsage` keyed `stub`; the record shows `result: 'PONG'` and `MODEL SERVED: claude-fable-5-1`, and `grep -c "RECORDS SAFE\|stub"` on the record → **0**. I also read the script: `door.subprocess.run = fake_run` at `:22`, then `subprocess.run = orig_run` at `:28` with the comment "door.subprocess IS this module: restore before the real run", and the real `subprocess.run(argv, …)` at `:34` — the restore precedes the run. |
| C117 | **Is it a fresh run, or the old `probe-flags.json` re-described?** | CONFIRMED FRESH, on two independent grounds. (i) `total_cost_usd`: the old `probe-flags.json` reads **0.18757**; the new record reads **0.1142499…**. Different calls. (ii) Timestamps: the record says `2026-09-10T01:07:32Z`; this machine is `+0530` (`date` → `2026-09-10T06:39:59+0530` / `01:09:59Z`), so that is 06:37:32 local, and the file's mtime is **06:37**. It was written 4 minutes before the banner (06:38) and 1 minute after the package's `door.py` (06:36). |
| C118 | **Does the recorded argv match what the staged program actually builds?** | CONFIRMED, item for item and in order. The record's line 18 is `claude -p --model best --effort max --tools "" --max-turns 1 --output-format json --no-session-persistence --setting-sources user --strict-mcp-config --system-prompt <the system turn>`; `door.py`'s own list is `["claude", "-p", "--model", model, "--effort", effort, "--tools", "", "--max-turns", "1", "--output-format", "json", "--no-session-persistence", "--setting-sources", "user", "--strict-mcp-config", "--system-prompt", system]`. Same seventeen items, same order, with `model` = `MODEL_DEFAULT` = `best` and `effort` = `EFFORT_DEFAULT` = `max`. |
| C119 | "answered from `claude-fable-5-1`" | CONFIRMED — the record's `MODEL SERVED: claude-fable-5-1`, and the generator reads that same line into its new `PROBEMODEL` marker (`must(r"MODEL SERVED: \`([^\`]+)\`", …)` → `claude-fable-5-1`). |
| C120 | the banner claims **no more** than the record | CONFIRMED, and it now claims slightly **less**: the record's argv shows `--effort max`, and the banner does **not** say the probe ran at `max` — it stops at the served model. The `max` in that paragraph attaches only to the #142 run, where `live-judgement.md:13` shows `--effort max` in the command block. |

**One thing correct by construction that a reader could mistake.** The probe ran
with `CLAUDE_CODE_OAUTH_TOKEN` **absent** — the record says so ("`ANTHROPIC_API_KEY`,
`CLAUDECODE` and `CLAUDE_CODE_OAUTH_TOKEN` absent from the environment (the
keychain supplied the login)"), and the script strips it at `:31`. So the
credential path the door will actually use in CI is *not* what this probe
exercised. The banner does not claim otherwise: the very next sentence says "Not
proved here: the same call on `ubuntu-latest` **under the one-year token**". The
unproved half is named, in the right words.

## R2.4 A1 — CURED

The generator now measures with git's own numstat
(`fill-banner-model.py:51-60`): "Lines added/removed come from git's own numstat
(what `git show --stat` will say…)", `git diff --no-index --numstat`, with a
`REFUSE` if it returns no counts.

| # | Claim | Verdict |
|---|---|---|
| C111 | "599 lines added, 193 removed" | CONFIRMED, re-derived independently on my own clone: `git diff --numstat` over the three files → **+599 −193**. This is now the number `git show --stat` will print after the landing, so the banner and the commit will agree — which is what A1 asked for. (599, not round 1's 597, because the docstring grew by two lines under the A4 cure; 597 + 2 = 599, and 193 is unchanged.) |
| C112 | "20 hunks" | CONFIRMED — `git diff … | grep -c '^@@'` → **20**, unchanged, and still the figure every engine agrees on. |

## R2.5 A4 — CURED, and the cure is measured rather than asserted

**The cured sentence:** "model `best` (the harness's alias that resolves to the
model `fable` names where Fable is available to this plan and otherwise to its
latest Opus — the ruling's own phrase, with no family name in it; what actually
served is read from the answer and recorded in the report)".

Judged against the model-config rows I quoted in round 1
(`research/claude-code-github.md:171`):

> "**`best`** | Uses the model the `fable` alias resolves to where Fable is
> available to you, otherwise the same model as `opus`"
> "**`opus`** | Uses the latest Opus model for complex reasoning tasks"

| # | Clause | Verdict |
|---|---|---|
| C121 | the fallback is `best` | CONFIRMED — `door.py:105` `MODEL_DEFAULT = "best"` |
| C122 | "resolves to the model `fable` names where Fable is available to this plan and otherwise to its latest Opus" | CONFIRMED — a faithful composition of the two rows above, and no firmer than either. "its latest Opus" is the `opus` row's "the latest Opus model"; "this plan" is the `best` row's "you" (a token is plan-scoped), and the research separately VERIFIED "Claude Fable 5 and Claude Fable 5.1 are available on all paid plans". The banner uses the docs' own word "available" and, correctly, promises nothing about what happens once the Max plan's 50%-of-weekly Fable allowance is spent — no fetched page says, and the banner does not fill the gap. |
| C123 | "the ruling's own phrase" | CONFIRMED, and it is literally his word. Ruling 7, his words as recorded: "*But the general rule of thumb is — **the best model available at the time** with the highest or the second to highest reasoning effort.*" The span "the best model available at the time" occurs **once** in the record (flattened, wrap-safe). The DESIGN §5A amendment attributes the phrase as "the most capable model available"; the founder's literal "best" is the stronger warrant, and the banner's claim holds on either. |
| C124 | "with no family name in it" | CONFIRMED — `best` names no model family; `fable` does. This was the axis my A4 said `fable` lost on, and the cure takes it. |
| C125 | `best` actually works on the pinned harness | CONFIRMED BY MEASUREMENT, which is more than round 1 had for `fable`: the probe ran `--model best` on the installed binary and got exit 0, `num_turns` 1, `PONG`, served by `claude-fable-5-1`. Note `claude --help`'s `--model` row names only "'fable', 'opus', or 'sonnet'" as examples — `best` is documented on the model-config page and now demonstrated on the binary, which closes the gap the help text leaves. |
| C126 | the superlative is gone | CONFIRMED — `grep -c 'least hard-coded'` → **0** in the banner, the land message, `build/model/pkg/tools/door.py` **and** `build/harness/DESIGN.md`. The docstring now quotes the model-config page verbatim instead. |
| C127 | the witness moved with the fallback | CONFIRMED — `test_the_fallbacks_are_the_rule_not_a_pin` now asserts `(door.MODEL_DEFAULT, door.EFFORT_DEFAULT) == ("best", "max")`. **Mutation:** setting `MODEL_DEFAULT = "fable"` reds exactly that named test — `AssertionError: Tuples differ: ('fable', 'max') != ('best', 'max')`, `FAILED (failures=1)`. Restored byte-identical to the package; 32 green again. |
| C128 | "goes from 22 to 32 tests" still true | CONFIRMED — `grep -c "def test_"` → 32 staged, 22 on `main`; and the runner reports `Ran 32 tests … OK` with `SPINE_TEST_WORKER=733`, `PYTHONDONTWRITEBYTECODE=1`. |

**The follow-through is consistent everywhere the coordinator declared it**, and I
checked each: `door.yml`'s header now reads "with `best` and `max` as the
program's own fallbacks"; the window script's log-entry template says "with model
`best` and effort `max` as fallbacks" and its read-back grep at `:154` now
refuses unless `^MODEL_DEFAULT = "best"` and `^EFFORT_DEFAULT = "max"` both match
(count must be 2); `RUNBOOK.md:179-180` carries `best`; `DESIGN.md:111-116` gains
a dated amendment paragraph that names my A4 as its cause and says "Nothing else
in this section changes."

## R2.6 A2, A3, A5, A6, A7, A8 — each cure read against the source it must not outrun

| # | Advisory | Cured text | Verdict |
|---|---|---|---|
| C129 | **A2** | "a notional API cost of $5.23 — what the API route would have charged; the subscription route bills no per-token fee" | CURED. The counterfactual and the structural fact are now separated, which is what the evidence supports: `total_cost_usd` 5.23159 with `costBasis` `list` is what the API would have charged, and "no per-token fee" is ruling 10's own frame. The flat second clause is qualified three sentences later, in the same paragraph, by the A5 cure — which quotes the very phrase it qualifies. |
| C130 | **A3** | "at the model and effort item 7's rule on the API route named (`claude-fable-5-1`, `max`; the package this landing supersedes)" | CURED — this is now ruling 10(v)'s own construction ("at the model rule of item 7 on the API route (`claude-fable-5-1`, effort `max`, a 64,000-token cap)"), and the appositive names the referent, so no reader will look for it on `main`. |
| C131 | **A5** | "— unless he has opted into usage credits, which the docs bill at API rates; "no per-token billing" holds while he has not." | CURED, and placed on the right sentence (the cap). The research is VERIFIED on both halves: "Usage credits are billed at standard API rates" and credits are an opt-in ("Enable", a payment method). The banner's condition — *opted in* — is if anything more accurate than Q6's own "holds only while the cap is not hit", since a cap hit without credits stalls and bills nothing; it errs toward warning earlier. `"no per-token billing"` is his phrase and is in the record (verified in-record, wrap-safe). |
| C132 | **A6** | "larger in degree twice over — by the App's `contents: write` (the previous ruling) and now by a second credential" | CURED. A count of two that enumerates both beneath it. `door.yml:45-48` carries the same fact in the file that lands: "THE DEGREE CHANGED with `contents: write`, which the founder granted the App on 2026-09-10 … a pull request that edits this file can then, with the token it mints on its own terms, approve AND merge itself." One residue → **A9** below. |
| C133 | **A7** | "no page the research fetched documents revoking such a token directly (one names signing out of claude.ai as a route that may reach it), so rotation is "mint again", with the old token's death unverified" | CURED, and precisely. "**directly**" is the qualifier that makes the universal match Q1c's "names a command or page for revoking"; the parenthesis carries the errors-page route the research itself called "a revocation path", with the research's own hedge word "**may**" intact; and "the old token's death unverified" replaces round 1's stronger "let the old one expire". The unfetched `claude.ai/settings/claude-code` lead is correctly outside a claim scoped to "pages the research fetched". |
| C134 | **A8** | "Two of the founder's rulings of 2026-09-10 govern this landing." | CURED — it no longer counts that day's rulings (there were five, items 7–11); it counts the ones this landing implements, which is two, and names both. |

## R2.7 The round-1 findings that were not charged, re-checked against the new text

| # | Claim | Verdict |
|---|---|---|
| C135 | banner and land message still do not contradict each other | CONFIRMED — 36 facts counted in both flattened texts (`8 paths`, `20 hunks`, `599`, `193`, `2,400`, `best`, `max`, `2.1.263`, `0 references`, `50 minutes`, `5.23`, `1,062`, `224,430`, `11.6`, `RECORDS SAFE`, `claude-fable-5-1`, `16,000`, `claude-opus-4-8`, the three flags, `ANTHROPIC_API_KEY`, `CLAUDECODE`, `exit 2`, `ubuntu-latest`, `one-year`, `pull_request_target`, `probe-landed-argv.md`, `contents: write`, `usage credits`, `item 7's`, `supersedes`, both report names, `22`): **zero facts present in only one text.** |
| C136 | the two retired strings | CONFIRMED — **0, 0** in the banner, the land message, both carried reports, and this report, whitespace-flattened on both sides. The `stale` tuple still holds exactly 2. |
| C137 | the strip rule | CONFIRMED — 0 for first person, `we`/`our`/`my`, `coordinator`, `the hand`, `draft`, `round 2`, `advisor…`, `banner door`, `code door`. The one hit for `refused` is "**he refused**" — the founder refusing the key, which is the ruling itself, not a door's refusal as process. |
| C138 | quotations byte-for-byte | CONFIRMED, wrap-safe. Two attributed spans, both in the record: "Running these models at API cost for every pull request is extremely expensive" and "no per-token billing". The third quoted span, "mint again", is a coined phrase in scare quotes attributed to nobody, and its content is Q1c's "run `claude setup-token` again". |
| C139 | "every sentence of §4.5–§4.7 and of the ceremony's condition 3 stands as landed" still holds after the `door.yml` change | CONFIRMED — I re-diffed: the last hunk in the workflow lands at `main`'s line 109, and the **Mint / Post / green** steps are still **byte-identical** to `main`'s lines 126-171 (46 lines, `diff` silent). The identity block is untouched, so the tenth check run keeps its name and §4.5's count of ten stands. Re-spot-checked: `secrets.ANTHROPIC_API_KEY` → **0**, `timeout-minutes: 50`, `vars.DOOR_HARNESS_VERSION || '2.1.263'`, and `DOOR_CONFIGURED` still testing exactly the three secret names. |
| C140 | the head's arithmetic is unchanged | CONFIRMED — package still 5 files (3 tracked + 2 door reports), `TOTALPATHS` → **8**, clone status 3 ` M` + 2 `??`. |

## R2.8 The one new advisory

**A9 (ADVISORY, minor) — "(the previous ruling)" is one hop from exact.** The A6
cure attributes `contents: write` to "the previous ruling". That is ruling **9**,
and the attribution is correct — item 9 is the item immediately before item 10,
and its heading is "THE APP'S APPROVAL DID NOT COUNT WITH `contents: read` —
RULED: GRANT `contents: write` AND RE-PROVE". But the banner cites every other
ruling by number ("ruling 7", "item 10", "items 7 and 10"), and this one by
position only, in a file it names two paragraphs earlier. Unlike R1, the pointer
does lead somewhere retrievable, so this is an advisory and not a refusal.
**Cure: "(ruling 9)".**

## R2.9 What I could not verify in round 2

- **The code door's round-2 verdict** — not in the file (R2.1). I state its
  absence; I do not stand in for it.
- **Whether usage credits are enabled on the founder's account.** Unchanged from
  round 1, and now correctly surfaced as a fork in the banner itself rather than
  omitted.
- **Anything requiring a GitHub Actions run.** The banner still says so, and now
  says it more precisely: the probe proved the argv and the alias on his machine
  on the keychain login; the token path on `ubuntu-latest` remains named as
  unproved.
- **What `best` resolves to once the Max plan's Fable allowance is spent.** No
  fetched page says. The banner does not claim.

## R2.10 The close of round 2

**Round 2 claims driven: 31 (C110–C140). Cumulative: 140.**

**Refusals: 0.** R1 and R2 are both cured, and I verified each against its
source rather than against the coordinator's description of it — the workflow
header read joined (it wraps), the probe's `door.py` sha matched against the
package byte for byte, the probe distinguished from the stub by its own output
and from the earlier run by its cost and its timestamp, and the recorded argv
compared item for item against the program that builds it.

**Advisories: 1 (A9, minor).** A1–A8 are all cured; two of the cures — A1's
numstat and A4's `best` — are now measured facts rather than better wording, and
A4's cure carries a witness and a mutation behind it.

**One thing the coordinator must carry forward, which is not a banner defect:**
the standing `CODE SAFE` covers three shas that no longer exist. The code door's
round 2 is not in this tree. My verdict is on the banner only.

BANNER SAFE

---
---

# ROUND 3 — 2026-09-10, the A9 cure (delta only)

*Same door, model and effort. Claims continue: **C141–C147**.*

## R3.1 The object, and a byte-exact proof of the delta

```
$ shasum -a 256 build/banner-model.txt build/land-msg-model.txt
2c7eadd2f8b69457e913b82c32b3e518748071976387f5872965fad0a1f3f8e3  build/banner-model.txt
df3b387f8983e69ab9f84130fc8e1bff5ad028f29340207c0904159398f8c3ee  build/land-msg-model.txt
$ wc -c …
    6993 build/banner-model.txt     (round 2: 7004 — 11 fewer)
    5275 build/land-msg-model.txt   (round 2: 5286 — 11 fewer)
```

Both match the dispatch. I did not take "only these two spans changed" on
description. I proved it: **reverse the one substitution in each file and the
round-2 sha256 must come back.**

```
banner :  bytes.replace(b"(ruling 9)",     b"(the previous ruling)")
          → sha256 367ce0df9bb7dc3e53fdd733452c7d444d1b9f5ef3c5dd335594d48eff1cea5f  ✓ == round 2
message:  bytes.replace(b"from ruling 9;", b"from the previous ruling;")
          → sha256 000731f41dcbe093aaf0fe33a7f92be32b910de3b6e5bef7deb831c96f9c9660  ✓ == round 2
occurrences replaced: 1 and 1.   byte delta: −11 and −11.
```

| # | Claim | Verdict |
|---|---|---|
| C141 | the object is the dispatched bytes | CONFIRMED |
| C142 | the **only** difference from the bytes I verified in round 2 is those two spans | CONFIRMED **by reconstruction, not inference** — a single reverse substitution in each file reproduces the round-2 digest exactly, so no other byte anywhere in either file moved. Everything C1–C140 established therefore stands unre-examined by construction, except the two sentences below. |

## R3.2 The cured sentences, and that ruling 9 is the right number

> banner: "larger in degree twice over — by the App's `contents: write` **(ruling 9)** and now by a second credential"
> message: "larger in degree twice over (the App's contents: write **from ruling 9**; now a second credential)"

| # | Claim | Verdict |
|---|---|---|
| C143 | ruling 9 is the item that granted `contents: write` | CONFIRMED — I enumerated every numbered item in `RULINGS_2026-09-08.md` and tested each for `contents: write`/`contents: read`. **Exactly one matches: item 9**, whose heading is "THE APP'S APPROVAL DID NOT COUNT WITH `contents: read` — RULED: GRANT `contents: write` AND RE-PROVE, RATHER THAN REQUIRE THE DOOR'S CHECK." His selection is recorded verbatim in it ("Grant the App Contents write; re-prove", 1 occurrence). No other item can be meant. |

A9 is cured, and the banner now cites every ruling it names by number.

## R3.3 The cross-sweep, re-run on the cured bytes

| # | Claim | Verdict |
|---|---|---|
| C144 | banner and land message still agree | CONFIRMED — 37 facts counted in both flattened texts (round 2's 36 plus `ruling 9`): **zero present in only one text**; `ruling 9` reads 1 and 1. |
| C145 | the retired strings and the strip rule | CONFIRMED — retired strings **[0, 0]** in both texts (and 0 in this report); strip probes for first person, `we`/`our`/`my`, `coordinator`, `the hand`, `draft`, `advisor…`, `banner door`, `code door` all **0**. |

## R3.4 Correcting my round 2: the code door's ROUND 2 **is** in

My round-2 §R2.1 said no code verdict covered the bytes that would land. **That
was true of the tree I read and is no longer true**, and the correction belongs
here rather than in a quiet edit of what I wrote then.

| # | Claim | Verdict |
|---|---|---|
| C146 | a code verdict now covers the landing bytes | CONFIRMED — `build/model/doors/code-door-harness.md` is **1,138 lines**, its ROUND 2 opens at `:847` ("ROUND 2 — the `best` delta"), its close reads "**Round 2: 0 defects · 6 advisories (B1–B6)**", and its last line is `CODE SAFE`. It covers all three changed files by hunk (`tools/door.py` 3, `test_door_verdict.py` 2, `door.yml` 1 — "one word"), independently confirms **599 insertions / 193 deletions**, and says it measured the staged `door.py`'s sha itself, quoting `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88` — the sha I also measured. So R2.1's caveat is discharged. |

## R3.5 Two advisories I take from the code door's round 2, because they land on the banner too

I read B1–B6. Four are about files the banner does not carry (B3 and B4 concern
the probe record, and B3's point — the probe authenticated on the keychain, not
the token — is what I recorded myself at R2.3; B5 concerns a comment in the
generator, which changes none of the numbers I re-derived). Two apply to the
banner, and I would rather carry them than let my own pass stand on a sentence a
sibling door read twice.

**A10 (ADVISORY) — the em-dash apposition reads two ways.** The banner's clause
is "…resolves to the model `fable` names where Fable is available to this plan
and otherwise to its latest Opus — **the ruling's own phrase, with no family name
in it**". The code door's **B1(i)** found this exact shape in `door.py`'s
docstring: "The quoted definition *does* name two families; the clause is true of
the alias token `best` and of ruling 7's own words, and **false if read as
apposition to the quote**." The same is true here, and the banner's gloss is
longer than the docstring's, so the misreading is if anything more available. In
round 2 I confirmed this clause (C123/C124) on the reading that attaches it to
`best` — which is correct, and which I re-affirm: `best` is literally his word
("the best model available at the time", 1 occurrence in the record) and names no
family. This is the same class as my round-1 **A3** — true under its intended
reading, false under an available one — and I grade it the same way, as the code
door graded B1: **not blocking, no behaviour turns on it.** Cure: move the
apposition next to what it modifies — "model `best` — the ruling's own word, with
no family name in it — the harness's alias that resolves to …".

**A11 (ADVISORY, minor) — "available to **this plan**" for the page's "available
to **you**".** The code door's **B2** raises this substitution against
`RUNBOOK.md` and notes "The campaign's own rule is to carry a COULD NOT VERIFY
rather than resolve it," because "available" could mean entitlement or remaining
allowance (the Max plan's 50%-of-weekly Fable cap). The banner makes the same
substitution — and unlike the RUNBOOK, **the banner lands**. In round 2 I passed
it (C122) on the research's VERIFIED "Claude Fable 5 and Claude Fable 5.1 are
available on all paid plans", which supports the entitlement reading, and I still
think that is the right reading; the banner also promises nothing about the
allowance case. But it resolves the ambiguity silently where the page hedges.
Cure: the page's own word — "available to you". Not blocking.

Neither advisory changes a number, a flag, a witness or a mechanism, and neither
makes any sentence false on the reading intended.

## R3.6 The `__pycache__` the code door found (B6) is gone

B6 reports `build/model/pkg/tools/__pycache__/door.cpython-314.pyc`, mtime
06:37:01, traced to the coordinator's probe script importing the staged file.

| # | Claim | Verdict |
|---|---|---|
| C147 | the package carries no bytecode cache, and never could have landed one | CONFIRMED, measured three ways. (i) **It is not there now**: `find build -name __pycache__ -type d` returns exactly the three pre-existing directories the maker already declared — `build/harness/` (2026-09-05T17:04), `build/arch/tools/` (2026-09-05T22:07), `build/arch/packages/spine/tests/` (2026-09-06T20:16) — and nothing under `build/model/`. `find build/model/pkg -type f` lists exactly the five package files. (ii) **It could not have been copied**: `fill-banner-model.py:34` excludes `*.pyc` and any `__pycache__` path, and the window script's copy loop (`:70`) does the same, then `:75` runs `rm -rf tools/__pycache__` after `py_compile`. (iii) **It could not have been committed**: `platform`'s `.gitignore` carries `__pycache__/` and `*.pyc`. My own round-2 check reported none and my own copy loop excluded them; I record B6's observation rather than contradict it, and note only that the tree I read in round 3 no longer holds it. |

## R3.7 Close of round 3

**Round 3 claims: 7 (C141–C147). Cumulative: 147.**

**Refusals: 0.** The delta is byte-exactly the A9 cure, proved by reconstructing
the round-2 digests; ruling 9 is the item that granted `contents: write`, and it
is the only one that could be; the two texts still agree across 37 facts; the
retired strings and the strip rule are clean.

**Advisories: 2 (A10, A11)** — both carried from the code door's round 2, both
about wording of the same `best` sentence, both non-blocking, neither making any
sentence false on its intended reading. Cumulative advisories A1–A11, of which
A1–A9 are cured.

**And the round-2 caveat is discharged:** a `CODE SAFE` now covers the shas that
would land.

BANNER SAFE

---
---

# ROUND 4 — 2026-09-10, the A10 and A11 cures (delta only)

*Same door, model and effort. Claims continue: **C148–C153**.*

## R4.1 The object, and the delta proved by reversal in both files

```
$ shasum -a 256 build/banner-model.txt build/land-msg-model.txt
4b1c768bbf290715bef17ce801ddec56bb7d3939d825548c5af77b7f298ddd76  build/banner-model.txt
e02c61c11247de76a15d6a2b67b39769f215faa2acd7b2efff405d4dd0e5d3c0  build/land-msg-model.txt
$ wc -c …
    7013 build/banner-model.txt     (round 3: 6993 — 20 more)
    5298 build/land-msg-model.txt   (round 3: 5275 — 23 more)
```

Both match the dispatch. As in round 3, I did not accept "one span per file" on
description — I reconstructed round 3 from round 4 and required the digests back.
The land message wraps, so its span had to be reversed **with its newlines
intact**; it was, and the digest returned:

```
banner : replace(new fallback parenthesis → the round-3 parenthesis)
         → sha256 2c7eadd2f8b69457e913b82c32b3e518748071976387f5872965fad0a1f3f8e3  ✓ == round 3
message: replace(new parenthesis, 4 wrapped lines → the round-3 parenthesis, 4 wrapped lines)
         → sha256 df3b387f8983e69ab9f84130fc8e1bff5ad028f29340207c0904159398f8c3ee  ✓ == round 3
occurrences replaced: 1 and 1.   byte delta: +20 and +23.
```

| # | Claim | Verdict |
|---|---|---|
| C148 | the object is the dispatched bytes | CONFIRMED |
| C149 | the **only** difference from round 3 is one span per file | CONFIRMED by reconstruction. No other byte in either file moved, so everything C1–C147 established stands by construction except the two sentences below. |

## R4.2 A10 — CURED: the apposition now sits beside `best`, before the gloss

> "model `best` (the harness's alias **— the ruling's own word, with no family
> name in it —** that resolves to the model `fable` names where Fable is
> "available to you", in the page's words, and otherwise to its latest Opus;
> what actually served is read from the answer and recorded in the report)"

| # | Claim | Verdict |
|---|---|---|
| C150 | the two-way reading is closed | CONFIRMED, structurally. The appositive is now bracketed by em-dashes **immediately after "the harness's alias"** — i.e. attached to `best` itself — and the gloss that names two families comes **after** it. Measured: the offset of "no family name in it" is **less than** the offset of "names where Fable", so the clause can no longer be read as apposition to a definition it now precedes. That was the whole of B1(i)/A10. |
| — | and the claim inside it got *more* exact | "the ruling's own **phrase**" became "the ruling's own **word**", which is the precise thing: `best` is one word, and it is his — "the best model available at the time" occurs **once** in the ruling record (flattened, wrap-safe). |

## R4.3 A11 — CURED: the page's words, quoted and attributed

| # | Claim | Verdict |
|---|---|---|
| C151 | the silent resolution is gone | CONFIRMED. "available to this plan" now reads **0** in both texts. In its place: `"available to you", in the page's words` — 1 occurrence in each. The quoted phrase is the page's: the `best` row I quoted in round 1 is present verbatim once in `research/claude-code-github.md` — "**`best`** \| Uses the model the `fable` alias resolves to where Fable is available to you, otherwise the same model as `opus`" — and "available to you" occurs **exactly once** in the whole research file, inside that row. So the banner now carries the page's own hedge rather than picking the entitlement reading, which is what B2/A11 asked. |

**Where a reader finds "the page".** The banner names it only as "the page", but
the pointer resolves inside this landing's own files: the landed
`tools/door.py` docstring quotes the same definition and names its source — "(the
live model-config page)" — 1 occurrence, wrap-safe. (My line-by-line `grep` for it
returned nothing because that phrase wraps; the flattened read found it. Second
time this file's wrapping has hidden a true string from me, and both times the
joined read settled it.) Recorded as a note, not a finding.

**The docstring still carries B1(i)'s ordering**, which the code door graded
non-blocking and which is a code file, not my charge. The banner is now the more
careful of the two texts — the same posture I recorded at §3.4 for the A2 cure.

## R4.4 The sweeps, re-run

| # | Claim | Verdict |
|---|---|---|
| C152 | the two texts still agree, and the rules hold | CONFIRMED — cross-sweep over **39 facts** (round 3's 37 plus `available to you` and `latest Opus`): **zero present in only one text**. Retired strings **[0, 0]** in the banner, the land message and this report. Strip probes (first person, `we`/`our`/`my`, `coordinator`, `the hand`, `draft`, `advisor…`, `banner door`, `code door`) all **0**. |
| C153 | nothing else in the landing moved | CONFIRMED — the package's three tracked shas are byte-for-byte those of round 3 (`f542308b…`, `0ee7d784…`, `bf4baf5e…`), so the code door's `CODE SAFE` still covers the landing bytes; `code-door-harness.md` is unchanged at 1,138 lines ending `CODE SAFE`. `build/identity/RUNBOOK.md` took the same "available to you", in the page's words (and "available to the plan" now reads 0 there) — it is a campaign file that does not land, and it carries no banner claim. |

## R4.5 Close of round 4

**Round 4 claims: 6 (C148–C153). Cumulative: 153.**

**Refusals: 0. New advisories: 0.** Both round-3 advisories are cured, and each
cure is verifiable rather than editorial: A10 by the offsets of the two clauses,
A11 by a phrase that is now a quotation with a source I can find in the research
and in the landed program.

**Every finding this door raised is now closed:** R1 and R2 cured in round 2,
A1–A8 cured in round 2, A9 in round 3, A10 and A11 in round 4 — eleven
advisories and two refusals, all cured, none outstanding. The package is
unchanged since the code door's `CODE SAFE`, which covers the exact shas that
would land.

BANNER SAFE
