# MAKER REPORT — "the door judges through the harness" (L4h)

*Maker's report. Nothing was committed and nothing in the founder's checkout was
edited. `/Users/deepankerseth/Work/Libration AI Platform` sits at `main` =
`7f6ec4fc6a57fb3a4793d82e0312e3a42ae55699`, `git status --porcelain` → **0 lines**,
before this report and after it (measured; see §7 B1). The change is staged as
full-file copies under `/Users/deepankerseth/Work/libration-campaign/build/model/pkg/`
at their repository-relative paths; the work was done and tested in a clone at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-clone`.*

**Model and effort I ran as.** Model `claude-opus-5[1m]` ("Opus 5", 1M context) —
read from this session's own system prompt, which is the only place it is stated
to me. **The effort level is not exposed to me and I do not guess it**; it is
whatever the caller set. This is the maker, not the door: no judgement in this
report is a model's verdict.

**3 package files rewritten · 3 campaign scripts edited in place · 32 tests green
(22 on `main`) · 0 model calls made by this maker.**

| staged path | sha256 (staged) | sha256 (`main` 7f6ec4f) |
|---|---|---|
| `pkg/tools/door.py` | `75ac44acefe7f0ea4aa8d66de7e274848d938a0c229c6eda527c926e4b0dd4e0` | `8f514f93f4fd481efb563f0b62ba422856568f6900739f44e92af105f8a607c6` |
| `pkg/.github/workflows/door.yml` | `41eea927f373fd780f79116af611d37ffeb9059f2bc3dab1faf2c20f35235c26` | `35aaef81f9ce06f728269d0941f4a35a300aa4bce242d686ab74b5c0500151dc` |
| `pkg/packages/spine/tests/test_door_verdict.py` | `6d6e0fcd257849ddb11202dd6928088873a39234344accf649208d567f42b87b` | `f200538a08379c0c5919e1dc410df2ba9de08f1292897b173346a25ab2f1238e` |

`git diff --stat` in the clone: **597 insertions, 193 deletions across 3 files**
(`door.py` +166/−58 in 7 hunks · `door.yml` +109/−36 in 5 hunks ·
`test_door_verdict.py` +286/−93 in 8 hunks — each counted with
`git diff -- <file> | grep -c '^+[^+]'` / `'^-[^-]'` / `'^@@'`).

---

## 1. What I built, and why each decision is somebody else's

Everything below is tied to a section of
`build/harness/DESIGN.md` or to a quote from `build/harness/research/`. Where a
research report said COULD NOT VERIFY, this report says COULD NOT VERIFY (§6).

### 1.1 `tools/door.py` — the seam is gone; the judge is a subprocess

**DESIGN §5A** is the whole specification and I did not deviate from it except
where §1.4 below records a deviation and says so.

* **`call_model` → `call_harness(system, user, model, effort, hard_timeout)`.**
  The provider-seam call is retired by DESIGN §1: it is an API-key path, and per
  the live legal page a harness other than Claude Code, which the subscription
  token is not for (research Q2). What survives untouched: `build_brief`,
  `rubric`, `parse_verdict`, `exit_code`, the transcript-then-report write order,
  `could_not_judge`, `--dry-run`, `--pr-body-file`, `MAX_DIFF_BYTES`, and the
  last-wall `__main__`.
* **The argument list**, exactly as DESIGN §5A specifies it: `claude -p --model
  <model> --effort <effort> --tools "" --max-turns 1 --output-format json
  --no-session-persistence --setting-sources user --strict-mcp-config
  --system-prompt <system>`, the user turn on stdin. Every flag was checked
  against the INSTALLED CLI, `claude --version` → `2.1.263 (Claude Code)` — see
  §5 for the flag-by-flag record, including the one flag that is NOT in
  `claude --help`.
* **`MODEL_DEFAULT = "fable"`, not a model id.** DESIGN §5A: "the harness's alias
  for its latest Fable — the least hard-coded form of 'the most capable model'".
  Research Q5 quotes the model-config page: "Unless you set
  `ANTHROPIC_DEFAULT_FABLE_MODEL`, the `fable` alias resolves to Fable 5.1"
  (https://code.claude.com/docs/en/model-config). `EFFORT_DEFAULT = "max"` —
  research Q5: "Fable 5.1 and Fable 5 | `low`, `medium`, `high`, `xhigh`, `max`",
  so `max` is the highest, which is what ruling 7 asks for.
* **`HARD_TIMEOUT_DEFAULT = 2400.0`** (40 minutes), per DESIGN §5A. The measured
  ground for it: the hand's live judgement of pull request #142 took **697 s wall
  (11.6 minutes)** at effort `max` on a 224,430-byte brief
  (`research/live-judgement.md`). 2400 s is 3.4× that.
* **`MAX_TOKENS`, `FIRST_PROGRESS_SECONDS`, the seam import and the D-015 pin
  comment are gone.** `MAX_TOKENS` has no meaning on this route —
  `research/live-judgement.md` finding 4: "the harness sets no such cap, so a
  longer report is not cut". `FIRST_PROGRESS_SECONDS` was a budget on a stream
  this program no longer watches: there is one wall now, and only one.
* **The three environment overrides** are read with `or`, never `os.environ.get(k,
  default)`, because "`env:` in Actions exports an unset variable as the EMPTY
  STRING" — the comment `main` already carried, and the reason a code door once
  measured `model=""` going to the wire. `--hard-timeout` uses argparse's
  `type=float` on a string default, which argparse converts; measured:
  `DOOR_HARD_TIMEOUT=99.5` → `99.5`, `DOOR_HARD_TIMEOUT=` (empty) → `2400.0`.
* **Failure mapping**, all to exit 2 and never to 1, because 1 is
  REQUEST_CHANGES in the founder's name: `TimeoutExpired`; exit status 4 ("the
  harness reports a usage cap (exit 4) …" — research Q6, quoting
  https://code.claude.com/docs/en/errors: "For non-interactive use with the `-p`
  option, Claude Code exits with status code 4 when you hit a usage limit");
  any other non-zero exit, carrying **the first 300 characters** of stderr or
  stdout; unparseable JSON; a JSON that is not an object; `is_error` true,
  carrying `result`; and a `result` that is not a string.
* **Why the 300-character cap is in the code and not only in a comment.** The
  code comment says it: the CLI never echoes the credential it authenticated
  with, so the token cannot be in either stream — and the text goes into a report
  that `door.yml` **posts publicly on the pull request**, so whatever a future
  harness decides to print on the way out is capped before it can become a paste.
  The cap is not a claim that a leak is expected; it is the cheap bound on one.

### 1.2 The meta line, and the one number I got wrong first

DESIGN §5A gives the shape: `_harness: claude <version…>; model served:
<modelUsage keys…>; tokens in/out: …; notional API cost as the harness reports
it: $…_`. Every field name is verified:

* `modelUsage` — "The result message includes `modelUsage`, a map of model name
  to per-model token counts and cost" (https://code.claude.com/docs/en/agent-sdk/cost-tracking),
  and observed live: "model served (`modelUsage` keys): claude-fable-5-1"
  (`research/live-judgement.md`).
* `total_cost_usd` — same page, with its warning carried verbatim into a code
  comment: "The `total_cost_usd` and `costUSD` fields are **client-side
  estimates, not authoritative billing data**". That is exactly why the report
  says "notional API cost as the harness reports it" and not "cost".
* `is_error` / `result` — `is_error: False; subtype: success` observed live
  (`research/live-judgement.md`); `result` is documented as "the text result in
  the `result` field" (https://code.claude.com/docs/en/headless).

**THE CORRECTION.** My first draft printed `usage["input_tokens"]` as "tokens
in". `research/live-judgement.md` — which appeared in `research/` partway through
this build — records that the real run reported **`input_tokens` = 2** on a
224,430-byte brief, with **115,726** in `cache_creation_input_tokens`. A report
printing "tokens in/out: 2/58341" would read as a door that never saw the diff.
`call_harness` now sums `input_tokens + cache_creation_input_tokens +
cache_read_input_tokens`, with the measurement written into the comment, and a
test drives that run's own numbers and asserts `115728/58341`. The docs support
the sum: "Track these separately from `input_tokens` to understand caching
savings" (cost-tracking page).

**The version field is omitted, never invented.** `payload.get("version")` is
used when present and the word "claude" alone stands when it is not. **No page I
fetched documents a `version` key on the result message** (§6). The version that
IS recorded is the one `door.yml`'s install step prints into the run log.

### 1.3 `.github/workflows/door.yml`

* **`DOOR_CONFIGURED`** is now `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY` and
  `CLAUDE_CODE_OAUTH_TOKEN`, all non-empty (DESIGN §5A). The "not configured"
  message names **RUNBOOK steps 1–6** — the steps that now make it configured
  (1 create the App, 2 its key, 3 install, 4 the `delete_repo` scope, 5 the
  throwaway proof, 6 the three secrets). It said "steps 1-4" on `main`, which was
  already stale; no step was removed by my RUNBOOK edit, so no number moved.
* **`actions/checkout@v4` with `fetch-depth: 0` and `actions/setup-python@v5`
  3.12 are byte-identical to `main`** — measured:
  `diff <(sed -n '/checkout@v4/,/python-version/p' <main>) <(… <staged>)` → empty.
* **The spine install step is removed** (`door.py` imports no seam) and replaced
  by "Install the harness" — see §2 for the install command's verification.
* **`timeout-minutes: 50`** on the job, above `door.py`'s own 40-minute wall so
  the program's wall is reached first and writes a report the workflow can post.
* **The Judge step's env** carries `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_MODEL`,
  `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT`, `BASE_SHA`, `HEAD_SHA` — verified by
  parsing the YAML: `["CLAUDE_CODE_OAUTH_TOKEN", "DOOR_MODEL", "DOOR_EFFORT",
  "DOOR_HARD_TIMEOUT", "BASE_SHA", "HEAD_SHA"]`. **`ANTHROPIC_API_KEY` appears
  nowhere in the file except one comment saying it must never appear**, because
  in `-p` "the key is always used when present"
  (https://code.claude.com/docs/en/env-vars, research Q4).
* **The artifact, mint, post and green-only-on-SAFE steps are byte-for-byte
  identical to `main`** — measured by extracting each block from both files and
  comparing (`SAME` for all four; §7 B4).
* **`pull_request` stays the trigger and `permissions: contents: read` stays.**
* **The header comment block is rewritten** to carry DESIGN §7: the self-source
  hole unchanged in class (a `pull_request` run uses the pull request's own copy)
  and its **degree** changed by the `contents: write` grant of ruling 9; the
  token's class and its documented bound ("It can only make model requests, so it
  can't establish Remote Control sessions or fetch claude.ai connectors");
  rotation as "mint again and replace", with **revocation carried as COULD NOT
  VERIFY** rather than upgraded; fork pull requests silent by construction, with
  GitHub's own sentence quoted; `pull_request_target` still deferred and WHY
  (those triggers attach the check run to the base commit, which §4.5's count
  reads); and the shared-budget stall as exit 2, never REFUSED.
* **YAML validated**: `ruby -ryaml -e 'YAML.load_file(ARGV[0])'` → `YAML OK`
  (PyYAML is indeed absent; the first attempt failed on a real defect — an
  unquoted `: ` inside a plain scalar in the "not configured" message — and the
  message was rephrased with an em dash, which is why the validator earns its
  place in this report rather than being a formality).

### 1.4 The one deviation from the letter of the spec, declared

DESIGN §5A and the brief both say the child's `cwd` is
`tempfile.mkdtemp(prefix="door-")`. **That is what I wrote, verbatim, and the
directory is not removed afterwards.** I considered `TemporaryDirectory` for
cleanup and rejected it: its cleanup can raise, which would turn a successful
judgement into an exit 2 — the one direction a door must never fail in. The cost
is one empty directory per judgement, on an ephemeral runner. Nothing else in
this package departs from the spec's letter.

### 1.5 `packages/spine/tests/test_door_verdict.py`

Kept: every test that does not touch the fake provider seam — `parse_verdict`'s
five, `exit_code`'s two, and the eight driven-failure tests (dry run, the cap,
an absent commit, a missing rubric, `git()` raising, the catch-all, the
`log A..B` vs `diff A...B` witness, an unwritable output). Deleted: `_HARNESS`,
`_run_with_fake_seam`, the whole `TheRealReplyPathThroughAFakeSeam` class, and
`test_no_key_is_exit_two_not_one` (its subject, `ANTHROPIC_API_KEY`, is no longer
a credential this program reads).

Added: a fake `claude` — a Python script written to a temp directory,
`chmod 0o755`, prepended to the child's `PATH` — that records `argv`, `os.getcwd()`,
**which of three env names were present (never a value)** and its stdin to
`DOOR_FAKE_OUT`, prints `DOOR_FAKE_STDOUT` (default: a success result ending
`RECORDS SAFE`) and exits `DOOR_FAKE_EXIT` (default 0). Sixteen witnesses read
that record — see §3 for the list and what each would catch.

`_clean_env()` now strips **every `DOOR_*` variable and all three of
`ANTHROPIC_API_KEY`, `CLAUDECODE`, `CLAUDE_CODE_OAUTH_TOKEN`**. That is not
hygiene: this suite runs inside a real Claude Code session on a machine where
`CLAUDECODE` is set and the founder's own token may be exported, so a suite that
did not strip them could pass for the wrong reason and could put a live
credential on a child's environment.

---

## 2. The install command — verified on the live page, quoted

Fetched 2026-09-10 from **https://code.claude.com/docs/en/setup** (§ "Advanced
installation options" → "Install a specific version"), quoted verbatim:

> To install a specific version number:
> ```bash
> curl -fsSL https://claude.ai/install.sh | bash -s 2.1.89
> ```
> To confirm which version installed, run `claude --version`: the command prints
> the exact version you passed, such as `2.1.89 (Claude Code)`.

and, from the same page's "Auto-updates" section, the fact that decides where the
binary lands:

> On macOS and Linux, the native installer manages the launcher at
> `~/.local/bin/claude` as a symlink into `~/.local/share/claude/versions/`.

So a versioned install **is** documented, and the workflow uses that exact form
with the version substituted from `${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}`,
adds `$HOME/.local/bin` to `$GITHUB_PATH` (because the docs say that is where the
launcher goes, not because I assumed it), and prints `claude --version`. The
quote and the URL are in a YAML comment above the step. Version `2.1.263` is the
version proven on this machine (`claude --version` → `2.1.263 (Claude Code)`) and
is above the `2.1.255` floor research Q5 quotes for Fable 5.1.

**A pinned version is a defence, not tidiness**, and the comment says why:
`--bare` "will become the default for `-p` in a future release"
(https://code.claude.com/docs/en/headless, research Q4) and bare mode "does not
read `CLAUDE_CODE_OAUTH_TOKEN`" — an unpinned harness could one day drop the
subscription without a landing.

---

## 3. The witnesses, and what each one would catch

| witness | what fails without it |
|---|---|
| `test_the_fallbacks_are_the_rule_not_a_pin` | a pin creeping back in; `fable`/`max` not reaching argv |
| `test_the_repository_variables_re_point_model_and_effort` | `DOOR_MODEL`/`DOOR_EFFORT` read but not passed |
| `test_an_empty_variable_falls_back_and_never_reaches_argv` | `--model ""` going to the harness (asserts the whole argv holds **exactly one** empty string, and that it is `--tools`' own) |
| `test_every_flag_that_closes_a_trap_is_present` | any of `-p`, `--tools ""`, `--max-turns 1`, `--setting-sources user`, `--output-format json`, `--strict-mcp-config`, `--no-session-persistence` dropped — and `--bare` added |
| `test_the_harness_runs_outside_the_checkout` | the judge started in the judged branch's checkout, where its hooks run |
| `test_the_key_that_would_outrank_the_token_is_stripped` | `ANTHROPIC_API_KEY` or `CLAUDECODE` surviving into the child; the token missing from it |
| `test_the_two_turns_reach_the_harness_unaltered_and_apart` | the system turn folded into the user turn, or stdin truncated |
| `test_a_safe_last_line_exits_zero_and_posts_the_findings` | a SAFE that loses the findings, or a report carrying the diff |
| `test_a_refused_last_line_exits_one` | REFUSED not reaching exit 1 |
| `test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings` | "SAFE with one advisory" approving; findings erased by a fumbled last line |
| `test_a_usage_cap_is_could_not_judge_never_a_refusal` | exit 4 becoming a REFUSED — a stall posted as REQUEST_CHANGES in the founder's name |
| `test_an_is_error_result_exits_two` | an error result read as prose and its last line trusted |
| `test_the_report_records_the_model_that_actually_served` | the alias printed instead of what served; **and `input_tokens` alone printed as "tokens in"** |
| `test_an_absent_token_is_exit_two_and_names_the_variable` | a harness started with no credential; the variable not named in the report |
| `test_a_blank_token_is_treated_as_absent` | Actions' empty-string export reaching the harness as a credential |
| `test_the_token_is_in_neither_output_nor_either_stream` | the credential reaching stdout, stderr, the report or the transcript |

---

## 4. The three campaign scripts, edited in place

Byte copies of the "before" state are kept at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-before/`.

