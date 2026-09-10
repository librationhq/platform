# CODE DOOR — "the door judges through the harness" (L4h)

*Independent code door on the L4h package. I made none of this change and I did
not speak with the maker. Written as I went, §4.10: each check was checkpointed
to this file before the next began.*

**Model and effort.** Model `claude-opus-5[1m]` ("Opus 5", 1M context), read from
this session's own system prompt — the only place it is stated to me. **The
effort level is not exposed to me and I do not guess it**; it is whatever the
caller set.

**The tip.** The founder's checkout `/Users/deepankerseth/Work/Libration AI Platform`
is READ-ONLY and was not written. My clone is
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/code-door-harness-clone`, reset to
`main` = `7f6ec4f` (`ceremony: §4.6 reads the reviews rule from the protection and
names the tenth check run …`), with the package copied over it.

---

## CHECK 1 — nothing else moved

### 1.1 The diff against `main` lists exactly three files

```
$ git -C <clone> diff --stat
 .github/workflows/door.yml                | 145 ++++++++---
 packages/spine/tests/test_door_verdict.py | 415 +++++++++++++++++++++++-------
 tools/door.py                             | 230 ++++++++++++-----
 3 files changed, 597 insertions(+), 193 deletions(-)
```

`git status --porcelain` in the clone reads exactly five lines: those three as
`M`, plus the two carried reports as `??`:

```
 M .github/workflows/door.yml
 M packages/spine/tests/test_door_verdict.py
 M tools/door.py
