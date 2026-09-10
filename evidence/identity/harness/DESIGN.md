# The door judges through the harness — design under the founder's ruling of 2026-09-10

*Written 2026-09-10 by the hand, after three research doors read the live
documentation (`research/claude-code-github.md`, `research/codex-github.md`,
both `RESEARCH COMPLETE`) and one measured the cost (`research/api-cost.md`,
`MEASUREMENT COMPLETE`). Every sentence about a harness below is either tied
to a VERIFIED item in those reports or to a command the hand ran on this
machine today; the hedges are carried. The ruling itself is item 10 of
`build/ruling/pkg/exchange/RULINGS_2026-09-08.md`.*

## 1. The ruling, and what it retires

The founder will set no Anthropic or OpenAI API key, ever. The door must judge
through Claude Code or Codex on a subscription he already pays for, with no
per-token billing, using the most capable model that harness offers at its
highest or second-highest effort, never hard-coded (items 7 and 10).

Retired by that ruling, and not softened: `tools/door.py`'s call through the
spine's provider seam (an API key path, and — per Anthropic's live legal page —
a harness other than Claude Code, which the subscription token is not for);
the door landing's "silent until the founder's secrets exist" resolving by a
key; the staged L4m package as built (a model rule on the API route: its
`provider.py` effort seam, its `router.py` comment, its `test_provider.py`
witnesses). What survives from L4m: the idea — the model and effort are
repository variables with fallbacks, never pins — and the carried ceremony
door reports.

## 2. What the cost would have been (the reason, as a number)

Measured on pull request #142's real brief (63,811 input tokens at 3.5
characters a token) with the median door report and thinking to half the cap,
at the campaign's staged rule (`claude-fable-5-1`, effort `max`, cap 64,000):
**$2.90 per judged pull request** (bounds $1.30–$3.84), **$504 a month** at the
repository's measured rate of 149 pull-request events in 22 days (bounds
$188–$690) — and then MEASURED LIVE: the harness itself reported **$5.23** for
that brief (115,726 input tokens on the real tokenizer, 58,341 output tokens
with thinking), so the month is nearer **$1,060**; the estimate's 3.5
characters a token was optimistic, as its own report warned. The rule `main` actually pins today (`claude-opus-4-8`, 16k cap, no
effort) would have been $0.72 and ~$142 a month. Pricing VERIFIED from
`platform.claude.com/docs/en/about-claude/pricing` on 2026-09-10; thinking is
billed as output. The subscription routes cost $0 at the margin on a flat
$100/$200 (Max 5x/20x) or $20/$100/$200 (Plus/Pro) plan. A Claude Code
judgement reports a *notional* API-equivalent figure in its JSON: the one-word
probe at `max` reported $0.19–$0.26, which is the price of the harness's own
system prompt.

## 3. What the harnesses can do today (verified) — and what they cannot

**Claude Code.** `claude setup-token` mints a one-year OAuth token tied to the
person's subscription (Pro/Max/Team/Enterprise; browser flow; printed to the
terminal, never saved). `CLAUDE_CODE_OAUTH_TOKEN` is documented "for CI
pipelines and scripts"; the official Action's `claude_code_oauth_token` input
says "runs use your Claude subscription instead of API billing". Headless
`claude -p` takes `--model` (aliases `fable`/`opus`/`sonnet` → the latest of
each), `--effort low|medium|high|xhigh|max`, `--tools ""` (no tools),
`--max-turns`, `--output-format json` (+ `--json-schema`),
`--no-session-persistence`, `--setting-sources user` (never the project's
settings), `--strict-mcp-config` (no MCP servers). Traps, VERIFIED: an
`ANTHROPIC_API_KEY` in the environment always outranks the token in `-p`;
`--bare` does NOT read the token (so the door must not pass it, and a future
default flip to bare is announced without a date); a non-bare session runs the
project's `.claude/settings.json` hooks and `.mcp.json` servers from the
directory it runs in — and `platform` carries both a settings file and two
hooks. A usage cap in `-p` is exit status 4. Fable on a Max plan is capped at
50% of the weekly limit, then usage credits at API rates or `opus`. Fable 5.1
needs Claude Code ≥ 2.1.255. COULD NOT VERIFY: revocation of a setup token
(no Anthropic page); whether a pull-request-triggered judge is the "ordinary,
individual usage" the limits page assumes; any published hour or token figure
for the weekly caps.