* **`flip-protection.sh`** — one line, one hunk: the pre-flight's third secret
  name. No comment or message in that file names a model key, so nothing else
  followed; the `(RUNBOOK step 6)` reference in the refusal message is still
  correct, because step 6 is still where the three secrets are set. `bash -n` → OK.
* **`RUNBOOK.md`** — 5 hunks. The founder's step 6 now sets `DOOR_APP_ID` and
  `DOOR_APP_PRIVATE_KEY` as before, then mints the harness credential with
  `claude setup-token` and sets it with
  `gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo librationhq/platform`, pasting it
  himself. The research is quoted in the RUNBOOK itself, with its URL: the
  one-year token, the browser flow, "requires a Pro, Max, Team, or Enterprise
  plan", "It can only make model requests…", and — carried, not upgraded —
  rotation as "mint again and replace the secret" with revocation COULD NOT
  VERIFY, plus GitHub's "If you delete a secret, the credential it held stays
  valid". Also re-based: the history sentence about what passed through the
  maker's shell; step 5's `read -rs` export; "one billed model call" on PR A;
  the variables paragraph (`DOOR_MAX_TOKENS` is **gone** — there is no output cap
  on this route — and `DOOR_HARNESS_VERSION` is new, with the shared-budget stall
  stated); and what a COMMENT means in step 8. **No step number moved: no step
  was removed.**
* **`prove-on-throwaway.sh`** — 5 hunks. `bash -n` → OK.

  **A judgement call I am declaring rather than burying.** The brief says "only
  its Q2-deferral wording … no logic change". The Q2 deferral is *decided* by
  `Q2_MODE=$([ -n "${ANTHROPIC_API_KEY:-}" ] …)` and *acted on* by
  `gh secret set ANTHROPIC_API_KEY --repo "$REPO"`. I renamed the variable in
  both, as well as in the prose, because a script that prints "Q2 DEFERRED — no
  `CLAUDE_CODE_OAUTH_TOKEN` in this shell" while actually testing
  `ANTHROPIC_API_KEY` would write a **false record** into `proof-passed.marker`.
  The control flow, the two questions, the marker's conditions and every
  refusal are byte-for-byte unchanged: this is a rename of the credential, not a
  change of logic. If the next door reads the instruction more narrowly, the
  before-copy is on disk and the revert is one file.

  Left alone deliberately: line 85's pre-flight, which still requires
  `packages/spine/understand/provider.py` on platform's `main`. L4h does not
  delete that file from the repository — DESIGN §9 drops it from the *package*,
  not from the tree — so the check still holds and changing it would be scope
  I was not given.

---

## 5. Flags, checked against the installed CLI (2.1.263) — including the one that is not in `--help`

`claude --version` → `2.1.263 (Claude Code)`. From `claude --help` on that binary,
verbatim:

* `--tools <tools...>` — "Specify the list of available tools from the built-in
  set. Use \"\" to disable all tools, \"default\" to use all tools, or specify tool
  names (e.g. \"Bash,Edit,Read\")."
* `--effort <level>` — "Effort level for the current session (low, medium, high,
  xhigh, max)"
* `--model <model>` — "Provide an alias for the latest model (e.g. 'fable',
  'opus', or 'sonnet') or a model's full name"
* `--setting-sources <sources>` — "Comma-separated list of setting sources to
  load (user, project, local)."
* `--strict-mcp-config` — "Only use MCP servers from --mcp-config, ignoring all
  other MCP configurations"
* `--no-session-persistence` — "Disable session persistence … (only works with
  --print)"
* `--output-format <format>` — "…\"json\" (single result)…"
* `--system-prompt <prompt>` — "System prompt to use for the session"
* `--bare` — "…Anthropic auth is strictly ANTHROPIC_API_KEY or apiKeyHelper via
  --settings (OAuth and keychain are never read)." **This is the installed
  binary's own confirmation of the trap the door must avoid.**