?? evidence/doors/banner-door-ceremony.md
?? evidence/doors/records-door-142.md
```

`git ls-files --others --exclude-standard` lists those two and nothing else. So
the package is three EDITS and two ADDS, and the 597/193 figure the maker's
header states is the measurement, not a claim. **HOLDS.**

### 1.2 The two carried reports are `cmp`-identical

```
$ cmp pkg/evidence/doors/banner-door-ceremony.md build/ceremony/doors/banner-door-ceremony.md  → IDENTICAL
$ cmp pkg/evidence/doors/records-door-142.md      build/ceremony/doors/records-door-142.md      → IDENTICAL
```

Their last lines are `BANNER SAFE` and `RECORDS SAFE`. Not mine to judge further.
**HOLDS.**

### 1.3 The three campaign scripts, each against its "before" copy

`diff -u` against `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-maker-before/`
reproduces the maker's §8.4–§8.6 diffs exactly — 1 hunk in `flip-protection.sh`,
5 in `RUNBOOK.md`, 5 in `prove-on-throwaway.sh`. I diffed each myself; every hunk
is a re-pointing of the credential name and the sentences that describe it.

`bash -n` on both scripts: **OK** and **OK**.

**The one hunk that is more than prose, judged.** In `prove-on-throwaway.sh` the
maker renamed the credential inside two *executable* lines, not only in comments:

```sh
Q2_MODE=$([ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && echo throwaway || echo deferred)
...
  printf '%s' "$CLAUDE_CODE_OAUTH_TOKEN" | gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo "$REPO"
```

**This is the smallest correct change.** The alternative — prose only — leaves
`Q2_MODE` keyed on `ANTHROPIC_API_KEY`, a variable the founder has ruled will
never exist, so `Q2_MODE` would be `deferred` on every run *while the record it
writes says the reason is a missing `CLAUDE_CODE_OAUTH_TOKEN`*; and the throwaway
branch would set the wrong secret name, so the landed `door.yml`'s
`DOOR_CONFIGURED` (which now names `CLAUDE_CODE_OAUTH_TOKEN`) would read false and
Q2 could never be answered on the throwaway at all. Renaming only the prose would
make the script's own marker false — which is the thing this campaign refuses.
The control flow, the two questions, the marker's conditions and every refusal
are unchanged; I compared them line by line in the `diff -u`. **HOLDS.**

### 1.4 What the three scripts still say that is now false — one finding

`build/identity/prove-on-throwaway.sh`, in the header comment describing Q2:

```
#      is. One billed model call. PR A is never merged.
```

Under ruling 10 there is no billed model call anywhere in this design; a Q2 run
on the throwaway is a judgement drawn from the founder's subscription. The maker
re-based the *same* sentence where it appears in `RUNBOOK.md`
("one judgement on your subscription, not a billed API call") and left this copy
standing. See ADVISORY A1.

### 1.5 The two retired claim strings

I scanned every file in `build/model/pkg/` for both strings of the `stale` tuple
in `packages/spine/tests/test_corpus.py`: **0 hits**. (Neither is quoted here.)

### 1.6 `__pycache__`

`find /Users/deepankerseth/Work/libration-campaign/build -name __pycache__` —
recorded and re-measured at the close of this report (§CLOSE). Every test I ran
ran in the clone.

**CHECK 1: HOLDS.** One advisory (A1).

---

## CHECK 2 — the mechanism is the spec, and the spec is the verified fact

### 2.1 Every argv item, against DESIGN §5A and against the research

DESIGN §5A, verbatim:

> `claude -p --model $DOOR_MODEL --effort $DOOR_EFFORT --tools "" --max-turns 1
> --output-format json --no-session-persistence --setting-sources user
> --strict-mcp-config --system-prompt <system>` with the user turn on stdin

The staged `call_harness` (`tools/door.py`):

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

and `p = subprocess.run(argv, input=user, cwd=cwd, env=env, timeout=hard_timeout, capture_output=True, text=True)`.

**Item for item, and nothing else in the list.** Ten flags, the same ten, in the
same order, with the user turn on stdin (`input=user`). I enumerated the argv
myself: it is 15 elements, and every one is accounted for by the design's
sentence. There is no eleventh flag.

Where each rests on a harness fact, the VERIFIED quote:

| in the code | the verified quote, and where |
|---|---|
| `-p` | "To run Claude Code in non-interactive mode, pass `-p` with your prompt and the CLI options you need" — research Q4, https://code.claude.com/docs/en/headless |
| `"--model", model` | "`--model` \| Sets the model for the current session with a model alias such as `sonnet`, `opus`, `haiku`, or `fable`, or a model's full name." — research Q4, cli-reference; **I re-fetched the page today and it still reads that way** |
| `"--effort", effort` | "`--effort` \| Set the effort level for the current session. Options: `low`, `medium`, `high`, `xhigh`, `max`, or `ultracode`." — research Q4, cli-reference; re-fetched today, unchanged |
| `"--tools", ""` | "`--tools <tools...>` — … Use \"\" to disable all tools" — the INSTALLED binary's `--help` (maker §5). The cli-reference table row for `--tools` did not come back in my own re-fetch; see A4 |
| `"--max-turns", "1"` | "`--max-turns` \| Limit the number of agentic turns (print mode only). **Exits with an error when the limit is reached.** No limit by default." — research Q4 and my own re-fetch of the cli-reference today (§2.2) |
| `"--output-format", "json"` | "`json`: structured JSON with result, session ID, and metadata … with the text result in the `result` field" — research Q4, headless |
| `--no-session-persistence` | "Disable session persistence so sessions are not saved to disk and cannot be resumed. Print mode only." — my re-fetch of cli-reference today |
| `--setting-sources user` | "Comma-separated list of setting sources to load (`user`, `project`, `local`)" — my re-fetch of cli-reference today. See A2 for the hedge the research attached to what this *closes* |
| `--strict-mcp-config` | "Only use MCP servers from `--mcp-config`, ignoring all other MCP configurations" — my re-fetch of cli-reference today (`--mcp-config` is not passed, so the set is empty) |
| `--system-prompt` | "Replace the entire system prompt with custom text" — my re-fetch of cli-reference today |
| **NOT `--bare`** | "Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`." and "In bare mode, Claude Code never reads OAuth credentials or the system keychain." — research Q4, authentication + headless |

**`--bare` appears nowhere in the staged `door.py` except in the docstring
paragraph that forbids it**, and a witness fails the moment it is added (§4).

### 2.2 `--max-turns` — is the evidence proof of acceptance?

The maker's §5 and §6 item 7 call his own two probes INCONCLUSIVE and rest
acceptance on the docs plus the binary's option table. **My reading is that the
evidence available is stronger than that, and I say so as an advisory in the
maker's favour, not as a ground.**

1. **The flag is documented, and I re-fetched the page today** (2026-09-10),
   https://code.claude.com/docs/en/cli-reference: "`--max-turns` | Limit the
   number of agentic turns (print mode only). Exits with an error when the limit
   is reached. No limit by default."
2. **An unknown flag is documented to error before the run**, research Q4 quoting
   https://code.claude.com/docs/en/headless: *"If you pass an invalid flag, Claude
   Code reports the error to stderr before the run starts."*
3. **Three runs on this machine passed it and exited 0 with a result.** I read
   all three JSONs myself:
   `…/tmp/probe-fable-max2.json`, `…/tmp/probe-flags.json` and
   `…/tmp/harness-probe-clone/verdict.json` each carry
   `type: result`, `subtype: success`, `is_error: false`, `stop_reason: end_turn`,
   `modelUsage` keyed `claude-fable-5-1`, and a non-empty string `result` (4, 4
   and 11,441 bytes; the third ends `RECORDS SAFE`).

Taken together (2) + (3) is **proof that the 2.1.263 binary did not reject
`--max-turns`** — a rejected flag would have errored before the run and no result
would exist. It is *not* proof the flag was honoured, because a silently-ignored
flag and an honoured one both produce a result. But the third JSON carries
`"num_turns": 1` — I read that key myself — which is the run reporting that it
took exactly one turn. **And the assumption the code actually makes is the weak
one:** with `--tools ""` the judge has nothing to call, so one turn is the whole
answer; `--max-turns 1` is a belt, not the mechanism. The documented failure mode
("exits with an error when the limit is reached") maps to a non-zero exit, which
`door.py` sends to exit 2 — never to an APPROVE. I cannot falsify the maker's
narrower statement, and I do not; I record that the evidence goes further than
he claimed. **ADVISORY A3.**

### 2.3 The environment rule

DESIGN §5A: "in an environment that carries the token and PATH and NOT
`ANTHROPIC_API_KEY` or `CLAUDECODE`."

```python
    token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN", "").strip()
    ...
    env = dict(os.environ)
    env["CLAUDE_CODE_OAUTH_TOKEN"] = token
    env.pop("ANTHROPIC_API_KEY", None)   # in `-p` a key always outranks the token
    env.pop("CLAUDECODE", None)          # never inherit an enclosing harness session
```

Both required removals are made; the token is carried; PATH (and everything else
the parent holds) is inherited. Verified quote behind the first pop, research Q4:
*"`ANTHROPIC_API_KEY` environment variable … In non-interactive mode (`-p`), the
key is always used when present."* The `CLAUDECODE` pop is ordered by DESIGN §5A;
the docstring's *explanation* of what `CLAUDECODE` means is not sourced to any
fetched page — see A5.

`grep -n ANTHROPIC_API_KEY` over both staged files returns **three** hits and I
read each: one `door.yml` comment saying it must stay absent, one `door.py`
docstring paragraph, one `env.pop`. It is nowhere as a value or an `env:` key.

### 2.4 The cwd rule, and the declared deviation (a)

```python
    cwd = tempfile.mkdtemp(prefix="door-")
```

Exactly DESIGN §5A's "run from a fresh temporary directory (never the checkout)".
The maker declares that the directory is never removed, on purpose, because
`TemporaryDirectory`'s cleanup can raise and would turn a successful judgement
into an exit 2. **I judge that reasoning correct and the deviation acceptable:**
`TemporaryDirectory.__exit__` calls `shutil.rmtree`, which raises on a
`PermissionError` or an `OSError` — and the exception would be raised *after*
`text, meta` were computed but before `main` left its `try:`, so `main`'s
`except Exception` would convert a real verdict into "could not judge". That is
the one direction a door must not fail in. The cost is one empty directory per
judgement on an ephemeral runner. **Not a defect.**

### 2.5 The exit mapping — every failure path traced to 2

`exit_code` is unchanged from `main`: `return EXIT.get(verdict, COULD_NOT_JUDGE)`
with `EXIT = {"SAFE": 0, "REFUSED": 1}` and `COULD_NOT_JUDGE = 2`. In `main`, the
whole judging body sits inside one `try:` whose two handlers both `return
could_not_judge(...)`, and `could_not_judge` ends `return exit_code(None)` → 2.
I traced each path the brief names:

| path | line in `door.py` | reaches |
|---|---|---|
| missing token | `if not token: raise CouldNotJudge("CLAUDE_CODE_OAUTH_TOKEN is not set, or is empty; …")` | 2 |
| blank token | same line — `.strip()` makes `"   \n"` falsy | 2 |
| exit 4 | `if p.returncode == HARNESS_USAGE_CAP_EXIT:` → `raise CouldNotJudge("the harness reports a usage cap (exit %d) …")` | 2 |
| any other non-zero exit | `if p.returncode != 0:` → `raise CouldNotJudge("the harness exited %d: %s" …)` | 2 |
| `TimeoutExpired` | `except subprocess.TimeoutExpired: raise CouldNotJudge("the harness did not answer within the %s-second hard timeout …")` | 2 |
| malformed JSON | `except ValueError as e: raise CouldNotJudge("the harness's JSON did not parse (%s); …")` | 2 |
| JSON not an object | `if not isinstance(payload, dict): raise CouldNotJudge("the harness's JSON was %s, not an object" …)` | 2 |
| `is_error` | `if payload.get("is_error"): raise CouldNotJudge("the harness returned an error result: %s" …)` | 2 |
| non-string `result` | `if not isinstance(text, str): raise CouldNotJudge("the harness's JSON carried no string \`result\` (it carried %s)" …)` | 2 |
| a last line that is neither verdict | `if code == COULD_NOT_JUDGE: return could_not_judge("the reply's last line was not RECORDS SAFE or RECORDS REFUSED")` | 2 |
| **an exception in the meta construction** | the meta line is built INSIDE `call_harness`, which is called inside `main`'s `try:`; `except Exception as e: return could_not_judge("unexpected %s: %s" …)` | 2 |

**The meta construction, specifically.** `sum(int(usage.get(k) or 0) …)` raises
`AttributeError` if `usage` is a list, `ValueError`/`TypeError` on a non-numeric
counter; `", ".join(payload.get("modelUsage") or {})` raises `TypeError` on a
list of non-strings; `payload["version"]` is guarded by `payload.get("version")`
in the same conditional expression, so it cannot `KeyError`. **Every one of those
lands in `main`'s catch-all and returns 2.** I confirmed by reading that
`call_harness(...)` is the last statement before `report = …` inside the `try:`.

**Nothing can escape as 1 or 0.** `parse_verdict` and `exit_code` sit *after* the
`try:`, and neither can raise on a value `call_harness` guaranteed to be `str`.
The module's last wall catches `BaseException` and exits 2, re-raising only
`SystemExit`. **Measured, not assumed**: a non-numeric `DOOR_HARD_TIMEOUT` exits
**2** (argparse's own error status, which happens to equal `COULD_NOT_JUDGE`) —
`DOOR_HARD_TIMEOUT=abc` → `door.py: error: argument --hard-timeout: invalid float
value: 'abc'`, exit 2, no report written; `door.yml` has a fallback body for a
missing report, so it posts a COMMENT. `''` → 2400.0, `99.5` → 99.5, `0` → 0.0
(which raises `TimeoutExpired` immediately → 2). I ran all four.

### 2.6 The token can never reach stdout, the transcript or the report

* **It is not in argv.** The token is placed in `env`, never on the command line.
  The program never prints `argv` (I grepped: there is no `print` of `argv` and
  no logging module at all).
* **It is not in the transcript.** The transcript is `head_line` + the model/effort
  line + the system turn + the user turn. Both turns are built by `build_brief`
  from `git` output and the rubric file; no environment value enters them.
* **It is not in the report.** The report is `head_line` + `meta` + the model's
  text. `meta` is built from `payload`'s own fields.
* **The one path that carries child output outward** is
  `detail = (p.stderr.strip() or p.stdout.strip())[:300]` on a non-zero exit, and
  the unparseable-JSON path's `p.stdout.strip()[:300]`. **What does the CLI print
  on auth failure?** Research Q4 quotes the answer twice, and neither form echoes
  a credential: headless — *"When a failure happens inside the run, such as
  missing authentication, Claude Code prints the failure as the result on
  stdout"* (i.e. exit 0 with `is_error`, which `door.py` sends to exit 2 before
  any of this text is read); errors — the auth strings are *"Invalid API key ·
  Please run /login"*, *"Login expired · Please run /login"*, *"OAuth token
  revoked"*, *"OAuth token has expired"*. **None contains the credential.** The
  300-character cap is therefore a bound on a future harness's behaviour, not a
  cure for a known leak, and the code's own comment says exactly that.
* **The missing-token report names the VARIABLE, not a value** — the one thing
  about a credential a public review body may carry.
* **Witnessed**: `test_the_token_is_in_neither_output_nor_either_stream` asserts a
  stand-in token is absent from stdout, stderr, the report *and* the transcript.

I could construct no path by which the value reaches an output. **HOLDS.**

### 2.7 What is in the code that the design does not say

| in the code, not in DESIGN §5A | judgement |
|---|---|
| `HARD_TIMEOUT_DEFAULT = 2400.0` | The design names `DOOR_HARD_TIMEOUT` and a `timeout-minutes` but no number. 2400 s is 3.4× the one measured real judgement (697 s wall on a 224,430-byte brief, `research/live-judgement.md`). Grounded, and the comment carries the ground. **Fine.** |
| `HARNESS_USAGE_CAP_EXIT = 4` | The design says "Exit 4"; the constant names it once and the comment cites https://code.claude.com/docs/en/errors. **Fine.** |
| the three-counter `tokens_in` sum (declared deviation (c)) | See §2.8. **Fine and necessary.** |
| `env["CLAUDE_CODE_OAUTH_TOKEN"] = token` re-writing the STRIPPED value | An improvement the design does not ask for: a secret with trailing whitespace reaches the child clean. **Fine**, but it is not witnessed — see A6. |
| `served = ", ".join(payload.get("modelUsage") or {}) or model` | The design says "the JSON's `modelUsage` names what actually served, and the report records it". This is that, with the requested name as a last resort. **Fine.** |
| `head = "claude %s" % payload["version"] if payload.get("version") else "claude"` | Honest: no fetched page documents a `version` key. **I confirmed on all three real JSONs on this machine that there is no `version` key**, so in practice the meta line will read `_harness: claude; …`. Uninformative but never invented; the version is printed by the install step. **Fine** — see A7. |
| `MAX_DIFF_BYTES = 800_000`, `build_brief`, `rubric`, `parse_verdict`, `exit_code`, `could_not_judge`, `--dry-run`, `--pr-body-file`, the `__main__` wall | **unchanged from `main`** — I confirmed from `git diff -U2 -- tools/door.py`, which shows no hunk touching any of them. Not this landing's to judge. |

### 2.8 The meta line and declared deviation (c)

`tokens_in = sum(int(usage.get(k) or 0) for k in ("input_tokens",
"cache_creation_input_tokens", "cache_read_input_tokens"))`.

**Necessary, and I verified the ground myself rather than from the report.** I
read `…/tmp/harness-probe-clone/verdict.json` directly:

```
usage {"input_tokens": 2, "cache_creation_input_tokens": 115726,
       "cache_read_input_tokens": 0, "output_tokens": 58341, …}
```

`input_tokens` alone is **2** on a 224,430-byte brief. A meta line printing
"tokens in/out: 2/58341" would read as a door that never saw the diff. The sum is
115,728, which is what the witness drives and asserts. **Correct.**

`total_cost_usd` is labelled in the report text as "notional API cost as the
harness reports it", matching the cost-tracking page's own warning that these are
"client-side estimates, not authoritative billing data" — and on this route
nothing is billed per token at all. **Not softened.**

### 2.9 The module docstring — does it say what the door is now, without claiming more?

It does, with two places where it is firmer than the research (A2, A5) and one
place where the research is firmer than it (A3). Its four load-bearing claims —
that the judging call is `claude -p` on `CLAUDE_CODE_OAUTH_TOKEN`; that a usage
cap is exit 4 mapped to "could not judge"; that `fable`/`max` are fallbacks the
repository variables re-point; that what served is read back from `modelUsage` —
are each carried by a VERIFIED quote in `research/claude-code-github.md`. It does
**not** claim the door has judged anything through the harness, does **not**
claim a token can be revoked, and does **not** claim the self-source hole is
closed.

**CHECK 2: HOLDS.** No defects. Advisories A2–A7.

### 2.10 One thing the design assumes that no fetched page states outright

DESIGN §5A puts "the user turn on stdin". No page I fetched says in so many words
that `claude -p` with no positional prompt reads the prompt from standard input.
What is documented is adjacent: headless — *"Piped stdin is capped at 10MB. If you
exceed the cap, Claude Code exits with a clear error and a non-zero status"* —
which presupposes a piped prompt. And it is **proved on this machine**: the live
judgement ran `claude -p … --system-prompt "$(cat sys.txt)" < user.txt` and
returned an 11,441-byte report. The cap is not reachable here: `MAX_DIFF_BYTES` is
800,000 and the rest of the brief is small, so the user turn cannot approach 10 MB
— and if it ever did, the non-zero exit maps to 2. Recorded, not a finding.

---

## CHECK 3 — the workflow

Validator, since PyYAML is absent:
`ruby -ryaml -e 'YAML.load_file(ARGV[0])'` → **YAML OK**. I then read the parsed
tree rather than the text.

### 3.1 `DOOR_CONFIGURED` names exactly the three secrets

```
DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.CLAUDE_CODE_OAUTH_TOKEN != '' }}
```

Three secrets, all three non-empty, exactly the three DESIGN §5A names. Parsed
back out of the YAML, not read off the page. **HOLDS.**

### 3.2 The Judge step's env

Parsed: `["CLAUDE_CODE_OAUTH_TOKEN", "DOOR_MODEL", "DOOR_EFFORT",
"DOOR_HARD_TIMEOUT", "BASE_SHA", "HEAD_SHA"]`. The token, the three `DOOR_*`
variables, and the two shas `main` already carried. **`ANTHROPIC_API_KEY` is not
an `env:` key in any step of this file** — `grep -n ANTHROPIC_API_KEY
.github/workflows/door.yml` returns exactly one hit, and it is the comment
saying it must stay absent. **HOLDS.**

Every step's env, parsed, for the record:

```
Say so when the door is not yet configured   env=[]
actions/checkout@v4                          env=[]
actions/setup-python@v5                      env=[]
Install the harness                          env=["HARNESS_VERSION"]
Write the pull request body for the brief    env=["PR_BODY"]
Judge                                        env=["CLAUDE_CODE_OAUTH_TOKEN","DOOR_MODEL","DOOR_EFFORT","DOOR_HARD_TIMEOUT","BASE_SHA","HEAD_SHA"]
Keep the transcript and the report …         env=[]
Mint the door's token                        env=[]
Post the verdict as the door's review        env=["GH_TOKEN","CODE","REPO","PR"]
The job is green only on SAFE                env=["CODE"]
```

The token is on exactly one step. It is never on the posting step, which is the
step that talks to GitHub.

### 3.3 The install step, re-verified against the live page today

I re-fetched **https://code.claude.com/docs/en/setup** myself on 2026-09-10. The
page carries, under "Advanced installation options" → "Install a specific
version", verbatim:

> To install a specific version number:
> ```bash
> curl -fsSL https://claude.ai/install.sh | bash -s 2.1.89
> ```
> To confirm which version installed, run `claude --version`: the command prints
> the exact version you passed, such as `2.1.89 (Claude Code)`.

and, under "Auto-updates":

> On macOS and Linux, the native installer manages the launcher at
> `~/.local/bin/claude` as a symlink into `~/.local/share/claude/versions/`.

The maker's §2 quotes and the YAML comment reproduce these **verbatim** — I
compared the strings programmatically after flattening the comment markers, and
all three match. The step's own command is that form with the version
substituted:

```yaml
        env:
          HARNESS_VERSION: ${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}
        run: |
          curl -fsSL https://claude.ai/install.sh | bash -s "$HARNESS_VERSION"
          echo "$HOME/.local/bin" >> "$GITHUB_PATH"
          "$HOME/.local/bin/claude" --version
```

The launcher is invoked by **absolute path** on the third line, not through
`$GITHUB_PATH` — correct, because `GITHUB_PATH` takes effect only in *subsequent*
steps, and the Judge step (which spawns `claude` from `PATH`) is a subsequent
step. **HOLDS**, with A8 and A9 on the two things about it that are not proved.

`2.1.263` ≥ the `2.1.255` floor research Q5 quotes for Fable 5.1, and is the
version the three probe JSONs on this machine were produced by. What is NOT
verified — and the maker says so in §6 item 1 — is that this command succeeds on
`ubuntu-latest`, that 2.1.263 is still served, and that the launcher lands there.
I cannot verify it either. **The first `pull_request` run is the experiment**, and
the failure direction is safe (§3.6).

### 3.4 `timeout-minutes` exceeds the hard timeout

Parsed: `timeout-minutes = 50`. `door.py`'s `HARD_TIMEOUT_DEFAULT = 2400.0` = 40
minutes. 50 > 40, with ten minutes for checkout, Python and the install.
**HOLDS.** The comment states the invariant and names the one way it can be
broken (`vars.DOOR_HARD_TIMEOUT` raised without raising this); if that happened,
the job's wall fires first and the job dies red with nothing posted — again the
safe direction.

### 3.5 The mint / post / green steps are unchanged from `main`

Measured, not by block extraction but by the diff's own extent: `git diff --
.github/workflows/door.yml` in my clone produces its **last hunk at the Judge
step's `run: |` line**. Everything from "Keep the transcript and the report
whatever happens" onward — the artifact step, "Mint the door's token", "Post the
verdict as the door's review", and "The job is green only on SAFE" — produces no
hunk at all, which is byte identity. `permissions: contents: read`, the
`pull_request` trigger and its four types, the concurrency group, the
`draft == false` guard and `name: the door (libration-door)` are likewise
unhunked. **HOLDS.**

Two references changed where they had gone stale, and both are now true:

* header, "Once branch protection requires one approving review (RUNBOOK.md
  **step 9**)" — was `step 8` on `main`. The **before**-copy of the RUNBOOK
  already numbered `**9. Flip \`platform\`.**` as the flip; `main`'s `step 8` was
  stale before this landing. Correct now.
* "not configured" message, "**steps 1-6** — the App, its key, and
  `CLAUDE_CODE_OAUTH_TOKEN` from 'claude setup-token'" — was `steps 1-4`. I
  listed the edited RUNBOOK's step headings: 1 create the App, 2 the key,
  3 install, 4 the `delete_repo` scope, 5 the throwaway proof, **6 set the three
  secrets on `platform`**, 7 delete the `.pem`. Steps 1–6 all exist under those
  numbers and 6 is where it becomes configured. Correct. (See A10 on where that
  file lives.)

`door.py`'s missing-token message also says "RUNBOOK step 6" — same step, correct.

### 3.6 A failed install cannot become an approval

I checked this rather than assumed it. If "Install the harness" fails, the Judge
step never sets `code`, so `steps.judge.outputs.code` is the empty string, and
the post step's dispatch is:

```sh
          case "$CODE" in
            0) EVENT=APPROVE ;;
            1) EVENT=REQUEST_CHANGES ;;
            *) EVENT=COMMENT ;;
          esac
```

`""` matches `*` → **COMMENT**, never APPROVE — and "The job is green only on
SAFE" then exits 1. Two independent guards, both pointing the safe way.

### 3.7 The header's "not defended" paragraph against DESIGN §7

DESIGN §7's six propositions, each traced into the header:

| DESIGN §7 says | the header |
|---|---|
| fork pull requests receive no secrets, so the door is silent by construction | carries GitHub's sentence **verbatim** — I compared the strings — with its URL |
| anyone who can push a branch can cause a judgement; a branch that edits `door.yml` can read the token; same class as the App key, now a second credential | present, in those terms |
| the token "can only make model requests… can't establish Remote Control sessions"; it cannot touch GitHub | carries Anthropic's sentence **verbatim**, with its URL |
| its laws are the private key's: minted by his hand, set by his hand, never opened, never printed, never in a transcript | present |
| rotation is "mint again and replace"; **revocation is COULD NOT VERIFY** | present, and explicitly *"whether the old token can be REVOKED is COULD NOT VERIFY — no Anthropic page fetched on 2026-09-10 names a way — so a rotated token is replaced and left to expire, and this comment says so rather than implying a revocation that was not found"* |
| `pull_request_target` changes shape only in degree; the experiment settles it | present, with the reason it is deferred (those triggers attach the check run to the base commit, which §4.5's count reads) |

**Nothing is softened.** Two specific tests of that:

1. Research Q1c also carried a **WebSearch digest** naming a claimed revocation
   workaround at a settings page, explicitly labelled UNVERIFIED. The header does
   **not** repeat it. Omitting an unverified workaround is the correct direction;
   including it would have been the upgrade.
2. The header's added sentence — "THE DEGREE CHANGED with `contents: write`,
   which the founder granted the App on 2026-09-10 (its approval did not count
   without it — measured on a throwaway): a pull request that edits this file can
   then… approve AND merge itself" — I checked against ruling 9's own text in
   `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, which says: *"with
   `contents: write` and `pull_requests: write` such a pull request could write,
   approve and merge itself, and no key need leak for it."* The header states the
   hole at the ruling's own strength, not below it.

**HOLDS.**

**CHECK 3: HOLDS.** No defects. Advisories A8–A10.

---

## CHECK 4 — the witnesses

### 4.1 Green, and the count

```
$ cd <clone with the package applied>
$ SPINE_TEST_WORKER=734 python3 -m unittest packages.spine.tests.test_door_verdict
Ran 32 tests in 11.4s
OK
```

Python 3.14.3 on this machine. No DB suite run; the file starts no container. One
`ResourceWarning: unclosed file … THE_HANDOFF.md` is emitted from `door.py`'s
`rubric()` — pre-existing on `main`, not this landing's.

`grep -c "def test_"`: **22** on `main`, **32** staged. The maker's 22 → 32 is the
measurement.

### 4.2 The mutations — every one turns a NAMED test red

I restored `tools/door.py` from a pristine copy after each and re-ran; the final
`cmp` against the staged file is identical and the suite is green again.

| # | mutation | test that went red |
|---|---|---|
| i | `--bare` inserted into `argv` | `test_every_flag_that_closes_a_trap_is_present` |
| ii | `env.pop("ANTHROPIC_API_KEY", None)` deleted | `test_the_key_that_would_outrank_the_token_is_stripped` |
| iii | exit 4 mapped to 1 | `test_a_usage_cap_is_could_not_judge_never_a_refusal` |
| iv | `os.environ.get("DOOR_MODEL") or MODEL_DEFAULT` → `os.environ.get("DOOR_MODEL", MODEL_DEFAULT)`, so an empty variable reaches argv as `""` | `test_an_empty_variable_falls_back_and_never_reaches_argv` **and** `test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too` (2 failures) |
| v | `cwd = tempfile.mkdtemp(prefix="door-")` → `cwd = repo_root()` | `test_the_harness_runs_outside_the_checkout` |

The brief asked for five; I ran six more, because a property with no falsifier is
the defect this check exists to find:

| # | mutation | test that went red |
|---|---|---|
| vi | `--effort` hard-coded to `EFFORT_DEFAULT`, ignoring the variable | `test_the_repository_variables_re_point_model_and_effort` |
| vii | the report written from the transcript (so it carries the brief and the diff) | `test_a_safe_last_line_exits_zero_and_posts_the_findings` |
| viii | the `is_error` check disabled | `test_an_is_error_result_exits_two` |
| ix | `MODEL_DEFAULT = "fable"` → `"claude-fable-5-1"` (a pin) | `test_the_fallbacks_are_the_rule_not_a_pin` |
| x | the missing/blank-token guard removed | `test_an_absent_token_is_exit_two_and_names_the_variable` **and** `test_a_blank_token_is_treated_as_absent` (3 failures, both blanks) |
| xi | `parse_verdict` accepts a last line that merely CONTAINS the verdict | `test_safe_with_a_defect_never_approves` (4 tails) **and** `test_empty_and_json_are_no_verdict` (5 failures) |

### 4.3 The banner's claimable properties, each with its falsifier

| property a banner may claim | falsified by |
|---|---|
| the fallbacks are a rule, not a pin | ix |
| the repository variables re-point model and effort | vi |
| empty means unset | iv |
| the isolation flags are all present and `--bare` is not | i |
| the environment is stripped of the key that would outrank the token | ii |
| the harness runs in a temporary directory, never the checkout | v |
| exit 4 → exit 2, never a refusal | iii |
| a harness error result → exit 2 | viii |
| a missing or blank token → exit 2, naming the variable | x |
| the three verdict outcomes, and "SAFE with a defect" never approving | xi, plus `test_a_refused_last_line_exits_one` and `test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings` |
| the report is what gets posted, never the brief | vii |
| the token reaches no output or stream | `test_the_token_is_in_neither_output_nor_either_stream` |

**Every property on the brief's list has a falsifier. NO DEFECT.**

### 4.4 What the suite does NOT witness — said, not claimed

The staged docstring names this itself and I confirmed it: of the fifteen
`could_not_judge` sites, the file drives nine. **Not driven**: an unreadable
rubric file, `TimeoutExpired`, a non-4 non-zero exit, unparseable JSON, a
non-object JSON, and a non-string `result`. I traced all six by reading (§2.5)
and each raises `CouldNotJudge` inside `main`'s `try:`; none can reach 0 or 1.
A banner may say those paths are *traced*, not that they are *witnessed*.

Also unwitnessed: that the token is passed to the child **stripped** (A6), and
that the effort actually served matches the effort requested (A11).

**CHECK 4: HOLDS.** No defects.

---

## THE CROSS-CHECKS

### `exchange/THE_HANDOFF.md` §4.5–§4.7 on `main`

I read all three sections in my clone at `7f6ec4f`.

* **§4.5** names ten check runs, one of them `the door (libration-door)`. The
  staged workflow's job `name:` is still `the door (libration-door)` (line 101),
  it adds no job, and steps are not check runs — the "Install toolchain" step
  became "Install the harness" inside the same job. **Ten stay ten.** No
  contradiction.
* **§4.6** condition 3 requires that every review present is by the App and that
  the door's most recent review is an APPROVE, with a `REQUEST_CHANGES` or
  `COMMENT` as the most recent review a refusal until a later run approves. The
  posting half — which token mints the review, which event each exit code
  becomes, one review per run — is **byte-identical to `main`** (§3.5). No
  contradiction.
* **§4.7**'s six checks are still read from the file at run time by `rubric()`,
  which is unchanged. The brief still tells the judge to mark check 6 NOT
  AVAILABLE and check 2 NOT ESTABLISHED where nothing states a sha — also
  unchanged from `main`. No contradiction.

DESIGN §4's claim that "no sentence of `THE_HANDOFF.md` §4.5–§4.7 … moves" is
true of this package: the package does not touch `THE_HANDOFF.md` at all.

### The ceremony's condition 3

Condition 3 *is* §4.6 item 3, and it holds because the judging half and the
posting half were already separate steps, and only the judging half changed. The
one thing that changed shape for condition 3 is **why** a COMMENT can now appear:
a usage cap on the founder's subscription. That is disclosed — in `door.yml`'s
header ("A USAGE CAP STALLS A LANDING… never a REFUSED"), in `door.py`'s
docstring, and in the RUNBOOK's step 8 edit, which now reads "a COMMENT does not
[count] — it is what the door posts when it could not judge (exit 2: a harness
call that failed, **a usage cap on the subscription**, a diff over the cap)".
**Disclosed, not smuggled.**

### The flip script's verdict selector

`build/identity/flip-protection.sh` pre-flight #4 counts:

```
select(.author.__typename=="Bot" and (.author.login|startswith("libration-door"))
       and (.state=="APPROVED" or .state=="CHANGES_REQUESTED"))
```

The post step maps exit 0 → `APPROVE` (→ state `APPROVED`) and exit 1 →
`REQUEST_CHANGES` (→ `CHANGES_REQUESTED`); everything else → `COMMENT` (→
`COMMENTED`), which the selector excludes. **Consistent**, and the script's own
comment already says a COMMENTED review "proves posting but not judging". The
edited pre-flight #1 now demands `CLAUDE_CODE_OAUTH_TOKEN` in the secret list,
which is exactly the third name in the staged `DOOR_CONFIGURED` — the two would
otherwise disagree about what "configured" means. The `(RUNBOOK step 6)` in its
refusal message is still the step that sets the three secrets. **No
contradiction.**

The consequence the founder should know, stated once: because a usage cap is a
COMMENT and a COMMENT does not count, a capped window at RUNBOOK step 8 leaves
the flip's pre-flight #4 unsatisfied and the campaign waits. That is the ruled
design, and the RUNBOOK now says it.

### `door.py`'s module docstring

It says what the door is now — a subprocess judgement through `claude -p` on the
founder's subscription token, with the model a rule and not a pin, and a usage
cap mapped to "could not judge" — and it claims nothing the research did not
verify, with the two exceptions at A2 and A5 (both firmer-than-the-research
*explanations*, neither load-bearing) and one place (A3) where it is *weaker*
than the evidence. It does not claim a judgement has been made through the
harness, does not claim a token can be revoked, and does not claim the
self-source hole is closed.

---

## FINDINGS

### DEFECTS (blocking): **none**

### ADVISORIES (true-but-improvable; none blocks)

**A1 — a sentence that ruling 10 made false, left standing in an edited file.**
`build/identity/prove-on-throwaway.sh`, header comment describing Q2:

```
#      is. One billed model call. PR A is never merged.
```

There is no billed model call anywhere in this design. The maker re-based the
same sentence where it appears in `RUNBOOK.md` — "one judgement on your
subscription, not a billed API call" — and left this copy. Not blocking: it is a
comment in a campaign script that never lands in `platform`, and the script's
logic and marker text are correct. But a banner may not repeat it, and the next
hand in that file should cure it.

**A2 — `door.py`'s docstring is firmer than the research on what the flags
close.** The docstring says of the hooks trap: *"`--setting-sources user` and
`--strict-mcp-config` close the same door twice."* Research Q7 recorded the
opposite posture on that exact proposition: *"no fetched page documents a flag
that skips project hooks while keeping OAuth auth. COULD NOT VERIFY such a flag
exists."* The cli-reference's own description — "Comma-separated list of setting
sources to load (`user`, `project`, `local`)" — supports the plain reading, and
`research/live-judgement.md` finding 2 records the cure as proved only "on a
one-word prompt from an empty directory", which cannot separate the flag's effect
from the empty directory's. **Why it is not blocking:** the PRIMARY cure is the
fresh temporary `cwd`, which has no `.claude/settings.json` to load at all, and
that one is witnessed (mutation v). The sentence would cost one clause to hedge.

**A3 — the `--max-turns` evidence is stronger than the maker allowed** (§2.2).
Advisory in the maker's favour. A banner may say the flag is documented on the
live CLI reference (re-fetched today), that an invalid flag is documented to error
before the run starts, and that three runs on this machine passed it and returned
results — the third reporting `num_turns: 1`. A banner may **not** say its
enforcement was observed, because a silently-ignored flag and an honoured one
produce the same result.

**A4 — `--tools ""`'s semantics rest on the installed binary, not on a page I
could re-fetch.** The live cli-reference table row for `--tools` did not come back
in my fetch today; the code's assumption rests on the 2.1.263 binary's own `--help`
("Use \"\" to disable all tools", maker §5) and on behaviour in
`research/live-judgement.md` finding 3, where the judge marked §4.7 checks 2 and 6
NOT ESTABLISHED / NOT AVAILABLE — which is a judge that had no tools. Carried,
not upgraded; the maker's §6 item 2 already says so.

**A5 — the `CLAUDECODE` explanation is unsourced.** The docstring's *"it marks a
session already running inside the harness"* is not quoted from any fetched page.
The *removal* is ordered by DESIGN §5A and is harmless in either direction.

**A6 — the token is passed to the child STRIPPED, and nothing witnesses it.**
`env["CLAUDE_CODE_OAUTH_TOKEN"] = token` writes `os.environ.get(...).strip()`, so
a secret with trailing whitespace reaches the harness clean. The fake `claude`
records presence, never value — which is right — so no test distinguishes this
from passing the raw value. Not a property any banner should claim.

**A7 — the meta line's `harness:` field will be bare.** `payload.get("version")`
guards a `version` key, and I confirmed **no `version` key exists** on any of the
three real result JSONs on this machine. In practice the line will read
`_harness: claude; model served: …_`. Honest (nothing is invented) and
uninformative; the version that actually ran is printed by the install step into
the run log, which the header comment already says.

**A8 — `${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}` is valid syntax whose
return-value semantics I could not verify on a live page.** I fetched
https://docs.github.com/en/actions/reference/workflows-and-actions/expressions
today: `||` is in the operator table as "Or", and *"falsy values (`false`, `0`,
`-0`, `\"\"`, `''`, `null`) are coerced to `false`"* is stated — but **the page
does not say what `||` returns**, and the variables reference does not show the
default-value idiom either. The idiom is universal in GitHub Actions and I have
no reason to doubt it; I record only that no fetched page proves it. **The failure
direction is safe:** a wrong version string fails the install step, which skips
the Judge, Mint and Post steps and reds the job, and even if the post step ran,
an empty `$CODE` maps to COMMENT (§3.6).

**A9 — the install pipe has no `pipefail`.** GitHub's default shell for a `run:`
block is `bash -e {0}`, not `bash -eo pipefail`, so `curl -fsSL … | bash -s …`
would not fail the step on a curl error alone. It is caught one line later by
`"$HOME/.local/bin/claude" --version`, which cannot run if nothing installed.
Named so a later hand does not "tidy away" that line as redundant.

**A10 — the "not configured" message points at a file that is not in the judged
repository.** `RUNBOOK.md` lives in the campaign tree, not in `platform`; a reader
of a `platform` run log cannot follow the reference. **Carried unchanged in shape
from `main`** (which said "RUNBOOK.md steps 1-4"), so this landing did not
introduce it, and the maker's numbers are correct.

**A11 — two environment variables that could re-point the judge are not
stripped.** `ANTHROPIC_DEFAULT_FABLE_MODEL` (research Q5: *"Unless you set
`ANTHROPIC_DEFAULT_FABLE_MODEL`, the `fable` alias resolves to Fable 5.1"*) and
`CLAUDE_CODE_EFFORT_LEVEL` (research Q5 lists it in the same "explicit choice"
tier as `--effort`). Neither is set by the Judge step, so **neither is reachable
in the shipped configuration**, and reaching them requires editing `door.yml` —
which already permits worse (editing `door.py`). Asymmetry worth naming: a model
re-point is **recorded** in the report via `modelUsage`; an **effort** re-point
would be silent, because the meta line records the model that served but not the
effort that served.

---

## THE CLOSE

* **Founder's checkout, after this door:** `git status --porcelain | wc -l` → **0**;
  `git rev-parse HEAD` → `7f6ec4fc6a57fb3a4793d82e0312e3a42ae55699`. Never written.
* **`__pycache__` under `build/`:** three directories exist —
  `build/harness/__pycache__`, `build/arch/tools/__pycache__`,
  `build/arch/packages/spine/tests/__pycache__`. `find … -newermt "2026-09-10 05:40"`
  → **0**: **none of them is mine.** Every test I ran ran in the clone. I left them
  as the maker did, and say so rather than delete another hand's directories.
* **My clone**, `…/tmp/code-door-harness-clone`, is left with the package applied
  and `tools/door.py` `cmp`-identical to the staged copy after eleven
  restore-and-rerun cycles.
* **Sealed paths:** I opened none of `sheets/`, `exchange/founder-lane/`,
  `exchange/sealed-lane/`, any `DOSSIER`, `crucible/ANSWERS*`, any `.env`, or
  `~/Work/Libration Docs`. No secret, key, token value or person's data is in this
  report. The two retired claim strings appear nowhere in the package (0 hits) and
  nowhere here.
* **Counts:** **0 defects · 11 advisories.**

### What this door verified, and what it could not

**Verified by measurement here:** the three-file diff and the two `cmp`-identical
carried reports; the three campaign scripts' every hunk against their before
copies and `bash -n` on both scripts; the argv item-for-item against DESIGN §5A;
the environment rule; the temporary cwd; every failure path traced to exit 2;
that no path puts the token in an output; the YAML's validity and its parsed
shape; the install page's three quotes re-fetched from the live page today; the
four kept workflow steps' byte identity with `main`; 22 → 32 tests green; and
eleven mutations each turning a named test red.

**NOT verified, by me or by anyone:** that the install command succeeds on
`ubuntu-latest` and puts the launcher where the docs say; that a `setup-token`
token can be revoked (COULD NOT VERIFY, carried); that a pull-request-triggered
judge is the "ordinary, individual usage" the limits page assumes; that the
2.1.263 binary *honours* `--max-turns` rather than accepting and ignoring it; and
**that this door has ever judged a pull request through the harness in CI** — it
has not, no model call was made by the maker, and every witness in the package
drives a fake `claude`. The first `pull_request` run is the experiment, exactly as
DESIGN §8 orders.

CODE SAFE

---

# ROUND 2 — the `best` delta (2026-09-10)

*Resumed once by the coordinator after my `CODE SAFE` of round 1, to judge one
change: the model fallback `fable` → `best`, made on the banner door's advisory
A4. Same model and effort as the header. Clone reset to `main` (`7f6ec4f`) and
the amended package re-applied. Round 1's findings are untouched by this delta
and still stand.*

## (a) The three package files against their pre-delta copies

`diff -u` against `…/tmp/door.pre-best.py`, `…/tmp/test_door_verdict.pre-best.py`
and `…/tmp/door.pre-best.yml`. **Exactly the hunks named, and nothing else:**

* **`tools/door.py` — 3 hunks.** (1) the docstring's alias sentence now quotes the
  model-config page's definition of `best`; (2) `MODEL_DEFAULT = "fable"` →
  `MODEL_DEFAULT = "best"` with its "THE FALLBACKS, NOT PINS" comment reworded;
  (3) the one-line `served` comment, `fable` → `best`. **No executable line
  changed except `MODEL_DEFAULT`.** I read every `+`/`-` line.
* **`packages/spine/tests/test_door_verdict.py` — 2 hunks.** The fallback
  assertion `("fable", "max")` → `("best", "max")`, and one comment word.
* **`.github/workflows/door.yml` — 1 hunk, one word** in the header comment.

Nothing else in the package moved. `git diff --stat` in the clone still lists
exactly the three files, now **599 insertions / 193 deletions** (`door.py`
230 → 232) — the +2 is the docstring sentence and the constant's comment each
gaining a line. `git status --porcelain` is still those three plus the two
carried reports, which I did not re-`cmp` because nothing touched them.

**YAML re-validated:** `ruby -ryaml -e 'YAML.load_file(ARGV[0])'` → **YAML OK**;
`timeout-minutes = 50` and the Judge step's env keys unchanged
(`["CLAUDE_CODE_OAUTH_TOKEN","DOOR_MODEL","DOOR_EFFORT","DOOR_HARD_TIMEOUT","BASE_SHA","HEAD_SHA"]`).

**Suite:** `SPINE_TEST_WORKER=734 python3 -m unittest
packages.spine.tests.test_door_verdict` → **Ran 32 … OK**, `def test_` = 32.
And the witness tracks the new value, not just the old one: I mutated
`MODEL_DEFAULT` back to `"fable"` and
`test_the_fallbacks_are_the_rule_not_a_pin` went red; restored, green,
`cmp`-identical to the staged file.

## (b) Is `best` the right fallback under ruling 7?

**I re-fetched https://code.claude.com/docs/en/model-config today.** The model
aliases table's `best` row, verbatim from the live page:

> | **`best`** | Uses the model the [`fable` alias resolves to](#fable-alias-resolution) where Fable is available to you, otherwise the same model as `opus` |

and, for the comparison the change turns on:

> | **`fable`** | Uses the [Fable model for your provider](#fable-alias-resolution) for your hardest and longest-running tasks |

**Yes, `best` is the right fallback, and the banner door's A4 was correct.**
Ruling 7 asks for "the most capable model available to the harness … never
hard-coded". `fable` names a family and has no "otherwise" clause: on a plan or
provider where Fable is not available it is a request for something that is not
there. `best` names no family and carries the fallback in its own definition. It
is strictly the less hard-coded of the two and strictly closer to the ruling's
words. Nothing recorded a reason for `fable` over `best`, and there is none.

**Does the docstring claim no more than the page says?** The quoted clause is the
page's own sentence with the link markup stripped — I compared them. Two glosses
around it go a little beyond the page, neither load-bearing: see B1.

## (c) Does anything in the tests still assume `fable`?

`grep -rn fable` over the whole staged package returns **three** hits and I read
each:

* `tools/door.py:29` — inside the verbatim quote of the `best` definition. It
  must stay; it is a quotation.
* `test_door_verdict.py:125` and `:205` — `"modelUsage": {"claude-fable-5-1": …}`
  in the fake harness's default payload and in `_result_json`.

Those two are the name the fake reports as **served**, never as **requested**.
No test asserts that `fable` is asked for; the requested name is asserted only as
`door.MODEL_DEFAULT`, which is now `"best"`. And
`test_the_report_records_the_model_that_actually_served` deliberately drives a
served name (`claude-somefuture-9-9`) that is not any alias, so the read-back
cannot pass by coincidence. **Nothing assumes `fable`.** The two stand-ins are
also now *realistic* rather than arbitrary: `best` really does resolve to
`claude-fable-5-1` on this account — proved in (a2) below.

## (a2) The probe — `research/probe-landed-argv.md`

**It is not a stub.** The file records `MODEL SERVED: \`claude-fable-5-1\`` — a
real `modelUsage` key — with `exit code: 0`, `is_error: False`,
`subtype: success`, `num_turns: 1`, `result: 'PONG'`, 5.8 s.

**Is the derivation sound? Yes, with two limits it states and one it does not.**
I read the script at `…/tmp/probe-landed-argv.py` line by line.

* **It really is the staged program's argv.** The script sha256s the staged
  `tools/door.py`, imports it, and calls its own `call_harness` with
  `model=door.MODEL_DEFAULT`, `effort=door.EFFORT_DEFAULT` under a fake
  `subprocess.run` that records `argv`, `cwd`, `input` and the env's shape. **I
  measured the sha myself**: `shasum -a 256` of the staged file is
  `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`, which is
  the sha the record states, character for character. So the argv in the record
  was derived from the exact bytes I am judging — not retyped.
* **The first-run trap is cured, and the cure is the right one.** `door.subprocess`
  and the probe's own `subprocess` are the *same module object*, so patching
  `door.subprocess.run` patches the probe's own. The script saves
  `orig_run = subprocess.run` before the patch and restores
  `subprocess.run = orig_run` before the real call, with a comment naming exactly
  that. That is why the record now shows a real served model where the first
  attempt showed the fake's `"stub"` key. **Verified by reading the script and by
  the record's own content.**
* **What the capture shows, and it is the landed behaviour**: cwd
  `…/T/door-bcxkjnka` (a `door-` temporary directory, not the repository), the
  child env carried the token `True`, lacked `['ANTHROPIC_API_KEY','CLAUDECODE']`,
  and the user turn arrived on stdin `True`.
* **Limit it states**: only the `--system-prompt` value was replaced, by the
  one-word instruction — so the *flags* are the landed ones and only the content
  is a probe.
* **Limit it states but does not draw the conclusion from** (B3): the real run's
  environment was hand-built by the probe with `CLAUDE_CODE_OAUTH_TOKEN` removed,
  and the keychain supplied the login. So it proves this argv works **on a
  keychain login**; it does not exercise the `CLAUDE_CODE_OAUTH_TOKEN` path CI
  will use. The record says the variable was absent; it does not say that
  therefore the token route is still unproven. It is — and my round-1 close
  already says no judgement has been made through the harness in CI.
* **A weak line** (B4): `env_lacks` reports which of the two names are *absent*
  from the child env, which is the outcome, not proof the `pop` caused it — the
  parent may never have carried `ANTHROPIC_API_KEY`. (`CLAUDECODE` is set inside
  a Claude Code session, so its absence does demonstrate that pop.) The real
  witness for both is mutation ii of round 1.

The probe is sound and it is the strongest evidence in this package: it is the
only record that runs **the landed program's own argument list**, unretyped, and
it is the live confirmation that `best` resolves to Fable on this subscription.

## (d) Does the served-model meta still make a re-pointed alias visible?

**Yes, and it is now proved twice.** The line is unchanged:

```python
    served = ", ".join(payload.get("modelUsage") or {}) or model
```

The requested name (`best`) is only the last resort; what the report prints is
whatever key `modelUsage` carries. Synthetically,
`test_the_report_records_the_model_that_actually_served` drives
`{"claude-somefuture-9-9": …}` and asserts `model served:
claude-somefuture-9-9` in the report. For real, the probe asked for `best` and
the harness answered `claude-fable-5-1` — an alias resolving to a name, recorded.
**A silent re-point of the alias is impossible to hide from the report.** The
same is *not* true of effort, which the meta line still does not record (round 1,
A11 — unchanged by this delta).

## (e) `best` on a Max plan once Fable's weekly share is spent

**VERIFIED:**

* The alias's definition, re-fetched today: *"Uses the model the `fable` alias
  resolves to where Fable is available to you, otherwise the same model as
  `opus`"* (https://code.claude.com/docs/en/model-config).
* The Fable sub-cap, research Q5 quoting
  https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan:
  *"Once you use up to 50% of your weekly usage limits on Fable models, you can
  continue in one of two ways: keep using Fable models with usage credits, or
  switch to another Claude model."*
* A usage limit in `-p` is exit status 4 (research Q6, errors page), which
  `door.py` maps to exit 2 → COMMENT → job red, never a REFUSED and never an
  APPROVE. **That mapping is what makes every branch below safe.**
* Usage credits are *"billed at standard API rates"* (research Q6) — which is the
  per-token billing ruling 10 forbids.

**COULD NOT VERIFY — and this is the crux:** whether *"available to you"* in the
`best` row means **plan entitlement** or **remaining headroom**. I asked the live
page that question directly in my fetch and it does not answer it; the banner
door's §2.3 found the same. So the behaviour splits, and no page settles which
branch runs:

1. **If "available" is entitlement:** `best` keeps requesting Fable after the 50%
   share is spent, and the outcome is the pair the support page names — usage
   credits (per-token, contrary to ruling 10, if the founder has them enabled;
   whether he has is not mine to check and I did not) or a usage limit → exit 4 →
   exit 2 → the landing **stalls**, which is the ruled and disclosed behaviour.
2. **If "available" is headroom:** `best` serves Opus instead. The door then
   judges with a less capable model than the ruling asks for — but **not
   silently**: `modelUsage` would carry the Opus name and the report's meta line
   would print it, so the record shows it and a human reading the review sees it.

**Neither branch can produce a false APPROVE**, and no branch is *worse than
`fable`*: with `fable` the same 50% boundary yields the same two outcomes of
branch 1 and has no branch 2 at all. So the delta does not add a risk; it may
remove one. What it does add is an unanswered question that the campaign should
carry rather than resolve in prose — see B2.

## ROUND 2 FINDINGS

### DEFECTS (blocking): **none**

### ADVISORIES

**B1 — two glosses go a little past the page.** (i) `door.py`'s docstring reads
"…otherwise the same model as `opus`" (the live model-config page) — **the
ruling's phrase with no family name in it**". The quoted definition *does* name
two families; the clause is true of the alias token `best` and of ruling 7's own
words, and false if read as apposition to the quote. DESIGN §5A's amendment gets
this right and unambiguous ("ruling 7's own phrase, 'the most capable model
available', with no family name in it; `fable` names a family and has no
'otherwise'"); the docstring's compression is where it becomes readable two ways.
(ii) the constant's comment calls `best` "the CLI's alias for **the most capable
model available to the plan**" — the page never ranks Fable above Opus nor calls
`best` "the most capable"; it is a fair gloss on an alias literally named `best`,
but it is a gloss. Its parenthetical, "(Fable where it is available, otherwise
Opus)", is faithful and preserves the ambiguity. Not blocking: no behaviour turns
on either.

**B2 — the RUNBOOK resolves, in prose, the one thing no page settles.** The
edited `build/identity/RUNBOOK.md` now says `best` is "the harness's own alias for
the model `fable` resolves to where Fable is available **to the plan**, otherwise
Opus". The page says "available **to you**". "To the plan" picks the entitlement
reading of exactly the ambiguity in (e), in the file the founder acts from, with
no hedge. The campaign's own rule is to carry a COULD NOT VERIFY rather than
resolve it. **Not blocking** — it changes no behaviour, no landed file carries the
paraphrase (`door.py` quotes "available to you" verbatim and `door.yml` says only
"`best` and `max` as the program's own fallbacks"), and the same paragraph already
discloses the stall. **The cure is one clause**: restore "available to you" and
say no page settles which sense it has.

**B3 — the probe's real run authenticated on the keychain, not on the token.**
Stated as an environment fact in the record, not drawn as a conclusion. The probe
proves the landed argv on a keychain login; the `CLAUDE_CODE_OAUTH_TOKEN` route
is still exercised by nothing but the fake `claude` in the suite. A banner may
say the landed argv was derived from the staged file and run for real; it may not
say the token path was proved.

**B4 — the probe's `env_lacks` line reports an outcome, not a cause.** For
`ANTHROPIC_API_KEY` the parent may never have carried it. Mutation ii of round 1
is the real witness for the `pop`.

**B5 — a comment in `build/fill-banner-model.py` cites the pre-delta counts.**
Its explanatory note about a past banner door's regex error says "against git's
597/193"; the live derivation now yields **599/193**. **Harmless in effect**,
because the file *derives* the numbers at run time from `git diff --no-index
--numstat` and refuses if numstat gives none — I read the code. Only the anecdote
in the comment is of its moment; a next hand should not quote 597 from it.

**Round 1's A2 and A5–A11 stand unchanged.** A1 is cured: I read
`build/identity/prove-on-throwaway.sh` line 19, which now reads "One judgement on
the founder's subscription (ruling 10), unbilled." — correct, and no other
"billed" sentence survives in that file.

### ROUND 2 CLOSE

* Founder's checkout: `git status --porcelain | wc -l` → **0**, still `7f6ec4f`.
  Never written.
* **CORRECTED, and the correction is the finding.** I first wrote "→ 0; the same
  three pre-existing directories" here from a measurement taken before the state
  settled, and my own verification pass one command later returned **1**. The
  true reading: `find …/build -name __pycache__ -newermt "2026-09-10 05:40"` →
  **1**, a FOURTH directory,
  `build/model/pkg/tools/__pycache__/door.cpython-314.pyc`, dated 06:37:01 —
  **inside the staged package**. See B6. I record the wrong number and its cure
  rather than overwrite it, because a door that quietly fixes its own arithmetic
  has taught the next reader nothing.
* My clone is left with the amended package applied and `tools/door.py`
  `cmp`-identical to the staged copy after the round-2 mutation.
* No secret, key, token value or person's data appears in this report; the two
  retired claim strings appear nowhere in the package and nowhere here.
* **Round 2: 0 defects · 6 advisories (B1–B6).**

**B6 — a `__pycache__` now sits INSIDE the staged package, and it is not mine.**
`build/model/pkg/tools/__pycache__/door.cpython-314.pyc`, mtime **06:37:01**,
compiled from the staged `tools/door.py`. **Whose:** the only thing that imports
that path is the coordinator's `…/tmp/probe-landed-argv.py`
(`DOOR = ".../build/model/pkg/tools/door.py"`, `spec_from_file_location`), and the
probe record beside it was written 36 s later. **I never imported that path**:
every import in both my rounds was of the clone's copy, and every `python3` I ran
against the campaign tree read files as text. **What it costs the landing:
nothing, and I measured that rather than assumed it** — `platform`'s own
`.gitignore` line 5 is `__pycache__/`, confirmed by
`git check-ignore -v tools/__pycache__/door.cpython-314.pyc` in my clone, and
`git status --porcelain --ignored` lists it as `!!`. So no window, `git add` or
commit can carry it in, and no landed byte changes. **What it costs otherwise:**
it rides along with any wholesale copy of the package — my own `tar` of
`build/model/pkg/` carried it into my clone — so a later hand can end up with a
stale `.pyc` of an older `door.py` beside the new one. **Not blocking**, and I did
not remove it: it is not mine, and a door that edits the tree it judges is worse
than one that reports it. The cure is one command by the hand that made it:
`rm -rf build/model/pkg/tools/__pycache__`. **I left no `__pycache__` of my own
anywhere under `build/`**; the three from 2026-09-05/06 are also untouched and
unchanged, exactly as round 1 recorded them.

The delta is three files, one executable line, and it moves the fallback from a
family name to the alias whose published definition is ruling 7's own sentence.
The witness tracks the new value. The probe is real, is derived from the bytes I
judged, and is the first record in this campaign to run the landed program's own
argument list.

CODE SAFE