**Proved on this machine today:** `claude -p --model fable --effort max
--tools "" --max-turns 1 --output-format json --setting-sources user
--strict-mcp-config`, from an empty directory, on the keychain login, with no
API key in the environment, answered `PONG` with `modelUsage` naming
`claude-fable-5-1` (claude 2.1.263). The same call on PR #142's real brief
(system 1,143 B, user 224,430 B) answered `RECORDS SAFE` in 11.6 minutes at a
notional $5.23 the subscription did not bill — recorded, with two findings (the
hooks trap fired because that run's working directory was a clone; a judge
without tools cannot establish checks 2 and 6), in `research/live-judgement.md`.

**Codex.** `openai/codex-action` is API-key-only; OpenAI's plain guidance is
"Use API key authentication for programmatic Codex CLI workflows, such as
CI/CD jobs." A ChatGPT-account route in CI exists only on an "advanced" page:
an `auth.json` placed on the runner from a secret, private repositories only,
one file per serialized stream ("Do not share the same file across concurrent
jobs"), refreshed tokens (~8 days) that the job must persist somewhere a
repository secret is not. Codex's hosted pull-request review posts as
`chatgpt-codex-connector`, flags "only P0 and P1 issues", and has no documented
way to post nothing. `codex exec review --base <branch>` runs a review locally
on the ChatGPT login; `-m gpt-6-astra -c model_reasoning_effort=xhigh`; the
verdict is read from `--output-last-message` (exit codes undocumented). On
this machine Codex 0.145.0 is logged in with ChatGPT but `gpt-6-astra`
"requires a newer version of Codex" (brew has 0.153.4).

## 4. The identity architecture survives — nothing landed has to change

The ceremony (#142) says every review must be by the App `libration-door` and
the door's most recent review must be an APPROVE; the flip's pre-flight demands
a VERDICT by the App. Both hold under this design because **the judging half
and the posting half were already separate steps in `door.yml`**: the Judge
step produces a report and an exit code; a later step mints the App's token
and posts the review. Only the Judge step's engine changes — from a funded API
call to `claude -p` on the subscription token. No sentence of `THE_HANDOFF.md`
§4.5–§4.7, of the ceremony's condition 3, of the flip script's verdict test, or
of the ratified amendment moves. Codex's hosted review would break condition 3
(a review by another identity is a refusal), so it is never enabled.

## 5. Options, and the recommendations

**A. Claude Code CLI as the judge, the App posts — FIRST RECOMMENDATION.**
*(Amended 2026-09-10 after the banner door's A4: the model fallback is the
alias `best`, not `fable`. The live model-config page defines `best` as "Uses the
model the `fable` alias resolves to where Fable is available to you, otherwise
the same model as `opus`" — ruling 7's own phrase, "the most capable model
available", with no family name in it; `fable` names a family and has no
"otherwise". Nothing else in this section changes.)*
`door.py` keeps its brief, its verdict grammar (last line `RECORDS SAFE` /
`RECORDS REFUSED`), its exit codes (0/1/2) and its transcript/report files; its
judging call becomes a subprocess: `claude -p --model $DOOR_MODEL --effort
$DOOR_EFFORT --tools "" --max-turns 1 --output-format json
--no-session-persistence --setting-sources user --strict-mcp-config
--system-prompt <system>` with the user turn on stdin, run from a fresh
temporary directory (never the checkout — the checkout's hooks and MCP config
never load), in an environment that carries the token and PATH and NOT
`ANTHROPIC_API_KEY` or `CLAUDECODE`. Fallbacks: model `best` (see the amendment above; the JSON's `modelUsage`
names what actually served, and the report records it), effort `max`; repository variables `DOOR_MODEL` and `DOOR_EFFORT`
override without a landing, empty meaning unset. Exit 4, `is_error`, a missing
token, a timeout, or a last line that is neither verdict → exit 2 → COMMENT →
job red; never an APPROVE. `door.yml`: `DOOR_CONFIGURED` becomes the three
secrets `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`; the
toolchain step installs Claude Code at a pinned version (variable
`DOOR_HARNESS_VERSION` overrides; the maker verifies the install command
against the live setup page and quotes it); the Judge step's env carries the
token, `DOOR_MODEL`, `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT`; the job gets a
`timeout-minutes`. Cost: $0 per judgement at the margin; it draws on the
founder's own Claude usage (his sessions and the door share one budget; a cap
he hits stalls a landing as exit 2 until the window resets); one-year token
re-minted by his hand; terms hedge carried (§3). Witnesses: a fake `claude` on
PATH records argv, env and stdin, and returns JSON — the fallbacks, the
re-pointing, the empty-means-unset rule, the stripped environment, the
temporary working directory, exit 4 → 2, `is_error` → 2, the three verdict
outcomes.

**B. Codex as a second opinion, run LOCALLY in the ceremony — SECOND
RECOMMENDATION (a later landing, not this one).** `codex exec review --base
main -m gpt-6-astra -c model_reasoning_effort=xhigh --sandbox read-only` on
the founder's ChatGPT login, before the gate, its report landing under
`evidence/doors/` like every other door report; nothing posts to GitHub, so
condition 3 is untouched. Cost: $0 at the margin on his Plus/Pro allowance; a
Codex CLI upgrade first (0.145.0 → ≥0.153.4); a brief written for Codex's
review grammar. It is an opinion, not a verdict: only the App's review counts.

**C. Codex as the CI judge on OpenAI's advanced account-auth path — NOT
RECOMMENDED NOW.** Documented, but the conditions are operational debt the
campaign has no mechanism for: a serialized single stream across the whole
repository, a refreshed auth file persisted by the job, private-repo-only, and
the same shared-budget stall. Business/Enterprise workspace tokens would make
it clean; he has neither.

**D. A separate Claude seat for the door (Team plan) — the strongest
independence money can buy here.** Its own account, its own limits, its own
token, no shared budget with the founder's sessions, and the terms question
("ordinary, individual usage") answered by construction. Cost: a second seat's
monthly price (not measured today — a Team plan's per-seat price was not on a
fetched page; hedge). This is the honest answer to "strongest independence"; it
is not taken because he ruled on the subscriptions he already pays for.

**E. The official Action (`anthropics/claude-code-action`) as the wrapper —
NOT TAKEN.** It documents the same token, but it installs the Claude GitHub App
(its own identity, `claude[bot]`), runs with the checkout as its working
directory (hooks), and adds a third party between the brief and the verdict;
A does the same judgement with fewer moving parts and the App we already have.

## 6. Independence, said plainly

Yes: an independent, subscription-billed judge in GitHub Actions is achievable
today, via Claude Code, with the conditions in §3 and §5A. What "independent"
means here: a separate process, a separate context (the brief and the diff,
never the maker's conversation), a separate identity (the App posts), and a
judge the maker cannot re-prompt. What it does not mean: independent of the
founder's account or budget — the door spends his subscription, and Anthropic
sees one person. A maker who controls its own source can still defeat the
mechanism (a pull request editing `door.yml` runs its own workflow; the
`pull_request_target` cure stays deferred for the same reason as before — such
a run attaches to the base commit, which §4.5's count reads). Option D is the
only route to account-level independence.

## 7. Who can trigger the door, and the token's shape

Only pull requests from this repository's own branches: fork pull requests
receive no secrets ("With the exception of `GITHUB_TOKEN`, secrets are not
passed to the runner when a workflow is triggered from a forked repository"),
so on a fork the door is silent by construction. Anyone who can push a branch
here can cause a judgement, and a branch that edits `door.yml` can read the
token — the same class as the App key, now with a second credential in it. The
token can make model requests on his subscription and nothing else ("It can
only make model requests, so it can't establish Remote Control sessions");
it cannot touch GitHub. Its laws are the private key's: minted by his hand
(`claude setup-token`), set by his hand (`gh secret set CLAUDE_CODE_OAUTH_TOKEN
--repo librationhq/platform`), never opened, never printed, never in a
transcript; rotated by minting again — revocation of the old one is
COULD NOT VERIFY on any Anthropic page, so rotation is "replace and let it
expire", and the record says so. `pull_request_target` changes shape only in
degree: the same experiment settles it.

## 8. The new landing order, and why

1. **L4h — "the door judges through the harness"** (the rebuilt L4m, in
   `build/model/`): `tools/door.py`, `.github/workflows/door.yml`,
   `packages/spine/tests/test_door_verdict.py`, plus the carried ceremony door
   reports. Built to the doorstep of the gate — code door, banner door, window
   dry run — and **gated only after his two steps below**, so that its own pull
   request is the first the door judges (a `pull_request` workflow runs the
   pull request's own `door.yml`, so the new door judges its own landing — the
   known self-source hole, unchanged in class). Why not land it silent first:
   nothing after it can move without his hand, and a judged landing proves the
   mechanism end to end where a silent one proves nothing.
2. **His steps** (each unlocks the next): (a) `claude setup-token` in his
   terminal, then `gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo
   librationhq/platform` (paste; it never passes through the hand) — unlocks
   the door judging; (b) put the rotated App key file back under
   `~/Downloads` (GitHub names it `libration-door.<date>.private-key.pem`) or
   name its path — unlocks the hand re-setting `DOOR_APP_PRIVATE_KEY` by path,
   which unlocks the App posting. A watch on the secret names and on
   `~/Downloads` resumes the campaign by itself.
3. **Step 8** = L4h's pull request judged with a VERDICT by the App (Q2 proven
   on `platform`). Step 9 = `build/identity/flip-protection.sh` (its pre-flight
   re-pointed from `ANTHROPIC_API_KEY` to `CLAUDE_CODE_OAUTH_TOKEN`).
4. **L4b — the proof's evidence** (`build/proof/`): first landing merged on the
   App's review under the flipped protection; its README's "model key"
   sentences re-based on this design.
5. **L4c — ruling 5 amended** (`build/ruling/`): items 1–11; its
   `THE_HANDOFF.md`, `copilot.md` and `door.yml` hunks re-based on the landed
   copies; the §4.7 seventh fact.
6. **STOP** at buildout-readiness. Option B (Codex second opinion) and the
   `pull_request_target` experiment are recorded as the buildout's open items.

## 9. What changes in the campaign's own files for this design

`build/model/pkg/`: drop `provider.py`, `router.py`, `test_provider.py`; rewrite
`tools/door.py`, `door.yml`, `test_door_verdict.py`. `build/identity/
flip-protection.sh` line 39 (secret names) and `RUNBOOK.md` (the founder's step
that named the model key; the hand's steps 8–10) and `prove-on-throwaway.sh`
(the Q2-deferral wording names "a model key") — re-doored as a delta.
`build/banner-model-draft.md`, `land-msg-model-draft.txt`,
`fill-banner-model.py`, `free-tree-window-model.sh` (three edits, the log
entry, the FLOOR), `briefs/*` — rewritten for the harness door.
`build/proof/pkg/evidence/identity/README.md` — L4b. `build/ruling/pkg/`:
items 10–11 recorded; its `door.yml` hunk re-based after L4h lands.