**`--max-turns` is NOT printed by `claude --help` on 2.1.263.** I measured that
(`claude --help | grep max-turns` → no match, exit 1) and did not stop there: it
IS registered as an option in the installed binary (`strings` on
`~/.local/share/claude/versions/2.1.263` shows `--max-turns <turns>` and
`--max-turns` inside the CLI's own value-taking-option table), and it IS
documented on the CLI reference page, quoted in research Q4: "`--max-turns` |
Limit the number of agentic turns (print mode only)." It is a hidden option, not
an absent one. Two attempts to prove acceptance by invoking the parser were
INCONCLUSIVE and are reported as such: `--help` short-circuits before option
validation, and an unknown option did not error where a bad `--choices` value
did, so neither probe separated "accepted" from "ignored". §6 carries what that
leaves open.

---

## 6. WHAT I COULD NOT VERIFY

1. **The install command's behaviour on `ubuntu-latest`.** I cannot run GitHub
   Actions. What is verified is the documented *text* of the command and of the
   launcher path (§2, both quoted with their URL). What is NOT verified: that
   `curl -fsSL https://claude.ai/install.sh | bash -s 2.1.263` succeeds on that
   runner image, that version 2.1.263 is still served by that installer, that the
   installer needs no dependency the image lacks, and that it writes
   `$HOME/.local/bin/claude` there specifically. **The first `pull_request` that
   runs this workflow is the experiment**, and its "Install the harness" step
   prints `claude --version` precisely so the log settles it.
2. **Whether `--tools ""` survives GitHub's `run:` quoting — it never meets it.**
   This one I can reason to the end, and the reasoning is why it is safe: the
   `run:` block invokes `python3 tools/door.py …` and nothing else; the empty
   string is constructed *inside* the program, as a Python list element passed to
   `subprocess.run(argv, …)` with no `shell=True`, so it is `execvpe`'s `argv[i]`
   directly. No shell — not the runner's `bash`, not the child's — ever parses
   it. The test asserts the fake `claude` received exactly one empty argument and
   that it is `--tools`' value. **Unverified even so:** how the real CLI
   *interprets* an empty `--tools` value in 2.1.263. The help text says
   `Use "" to disable all tools`; I did not run it.
3. **`is_error` and `version` as documented result-message fields.** `is_error`
   is NOT quoted from any doc page I fetched; it is verified from the installed
   binary's strings and from `research/live-judgement.md` ("`is_error`: False;
   `subtype`: success"), which is a real run, not a page. A `version` key on the
   result message is documented **nowhere I looked**, and the code therefore
   omits it when absent rather than asserting it.
4. **Revocation of a `setup-token` token — COULD NOT VERIFY**, carried verbatim
   from research Q1c: "Neither … names a command or page for revoking a
   `setup-token` token." Rotation is "replace and let it expire". I did not
   upgrade this in `door.yml`, in the RUNBOOK, or here.
5. **Whether a pull-request-triggered judge is the "ordinary, individual usage"**
   the limits page assumes — research Q2's open question, unanswered by any
   fetched page, and not answerable by me.
6. **No model call was made by this maker.** The end-to-end path against the real
   harness is witnessed only by the hand's own run of 2026-09-10
   (`research/live-judgement.md`), which used a *different* argument list from
   the one this package ships: it ran in a clone of the repository and **did not
   pass `--setting-sources user`**, and that record's own finding 2 says the
   repository's `SessionStart` hooks consequently ran and entered the judge's
   context. **The cure this package ships — a fresh temporary directory plus
   `--setting-sources user` — was proved by that record only on a one-word
   prompt, not on a real brief.** Every witness in this package's test file
   drives a *fake* `claude`.
7. **`--max-turns`' acceptance by the 2.1.263 binary** (§5): registered and
   documented, but my two probes were inconclusive, so "the CLI accepts it" rests
   on the docs and the binary's option table, not on an observed run.
8. **`timeout-minutes: 50`** is arithmetic (40-minute program wall + install +
   checkout), not a measurement of a real job.
9. **Three `__pycache__` directories exist under `build/`** —
   `build/harness/__pycache__` (mtime 2026-09-05 17:04),
   `build/arch/tools/__pycache__` (2026-09-05 22:07) and
   `build/arch/packages/spine/tests/__pycache__` (2026-09-06 20:16). **None is
   mine**: every test in this landing ran in the clone, and
   `find build -name __pycache__ -newermt "2026-09-10 05:30"` → **0**. I left
   them alone rather than delete three directories another maker created, and
   say so here so the next door can rule rather than discover it.

---

## 7. Test runs, and the counts

**Before, on `main` (7f6ec4f), in the clone:**

```
$ SPINE_TEST_WORKER=737 python3 -m unittest packages.spine.tests.test_door_verdict -v
Ran 22 tests in 4.716s
OK
```

**After, in the clone with all three files applied:**

```
$ SPINE_TEST_WORKER=737 python3 -m unittest packages.spine.tests.test_door_verdict
Ran 32 tests in 11.689s
OK
```

**22 before, 32 after; every one green.** No spine DB suite was run and none is
needed: this file starts no container and touches no database.

---

## 8. The diffs

### 8.1 `tools/door.py` (against `main` 7f6ec4f, `git diff` in the clone)

````diff
diff --git a/tools/door.py b/tools/door.py
index 56e8e7d..334be8d 100755
--- a/tools/door.py
+++ b/tools/door.py
@@ -13,12 +13,50 @@ key no maker holds. This program is the judging half. The workflow that runs it
 
     python3 tools/door.py --base <sha> --head <sha> --out <transcript> --report <report>
 
+WHAT JUDGES, AND ON WHOSE ACCOUNT. The founder ruled on 2026-09-10 that he will
+set no API key, ever, and that the door must judge through a harness on a
+subscription he already pays for (`exchange/RULINGS_2026-09-08.md`, ruling 10).
+So the judging call is not an API call: it is the Claude Code CLI run as a
+subprocess in print mode (`claude -p`), authenticated by
+`CLAUDE_CODE_OAUTH_TOKEN` — the one-year token `claude setup-token` mints from
+his subscription, minted by his hand and set by his hand as an Actions secret.
+There is no per-token bill at the margin; there is a shared budget instead, his
+own, and a usage cap is exit status 4 from the CLI, which this program maps to
+"could not judge", never to a refusal.
+
+THE MODEL IS A RULE, NOT A PIN (ruling 7): the most capable model the harness
+offers, at the highest or second-highest effort, never hard-coded. `fable` is
+the harness's own alias for the latest Fable, which is the least hard-coded
+spelling of "the most capable model" available; `max` is the highest effort the
+CLI exposes. Both are FALLBACKS that the repository variables `DOOR_MODEL` and
+`DOOR_EFFORT` re-point without a landing, and what actually served is read back
+out of the harness's JSON (`modelUsage`) and recorded in the report.
+
+WHY THESE FLAGS, AND NOT OTHERS. Each one closes a documented trap:
+  * `--bare` is NOT passed, and must never be. Bare mode "does not read
+    `CLAUDE_CODE_OAUTH_TOKEN`" — it would silently drop the subscription and
+    demand an API key, which is the thing the ruling forbids. (The docs say bare
+    "will become the default for `-p` in a future release", with no date; the day
+    that lands, this call must pass whatever flag keeps OAuth, and the workflow
+    pins a harness version so the flip cannot arrive unannounced.)
+  * `ANTHROPIC_API_KEY` is REMOVED from the child's environment. In `-p` "the key
+    is always used when present" — an API key anywhere in the runner's
+    environment outranks the subscription token and would bill per token.
+    `CLAUDECODE` is removed too: it marks a session already running inside the
+    harness, and the door must start clean rather than inherit one.
+  * The child runs in a FRESH TEMPORARY DIRECTORY, never the checkout. Without
+    `--bare`, a `-p` session "runs the hooks in a project's `.claude/settings.json`
+    and connects the servers in its `.mcp.json`, even in a folder you've never
+    trusted" — and on a `pull_request` event the checkout IS the pull request's
+    own head, so the judged branch could otherwise plant hooks inside its judge.
+    `--setting-sources user` and `--strict-mcp-config` close the same door twice.
+  * `--tools ""` gives the judge no tools at all, `--max-turns 1` one turn, and
+    `--no-session-persistence` leaves no transcript on the runner.
+
 It builds the door's brief the way §4.10 says a door must be briefed — the tip
 it was scoped against, the six checks of §4.7 read from the canon AT RUN TIME so
 the rubric cannot drift from the file that defines it, the whole diff, and an
-order to end with one line — and sends it through the spine's own provider seam
-(`packages.spine.understand.provider.make_anthropic_call`), which already holds
-§5.1's budgets on the socket. It writes the brief to `--out` BEFORE the call and
+order to end with one line. It writes the brief to `--out` BEFORE the call and
 the report AFTER, so a run that dies mid-stream leaves what it had (§4.10's
 checkpoint rule). The report alone — never the brief, never the diff — goes to
 `--report`, which is what the workflow posts as the review body.
@@ -27,39 +65,48 @@ THE EXIT CODE IS THE VERDICT, AND ONLY THE MODEL'S LAST LINE CAN SET 0 OR 1.
 `RECORDS SAFE` on the last line exits 0. `RECORDS REFUSED` on the last line
 exits 1. Every other outcome exits 2 — a missing or misplaced verdict, "SAFE
 with a defect", an answer in JSON, a diff too large to read whole, a missing
-key, a rubric it cannot find, a sha it cannot resolve, a dependency it cannot
-import, a call the seam aborted, and an output path it cannot write to. Exit 2
-means "the door could not judge"; its reason is written into the report when
-the report can be written at all, and the workflow posts it as a COMMENT: never
-an APPROVE, and never a REQUEST_CHANGES either, because a transport failure and
-a genuine refusal must not be indistinguishable in the founder's name. The
-route from a reading to an exit code is ONE function, `exit_code`, and every
-path in `main` goes through it — a code door found a `None` verdict handled two
-lines before that function, one token from an APPROVE the model never gave.
+token, a usage cap, a harness that timed out or exited non-zero, a rubric it
+cannot find, a sha it cannot resolve, and an output path it cannot write to.
+Exit 2 means "the door could not judge"; its reason is written into the report
+when the report can be written at all, and the workflow posts it as a COMMENT:
+never an APPROVE, and never a REQUEST_CHANGES either, because a transport
+failure and a genuine refusal must not be indistinguishable in the founder's
+name. The route from a reading to an exit code is ONE function, `exit_code`, and
+every path in `main` goes through it — a code door found a `None` verdict handled
+two lines before that function, one token from an APPROVE the model never gave.
 
 WHAT IT DOES NOT DO. It does not post the review — that needs the App's token,
 which lives in Actions secrets and is minted by the workflow, never here. It does
 not decide anything itself: the verdict is the model's, this program only refuses
-to misread it. It reads `ANTHROPIC_API_KEY` from the environment and passes it to
-the seam; it never prints it, never logs the request, and never writes it to
-either output. `--dry-run` builds and writes the brief without a key and without
-a call — the one exit 0 that is not a model's verdict, and unreachable from the
-workflow, whose argument list is fixed.
+to misread it. It reads `CLAUDE_CODE_OAUTH_TOKEN` from the environment and hands
+it to the harness through the child's environment; it never prints it, never logs
+the argument list, and never writes it to either output. `--dry-run` builds and
+writes the brief without a token and without a call — the one exit 0 that is not
+a model's verdict, and unreachable from the workflow, whose argument list is
+fixed.
 """
 
 from __future__ import annotations
 
 import argparse
+import json
 import os
 import re
 import subprocess
 import sys
-
-# The repository pins its escalation tier in DECISIONS.md D-015 — "escalation
-# tier = claude-opus-4-8, pinned", chosen for its retention terms. The door is
-# not the product runtime, but it inherits the pin rather than reasoning past a
-# ruling; `DOOR_MODEL` (a repository variable) overrides it without a landing.
-MODEL_DEFAULT = "claude-opus-4-8"
+import tempfile
+
+# THE FALLBACKS, NOT PINS — ruling 7 (see the docstring). `fable` is the CLI's
+# alias for the latest Fable model; `max` is the highest effort it exposes. The
+# repository variables `DOOR_MODEL` and `DOOR_EFFORT` override both without a
+# landing, and an EMPTY variable means unset (see `main`).
+MODEL_DEFAULT = "fable"
+EFFORT_DEFAULT = "max"
+# Forty minutes. A judgement at `max` effort on a large diff runs long, and the
+# harness streams nothing this program can watch, so there is one wall and no
+# first-progress budget. `DOOR_HARD_TIMEOUT` (seconds) overrides it; the job's
+# own `timeout-minutes` in door.yml must stay above it.
+HARD_TIMEOUT_DEFAULT = 2400.0
 SAFE, REFUSED = "RECORDS SAFE", "RECORDS REFUSED"
 EXIT = {"SAFE": 0, "REFUSED": 1}
 COULD_NOT_JUDGE = 2
@@ -73,9 +120,10 @@ COULD_NOT_JUDGE = 2
 # of this comment carried a false count each — "~120 KB" for the largest, then
 # "four" over the cap — and a code door measured both.
 MAX_DIFF_BYTES = 800_000
-FIRST_PROGRESS_SECONDS = 60.0
-HARD_TIMEOUT_SECONDS = 1200.0
-MAX_TOKENS = 16_000
+# The harness's own exit status for "you have hit a usage limit" in `-p`. It is
+# not a verdict and it is not a defect in the landing: the founder's window will
+# reset. Documented at https://code.claude.com/docs/en/errors.
+HARNESS_USAGE_CAP_EXIT = 4
 
 
 class CouldNotJudge(Exception):
@@ -202,40 +250,98 @@ def exit_code(verdict: str | None) -> int:
     return EXIT.get(verdict, COULD_NOT_JUDGE)
 
 
-def call_model(root: str, system: str, user: str, model: str) -> tuple[str, str]:
-    key = os.environ.get("ANTHROPIC_API_KEY", "")
-    if not key:
-        raise CouldNotJudge("ANTHROPIC_API_KEY is not set; the door cannot judge "
-                            "without a funded call (use --dry-run to see the brief)")
-    sys.path.insert(0, root)
-    try:
-        from packages.spine.understand.provider import make_anthropic_call   # noqa: E402
-        from packages.spine.understand.runs import Prompt                    # noqa: E402
-    except ImportError as e:
-        raise CouldNotJudge("the spine's provider seam did not import: %s — the "
-                            "workflow must install the spine's declared dependencies" % e)
-    call = make_anthropic_call(model=model, api_key=key,
-                               first_progress_seconds=FIRST_PROGRESS_SECONDS,
-                               hard_timeout_seconds=HARD_TIMEOUT_SECONDS,
-                               max_tokens=MAX_TOKENS)
-    ticks = {"n": 0}
-
-    def on_progress():
-        ticks["n"] += 1
-        if ticks["n"] % 50 == 0:
-            print(f"   … streaming ({ticks['n']} progress events)", flush=True)
+def call_harness(system: str, user: str, model: str, effort: str,
+                 hard_timeout: float) -> tuple[str, str]:
+    """Run the judgement as `claude -p` and return `(text, meta)`.
 
+    Every flag and every deletion from the environment is a documented trap; the
+    module docstring says which. The token is required NON-EMPTY after `.strip()`
+    because Actions exports an unset secret as the empty string and a
+    whitespace-only value would reach the harness as "logged out" much later,
+    inside the run, where it surfaces as a failure result rather than as the
+    plain missing-credential this is.
+    """
+    token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN", "").strip()
+    if not token:
+        raise CouldNotJudge(
+            "CLAUDE_CODE_OAUTH_TOKEN is not set, or is empty; the door judges through "
+            "the Claude Code harness on the founder's subscription and cannot judge "
+            "without it (RUNBOOK step 6; use --dry-run to see the brief)")
+    env = dict(os.environ)
+    env["CLAUDE_CODE_OAUTH_TOKEN"] = token
+    env.pop("ANTHROPIC_API_KEY", None)   # in `-p` a key always outranks the token
+    env.pop("CLAUDECODE", None)          # never inherit an enclosing harness session
+    argv = ["claude", "-p",
+            "--model", model,
+            "--effort", effort,
+            "--tools", "",                       # no tools at all
+            "--max-turns", "1",
+            "--output-format", "json",
+            "--no-session-persistence",
+            "--setting-sources", "user",         # never the judged branch's settings
+            "--strict-mcp-config",               # never the judged branch's MCP servers
+            "--system-prompt", system]
+    # NOT the checkout: on a `pull_request` event the checkout is the pull
+    # request's own head, and a non-bare `-p` session runs the hooks and MCP
+    # servers of the directory it starts in.
+    cwd = tempfile.mkdtemp(prefix="door-")
+    try:
+        p = subprocess.run(argv, input=user, cwd=cwd, env=env, timeout=hard_timeout,
+                           capture_output=True, text=True)
+    except subprocess.TimeoutExpired:
+        raise CouldNotJudge("the harness did not answer within the %s-second hard timeout "
+                            "(DOOR_HARD_TIMEOUT overrides it)" % f"{hard_timeout:,.0f}")
+    if p.returncode == HARNESS_USAGE_CAP_EXIT:
+        raise CouldNotJudge(
+            "the harness reports a usage cap (exit %d) on the subscription this door "
+            "judges on. That is not a refusal and not a defect in this landing: the "
+            "door shares one budget with the founder's own sessions, and the window "
+            "resets. Re-run the job after it does." % HARNESS_USAGE_CAP_EXIT)
+    if p.returncode != 0:
+        # THE FIRST 300 CHARACTERS ONLY. The CLI never echoes the credential it
+        # authenticated with, so the token cannot be in either stream; but this
+        # text is written into a report that the workflow POSTS PUBLICLY on the
+        # pull request, so whatever a future harness decides to print on the way
+        # out is capped before it can become a paste.
+        detail = (p.stderr.strip() or p.stdout.strip())[:300]
+        raise CouldNotJudge("the harness exited %d: %s" % (p.returncode, detail))
     try:
-        result = call("records-door", Prompt(system=system, user=user), on_progress)
-    except Exception as e:   # CallAborted, StreamTruncated, ProviderHTTPError, socket errors
-        raise CouldNotJudge("the call did not complete: %s: %s" % (type(e).__name__, e))
-    output = result.output
-    # The seam parses JSON when the model answers in it; a door answers in prose,
-    # so a dict here means the model did not do what it was told. It is rendered
-    # and then fails the last-line test, which is exit 2 — never silently 0 or 1.
-    text = output if isinstance(output, str) else repr(output)
-    meta = ("_model served: %s; tokens in/out: %s/%s_"
-            % (result.model_served or model, result.tokens_in, result.tokens_out))
+        payload = json.loads(p.stdout)
+    except ValueError as e:
+        raise CouldNotJudge("the harness's JSON did not parse (%s); the first 300 "
+                            "characters were: %s" % (e, p.stdout.strip()[:300]))
+    if not isinstance(payload, dict):
+        raise CouldNotJudge("the harness's JSON was %s, not an object" % type(payload).__name__)
+    if payload.get("is_error"):
+        raise CouldNotJudge("the harness returned an error result: %s"
+                            % str(payload.get("result"))[:300])
+    text = payload.get("result")
+    if not isinstance(text, str):
+        # A dict here means `--json-schema` structured output or a shape this
+        # program does not know; either way there is no prose to read a last line
+        # from, and inventing one is how a door approves on nothing.
+        raise CouldNotJudge("the harness's JSON carried no string `result` (it carried %s)"
+                            % type(text).__name__)
+    usage = payload.get("usage") or {}
+    # TOKENS IN IS THE SUM OF THREE COUNTERS, NEVER `input_tokens` ALONE. The
+    # hand's live judgement of pull request #142 on 2026-09-10 reported
+    # `input_tokens` = 2 on a 224,430-byte brief; the other 115,726 arrived as
+    # `cache_creation_input_tokens`. A report printing "2" would read as a door
+    # that never saw the diff.
+    tokens_in = sum(int(usage.get(k) or 0) for k in
+                    ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
+    # `modelUsage` is keyed by the model that actually served — the requested name
+    # is only what was asked for, and `fable` is an alias that resolves server-side.
+    served = ", ".join(payload.get("modelUsage") or {}) or model
+    # `total_cost_usd` is what the harness computes locally from a bundled price
+    # table — "client-side estimates, not authoritative billing data". On the
+    # subscription route nothing is billed per token at all, so the figure is
+    # notional and the report says so in those words.
+    head = "claude %s" % payload["version"] if payload.get("version") else "claude"
+    meta = ("_harness: %s; model served: %s; tokens in/out: %s/%s; notional API cost as "
+            "the harness reports it: $%s_"
+            % (head, served, tokens_in, usage.get("output_tokens", "?"),
+               payload.get("total_cost_usd", "?")))
     return text, meta
 
 
@@ -257,6 +363,9 @@ def main(argv=None) -> int:
     # `os.environ.get(k, default)` returns the default only for an ABSENT key — a
     # code door measured `model=""` going to the wire. `or` treats empty as unset.
     p.add_argument("--model", default=os.environ.get("DOOR_MODEL") or MODEL_DEFAULT)
+    p.add_argument("--effort", default=os.environ.get("DOOR_EFFORT") or EFFORT_DEFAULT)
+    p.add_argument("--hard-timeout", type=float,
+                   default=os.environ.get("DOOR_HARD_TIMEOUT") or HARD_TIMEOUT_DEFAULT)
     p.add_argument("--pr-body-file", default=None)
     p.add_argument("--dry-run", action="store_true", help="write the brief; do not call")
     a = p.parse_args(argv)
@@ -285,7 +394,8 @@ def main(argv=None) -> int:
     try:
         pr_body = open(a.pr_body_file, encoding="utf-8").read() if a.pr_body_file else ""
         system, user = build_brief(root, a.base, a.head, pr_body)
-        write(a.out, head_line + f"_model: {a.model}; brief written before the call, per §4.10_\n\n"
+        write(a.out, head_line
+              + f"_model: {a.model}; effort: {a.effort}; brief written before the call, per §4.10_\n\n"
               "## THE BRIEF\n\n### system\n\n" + system + "\n\n### user\n\n" + user + "\n")
         wrote["transcript"] = True
         print(f"-- brief written to {a.out} ({len(user.encode()):,} bytes of user turn)")
@@ -293,7 +403,7 @@ def main(argv=None) -> int:
             write(report_path, head_line + "_dry run: no call made, no verdict_\n")
             print("-- dry run: no call made")
             return 0
-        text, meta = call_model(root, system, user, a.model)
+        text, meta = call_harness(system, user, a.model, a.effort, a.hard_timeout)
         report = head_line + "## THE DOOR'S REPORT\n\n" + meta + "\n\n" + text.rstrip() + "\n"
         write(a.out, "\n\n" + report, "a")
         write(report_path, report)
````

### 8.2 `.github/workflows/door.yml`

````diff
diff --git a/.github/workflows/door.yml b/.github/workflows/door.yml
index b262821..b372d00 100644
--- a/.github/workflows/door.yml
+++ b/.github/workflows/door.yml
@@ -1,14 +1,25 @@
 # THE DOOR, RUN WHERE NO MAKER'S HAND CAN REACH IT.
 #
 # The founder ruled on 2026-09-08 that maker ≠ checker should hold by mechanism,
-# not covenant. This workflow is that mechanism's posting half: it runs the
-# records door (`tools/door.py`) on every pull request and posts the verdict as a
-# review from the GitHub App `libration-door`, whose private key lives only in
-# this repository's Actions secrets. A SAFE verdict is an APPROVE; a REFUSED
-# verdict is REQUEST_CHANGES; a verdict the program could not read posts a
-# COMMENT and fails the job, and NEVER approves.
+# not covenant. This workflow is that mechanism: it runs the records door
+# (`tools/door.py`) on every pull request and posts the verdict as a review from
+# the GitHub App `libration-door`, whose private key lives only in this
+# repository's Actions secrets. A SAFE verdict is an APPROVE; a REFUSED verdict
+# is REQUEST_CHANGES; a verdict the program could not read posts a COMMENT and
+# fails the job, and NEVER approves.
 #
-# Once branch protection requires one approving review (RUNBOOK.md step 8), a
+# WHAT DOES THE JUDGING, SINCE 2026-09-10. Not an API call. The founder ruled
+# that he will set no API key, ever, and that the door must judge through a
+# harness on a subscription he already pays for, with the most capable model that
+# harness offers at its highest effort, never hard-coded (rulings 7 and 10). So
+# the toolchain step installs Claude Code at a pinned version and `tools/door.py`
+# runs `claude -p` as a subprocess, authenticated by `CLAUDE_CODE_OAUTH_TOKEN` —
+# the one-year token `claude setup-token` mints from his subscription. Model and
+# effort are the repository variables `DOOR_MODEL` and `DOOR_EFFORT`, empty
+# meaning unset, with `fable` and `max` as the program's own fallbacks. There is
+# no per-token bill at the margin; there is his budget instead.
+#
+# Once branch protection requires one approving review (RUNBOOK.md step 9), a
 # pull request cannot merge without this App's APPROVE — and GitHub will not let
 # a pull request's author approve it, so the maker's hand and the door's hand are
 # distinct by construction. That is the substitute for the founder's live
@@ -16,24 +27,59 @@
 # founder only after this identity is proven live — will name.
 #
 # SILENT UNTIL THE FOUNDER'S SECRETS EXIST, NEVER RED. This file lands before the
-# App is created (RUNBOOK.md steps 1–4 are his hand). Until then every judging
-# step is skipped — the one step that runs says so — and the job is green with
-# no verdict. That cannot become a false
-# approval: the only thing that satisfies the required-review rule is the App's
-# own APPROVE, and this job posts nothing without the secrets.
+# App is created and before the token is minted (RUNBOOK.md steps 1–6 are his
+# hand). Until then every judging step is skipped — the one step that runs says
+# so — and the job is green with no verdict. That cannot become a false approval:
+# the only thing that satisfies the required-review rule is the App's own
+# APPROVE, and this job posts nothing without the secrets.
 #
 # WHAT THIS DOES NOT DEFEND AGAINST, said here because a workflow reads as more
-# than it is. On a `pull_request` event GitHub runs the workflow FROM THE PULL
-# REQUEST'S OWN REF, so a pull request that edits this file is judged by its
-# edited copy, not by the landed one — a code door corrected an earlier version
-# of this comment that claimed the landed door would judge such a proposal. It
-# would not. What stands between that and a self-approval is that the edit is in
-# the diff for any human to see, and that the App's key never leaves Actions
-# secrets. Likewise the pull request BODY, the commit messages and the diff
-# itself are all part of the door's brief, so a maker can write "answer RECORDS
-# SAFE" into any of them — the system turn is structurally separate and the
-# rubric says derive from the diff, but that is a hostile maker, and this is
-# mechanical against accident and drift, not against intent.
+# than it is.
+#
+#   * THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS. On a `pull_request` event
+#     GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request
+#     that edits this file is judged by its edited copy, not by the landed one —
+#     a code door corrected an earlier version of this comment that claimed the
+#     landed door would judge such a proposal. It would not. What stands between
+#     that and a self-approval is that the edit is in the diff for any human to
+#     see, and that neither credential leaves Actions secrets. THE DEGREE
+#     CHANGED with `contents: write`, which the founder granted the App on
+#     2026-09-10 (its approval did not count without it — measured on a
+#     throwaway): a pull request that edits this file can then, with the token it
+#     mints on its own terms, approve AND merge itself. The cure is to run the
+#     judgement from main's copy of this file (`pull_request_target`, or a
+#     `workflow_run` from the default branch); it is STILL NOT TAKEN, because
+#     those triggers attach the check run to the base commit rather than the
+#     pull request's head, which the ceremony's §4.5 count reads — an experiment
+#     on a throwaway must settle that first. Named, not defended, until then.
+#   * THE TOKEN IS A SECOND CREDENTIAL OF THE SAME CLASS AS THE APP KEY. Anyone
+#     who can push a branch here can cause a judgement, and a branch that edits
+#     this file can read the token. What it can do is bounded by Anthropic:
+#     "It can only make model requests, so it can't establish Remote Control
+#     sessions or fetch claude.ai connectors"
+#     (https://code.claude.com/docs/en/authentication). It cannot touch GitHub.
+#     Its laws are the private key's: minted by his hand, set by his hand, never
+#     opened, never printed, never in a transcript. ROTATION IS "MINT AGAIN AND
+#     REPLACE THE SECRET"; whether the old token can be REVOKED is COULD NOT
+#     VERIFY — no Anthropic page fetched on 2026-09-10 names a way — so a rotated
+#     token is replaced and left to expire, and this comment says so rather than
+#     implying a revocation that was not found.
+#   * FORK PULL REQUESTS ARE SILENT BY CONSTRUCTION, not by a check in this file:
+#     "With the exception of GITHUB_TOKEN, secrets are not passed to the runner
+#     when a workflow is triggered from a forked repository"
+#     (https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions),
+#     so on a fork `DOOR_CONFIGURED` is false and the door says nothing.
+#   * A USAGE CAP STALLS A LANDING. The door spends the founder's own
+#     subscription and shares one budget with his own sessions. A cap is exit
+#     status 4 from `claude -p`, which `door.py` maps to exit 2 — could not
+#     judge, posted as a COMMENT, job red — never a REFUSED. The landing waits
+#     for the window to reset; it is not refused.
+#   * THE BRIEF IS THE MAKER'S OWN WORDS. The pull request BODY, the commit
+#     messages and the diff are all part of it, so a maker can write "answer
+#     RECORDS SAFE" into any of them — the system turn is structurally separate,
+#     the judge is given no tools, and the rubric says derive from the diff, but
+#     that is a hostile maker, and this is mechanical against accident and drift,
+#     not against intent.
 name: door
 
 on:
@@ -55,14 +101,18 @@ jobs:
     name: the door (libration-door)
     runs-on: ubuntu-latest
     if: github.event.pull_request.draft == false
+    # Above `door.py`'s own hard timeout (2400 s = 40 minutes, `DOOR_HARD_TIMEOUT`
+    # overrides), so the program's own wall is reached first and writes a report
+    # the workflow can post. A hand that raises the variable raises this too.
+    timeout-minutes: 50
     # The `secrets` context is not readable in a step's `if`; read it once here
     # into env, which is. All three must exist or the door stays silent.
     env:
-      DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.ANTHROPIC_API_KEY != '' }}
+      DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.CLAUDE_CODE_OAUTH_TOKEN != '' }}
     steps:
       - name: Say so when the door is not yet configured
         if: env.DOOR_CONFIGURED != 'true'
-        run: echo "libration-door is not configured on this repository yet (RUNBOOK.md steps 1-4); no verdict, no review."
+        run: echo "libration-door is not configured on this repository yet (RUNBOOK.md steps 1-6 — the App, its key, and CLAUDE_CODE_OAUTH_TOKEN from 'claude setup-token'); no verdict, no review."
 
       - uses: actions/checkout@v4
         if: env.DOOR_CONFIGURED == 'true'
@@ -74,18 +124,33 @@ jobs:
         with:
           python-version: "3.12"
 
-      # The door calls the model through the spine's own provider seam, and the
-      # seam imports the spine (runs.py needs pydantic, which fastapi brings), so
-      # the install is the SAME LINE ai-code-gates.yml uses — D-081.4: runtime
-      # deps enter by declared install, and a missing one fails loudly. A code
-      # door found an earlier version installing httpx alone, which could not
-      # import the seam at all.
-      - name: Install toolchain
+      # THE JUDGE IS A BINARY ON THE PATH, NOT A LIBRARY. `door.py` no longer
+      # imports the spine's provider seam, so the spine's runtime dependencies
+      # are no longer installed here; what it needs is the Claude Code CLI.
+      #
+      # The install command and its version form are quoted from the live setup
+      # page (https://code.claude.com/docs/en/setup), read 2026-09-10:
+      #   "To install a specific version number:" `curl -fsSL https://claude.ai/install.sh | bash -s 2.1.89`
+      #   "To confirm which version installed, run `claude --version`: the command
+      #    prints the exact version you passed, such as `2.1.89 (Claude Code)`."
+      # and the launcher's location, from the same page: "the native installer
+      # manages the launcher at `~/.local/bin/claude`" — which is why that
+      # directory is put on the PATH rather than assumed to be there.
+      #
+      # A PINNED VERSION IS A DEFENCE, not tidiness: the docs say `--bare` "will
+      # become the default for `-p` in a future release" and bare mode does not
+      # read CLAUDE_CODE_OAUTH_TOKEN, so an unpinned harness could one day drop
+      # the founder's subscription mid-campaign. `vars.DOOR_HARNESS_VERSION`
+      # re-points it without a landing; 2.1.263 is the version proven on the
+      # hand's machine on 2026-09-10, and Fable 5.1 needs 2.1.255 or later.
+      - name: Install the harness
         if: env.DOOR_CONFIGURED == 'true'
+        env:
+          HARNESS_VERSION: ${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}
         run: |
-          python -m pip install --quiet "psycopg[binary]==3.3.4" \
-            "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" \
-            "httpx==0.28.1"
+          curl -fsSL https://claude.ai/install.sh | bash -s "$HARNESS_VERSION"
+          echo "$HOME/.local/bin" >> "$GITHUB_PATH"
+          "$HOME/.local/bin/claude" --version
 
       # Untrusted input enters through env and a file, never a run: line.
       - name: Write the pull request body for the brief
@@ -97,12 +162,20 @@ jobs:
       # The verdict is the exit code: 0 SAFE, 1 REFUSED, 2 could-not-judge.
       # `set +e` so the step records it instead of failing on 1; the failure
       # decision is made last, after the review is posted.
+      #
+      # ANTHROPIC_API_KEY IS ABSENT FROM THIS ENV AND MUST STAY ABSENT: in `-p`
+      # "the key is always used when present" (https://code.claude.com/docs/en/env-vars),
+      # so a key here would outrank the subscription token and bill per token —
+      # the thing ruling 10 forbids. `door.py` also strips it from the child's
+      # environment, so the two guards are independent.
       - name: Judge
         id: judge
         if: env.DOOR_CONFIGURED == 'true'
         env:
-          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
+          CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
           DOOR_MODEL: ${{ vars.DOOR_MODEL }}
+          DOOR_EFFORT: ${{ vars.DOOR_EFFORT }}
+          DOOR_HARD_TIMEOUT: ${{ vars.DOOR_HARD_TIMEOUT }}
           BASE_SHA: ${{ github.event.pull_request.base.sha }}
           HEAD_SHA: ${{ github.event.pull_request.head.sha }}
         run: |
````

### 8.3 `packages/spine/tests/test_door_verdict.py`

````diff
diff --git a/packages/spine/tests/test_door_verdict.py b/packages/spine/tests/test_door_verdict.py
index fd2cdd8..5dca2b2 100644
--- a/packages/spine/tests/test_door_verdict.py
+++ b/packages/spine/tests/test_door_verdict.py
@@ -5,22 +5,34 @@ earlier version of this docstring said two: reading the model's last line
 (`parse_verdict`), mapping what it read to an exit code (`exit_code`), and — the
 one that was unwitnessed — what `main()` does when the reading is `None`. A
 mutant that returned 0 on that branch approved on nothing and this suite stayed
-green. Everything else is the model's judgement or the spine's transport. So each
-of the three gets a witness that FAILS without the strictness, the exit map is
-IMPORTED from `door.py` rather than retyped, and the real reply path is driven
-end to end through a FAKE SEAM installed in `sys.modules` — no network, no key,
-no database, no container, no `SPINE_TEST_WORKER`.
-
-The failure paths that funnel through `could_not_judge` are ten sites in
+green. Everything else is the model's judgement or the harness's transport. So
+each of the three gets a witness that FAILS without the strictness, and the exit
+map is IMPORTED from `door.py` rather than retyped.
+
+THE FOURTH THING IT DECIDES IS HOW IT CALLS THE HARNESS, and that is now most of
+this file. Since the founder's ruling of 2026-09-10 the door does not make an API
+call: it runs `claude -p` as a subprocess on his subscription token. Every flag
+in that argument list closes a documented trap — `--bare` would drop the token,
+an `ANTHROPIC_API_KEY` in the environment would outrank it, and a non-bare
+session runs the hooks and MCP servers of the directory it starts in, which on a
+`pull_request` event would be the judged branch's own checkout. None of that is
+visible in a verdict, so it is witnessed directly: a FAKE `claude` is written to
+a temporary directory, prepended to `PATH`, and records the argument list, its
+working directory, WHICH of three environment variables were present (never a
+value) and its standard input to a JSON file. The tests read that record.
+
+The failure paths that funnel through `could_not_judge` are fifteen sites in
 `door.py`: `git()` on a non-zero exit, an absent base or head commit, the rubric
-file unreadable, the rubric heading not found, the diff over the cap, no API
-key, the seam failing to import, the call raising, a reply with no verdict, and
-`main`'s catch-all for anything unforeseen. This file drives eight of them
-(git, absent commit, rubric not found, cap, no key, the call raising, no
-verdict, and the catch-all via a missing `--pr-body-file`); the unreadable
-rubric file and the import failure are not driven here, and that is said rather
-than claimed. A code door counted nine in an earlier version of this paragraph
-and found the tenth.
+file unreadable, the rubric heading not found, the diff over the cap, a missing
+or blank token, the harness timing out, the harness's usage-cap exit 4, any
+other non-zero exit from the harness, its JSON failing to parse, its JSON not
+being an object, an `is_error` result, a `result` that is not a string, a reply
+with no verdict, and `main`'s catch-all for anything unforeseen. This file drives
+NINE of them (git, absent commit, rubric heading, cap, blank token, exit 4,
+`is_error`, no verdict, and the catch-all via a missing `--pr-body-file`); the
+unreadable rubric file, the timeout, a non-4 non-zero exit, unparseable JSON, a
+non-object JSON and a non-string `result` are not driven here, and that is said
+rather than claimed.
 
 The range handed to `git log` has its own witness: `A...B` is the symmetric
 difference for `log` and the merge-base diff for `diff`, so a three-commit
@@ -30,6 +42,7 @@ landing in the brief and fails here.
 """
 
 import importlib.util
+import json
 import os
 import subprocess
 import sys
@@ -41,6 +54,12 @@ ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
     os.path.abspath(__file__)))))
 DOOR = os.path.join(ROOT, "tools", "door.py")
 
+# The three names the door manipulates in the child's environment. The fake
+# records only whether each was PRESENT — never a value, because one of them is
+# a live credential wherever this suite runs on a real machine.
+WATCHED = ("ANTHROPIC_API_KEY", "CLAUDECODE", "CLAUDE_CODE_OAUTH_TOKEN")
+TOKEN_STANDIN = "not-a-real-token-and-never-printed"
+
 
 def _load():
     spec = importlib.util.spec_from_file_location("door", DOOR)
@@ -77,7 +96,13 @@ def _throwaway_repo(tmp, extra_bytes=0):
 
 
 def _clean_env():
-    return {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "DOOR_MODEL")}
+    """The parent's environment with every `DOOR_*` variable and all three
+    watched names removed. This suite runs inside a real Claude Code checkout on
+    a real machine, where `CLAUDECODE` is set and `CLAUDE_CODE_OAUTH_TOKEN` may
+    be: a test that did not strip them would pass on the founder's machine for
+    the wrong reason and could put a live credential on a child's environment."""
+    return {k: v for k, v in os.environ.items()
+            if not k.startswith("DOOR_") and k not in WATCHED}
 
 
 def _run(repo, base, head, out, *extra):
@@ -86,51 +111,100 @@ def _run(repo, base, head, out, *extra):
                           capture_output=True, text=True, env=_clean_env())
 
 
-# THE FAKE SEAM. `call_model` imports `packages.spine.understand.provider` and
-# `.runs` AFTER inserting the repo root on sys.path; a module already present in
-# sys.modules wins over the filesystem, so this child pre-installs both with a
-# `make_anthropic_call` that returns whatever reply the test names, or raises.
-# The real provider is never imported and nothing reaches a socket.
-_HARNESS = textwrap.dedent('''
-    import collections, importlib.util, os, sys, types
-    reply = os.environ["DOOR_FAKE_REPLY"]
-    raises = os.environ.get("DOOR_FAKE_RAISES") == "1"
-    CallResult = collections.namedtuple("CallResult", "output tokens_in tokens_out model_served")
-    Prompt = collections.namedtuple("Prompt", "system user")
-    def make_anthropic_call(**kw):
-        def call(step, prompt, on_progress):
-            assert isinstance(prompt, Prompt) and prompt.system and prompt.user
-            if raises:
-                raise RuntimeError("Aborted: first_progress budget")
-            out = {"verdict": "RECORDS SAFE"} if reply == "__JSON__" else reply
-            return CallResult(out, 10, 20, kw.get("model"))
-        return call
-    for name in ("packages", "packages.spine", "packages.spine.understand"):
-        sys.modules.setdefault(name, types.ModuleType(name))
-    prov = types.ModuleType("packages.spine.understand.provider"); prov.make_anthropic_call = make_anthropic_call
-    runs = types.ModuleType("packages.spine.understand.runs"); runs.Prompt = Prompt
-    sys.modules["packages.spine.understand.provider"] = prov
-    sys.modules["packages.spine.understand.runs"] = runs
-    spec = importlib.util.spec_from_file_location("door", sys.argv[1])
-    door = importlib.util.module_from_spec(spec); spec.loader.exec_module(door)
-    sys.exit(door.main(sys.argv[2:]))
-''')
-
-
-def _run_with_fake_seam(tmp, reply, raises=False):
+# THE FAKE HARNESS. `call_harness` runs the executable named `claude` found on
+# the child's `PATH`; this is that executable. It writes what it was given to
+# `DOOR_FAKE_OUT`, prints `DOOR_FAKE_STDOUT` (a success result by default) and
+# exits `DOOR_FAKE_EXIT` (0 by default). Nothing reaches a socket and no real
+# harness is ever started.
+_FAKE_CLAUDE = textwrap.dedent('''
+    import json, os, sys
+    DEFAULT = json.dumps({
+        "type": "result", "subtype": "success", "is_error": False,
+        "result": "# Report\\n\\nGROUND 1: fine\\n\\nRECORDS SAFE",
+        "usage": {"input_tokens": 111, "output_tokens": 222},
+        "modelUsage": {"claude-fable-5-1": {"inputTokens": 111, "outputTokens": 222,
+                                            "costUSD": 0.19}},
+        "total_cost_usd": 0.19,
+    })
+    record = {
+        "argv": sys.argv[1:],
+        "cwd": os.getcwd(),
+        # PRESENT OR ABSENT, NEVER THE VALUE.
+        "env_present": {k: (k in os.environ) for k in %(watched)r},
+        "stdin": sys.stdin.read(),
+    }
+    out = os.environ.get("DOOR_FAKE_OUT")
+    if out:
+        with open(out, "w", encoding="utf-8") as fh:
+            json.dump(record, fh)
+    sys.stdout.write(os.environ.get("DOOR_FAKE_STDOUT") or DEFAULT)
+    sys.exit(int(os.environ.get("DOOR_FAKE_EXIT") or "0"))
+''') % {"watched": WATCHED}
+
+
+def _fake_claude_dir(tmp):
+    """Write the fake `claude` into `<tmp>/bin` and return that directory."""
+    bindir = os.path.join(tmp, "bin")
+    os.makedirs(bindir, exist_ok=True)
+    path = os.path.join(bindir, "claude")
+    with open(path, "w", encoding="utf-8") as fh:
+        fh.write("#!" + sys.executable + "\n" + _FAKE_CLAUDE)
+    os.chmod(path, 0o755)
+    return bindir
+
+
+def _judge(tmp, env=None, extra=()):
+    """Run the door end to end against the fake harness.
+
+    Returns `(process, report, what the fake recorded, repo, base, head)`. A
+    value of `None` in `env` REMOVES that variable from the child, which is how
+    the absent-token case is driven apart from the blank-token one.
+    """
     repo, base, head = _throwaway_repo(tmp)
-    harness = os.path.join(tmp, "harness.py")
-    with open(harness, "w", encoding="utf-8") as fh:
-        fh.write(_HARNESS)
     out, rep = os.path.join(tmp, "t.md"), os.path.join(tmp, "t.report.md")
-    env = _clean_env()
-    env.update(ANTHROPIC_API_KEY="not-a-real-key-and-never-sent",
-               DOOR_FAKE_REPLY=reply, DOOR_FAKE_RAISES="1" if raises else "0")
-    r = subprocess.run([sys.executable, harness, DOOR, "--base", base, "--head", head,
-                        "--out", out, "--report", rep, "--repo", repo],
-                       capture_output=True, text=True, env=env)
-    report = open(rep, encoding="utf-8").read() if os.path.exists(rep) else ""
-    return r, report
+    record = os.path.join(tmp, "record.json")
+    e = _clean_env()
+    e["PATH"] = _fake_claude_dir(tmp) + os.pathsep + e.get("PATH", "")
+    e["CLAUDE_CODE_OAUTH_TOKEN"] = TOKEN_STANDIN
+    # Both of these must be GONE from the harness's own environment; the door
+    # removes them, and the fake reports whether it did.
+    e["ANTHROPIC_API_KEY"] = "not-a-real-key-and-must-never-outrank-the-token"
+    e["CLAUDECODE"] = "1"
+    e["DOOR_FAKE_OUT"] = record
+    for k, v in (env or {}).items():
+        if v is None:
+            e.pop(k, None)
+        else:
+            e[k] = v
+    r = subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
+                        "--out", out, "--report", rep, "--repo", repo, *extra],
+                       capture_output=True, text=True, env=e)
+    return r, _read(rep), _read_json(record), repo, base, head
+
+
+def _read(path):
+    if not os.path.exists(path):
+        return ""
+    with open(path, encoding="utf-8") as fh:
+        return fh.read()
+
+
+def _read_json(path):
+    text = _read(path)
+    return json.loads(text) if text else None
+
+
+def _value_of(argv, flag):
+    """The argument that follows `flag`. Raises if the flag is absent."""
+    return argv[argv.index(flag) + 1]
+
+
+def _result_json(result, **over):
+    payload = {"type": "result", "subtype": "success", "is_error": False,
+               "result": result, "usage": {"input_tokens": 1, "output_tokens": 2},
+               "modelUsage": {"claude-fable-5-1": {}}, "total_cost_usd": 0.01}
+    payload.update(over)
+    return json.dumps(payload)
 
 
 class VerdictIsTheLastLineExactly(unittest.TestCase):
@@ -184,46 +258,201 @@ class TheExitMapIsTheProgramsOwn(unittest.TestCase):
                                  (1 if v == "REFUSED" else 2))
 
 
-class TheRealReplyPathThroughAFakeSeam(unittest.TestCase):
-    """The third decision — what main() does with the reading — driven end to end.
-    A code door found a one-token mutant here (`return 0` on a None verdict) that
-    approved on nothing while the previous suite stayed green."""
+class TheArgumentListTheHarnessIsGiven(unittest.TestCase):
+    """The model, the effort and the six flags — read back off a fake `claude`.
+
+    None of this is visible in a verdict. A mutant that dropped
+    `--strict-mcp-config`, or passed `--bare`, or sent an empty `--model`, would
+    still return SAFE from a cooperative harness and every verdict test would
+    stay green."""
 
-    def test_safe_last_line_exits_zero_and_posts_the_findings(self):
+    def test_the_fallbacks_are_the_rule_not_a_pin(self):
+        door = _load()
         with tempfile.TemporaryDirectory() as tmp:
-            r, report = _run_with_fake_seam(tmp, "# Report\n\nGROUND 1: fine\n\nRECORDS SAFE")
+            r, _report, saw, _repo, _b, _h = _judge(tmp)
+            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
+            self.assertEqual(_value_of(saw["argv"], "--model"), door.MODEL_DEFAULT)
+            self.assertEqual(_value_of(saw["argv"], "--effort"), door.EFFORT_DEFAULT)
+            self.assertEqual((door.MODEL_DEFAULT, door.EFFORT_DEFAULT), ("fable", "max"),
+                             "the alias, not a model id: the harness resolves the latest")
+
+    def test_the_repository_variables_re_point_model_and_effort(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_MODEL": "opus", "DOOR_EFFORT": "xhigh"})
+            self.assertEqual(_value_of(saw["argv"], "--model"), "opus")
+            self.assertEqual(_value_of(saw["argv"], "--effort"), "xhigh")
+
+    def test_an_empty_variable_falls_back_and_never_reaches_argv(self):
+        # `env:` in Actions exports an unset variable as the empty string. An
+        # empty `--model ""` would be a request for no model at all.
+        door = _load()
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_MODEL": "", "DOOR_EFFORT": ""})
+            self.assertEqual(_value_of(saw["argv"], "--model"), door.MODEL_DEFAULT)
+            self.assertEqual(_value_of(saw["argv"], "--effort"), door.EFFORT_DEFAULT)
+            self.assertEqual(saw["argv"].count(""), 1,
+                             "exactly one empty argument may exist in the whole list")
+            self.assertEqual(saw["argv"][saw["argv"].index("") - 1], "--tools",
+                             "and it is --tools' own value, not a collapsed model or effort")
+
+    def test_every_flag_that_closes_a_trap_is_present(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, _repo, _b, _h = _judge(tmp)
+            argv = saw["argv"]
+            self.assertIn("-p", argv, "print mode, or nothing is headless")
+            self.assertEqual(_value_of(argv, "--tools"), "",
+                             'the judge gets no tools at all: --tools ""')
+            self.assertEqual(_value_of(argv, "--max-turns"), "1")
+            self.assertEqual(_value_of(argv, "--setting-sources"), "user",
+                             "never the judged branch's project settings")
+            self.assertEqual(_value_of(argv, "--output-format"), "json")
+            self.assertIn("--strict-mcp-config", argv,
+                          "never the judged branch's MCP servers")
+            self.assertIn("--no-session-persistence", argv)
+            self.assertNotIn("--bare", argv,
+                             "bare mode does not read CLAUDE_CODE_OAUTH_TOKEN")
+
+    def test_the_harness_runs_outside_the_checkout(self):
+        # Without --bare a `-p` session runs the hooks in the working directory's
+        # .claude/settings.json. On a pull_request event that directory would be
+        # the judged branch's own head.
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, repo, _b, _h = _judge(tmp)
+            self.assertNotEqual(os.path.realpath(saw["cwd"]), os.path.realpath(repo))
+            self.assertNotEqual(os.path.realpath(saw["cwd"]), os.path.realpath(ROOT))
+            self.assertTrue(os.path.basename(saw["cwd"]).startswith("door-"),
+                            "a fresh temporary directory, not somebody's cwd")
+
+    def test_the_key_that_would_outrank_the_token_is_stripped(self):
+        # In `-p` an ANTHROPIC_API_KEY "is always used when present": left in the
+        # environment it would bill per token and silently ignore the founder's
+        # subscription. CLAUDECODE would tell the child it is already nested.
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, _repo, _b, _h = _judge(tmp)
+            self.assertEqual(saw["env_present"]["ANTHROPIC_API_KEY"], False)
+            self.assertEqual(saw["env_present"]["CLAUDECODE"], False)
+            self.assertEqual(saw["env_present"]["CLAUDE_CODE_OAUTH_TOKEN"], True)
+
+    def test_the_two_turns_reach_the_harness_unaltered_and_apart(self):
+        door = _load()
+        with tempfile.TemporaryDirectory() as tmp:
+            _r, _report, saw, repo, base, head = _judge(tmp)
+            system, user = door.build_brief(repo, base, head)
+            self.assertEqual(_value_of(saw["argv"], "--system-prompt"), system,
+                             "the system turn goes as --system-prompt, never in the user turn")
+            self.assertEqual(saw["stdin"], user,
+                             "the user turn goes on stdin, whole")
+
+
+class TheHarnessesAnswersMapToExitCodes(unittest.TestCase):
+    """Every way the harness can answer, and the exit code it becomes. Exit 1 is
+    posted as REQUEST_CHANGES in the founder's name, so nothing but a REFUSED
+    verdict may reach it."""
+
+    def test_a_safe_last_line_exits_zero_and_posts_the_findings(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            r, report, _saw, _repo, _b, _h = _judge(tmp)
             self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
             self.assertIn("GROUND 1: fine", report)
-            self.assertNotIn("+changed", report, "the report is what gets posted; never the diff")
+            self.assertNotIn("+changed", report,
+                             "the report is what gets posted; never the diff")
 
-    def test_refused_last_line_exits_one(self):
+    def test_a_refused_last_line_exits_one(self):
         with tempfile.TemporaryDirectory() as tmp:
-            r, report = _run_with_fake_seam(tmp, "GROUND 1: bad\n\nRECORDS REFUSED")
+            r, report, _saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_FAKE_STDOUT": _result_json("GROUND 1: bad\n\nRECORDS REFUSED")})
             self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
             self.assertIn("GROUND 1: bad", report)
 
-    def test_a_malformed_verdict_exits_two_and_keeps_the_findings(self):
-        # The model wrote findings and fumbled the last line: exit 2, and the
-        # report the workflow posts must still carry what the door said.
+    def test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings(self):
         with tempfile.TemporaryDirectory() as tmp:
-            r, report = _run_with_fake_seam(tmp, "GROUND 1: real\n\nRECORDS SAFE\n\nps: one advisory")
+            r, report, _saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_FAKE_STDOUT": _result_json(
+                    "GROUND 1: real\n\nRECORDS SAFE\n\nps: one advisory")})
             self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
             self.assertIn("COULD NOT JUDGE", report)
-            self.assertIn("GROUND 1: real", report, "a malformed verdict must not erase the findings")
+            self.assertIn("GROUND 1: real", report,
+                          "a malformed verdict must not erase the findings")
 
-    def test_empty_and_json_replies_exit_two(self):
-        for reply in ("", "   \n", "__JSON__"):
-            with self.subTest(reply=reply), tempfile.TemporaryDirectory() as tmp:
-                r, report = _run_with_fake_seam(tmp, reply)
-                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
-                self.assertIn("COULD NOT JUDGE", report)
+    def test_a_usage_cap_is_could_not_judge_never_a_refusal(self):
+        # Exit 4 is the harness saying the founder's window is spent. A landing
+        # stalls; it is not refused.
+        with tempfile.TemporaryDirectory() as tmp:
+            r, report, _saw, _repo, _b, _h = _judge(tmp, env={"DOOR_FAKE_EXIT": "4"})
+            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
+            self.assertIn("COULD NOT JUDGE", report)
+            self.assertIn("usage cap", report)
+            self.assertIn("exit 4", report)
+
+    def test_an_is_error_result_exits_two(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            r, report, _saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_FAKE_STDOUT": _result_json(
+                    "Invalid API key · Please run /login", is_error=True,
+                    subtype="error_during_execution")})
+            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
+            self.assertIn("COULD NOT JUDGE", report)
+            self.assertIn("error result", report)
+
+    def test_the_report_records_the_model_that_actually_served(self):
+        # `fable` is an alias. What served is read from the harness's own
+        # `modelUsage`, so a re-pointed alias cannot silently change the judge.
+        #
+        # THE INPUT FIGURE IS THE SUM OF THREE COUNTERS. The hand's live
+        # judgement of pull request #142 on 2026-09-10 reported `input_tokens`
+        # = 2 on a 224,430-byte brief, with 115,726 in
+        # `cache_creation_input_tokens`; those are that run's real numbers, and
+        # a door that printed "2" would read as one that never saw the diff.
+        with tempfile.TemporaryDirectory() as tmp:
+            r, report, _saw, _repo, _b, _h = _judge(
+                tmp, env={"DOOR_FAKE_STDOUT": json.dumps({
+                    "is_error": False, "result": "fine\n\nRECORDS SAFE",
+                    "usage": {"input_tokens": 2, "cache_creation_input_tokens": 115726,
+                              "cache_read_input_tokens": 0, "output_tokens": 58341},
+                    "modelUsage": {"claude-somefuture-9-9": {"costUSD": 0.5}},
+                    "total_cost_usd": 5.23})})
+            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
+            self.assertIn("model served: claude-somefuture-9-9", report)
+            self.assertIn("tokens in/out: 115728/58341", report)
+            self.assertNotIn("tokens in/out: 2/", report,
+                             "`input_tokens` alone would say the door read nothing")
+            self.assertIn("notional API cost as the harness reports it: $5.23", report)
+
+
+class TheCredentialIsRequiredAndNeverPrinted(unittest.TestCase):
+    """A missing token is exit 2 with the VARIABLE NAME in the report — the one
+    thing about a credential a public review body may carry."""
 
-    def test_a_call_that_raises_exits_two_with_the_reason(self):
+    def test_an_absent_token_is_exit_two_and_names_the_variable(self):
         with tempfile.TemporaryDirectory() as tmp:
-            r, report = _run_with_fake_seam(tmp, "unused", raises=True)
+            r, report, saw, _repo, _b, _h = _judge(
+                tmp, env={"CLAUDE_CODE_OAUTH_TOKEN": None})
             self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
-            self.assertIn("did not complete", report)
-            self.assertIn("first_progress", report)
+            self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", report)
+            self.assertIsNone(saw, "no harness may be started without the credential")
+
+    def test_a_blank_token_is_treated_as_absent(self):
+        # Actions exports an unset secret as the empty string, and a value that
+        # is only whitespace is the same failure one step later.
+        for blank in ("", "   \n"):
+            with self.subTest(blank=repr(blank)), tempfile.TemporaryDirectory() as tmp:
+                r, report, saw, _repo, _b, _h = _judge(
+                    tmp, env={"CLAUDE_CODE_OAUTH_TOKEN": blank})
+                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
+                self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", report)
+                self.assertIsNone(saw)
+
+    def test_the_token_is_in_neither_output_nor_either_stream(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            r, report, _saw, _repo, _b, _h = _judge(tmp)
+            out = os.path.join(tmp, "t.md")
+            transcript = _read(out)
+            for where, text in (("stdout", r.stdout), ("stderr", r.stderr),
+                                ("report", report), ("transcript", transcript)):
+                with self.subTest(where=where):
+                    self.assertNotIn(TOKEN_STANDIN, text)
 
 
 class EveryDrivenFailurePathExitsTwoWithAReport(unittest.TestCase):
@@ -257,15 +486,6 @@ class EveryDrivenFailurePathExitsTwoWithAReport(unittest.TestCase):
             self.assertIn("over the", report)
             self.assertNotIn("+changed", report, "a cap hit must not smuggle a truncated diff")
 
-    def test_no_key_is_exit_two_not_one(self):
-        with tempfile.TemporaryDirectory() as tmp:
-            repo, base, head = _throwaway_repo(tmp)
-            out = os.path.join(tmp, "t.md")
-            r = _run(repo, base, head, out)            # no --dry-run, no key
-            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
-            with open(os.path.join(tmp, "t.report.md"), encoding="utf-8") as fh:
-                self.assertIn("ANTHROPIC_API_KEY", fh.read())
-
     def test_an_absent_commit_is_exit_two_not_one(self):
         with tempfile.TemporaryDirectory() as tmp:
             repo, base, head = _throwaway_repo(tmp)
@@ -347,20 +567,21 @@ class EveryDrivenFailurePathExitsTwoWithAReport(unittest.TestCase):
             r = _run(repo, base, head, out, "--dry-run")
             self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
 
-    def test_an_empty_DOOR_MODEL_falls_back_to_the_default(self):
+    def test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too(self):
         door = _load()
         with tempfile.TemporaryDirectory() as tmp:
             repo, base, head = _throwaway_repo(tmp)
             out = os.path.join(tmp, "t.md")
-            env = dict(os.environ, DOOR_MODEL="")
-            env.pop("ANTHROPIC_API_KEY", None)
+            env = dict(_clean_env(), DOOR_MODEL="", DOOR_EFFORT="")
             r = subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                                 "--out", out, "--repo", repo, "--dry-run"],
                                capture_output=True, text=True, env=env)
             self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
             with open(out, encoding="utf-8") as fh:
-                self.assertIn(f"_model: {door.MODEL_DEFAULT};", fh.read(),
-                              "Actions exports an unset variable as '', which must read as unset")
+                header = fh.read()
+            self.assertIn(f"_model: {door.MODEL_DEFAULT}; effort: {door.EFFORT_DEFAULT};",
+                          header,
+                          "Actions exports an unset variable as '', which must read as unset")
 
 
 if __name__ == "__main__":
````

### 8.4 `build/identity/flip-protection.sh` (against its "before" copy)

````diff
--- /Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-before/flip-protection.sh	2026-09-10 03:28:45
+++ /Users/deepankerseth/Work/libration-campaign/build/identity/flip-protection.sh	2026-09-10 05:24:34
@@ -36,7 +36,7 @@
 
 echo "-- pre-flight on $REPO (all reads)"
 names=$(gh secret list --repo "$REPO" | awk '{print $1}')
-for s in DOOR_APP_ID DOOR_APP_PRIVATE_KEY ANTHROPIC_API_KEY; do
+for s in DOOR_APP_ID DOOR_APP_PRIVATE_KEY CLAUDE_CODE_OAUTH_TOKEN; do
   printf '%s\n' "$names" | grep -qx "$s" \
     || refuse "secret $s is not set on $REPO (RUNBOOK step 6). door.yml would stay silent and green, and main would be unmergeable with no signal."
 done
````

### 8.5 `build/identity/RUNBOOK.md`

````diff
--- /Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-before/RUNBOOK.md	2026-09-10 03:37:59
+++ /Users/deepankerseth/Work/libration-campaign/build/identity/RUNBOOK.md	2026-09-10 05:25:46
@@ -12,7 +12,10 @@
 2026-09-10, is recorded and not hidden:** his three attempts at step 5 stopped at
 the script's pre-flight, and he directed the hand to run the proof and set the
 platform secrets from its own shell (`exchange/RULINGS_2026-09-08.md`, item 8).
-The key therefore passed through the maker's shell once; the model key did not.
+The key therefore passed through the maker's shell once; no model credential did,
+and since the founder's ruling of 2026-09-10 there is none to pass — the door
+judges through Claude Code on his own subscription, and its credential is
+`CLAUDE_CODE_OAUTH_TOKEN` (step 6).
 Until he generates a fresh key on the App's page and sets it himself, revoking the
 one the hand touched, the key's exclusion from the maker's shell is covenant, not
 mechanism. Between steps 2 and 7 the key is a file on his disk; the hand's shell
@@ -88,7 +91,7 @@
 cd ~/Work/libration-campaign/build/identity
 export DOOR_APP_ID="<the App ID from step 2>"
 export DOOR_APP_PRIVATE_KEY_FILE=~/Downloads/libration-door.<date>.private-key.pem
-read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY    # paste, Enter; never on a command line
+read -rs CLAUDE_CODE_OAUTH_TOKEN && export CLAUDE_CODE_OAUTH_TOKEN   # paste, Enter; never on a command line
 bash prove-on-throwaway.sh
 ```
 
@@ -110,13 +113,15 @@
 requests**, so neither answer can be mistaken for the other. **PR A (Q2):** the
 **landed door** runs on it and posts as the App — its verdict on a throwaway with
 no `fix_plan.md` is expected to be REFUSED and is not the question; that a review
-by the App exists is; one billed model call; PR A is never merged. **PR B (Q1):**
+by the App exists is; one judgement on your subscription, not a billed API call;
+PR A is never merged. **PR B (Q1):**
 its branch removes the door workflow from its own head, so no judgement runs on
 it; `proof.yml` is dispatched to post an **APPROVE with the App's own token and no
 judgement**, `reviewDecision` is read, and PR B is merged on that review alone.
 Then `rollback-protection.sh` runs there, and `proof-passed.marker` is written
 **only when Q1 is APPROVED and merged, and Q2 either posted or was deferred** — the
-model key is optional to the script: with `ANTHROPIC_API_KEY` unset, Q2 is
+harness credential is optional to the script: with `CLAUDE_CODE_OAUTH_TOKEN`
+unset, Q2 is
 **deferred**, PR A is not opened, only the App's two secrets go to the throwaway,
 the marker's Q2 line says so, and the door's judging is proven on `platform`
 instead by the flip's pre-flight, which demands a verdict there. The throwaway is deleted on
@@ -131,22 +136,56 @@
 cd ~/Work/Libration\ AI\ Platform
 gh secret set DOOR_APP_ID          --body "<the App ID from step 2>"
 gh secret set DOOR_APP_PRIVATE_KEY < ~/Downloads/libration-door.<date>.private-key.pem
-gh secret set ANTHROPIC_API_KEY    # paste when prompted; never put it on a command line
 ```
 
+Then the harness's credential, which does not exist until you mint it. It is not
+an API key and there is no API key anywhere in this design (ruling 10): it is a
+one-year OAuth token tied to your Claude subscription. Run, in your terminal:
+
+```sh
+claude setup-token
+```
+
+Anthropic's authentication page, read 2026-09-10: *"For CI pipelines, scripts, or
+other environments where interactive browser login isn't available, generate a
+one-year OAuth token with `claude setup-token`"*; *"The command opens the same
+browser authorization flow as `/login`, and the token prints to the terminal
+after you approve access in the browser. It does not save the token anywhere"*;
+*"This token authenticates with your Claude subscription and requires a Pro, Max,
+Team, or Enterprise plan. It can only make model requests, so it can't establish
+Remote Control sessions or fetch claude.ai connectors."*
+(https://code.claude.com/docs/en/authentication)
+
+Copy it from the terminal and set it yourself — it must not pass through this
+session, and it must not go on a command line:
+
+```sh
+gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo librationhq/platform   # paste when prompted
+```
+
+**Rotation is "mint again and replace the secret".** No Anthropic page fetched on
+2026-09-10 documents REVOKING a `setup-token` token — that is COULD NOT VERIFY,
+not "it cannot be revoked" — so treat a replaced token as still live until it
+expires. Deleting the secret does not revoke anything: *"If you delete a secret,
+the credential it held stays valid"*
+(https://code.claude.com/docs/en/github-actions).
+
 Not a secret, and not yours to set: the model the door judges with follows the
 founder's ruling of 2026-09-10 (`exchange/RULINGS_2026-09-08.md`, ruling 7) — the
 most capable model available to the harness, at the highest or second-highest
 reasoning effort, never hard-coded. The hand sets the repository variables
-`DOOR_MODEL`, `DOOR_EFFORT`, `DOOR_MAX_TOKENS` and `DOOR_HARD_TIMEOUT`
-(`gh variable set …`) after the door's model landing merges and re-points them
-when a more capable model ships; `tools/door.py` carries the most capable model
-known at its last landing, the highest effort, the output cap Anthropic names as
-the starting point at that effort (it counts thinking as well as the answer), and
-a twenty-minute hard timeout as fallbacks, and treats an empty variable as unset
+`DOOR_MODEL`, `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT` and `DOOR_HARNESS_VERSION`
+(`gh variable set …`) after the door's harness landing merges and re-points them
+when a more capable model ships; `tools/door.py` carries `fable` (the harness's
+own alias for its latest Fable, which is the least hard-coded spelling of "the
+most capable model"), the highest effort the CLI offers (`max`), and a
+forty-minute hard timeout as fallbacks, and treats an empty variable as unset
 (the workflow exports an unset variable as the empty string; a code door caught
-the version that did not). Every pull request judged is one billed call at that
-tier and effort.
+the version that did not). There is no output-token cap to set: the harness is
+not called with one. **No pull request judged is a billed API call — every one
+draws on your subscription instead**, which means the door and your own sessions
+share one budget: a cap you hit makes the door exit 2 (could not judge) and
+stalls a landing until the window resets. It is not refused.
 
 **7. Delete the `.pem`** — the secrets are now its only lawful home:
 
@@ -165,8 +204,8 @@
 it proves the whole path on platform itself: secrets, installation, workflow,
 posting, **judging**. A REQUEST_CHANGES from the door is a refusal to cure like
 any other, and it counts as a verdict; a COMMENT does not — it is what the door
-posts when it could not judge (exit 2: a model call that failed, a diff over the
-cap), and the flip's pre-flight refuses on it, because a door that cannot judge
+posts when it could not judge (exit 2: a harness call that failed, a usage cap on
+the subscription, a diff over the cap), and the flip's pre-flight refuses on it, because a door that cannot judge
 would make `main` unmergeable the moment the rule is on.
 Before step 9 the campaign's own merge conditions must already read the reviews
 rule from the protection rather than demanding `reviews=0` — that is the landing
````

### 8.6 `build/identity/prove-on-throwaway.sh`

````diff
--- /Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-before/prove-on-throwaway.sh	2026-09-10 03:38:02
+++ /Users/deepankerseth/Work/libration-campaign/build/identity/prove-on-throwaway.sh	2026-09-10 05:24:59
@@ -23,18 +23,21 @@
 #      judgement. Does `reviewDecision` read APPROVED under
 #      required_approving_review_count: 1, and does PR B then merge on it?
 # The marker is written only when Q1 is APPROVED and merged AND Q2 either posted
-# a review by the App or was deferred to platform (no model key in the proving
-# shell). rollback-protection.sh is exercised here before it is
+# a review by the App or was deferred to platform (no CLAUDE_CODE_OAUTH_TOKEN in
+# the proving shell). rollback-protection.sh is exercised here before it is
 # trusted on platform. The throwaway is deleted on every exit path unless
 # --keep; that needs the token's delete_repo scope, checked before anything is
 # created. No secret value is ever printed; the record written beside this
 # script (proof-run-<utc>.txt) carries names, states and numbers only.
 #
-# Usage:  export DOOR_APP_ID=…  DOOR_APP_PRIVATE_KEY_FILE=…  [ANTHROPIC_API_KEY=…]
+# Usage:  export DOOR_APP_ID=…  DOOR_APP_PRIVATE_KEY_FILE=…  [CLAUDE_CODE_OAUTH_TOKEN=…]
 #         bash prove-on-throwaway.sh [--keep]
-#   (the model key is OPTIONAL: absent, Q2 is deferred to platform — see below)
-#   (export first — never write a key on a command line; read the Anthropic key
-#    with `read -rs ANTHROPIC_API_KEY` so it never enters shell history)
+#   (the harness's credential is OPTIONAL: absent, Q2 is deferred to platform —
+#    see below. The door judges through Claude Code on the founder's
+#    subscription, so the credential is the token `claude setup-token` mints,
+#    never an API key)
+#   (export first — never write a credential on a command line; read the token
+#    with `read -rs CLAUDE_CODE_OAUTH_TOKEN` so it never enters shell history)
 set -euo pipefail
 ORG=librationhq; NAME=door-identity-proof; REPO="$ORG/$NAME"
 HERE="$(cd "$(dirname "$0")" && pwd)"
@@ -44,11 +47,12 @@
 exec > >(tee -a "$RECORD") 2>&1
 : "${DOOR_APP_ID:?export DOOR_APP_ID}"
 : "${DOOR_APP_PRIVATE_KEY_FILE:?export DOOR_APP_PRIVATE_KEY_FILE}"
-# The model key is OPTIONAL here. Without it Q2 (the landed door judging on the
-# throwaway) is DEFERRED to platform, where flip-protection.sh's pre-flight #4
-# demands a verdict by the App before the flip — the same fact, proven on the
-# repository that matters. Q1 (the mechanics) needs only the App's own token.
-Q2_MODE=$([ -n "${ANTHROPIC_API_KEY:-}" ] && echo throwaway || echo deferred)
+# The harness's credential is OPTIONAL here. Without it Q2 (the landed door
+# judging on the throwaway) is DEFERRED to platform, where flip-protection.sh's
+# pre-flight #4 demands a verdict by the App before the flip — the same fact,
+# proven on the repository that matters. Q1 (the mechanics) needs only the App's
+# own token.
+Q2_MODE=$([ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && echo throwaway || echo deferred)
 say() { printf '%s\n' "$*"; }
 refuse() { say "REFUSE: $*"; exit 1; }
 wait_run() {  # wait_run <workflow> <branch> <tries> <sleep>  → prints status/conclusion
@@ -129,7 +133,7 @@
 printf '%s' "$DOOR_APP_ID" | gh secret set DOOR_APP_ID --repo "$REPO"
 gh secret set DOOR_APP_PRIVATE_KEY --repo "$REPO" < "$DOOR_APP_PRIVATE_KEY_FILE"
 if [ "$Q2_MODE" = throwaway ]; then
-  printf '%s' "$ANTHROPIC_API_KEY" | gh secret set ANTHROPIC_API_KEY --repo "$REPO"
+  printf '%s' "$CLAUDE_CODE_OAUTH_TOKEN" | gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo "$REPO"
 fi
 say "   set: $(gh secret list --repo "$REPO" | awk '{print $1}' | sort | tr '\n' ' ')"
 if [ "$sel" != "all" ]; then
@@ -162,7 +166,7 @@
 DOOR_REVIEWS=$(app_reviews "$NA")
 say "   reviews by the App on A: $DOOR_REVIEWS"
 else
-say "== 4 · Q2 DEFERRED — no model key in this shell; the landed door's judging is proven on platform by flip-protection.sh's pre-flight #4 (a verdict by the App on a platform pull request), not here =="
+say "== 4 · Q2 DEFERRED — no CLAUDE_CODE_OAUTH_TOKEN in this shell; the landed door's judging is proven on platform by flip-protection.sh's pre-flight #4 (a verdict by the App on a platform pull request), not here =="
 NA=none; stA="not run (deferred)"; DOOR_REVIEWS=deferred
 fi
 
@@ -215,7 +219,7 @@
     say "repo $REPO — PR A #$NA (the door), PR B #$NB (the mechanics)"
     say "Q1 reviewDecision=APPROVED merged=MERGED — proof.yml posted the App's APPROVE on B with no judgement; the rule was satisfied and B merged on it"
     if [ "$DOOR_REVIEWS" = deferred ]; then
-      say "Q2 DEFERRED to platform: no model key in the proving shell; flip-protection.sh's pre-flight #4 requires a verdict by the App on a platform pull request before the flip"
+      say "Q2 DEFERRED to platform: no CLAUDE_CODE_OAUTH_TOKEN in the proving shell; flip-protection.sh's pre-flight #4 requires a verdict by the App on a platform pull request before the flip"
     else
       say "Q2 door run on A: $stA — reviews by the App on A: $DOOR_REVIEWS"
     fi
````

---

## 9. EVERY FILE I CHANGED

| # | path | sha256 BEFORE | sha256 AFTER |
|---|---|---|---|
| 1 | `build/model/pkg/tools/door.py` *(staged; "before" is `main` 7f6ec4f's copy)* | `8f514f93f4fd481efb563f0b62ba422856568f6900739f44e92af105f8a607c6` | `75ac44acefe7f0ea4aa8d66de7e274848d938a0c229c6eda527c926e4b0dd4e0` |
| 2 | `build/model/pkg/.github/workflows/door.yml` *(staged; "before" is `main`'s copy)* | `35aaef81f9ce06f728269d0941f4a35a300aa4bce242d686ab74b5c0500151dc` | `41eea927f373fd780f79116af611d37ffeb9059f2bc3dab1faf2c20f35235c26` |
| 3 | `build/model/pkg/packages/spine/tests/test_door_verdict.py` *(staged; "before" is `main`'s copy)* | `f200538a08379c0c5919e1dc410df2ba9de08f1292897b173346a25ab2f1238e` | `6d6e0fcd257849ddb11202dd6928088873a39234344accf649208d567f42b87b` |
| 4 | `build/identity/flip-protection.sh` *(edited in place)* | `76af793e29e49cc0f0ae8a5ae9d851300b30d2b3ead1623eba8f20a528a736f9` | `79b6e6a5c509f74eef6097ac70ece37495cc9f2e42409c80395bef48844900bf` |
| 5 | `build/identity/RUNBOOK.md` *(edited in place)* | `3247fb31cc6207a03da612c7ef51e55a4646b3ee3dee5ca07c6a1e582ed54116` | `8adc52807b259f6677a64ef74874a71896778a2a9aa729e74dd7caf90d37b013` |
| 6 | `build/identity/prove-on-throwaway.sh` *(edited in place)* | `aea4a1631aa2129cf46aa5732d7f0edb8b6b78f69019dad2517676c01cbf910d` | `094eaf3d716f8f40e216ec7496aa2358bc236bca921a4dbbe9592efd56d8c943` |

**Six files. Nothing else was written.** The staged files 1–3 were also copied
into `build/model/pkg/`; `cmp` confirms each is byte-identical to the clone's
copy that the tests ran against. The package's other two files —
`pkg/evidence/doors/records-door-142.md` and
`pkg/evidence/doors/banner-door-ceremony.md`, the carried ceremony door reports —
were not touched. Nothing under `build/banner-*`, `build/fill-*`,
`build/free-tree-window-*`, `build/model/briefs/` or the doors' reports was
opened for writing.

### The claims in this report, and the commands behind them

| # | claim | command | value |
|---|---|---|---|
| B1 | The founder's checkout is untouched. | `cd "…/Libration AI Platform" && git status --porcelain \| wc -l` and `git rev-parse HEAD` | **0** and `7f6ec4fc6a57fb3a4793d82e0312e3a42ae55699` |
| B2 | 22 tests on `main`, 32 after. | `SPINE_TEST_WORKER=737 python3 -m unittest packages.spine.tests.test_door_verdict` in the clone, before and after | **Ran 22 … OK** / **Ran 32 … OK** |
| B3 | 597 insertions, 193 deletions, 3 files. | `git diff --stat` in the clone | as quoted in the header |
| B4 | The four kept `door.yml` steps are byte-for-byte `main`'s. | block extraction of each step from `git show main:.github/workflows/door.yml` and from the staged file, compared as strings | **SAME** for artifact, mint, post, green-only-on-SAFE (and for checkout+setup-python) |
| B5 | The YAML is valid and its shape is what this report says. | `ruby -ryaml -e 'YAML.load_file(ARGV[0])'` plus key reads | `YAML OK`; `timeout-minutes: 50`; judge env keys `["CLAUDE_CODE_OAUTH_TOKEN","DOOR_MODEL","DOOR_EFFORT","DOOR_HARD_TIMEOUT","BASE_SHA","HEAD_SHA"]`; `permissions {"contents"=>"read"}`; trigger `pull_request` |
| B6 | `ANTHROPIC_API_KEY` survives only where it is being refused. | `grep -n ANTHROPIC_API_KEY .github/workflows/door.yml tools/door.py` | 3 hits: one `door.yml` comment saying it must stay absent, one `door.py` docstring paragraph, one `env.pop(…)` |
| B7 | The installed CLI is 2.1.263 and `--max-turns` is not in its help. | `claude --version`; `claude --help \| grep -c max-turns` | `2.1.263 (Claude Code)`; **0** (but present in the binary's option table — §5) |
| B8 | `DOOR_HARD_TIMEOUT` converts, and empty falls back. | argparse rebuilt with the same `type=float` and default expression | `99.5` → `99.5`; `""` → `2400.0` |
| B9 | No `__pycache__` under `build/` is mine. | `find build -name __pycache__ -newermt "2026-09-10 05:30" \| wc -l` | **0** (three exist, dated 2026-09-05/06 — §6 item 9) |
| B10 | `bash -n` passes on both edited scripts. | `bash -n flip-protection.sh`; `bash -n prove-on-throwaway.sh` | both **OK** |
| B11 | The staged copies are the tested copies. | `cmp -s <clone file> <pkg file>` for each of the three | **identical** ×3 |

### What a banner for this landing may NOT say

That the door has judged anything through the harness (it has not — no model call
was made by this maker; §6 item 6). That the install command works on
`ubuntu-latest` (unverified; §6 item 1). That a `setup-token` token can be
revoked (COULD NOT VERIFY; §6 item 4). That `pull_request_target` is fixed or
that the self-source hole is closed (neither — `door.yml`'s own header says so).
That the secrets exist (the door is still silent until RUNBOOK step 6).

MAKER DONE
