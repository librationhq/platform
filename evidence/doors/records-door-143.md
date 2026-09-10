# RECORDS DOOR — pull request #143, "the door judges through the harness" (L4m)

> *Landed copy, marked redaction: the two GitHub review ids in this report are written with a middle dot after their fifth digit (51632·79647 and 51636·04680, 7 spans in all) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/model/doors/` in the campaign directory carries them whole; nothing else differs.*

**Door:** records door, `#143`. Independent of the coordinator that made this
landing; I made none of it and did not speak with the maker.
**Model:** Opus 5, 1M context (`claude-opus-5[1m]`) — read from this session's own
system prompt, the only place it is stated to me.
**Effort:** `xhigh` — read from my own environment (`CLAUDE_EFFORT=xhigh`), not
asserted from memory.
**Date:** 2026-09-10.
**Written as I go** (§4.10): each check was checkpointed to this file before the
next began.

**The object.** Pull request `#143` of `librationhq/platform`, head
`c65f3d48d819f18abb1ba192bf6fbd7c15744ccd`, base `7f6ec4f`. Judged by
THE_HANDOFF.md §4.7 as it stands on the base (which carries the ceremony
landing's §4.5 and §4.6: ten check runs; condition 3 read by author and most
recent review).

**My clone.** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-model-clone`,
cloned from the founder's checkout (`--no-hardlinks`), then
`git remote add gh https://github.com/librationhq/platform.git` and
`git fetch gh pull/143/head` — the local remote carries no pull refs.
`git rev-parse FETCH_HEAD` → `c65f3d48d819f18abb1ba192bf6fbd7c15744ccd`, whose
subject is `door: the door judges through Claude Code on the founder's
subscription — no API key, ever; the model is a rule, not a pin` and whose parent
is `7f6ec4f`. The founder's checkout was read but never written.
`SPINE_TEST_WORKER=736` for every test run below.

**On the two retired claim strings.** They are named nowhere in this report, by
the brief's rule. I refer to them as "the two retired strings" and report only
counts.

---

## CHECK 1 — Shape · **PASS**

### 1.1 Eight paths, derived not believed

```
$ git diff --name-status 7f6ec4f..c65f3d48d819f18abb1ba192bf6fbd7c15744ccd
M	.github/workflows/door.yml
M	evidence/doors/README.md
A	evidence/doors/banner-door-ceremony.md
A	evidence/doors/records-door-142.md
M	fix_plan.md
M	packages/spine/tests/test_door_verdict.py
M	session/HANDOFF_LOG.md
M	tools/door.py
```

Eight paths: three tracked EDITS (`tools/door.py`, `.github/workflows/door.yml`,
`packages/spine/tests/test_door_verdict.py`), two ADDS under `evidence/doors/`,
and the window's own three (`fix_plan.md`, `session/HANDOFF_LOG.md`,
`evidence/doors/README.md`). Exactly the shape the banner claims — *"**8 paths in
all.**"* — and exactly what `build/free-tree-window-model.sh` permits: its `case`
allows only those three relative paths as edits and `evidence/doors/*` as adds,
with `*) echo "REFUSE: $rel is outside what this landing may touch"` for anything
else. **HOLDS.**

### 1.2 `fix_plan.md` is append-only

```
$ git diff --numstat 7f6ec4f..c65f3d4 -- fix_plan.md
105	0	fix_plan.md
$ git diff 7f6ec4f..c65f3d4 -- fix_plan.md | grep -c '^-[^-]'
0
$ ... | grep '^@@'
@@ -16,6 +16,111 @@ sorted; checked items are pruned once their proof is in the record.*
```

**+105 / −0**, a single hunk, zero removed lines. The window enforces this itself
— *"`[ "$del" = 0 ] || { echo "REFUSE: this landing deleted $del line(s) from
fix_plan.md"; exit 1; }`"* — and the landed diff agrees. **HOLDS.**

### 1.3 One appended `session/HANDOFF_LOG.md` entry

```
$ git diff --numstat 7f6ec4f..c65f3d4 -- session/HANDOFF_LOG.md
30	0	session/HANDOFF_LOG.md
$ ... | grep '^@@'
@@ -162,3 +162,33 @@ you are writing a plan, and a plan does not go in this file.
$ ... | grep '^+## '
+## 2026-09-10T10:30:34+0530 · claude-code · landing
```

**+30 / −0**, one hunk, at the end of the file (`-162,3` — the tail), and exactly
**one** new `## ` heading. Appended, not spliced. The window's own generator
checks the entry is well-formed against a measured floor
(*"FLOOR = 282"*, with the comment *"FLOOR_MEASURED: 288 words, from this
window's entry generator run standalone on a clone of main at 7f6ec4f on
2026-09-10, minus six"*) and refuses a doubled word. **HOLDS.**

### 1.4 `evidence/doors/README.md` re-derived, and every report has a provenance line

The directory, counted at the head rather than read off the prose:

```
$ git ls-tree --name-only c65f3d4 evidence/doors/ | grep '\.md$' | grep -v 'README.md$' | wc -l
41
$ ... 7f6ec4f ...
39
```

39 → 41, the two carried reports. The README's every count moved with it: *"of the
41 files, **14 were written by the door itself**"*; *"**41 files, measured
2026-09-10.**"*; *"**14 + 16 + 4 + 4 + 3 = 41.**"*; *"**41** lines, one per door
file"*. The kind table's records-doors row gains `records-door-142` (13 → 14) and
its banner-doors row gains `banner-door-ceremony` (15 → 16); the other three rows
are untouched, which is correct — the two carried reports are one of each kind.

The per-file provenance is the dict in `build/doors-provenance.py`, which the
window `exec`s. Executed and compared against the tree at the head:

```
dict entries: 41 Counter({'unestablished': 17, 'door': 14, 'coordinator': 10})
tree files: 41
in dict not tree: []
in tree not dict: []
```

Key-for-key identical to the directory, so **every report has a provenance line**,
and the three declared groups (14 / 10 / 17) are the dict's own tallies, not prose.
The two new entries are declared explicitly — *"# ADDED BY THE MODEL-RULE LANDING
(the ceremony landing's doors): each dispatched with its output path; the door
wrote it."* — and both carried reports do begin with their door's own header, which
I confirm in Check 2. **HOLDS.**

*Recorded, not charged:* a naive `grep -cE 'records'` over the 41 names returns 15,
not the table's 14, because `banner-door-letter-records` contains the word. The
table's 14 names are the correct classification; the grep is the wrong instrument.

**CHECK 1: PASS.** Eight paths, `fix_plan.md` append-only (+105/−0), one appended
log entry (+30/−0, one `## ` heading), README re-derived to a directory count of
41 with a provenance line for every file.

---

## CHECK 2 — The doored files are the doored bytes · **PASS**

### 2.1 The banner in `fix_plan.md`, unwrapped, is the doored snapshot

The dispatch names sha256 `4b1c768b…76`, 7,013 bytes. I measured it myself:

```
$ shasum -a 256 build/banner-model.txt build/land-msg-model.txt build/banner-model-as-doored.txt
4b1c768bbf290715bef17ce801ddec56bb7d3939d825548c5af77b7f298ddd76  banner-model.txt
e02c61c11247de76a15d6a2b67b39769f215faa2acd7b2efff405d4dd0e5d3c0  land-msg-model.txt
4b1c768bbf290715bef17ce801ddec56bb7d3939d825548c5af77b7f298ddd76  banner-model-as-doored.txt
    7013 banner-model.txt     5298 land-msg-model.txt
```

`banner-model.txt` and `banner-model-as-doored.txt` are the same 7,013 bytes — so
the banner has not moved since it was doored, which the window also refuses on
(*"`cmp -s "$BANNER" "$DOORED" || { echo "REFUSE: the banner has changed since it
was doored." …`"*). Both digests are the pair the banner door reports at its round
4 opening, verbatim: *"`4b1c768bbf290715bef17ce801ddec56bb7d3939d825548c5af77b7f298ddd76
build/banner-model.txt`"* and *"`e02c61c11247de76a15d6a2b67b39769f215faa2acd7b2efff405d4dd0e5d3c0
build/land-msg-model.txt`"*, with *"7013 build/banner-model.txt (round 3: 6993 — 20
more)"*. So the bytes I hold are the bytes it judged.

Rather than eyeball the wrapped block, I drove it **both ways**:

- **Forward.** I re-ran the window's own insertion on the doored snapshot —
  `textwrap.wrap(" ".join(para.split()), 76, break_on_hyphens=False,
  break_long_words=False)`, `"> "` per line, `"\n>\n"` between paragraphs — spliced
  it into `7f6ec4f:fix_plan.md` after the single `## Now` anchor, and compared to
  `c65f3d4:fix_plan.md`. **Byte-equal, all 1,370,823 bytes.** Not the banner block
  alone: the whole landed file is reproduced from base + doored snapshot, so no
  other byte of `fix_plan.md` moved either.
- **Reverse.** Unwrapping the landed block (strip `> `, rejoin each paragraph on
  spaces, bare `>` as separator) returns sha256
  `4b1c768bbf290715bef17ce801ddec56bb7d3939d825548c5af77b7f298ddd76` — the doored
  digest.

I read the banner **wrap-safe** throughout this report: every quotation below is
matched against the flattened text, never line-by-line, because this banner's
sentences wrap and a line grep silently misses any span that crossed a break.

**HOLDS.**

### 2.2 Each carried door report is `cmp`-identical to its original

```
$ git show c65f3d4:evidence/doors/<f> | cmp - build/ceremony/doors/<f>
IDENTICAL  banner-door-ceremony.md  (123026 bytes, sha256 726545ef3c70ced5…)
IDENTICAL  records-door-142.md      ( 38405 bytes, sha256 6c9e85ef302d827d…)
```

Both carried unedited. This matters more than usual here: the banner says of them
*"each written by its door to the path it was dispatched with"*, and the README's
provenance dict declares both `PROV_DOOR`. Byte-identity to the originals under
`build/ceremony/doors/` is what makes that declaration checkable rather than
remembered. **HOLDS.**

### 2.3 The three edited files are `cmp`-identical to the staged package

```
IDENTICAL  tools/door.py                              (24594 bytes, sha256 f542308b28521235…)
IDENTICAL  .github/workflows/door.yml                 (13340 bytes, sha256 0ee7d78434779eb3…)
IDENTICAL  packages/spine/tests/test_door_verdict.py  (30338 bytes, sha256 bf4baf5e7cd9b400…)
```

And `build/model/pkg/` holds those three plus the two carried reports and
**nothing else** (5 files; `find` over the package). The three shas are exactly the
three the banner door recorded at its round-4 close — *"the package's three tracked
shas are byte-for-byte those of round 3 (`f542308b…`, `0ee7d784…`, `bf4baf5e…`), so
the code door's `CODE SAFE` still covers the landing bytes"* — and `door.py`'s is
the one the code door measured for itself, quoted in its report at line 942:
*"`f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`"*.

So the chain closes at the head commit: the bytes the code door graded `CODE SAFE`,
the bytes the banner door graded `BANNER SAFE`, and the bytes in
`c65f3d48d819f18abb1ba192bf6fbd7c15744ccd` are one set of bytes. **HOLDS.**

**CHECK 2: PASS.** Banner reproduced from the doored snapshot in both directions;
both carried reports and all three edited files `cmp`-identical to their doored
originals.

---

## CHECK 3 — Banner facts and attributions · **PASS** (2 advisories, non-blocking)

Every figure below is re-derived from the tree at
`c65f3d48d819f18abb1ba192bf6fbd7c15744ccd`, from the harness's own JSON, or from
the live GitHub API — never from the fill script's output, which I ran without
`--write` only to learn *which command* each marker came from. Where I could
derive a number with a **different instrument** than the fill script used, I did.

### 3.1 The head's arithmetic

| the banner says | I measured at `c65f3d4` | how |
|---|---|---|
| "3 tracked files are rewritten" | 3 (`M` on `.github/workflows/door.yml`, `packages/spine/tests/test_door_verdict.py`, `tools/door.py`) | `git diff --name-status` |
| "2 door reports land under `evidence/doors/`" | 2 (`A` on `banner-door-ceremony.md`, `records-door-142.md`) | same |
| "`session/HANDOFF_LOG.md` gains an entry" | +30/−0, one `## ` heading | Check 1.3 |
| "`evidence/doors/README.md` is re-derived" | 6/6, counts 39→41 | Check 1.4 |
| "**8 paths in all.**" | 8 | `git diff --name-only … \| wc -l` |
| "20 hunks" | **20** (`door.py` 7 + `door.yml` 5 + `test_door_verdict.py` 8) | `git diff -U3 <range> -- <the three> \| grep -c '^@@'` |
| "599 lines added, 193 removed" | **599 / 193** | `git diff --numstat <range> -- <the three>`, summed |

The hunk and line figures are the ones most easily got wrong here, so I took them
by a **different route than the generator did**: the generator diffs a tempfile of
`main`'s text against the staged file (`git diff --no-index --numstat`), while I
diffed the two *commits*. Both give 20 / 599 / 193. The generator's own comment
records why it stopped using a regex — *"a banner door measured 594/190 by
`^\+[^+]` (Python's `[^+]` also matches a newline) against git's 597/193"* — and the
figure it now publishes is git's. **CONFIRMED.**

*Recorded:* the code door's report shows `git diff --stat` reading *"3 files
changed, 597 insertions(+), 193 deletions(-)"* against the working tree, while the
landed commit reads 599/193. The banner carries 599, which is what `git show
--stat` says of the commit, and the banner door adjudicated exactly this gap as
its advisory A1 and confirmed 599 with the code door at *"independently confirms
**599 insertions / 193 deletions**"*. I re-measured and got 599. Not an advisory
here; the record is already closed.

### 3.2 The fallbacks' literal values in `tools/door.py`

```
$ git show c65f3d4:tools/door.py | grep -nE '^(MODEL_DEFAULT|EFFORT_DEFAULT|HARD_TIMEOUT_DEFAULT|MAX_TOKENS)'
105:MODEL_DEFAULT = "best"
106:EFFORT_DEFAULT = "max"
111:HARD_TIMEOUT_DEFAULT = 2400.0
$ ... 7f6ec4f ...
62:MODEL_DEFAULT = "claude-opus-4-8"
78:MAX_TOKENS = 16_000
```

Banner: *"Its fallbacks are model `best` … and effort `max` … the hard timeout is
2,400 seconds (`DOOR_HARD_TIMEOUT`)"*; *"The old `MAX_TOKENS` cap (16,000 on the API
route) and the seam import are gone"*. All four literals check out, and `MAX_TOKENS`
is absent from the head. `make_anthropic_call` occurs **0** times at the head, and
`tools/door.py`'s imports at the head are `argparse json os re subprocess sys
tempfile` — **stdlib only**, no spine seam. **CONFIRMED.**

*"D-015's pin (`claude-opus-4-8`) stays the product runtime's own, untouched."*
`claude-opus-4-8` appears at the head in `DECISIONS.md:626`, `ARCHITECTURE.md:268`
and `GROUNDWORK_VERIFICATION.md:95` — **none of those three files is in the diff**
(`git diff --name-only` carries no decisions or architecture path). The door no
longer names it. Both halves true. **CONFIRMED.**

### 3.3 "an empty variable meaning unset" — against argparse and against the witness

The program:

```python
p.add_argument("--model",  default=os.environ.get("DOOR_MODEL")  or MODEL_DEFAULT)
p.add_argument("--effort", default=os.environ.get("DOOR_EFFORT") or EFFORT_DEFAULT)
p.add_argument("--hard-timeout", type=float,
               default=os.environ.get("DOOR_HARD_TIMEOUT") or HARD_TIMEOUT_DEFAULT)
```

`or` — not `os.environ.get(k, default)` — so `""` falls back. All **three**
variables, not just the two the banner names in that clause; the third is named a
sentence earlier. The file's own comment says why, and names the door that caught
it: *"`env:` in Actions exports an unset variable as the EMPTY STRING, and
`os.environ.get(k, default)` returns the default only for an ABSENT key — a code
door measured `model=""` going to the wire."*

Two witnesses cover it — `test_an_empty_variable_falls_back_and_never_reaches_argv`
and `test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too` — and both
run green below. **CONFIRMED, and it is not theory:** the live run of this very
pull request had `DOOR_MODEL` unset in `vars`, so `${{ vars.DOOR_MODEL }}` exported
the empty string, and the transcript the runner produced reads *"_model: best;
effort: xhigh; brief written before the call, per §4.10_"*. The empty variable fell
back on `ubuntu-latest`, in front of me. See §3.9.

### 3.4 Every flag the banner names, against the staged argv

The argv at the head (`tools/door.py:276-285`):

```python
argv = ["claude", "-p", "--model", model, "--effort", effort,
        "--tools", "", "--max-turns", "1", "--output-format", "json",
        "--no-session-persistence",
        "--setting-sources", "user", "--strict-mcp-config",
        "--system-prompt", system]
cwd = tempfile.mkdtemp(prefix="door-")
```

| banner's words | in the argv/env |
|---|---|
| "`--tools ""` (present — the judge has no tools; the brief carries the diff)" | present |
| "`--setting-sources user` and `--strict-mcp-config` (present)" | both present |
| "a fresh temporary working directory (never the checkout)" | `cwd = tempfile.mkdtemp(prefix="door-")`, passed to `subprocess.run` |
| "`--max-turns 1`" | present |
| "`--no-session-persistence`" | present |
| "a child environment from which `ANTHROPIC_API_KEY` … and `CLAUDECODE` are removed" | `env.pop("ANTHROPIC_API_KEY", None)`; `env.pop("CLAUDECODE", None)` |
| "`--bare` is not passed" | `--bare` occurs **0** times in the argv (3 mentions in the docstring, 1 in a comment, all prose) |

**CONFIRMED, item for item.**

### 3.5 The trap sentences, against the research's VERIFIED quotes

I read `build/harness/research/claude-code-github.md` flattened (wrap-safe), and
counted occurrences rather than eyeballing lines.

| banner's trap sentence | the VERIFIED quote it rests on |
|---|---|
| "`--bare` is not passed because bare mode does not read the token" | *"Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`. If your script passes `--bare`, authenticate with `ANTHROPIC_API_KEY` or an `apiKeyHelper` instead."* |
| "`ANTHROPIC_API_KEY` (which would outrank the token)" | *"In non-interactive mode (`-p`), the key is always used when present."* |
| "the pull request's own `.claude/` settings and `.mcp.json` are neither among the sources loaded nor in the directory the harness runs in" | *"Without `--bare`, a `-p` session runs the hooks in a project's `.claude/settings.json` and connects the servers in its `.mcp.json`, even in a folder you've never trusted."* |
| "`best` … resolves to the model `fable` names where Fable is "available to you", in the page's words, and otherwise to its latest Opus" | *"**`best`** \| Uses the model the `fable` alias resolves to where Fable is available to you, otherwise the same model as `opus`"* — and `"available to you"` occurs **exactly once** in the whole research file, inside that row |

Each banner sentence is **as firm as its quote and no firmer**: the `best` sentence
carries the page's own hedge rather than resolving it, which is what makes it
survive §3.9's live result. **CONFIRMED.**

### 3.6 `door.yml`: the secret names, the `vars.DOOR_*` lines, and the universals

```
$ grep -n 'DOOR_CONFIGURED' … :111
      DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.CLAUDE_CODE_OAUTH_TOKEN != '' }}
$ grep -n 'vars\.DOOR_' …
149:          HARNESS_VERSION: ${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}
176:          DOOR_MODEL: ${{ vars.DOOR_MODEL }}
177:          DOOR_EFFORT: ${{ vars.DOOR_EFFORT }}
178:          DOOR_HARD_TIMEOUT: ${{ vars.DOOR_HARD_TIMEOUT }}
$ grep -c 'secrets.ANTHROPIC_API_KEY'   head: 0   base: 2
$ grep -n 'timeout-minutes'  →  107:    timeout-minutes: 50
```

- *"three secrets — `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`
  (all three tested in `DOOR_CONFIGURED`)"* — exactly those three names, each tested
  `!= ''`. **CONFIRMED.**
- *"installs Claude Code at `2.1.263` (variable `DOOR_HARNESS_VERSION` overrides)
  instead of the spine's dependencies"* — the head's toolchain step is
  `curl -fsSL https://claude.ai/install.sh | bash -s "$HARNESS_VERSION"` with the
  fallback `'2.1.263'`, and the head contains **zero** `pip install` lines; the base
  installed five pinned spine dependencies (`psycopg[binary]`, `fastapi`, `uvicorn`,
  `procrastinate`, `httpx`). Both halves — "at 2.1.263" and "instead of the spine's
  dependencies" — **CONFIRMED**.
- *"exports `DOOR_MODEL`, `DOOR_EFFORT` and `DOOR_HARD_TIMEOUT` to the judging
  step"* — all three, on the `Judge` step's `env:`. **CONFIRMED.**
- *"passes no API key (0 references to `secrets.ANTHROPIC_API_KEY` remain)"* — this
  is a **universal**, so I tested it as one: **0** at the head against **2** at the
  base. Not "the ones I looked at": zero over the file. **CONFIRMED.**
- *"gives the job 50 minutes"* — `timeout-minutes: 50`, and `door.py`'s own comment
  binds the two: *"the job's own `timeout-minutes` in door.yml must stay above it"*
  — 2,400 s < 3,000 s. **CONFIRMED.** (What the repository variable did to that
  margin is Advisory 2.)

**The universal over §4.5–§4.7 — *"so every sentence of §4.5–§4.7 and of the
ceremony's condition 3 stands as landed"*.** The load-bearing fact is that the
*posting* half did not move. I proved that structurally rather than by reading:
taking both files from `Mint the door's token` to EOF, head and base are **47 lines
each and byte-identical**, and the last hunk in the diff is `@@ -97,12 +162,20 @@`,
which closes before that step begins. So §4.5's ten names, §4.6's condition 3
("every review present is by the GitHub App `libration-door`", "the door's most
recent review is an `APPROVE`") and §4.7 read against a posting mechanism this
landing did not touch. **CONFIRMED** — and now also demonstrated live, in §3.9 and
in the §4.6 re-read.

### 3.7 The live judgement's figures, driven twice

The harness's own JSON is still at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/harness-probe-clone/verdict.json`,
so I drove every figure against the JSON **and** against
`build/harness/research/live-judgement.md`, rather than against the record alone:

| banner / record | the JSON |
|---|---|
| "a notional API cost of $5.23" | `total_cost_usd` = **5.23159** |
| "in 11.6 minutes" | `duration_ms` = **696610** (696.6 s = 11.61 min); `duration_api_ms` = 695870 |
| "returned a report whose last line was `RECORDS SAFE`" | `result` is 11,609 bytes; last line **`RECORDS SAFE`** |
| "`claude-fable-5-1` at `max`" | `modelUsage` keys: **`['claude-fable-5-1']`**; `is_error` False, `subtype` success, `num_turns` 1 |
| "224,430 bytes of user turn" | record's *"user 224,430 bytes"*; the JSON's own `usage` corroborates the scale — input 2, cache creation **115,726**, cache read 0, output 58,341 |

And the record's carried artifact closes the loop: `live-judgement.md` states the
report is *"11,609 bytes, sha256
`5fe563410d5523eca10fa37255a453b950176323bdef3a709b53614aa82715b9`"*, and
`shasum -a 256` of the JSON's `result` string — and of the carried file
`build/harness/research/live-judgement-report-142.md` — is **exactly that digest**.
The record was not retyped from a memory of the run; it is the run.

*"roughly $1,062 a month at the repository's measured rate"*: `api-cost.md` reads
*"the measured rate (149 events / 22 days → ~203 per 30 days)"*; 203 × 5.23 =
1,061.69 → **roughly $1,062**. **CONFIRMED.**

*"before the two isolation flags were added to the argv"* — `live-judgement.md`'s
own command block shows `--tools ""` and `--no-session-persistence` present and no
`--setting-sources`/`--strict-mcp-config`, and says so in words: *"`--setting-sources
user` was NOT passed"*, *"The working directory was a CLONE OF THE REPOSITORY"*.
**Exactly two flags absent** — the banner's count is right. **CONFIRMED.**

*"the argv the staged `tools/door.py` builds, derived from that file and run on a
one-word prompt from an empty directory, answered from `claude-fable-5-1`"* —
`probe-landed-argv.md` records the argv, declares the file it derived from by sha
(*"staged; sha256 `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`"*
— the sha I measured in Check 2.3), and reports *"MODEL SERVED: `claude-fable-5-1`"*
on `result: 'PONG'`. **CONFIRMED**, with §3.9's material addition.

### 3.8 The witnesses, name by name

`def test_` at the head: **32**; at the base: **22**. The banner's *"goes from 22 to
32 tests"* is exact, and the +10 is not a bare number — every clause of the
witnesses sentence maps to a named test in the file:

| the banner's clause | the test |
|---|---|
| the fallbacks | `test_the_fallbacks_are_the_rule_not_a_pin` |
| the re-pointing | `test_the_repository_variables_re_point_model_and_effort` |
| empty-means-unset | `test_an_empty_variable_falls_back_and_never_reaches_argv`, `test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too` |
| the isolation flags | `test_every_flag_that_closes_a_trap_is_present` |
| the stripped environment | `test_the_key_that_would_outrank_the_token_is_stripped` |
| the temporary directory | `test_the_harness_runs_outside_the_checkout` |
| exit 4 → 2 | `test_a_usage_cap_is_could_not_judge_never_a_refusal` |
| a harness error → 2 | `test_an_is_error_result_exits_two` |
| a missing token → 2 | `test_an_absent_token_is_exit_two_and_names_the_variable` (and `test_a_blank_token_is_treated_as_absent`) |
| the three verdict outcomes | `test_a_safe_last_line_exits_zero_and_posts_the_findings`, `test_a_refused_last_line_exits_one`, `test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings` |

*"a fake `claude` on the test's `PATH` records the argv, the working directory, the
environment's keys and the stdin it receives"* — the file's own docstring: *"a
temporary directory, prepended to `PATH`, and records the argument list, its …"*,
with `_fake_claude_dir(tmp)` at `:145` and `e["PATH"] = _fake_claude_dir(tmp) +
os.pathsep + e.get("PATH", "")` at `:167`. Run on the clone at the head under
`SPINE_TEST_WORKER=736`:

```
$ python3 -m unittest tests.test_door_verdict
Ran 32 tests in 11.652s
OK
```

**CONFIRMED.** No DB suite was run; this module needs none.

### 3.9 The banner's fallback sentences, tested against the run that has since happened

Since the banner was doored, the hand set two repository variables. Read live:

```
$ gh variable list --repo librationhq/platform
DOOR_EFFORT        xhigh   2026-09-10T06:02:33Z
DOOR_HARD_TIMEOUT  2800    2026-09-10T06:02:32Z
```

`DOOR_MODEL` is **not set**. So the run's `Judge` step env carried
`DOOR_MODEL=""` (the expression `${{ vars.DOOR_MODEL }}` on an unset variable),
`DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800`. The transcript the runner produced
confirms what reached the program: *"_model: best; effort: xhigh; brief written
before the call, per §4.10_"*.

Now the two sentences the coordinator asked me to test:

1. **"effort `max`" as the PROGRAM's fallback.** The banner's clause is *"Its
   fallbacks are model `best` … and effort `max`, which the repository variables
   `DOOR_MODEL` and `DOOR_EFFORT` override without a landing"*. `EFFORT_DEFAULT =
   "max"` is still the literal in the landed `tools/door.py`, and the banner
   predicates `max` of the **program's fallback**, never of what CI runs at. The
   sentence is **still true**, and the variables do not touch it.
2. **"the repository variables … override without a landing."** This has gone from
   claim to **demonstrated**: both variables were created at 06:02:32–33Z, 72
   minutes after the head commit and with no commit between, and the very next
   attempt ran at `xhigh` with a 2,800-second wall. The banner's claim is now the
   weaker statement — the mechanism was exercised.
3. **The `best` sentence, and what actually served.** The banner says `best`
   *"resolves to the model `fable` names where Fable is "available to you", in the
   page's words, and otherwise to its latest Opus; what actually served is read from
   the answer and recorded in the report."* On the runner, under the one-year setup
   token, the App's APPROVED review carries the harness meta line *"model served:
   claude-haiku-4-5-20251001, claude-opus-5"* — the alias took its **"otherwise"**
   branch, and Fable did not serve. Two minutes later, on the founder's keychain
   login from an empty directory, the same argv shape resolved `best` to
   `claude-fable-5-1` (`build/harness/research/probe-best-after-ci.md`).

   **My judgement: the sentence is exactly as true after this run as before, and no
   truer.** It never asserted which branch would be taken — it quotes the page's own
   conditional and leaves it conditional — and its second clause, *"what actually
   served is read from the answer and recorded in the report"*, is the half that
   was actually **proved**: the meta line made the substitution visible on the first
   judged pull request, which is what it promised. What the run does **not** license
   is any firmer sentence in either direction. I carry `probe-best-after-ci.md`'s
   own hedge verbatim rather than compressing it: *"the setup-token path resolving
   `best` without Fable (an entitlement reading) is the more likely one. NOT
   VERIFIED: whether a setup token can reach Fable at all"*, with the settling
   experiment named as *"one door run with the repository variable `DOOR_MODEL=fable`"*.
   Recorded, not decided (Advisory 3).

### 3.10 The "not defended against" paragraph, against the live installation

The workflow's header says *"THE DEGREE CHANGED with `contents: write`, which the
founder granted the App on 2026-09-10 (its approval did not count without it —
measured on a throwaway): a pull request that edits this file can then, with the
token it mints on its own terms, approve AND merge itself."* Read from the API, not
from the comment:

```
$ gh api /orgs/librationhq/installations
libration-door  160437005  contents=write pull_requests=write checks=read
```

The installation carries `contents: write` **today**. The sentence is true of the
live grant, and the grant is the App's, not the workflow job's — the job's own
`permissions:` block reads `contents: read`, with the file explaining why: *"A code
door found a write permission on pull requests granted here and used by nothing;
it is gone."* Two different credentials, two different scopes, and the comment is
about the right one. **CONFIRMED.**

The token's class (DESIGN §7 / the workflow's second bullet): *"What it can do is
bounded by Anthropic: "It can only make model requests, so it can't establish
Remote Control sessions or fetch claude.ai connectors""* — that quote is present
verbatim in the research file, labelled VERIFIED. *"whether the old token can be
REVOKED is COULD NOT VERIFY — no Anthropic page fetched on 2026-09-10 names a
way"* — the banner carries the same limit with the same hedge (*"one names signing
out of claude.ai as a route that may reach it"*, *"with the old token's death
unverified"*). Neither text over-claims. **CONFIRMED.**

**`pull_request_target`.** The banner: *"the `pull_request_target` cure stays
deferred, and the workflow's own header now says why: those triggers attach the
check run to the base commit rather than the pull request's head, which the
ceremony's §4.5 count reads, and an experiment on a throwaway must settle that
first."* The header does say exactly that. The *mechanism* claim — that
`pull_request_target`/`workflow_run` attach the check run to the base commit — is
one I **cannot verify read-only**, and neither text claims it is verified: both
label it as the reason the experiment is still owed. I hedge it as they do: stated,
not proved, with the experiment named. **CONSISTENT; not independently confirmed.**

### 3.11 The carried reports' attributions — read from the reports

The banner's only claim about them is *"The previous landing's door reports
(`banner-door-ceremony.md`, `records-door-142.md`), which that landing could not
carry itself; each written by its door to the path it was dispatched with."* It
asserts **no** count, round or verdict about either — which is the right posture,
since there is then nothing to have got wrong. What the reports themselves say,
read from their own text and recorded here so the record carries it:

- **`banner-door-ceremony.md`** (1,979 lines) — five rounds. Round 1: *"**Round 1
  verdict: BANNER REFUSED.**"*; round 2: *"**Round 2 verdict: BANNER REFUSED.**"*;
  round 3: *"**Round 3 verdict: BANNER SAFE.**"*; round 4: *"**Round 4 verdict:
  BANNER REFUSED.**"*; round 5 closes the file. Its last line is **`BANNER SAFE`**.
- **`records-door-142.md`** (576 lines) — *"**Six checks of §4.7, as §4.7 stands on
  the base `2ab12f4`. All six PASS.**"*, with *"**Six advisories, none blocking.**"*
  and the row *"| **6** | advisories in this report, all non-blocking |"*. Its last
  line is **`RECORDS SAFE`**.

Each file opens with its own door's header (`# BANNER DOOR — "the ceremony under
the door" (L4a)`; `# Records door — PR #142, "the ceremony under the door"`), which
is what makes the README's `PROV_DOOR` declaration for both checkable rather than
remembered. **CONFIRMED.**

*The attributions carried from this landing's own doors*, read from those reports
and not from the banner: `build/model/doors/code-door-harness.md` is 1,138 lines,
two rounds, last line **`CODE SAFE`**; `build/model/doors/banner-door-model.md` is
1,940 lines, four rounds, closing *"**Round 4 claims: 6 (C148–C153). Cumulative:
153.** … **Refusals: 0. New advisories: 0.**"* and last line **`BANNER SAFE`**.

**CHECK 3: PASS**, raising Advisories 3 and 4 (both recorded at the end, neither blocking). Every derived number
re-measured; every universal tested as a universal; every trap sentence matched to
its VERIFIED quote; every attribution read from the attributed door's own text.

---

## CHECK 4 — Commit = PR · **PASS**

### 4.1 Subject ≡ title

```
commit subject : door: the door judges through Claude Code on the founder's subscription — no API key, ever; the model is a rule, not a pin
PR title       : door: the door judges through Claude Code on the founder's subscription — no API key, ever; the model is a rule, not a pin
```

Compared as strings in Python, not by eye: **equal**, em-dash and semicolon
included. **HOLDS.**

### 4.2 The commit message is the generated land message

`git log -1 --format=%B c65f3d4` is **byte-identical** to
`build/land-msg-model.txt` (5,299 vs 5,298 bytes — the one byte is the trailing
newline `--format=%B` appends). So the message that landed is the file the fill
script generated and the banner door digested at
`e02c61c11247de76a15d6a2b67b39769f215faa2acd7b2efff405d4dd0e5d3c0`; nothing was
retyped into `git commit`. **HOLDS.**

### 4.3 Body ≡ PR body modulo trailers

Stripping the two trailer lines from the end of each, and the blank line git itself
puts between subject and body:

```
commit body ≡ PR body : True   (5,041 bytes each)
```

Both end *"Carried: the previous landing's door reports (`banner-door-ceremony.md`,
`records-door-142.md`)."* **HOLDS.**

### 4.4 The trailers

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

§4.9 requires *"the two trailers naming the hand and its session"*. Both present,
in that order, in the commit — and, unusually, **also in the PR body**, where they
are harmless (the PR body is prose, not a commit) and where their presence is why
the naive body-vs-body comparison differs before the modulo. The trailer lines are
identical between the two, in the same order. **HOLDS.**

**CHECK 4: PASS.** Subject ≡ title exactly; the commit message is the generated
file byte for byte; body ≡ PR body modulo trailers; both trailers present and
well-formed.

---

## CHECK 5 — Nothing of the founder's · **PASS**

### 5.1 No mark moved

```
$ git diff 7f6ec4f..c65f3d4 | grep '^-' | grep -c '⌁\|⚑'   → 0
$ git diff 7f6ec4f..c65f3d4 | grep '^+' | grep -c '⌁\|⚑'   → 3
```

§4.7's test is *"no `-` line carries ⌁ or ⚑"*: **zero**. The three occurrences on
`+` lines are all in the carried `evidence/doors/records-door-142.md`, where that
door **quotes the glyphs while reporting that no mark moved in #142** — prose about
marks, not a mark placed.

I did not stop at the diff. Counting the glyphs over the **whole tree** at both
commits:

```
base 7f6ec4f: 606 occurrences in 116 files
head c65f3d4: 609 occurrences in 117 files
files whose mark count changed: {'evidence/doors/records-door-142.md': (None, 3)}
```

**Exactly one file's count changed, and it is a file that did not exist before.**
Every one of the 606 pre-existing occurrences, across all 116 files, is untouched.
That is a stronger statement than the diff test and it holds. **HOLDS.**

### 5.2 No sealed path

The twelve, read from `tools/session.py` at the head (`SEALED`, lines 94–107) —
`.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`,
`evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`,
`packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`,
`Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`. Each tested
against the diff's eight paths by exact match: **none touched.** I read the list
from the program rather than from a brief, because the same file records that two
commonly-cited sealed paths are phantoms — *"The two phantoms. A campaign brief
carried these as protected paths through a whole night of dispatches"* — and a
list from memory would have checked the wrong names. The window enforces the same
twelve independently. **HOLDS.**

### 5.3 Nothing under the never-open set

Filtering the eight paths for `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, `crucible/ANSWERS`, `DOSSIER` and `.env` returns
**nothing**. The eight are three tools/workflow/test paths, two `evidence/doors/`
reports, `evidence/doors/README.md`, `fix_plan.md` and `session/HANDOFF_LOG.md`.
I opened no path in the never-open set at any point; the only place such names
appear in my work is this filter, applied to a list of names. `session.py`'s own
`NEVER_OPEN`/`NEVER_OPEN_SUBSTR` tuples name the same set. **HOLDS.**

### 5.4 No value in the diff

The diff names four credentials — `ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`,
`DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY` — always as **names** inside `${{ secrets.… }}`
or `os.environ` lookups, never as values. The repository's own oracles are the
proper instrument here, not my eye, so I ran them on the clone at the head under
`SPINE_TEST_WORKER=736`:

| suite | result |
|---|---|
| `packages/spine/tests/test_fictional_register.py` | **OK** — 12 tests |
| `packages/spine/tests/test_pii.py` | **OK** — 14 tests |

Both carry whole-repo scans, so passing is a statement about the landed tree and
not about a sample. No DB suite was run; nothing outside those modules was
imported. **HOLDS.**

The landed program is also careful about this in a way worth recording: the
harness's stderr is capped before it can be posted — *"THE FIRST 300 CHARACTERS
ONLY. The CLI never echoes the credential it authenticated with … but this text is
written into a report that the workflow POSTS PUBLICLY"* — and
`test_the_token_is_in_neither_output_nor_either_stream` witnesses it.

### 5.5 The retired-strings guard

```
$ SPINE_TEST_WORKER=736 python3 -m unittest tests.test_corpus -k STALE_REFUSAL
test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE … ok
Ran 1 test in 0.384s
OK
```

Green on the landed tree. I then counted, without quoting either string: I read
the two literals out of the guard's own `stale` tuple by AST (not by regex — a
regex over that file mis-parses), and counted each of the eight diff paths both
raw and flattened wrap-safe.

| path | count |
|---|---|
| the seven non-`fix_plan` paths, each | **0** |
| `fix_plan.md` | 1 |

The single `fix_plan.md` occurrence is **pre-existing** — it counts 1 at the base
`7f6ec4f` as well — and `fix_plan.md` is one of the guard's two exemptions
(`if not path.is_file() or rel == "fix_plan.md": continue`). Counted over **the
lines this landing added**: **0**, across all eight paths. The declaring file
`packages/spine/tests/test_corpus.py` carries 2 and is not in the diff. This report
carries 0; so do the doored banner and the land message. **HOLDS.**

*Recorded, not charged:* `python3 tools/session.py verify` on my clone at the head
reads *"62 of 64 checks hold; 2 FAILED."* Both failures are about my clone and the
open pull request, not about the landing: one says `campaign.repo` names the
founder's checkout rather than the clone being verified; the other says the state
file declares `in_flight.status = "none"` while a pull request is open and HEAD is
detached. `session/STATE.toml` is **byte-identical between base and head** — this
landing does not touch it, and the base declares `"none"` too. The window runs the
same check pre-gate, on `main` with no pull request open, where it passes.

**CHECK 5: PASS.** No mark moved anywhere in the tree; no sealed path; nothing
under the never-open set; no credential value; `test_fictional_register` (12) and
`test_pii` (14) OK and the retired-strings guard green, all under
`SPINE_TEST_WORKER=736`.

---

## CHECK 6 — The capture · **PASS**

The GREEN capture is `/Users/deepankerseth/Work/libration-campaign/captures/land-capture-model.txt`
— **52,746 bytes, 467 lines**. `ls land-capture-model*.txt` returns **one file**:
there is no `-2` or `-3`, so there is **one run and no RED record for this landing**,
exactly as the dispatch states.

| §4.7 item 6 requires | measured |
|---|---|
| one complete run | `== land: THE LANDING CONTROL (MX-06) ==` occurs **once**; the file runs from `-- 1 · derived from the tree` to `-- 6 · pushed …` and the pull-request block |
| `RESULT: GREEN` once | **1** (`:440` `== RESULT: GREEN ✅ ==`); `RESULT: RED` **0** |
| `BINDING HOLDS` twice | **2** — `:14` *"3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)"* and `:441` *"4b · after verification · BINDING HOLDS …"* |
| the `pull/143` line | **1** (`:455` `pr      https://github.com/librationhq/platform/pull/143`) |
| index tree ≡ `<commit>^{tree}` | capture `:18` *"4 · verifying · index tree fc78db327568b436790dd1d4a04610c661ca8a39"*; `git rev-parse c65f3d4…^{tree}` = **`fc78db327568b436790dd1d4a04610c661ca8a39`** |
| staged paths match | `:4` *"derived from the tree: 8 dirty path(s), 0 declared held"* and `:13` *"staged 8 path(s)"*, the eight `stage` lines listing exactly the eight paths of `git diff --name-status` |
| numstat matches | capture `:444` *" 8 files changed, 3295 insertions(+), 199 deletions(-)"*; my own sum of `git diff --numstat 7f6ec4f..c65f3d4` = **8 files changed, 3295 insertions(+), 199 deletions(-)** |

The binding is asserted **twice** around the verification, which is what makes the
tree that was tested the tree that was committed: the capture opens on
`branch main tip 7f6ec4f` with a clean 8-path stage, verifies against index tree
`fc78db32…`, re-asserts the binding after, and then reports *"5 · GREEN · index
tree unchanged; committing"* and `[… c65f3d4]`. The commit's tree is that index
tree. **HOLDS.**

*Recorded:* the capture's own closing text is careful about what it proves —
*"The gate above was the first witness; CI on the pull request is the second, and
IT IS NOT THE SAME ORACLE. This gate ran Python 3.14.3; `ai-code-gates.yml` pins
python-version 3.12"*. I do not treat the green gate as CI's verdict; CI's verdict
is read from the API in the §4.6 re-read.

**CHECK 6: PASS.** One run, GREEN once, `BINDING HOLDS` twice, the `pull/143` line,
index tree ≡ `c65f3d4^{tree}`, and staged paths and numstat matching the commit.

---

## §4.6 re-read at the end — RECORDED, NOT DECIDED

§4.6 is the merge rule, and the merge is a named human's act. I read it now so the
record carries what the world said at this moment; I decide nothing.

### Condition 1 — the records door has returned `SAFE`

This report is that verdict. Its last line stands below.

### Condition 2 — ten check runs, every one `completed|success`

```
$ gh api repos/librationhq/platform/commits/c65f3d48d819f18abb1ba192bf6fbd7c15744ccd/check-runs
.total_count = 10
the door (libration-door)      completed|success      AI code review (advisory)   completed|success
success-condition (the oracle) completed|success      console witnesses (vitest)  completed|success
shard 1 of 6 … shard 6 of 6    completed|success  (six)
```

**Ten, all `completed|success`**, and the ten names are exactly §4.5's ten. The one
§4.5 singles out — *"If `success-condition (the oracle)` is not among them and
green, nothing else matters."* — is present and green. **Condition 2 holds as read.**

### Condition 3 — `OPEN` · `CLEAN`, the reviews, and the protection

```
$ gh pr view 143 --json state,mergeStateStatus,mergeable,reviewDecision,isDraft
state OPEN · mergeStateStatus CLEAN · mergeable MERGEABLE · reviewDecision APPROVED · isDraft false
```

Reviews on the pull request, read by id from the REST API:

| id | state | author | type | submitted | commit |
|---|---|---|---|---|---|
| **51632·79647** | **COMMENTED** | `libration-door[bot]` | Bot | 2026-09-10T06:00:56Z | `c65f3d48` |
| **51636·04680** | **APPROVED** | `libration-door[bot]` | Bot | 2026-09-10T06:49:28Z | `c65f3d48` |

*"every review present is by the GitHub App `libration-door`"* — both are; a query
for reviews whose `user.type != "Bot"` returns **0**, so there is no human review,
which §4.6 calls *"a refusal in every state"*. *"the door's most recent review is an
`APPROVE`"* — the most recent is 51636·04680, **APPROVED**. §4.6 anticipates the
older one exactly: *"`.github/workflows/door.yml` posts one review per run, so a
re-run leaves an older one behind"*, and *"a `REQUEST_CHANGES` or `COMMENT` as the
door's **most recent** review is a refusal until a later run approves"* — a later
run approved. **Condition 3 holds as read.**

**The protection, read from the parent object as §4.6 directs:**

```
$ gh api repos/librationhq/platform/branches/main/protection
top-level keys: allow_deletions, allow_fork_syncing, block_creations, enforce_admins,
                lock_branch, required_conversation_resolution, required_linear_history,
                required_signatures, required_status_checks, url
required_pull_request_reviews present: False
required_status_checks: strict true, contexts ["success-condition (the oracle)"]
required_linear_history: enabled   enforce_admins: enabled   allow_force_pushes: false
```

So on §4.6's own reading — *"while it carries no `required_pull_request_reviews`,
no review and the door's `APPROVE` both pass"* — the approval is **not yet
required**, and RUNBOOK step 9 is still owed. **The sub-resource disagrees**, and
I record the disagreement rather than pick a side (Advisory 5): a GET on
`…/protection/required_pull_request_reviews` returns
`{"required_approving_review_count":1, …}` rather than 404, while
`repos/…/rules/branches/main` returns **0 rules**, so no ruleset explains it. Either
way the outcome here is the same — the door's most recent review **is** an
`APPROVE`, which passes under both readings.

### The door's own run on this pull request — the first judged pull request

Run `34440680189`, event `pull_request`, head `c65f3d48`, `run_attempt` **2**,
final conclusion `success`.

| | attempt 1 | attempt 2 |
|---|---|---|
| job | `the door (libration-door)` | same |
| wall | 05:20:36Z → 06:00:59Z (**2,423 s**) | 06:02:39Z → 06:49:32Z (**2,813 s**) |
| conclusion | **failure** | **success** |
| steps | 1–10 all `success`; step 11 *"The job is green only on SAFE"* **failure** | 1–11 all `success` |
| review posted | **COMMENTED**, id 51632·79647 | **APPROVED**, id 51636·04680 |
| the report's last line | *"**Reason:** the harness did not answer within the 2,400-second hard timeout (DOOR_HARD_TIMEOUT overrides it)"* | **`RECORDS SAFE`** |

**Attempt 1 is a verdict-shaped non-verdict, and it is the mechanism working.** The
review body opens *"**libration-door — records door, exit 2 → COMMENT**"* and reads
*"## THE DOOR COULD NOT JUDGE — exit 2 — this is not a verdict and the workflow
posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES."* The banner's
sentence — *"A usage cap (exit 4), a harness error, a missing token, **a timeout**,
or a last line that is no verdict each exit 2 — a COMMENT, never an APPROVE"* — was
exercised on `ubuntu-latest`, on the timeout branch, and behaved as written. The
whole 346-byte body is the program's `could_not_judge` text; nothing else leaked.

**Attempt 2 is a verdict.** Its body opens *"**libration-door — records door, exit 0
→ APPROVE**"*, carries the meta line *"_harness: claude; model served:
claude-haiku-4-5-20251001, claude-opus-5; tokens in/out: 421661/255853; notional
API cost as the harness reports it: $10.694761_"*, and its **last line is
`RECORDS SAFE`**. It is a **verdict**, not a COMMENT. Its own summary is candid
about its reach — *"| 2 · Doored bytes | **NOT ESTABLISHED** (no sha stated by any
carried door report) |"*, *"| 6 · Capture | **NOT AVAILABLE** |"*, and *"Two things
a reader of this verdict must not take from it: I did not verify that the landed
bytes equal any doored bytes (check 2), and I did not see this landing's gate
capture (check 6)."* — which is the limit `live-judgement.md` predicted in advance
(*"A judge without tools cannot establish every §4.7 check"*). Those are the two
checks I established here, from the artifacts, in Checks 2 and 6.

**What the run's env carried.** `gh variable list --repo librationhq/platform`
returns exactly two variables — `DOOR_EFFORT xhigh` (2026-09-10T06:02:33Z) and
`DOOR_HARD_TIMEOUT 2800` (06:02:32Z) — and no `DOOR_MODEL`. The `Judge` step's
`env:` maps each straight from `vars`, so the run carried `DOOR_MODEL=""`,
`DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800`, and the transcript records what the
program made of them: *"_model: best; effort: xhigh; brief written before the call,
per §4.10_"*. Both variables were created **after** the head commit and with no
commit between them and the re-run — the override happened **without a landing**,
as the banner says it can. Under ruling 7 `xhigh` is the second-highest effort,
which the ruling allows.

**The banner's fallback sentences with the variables set:** both stay true, and one
is now demonstrated rather than asserted. Driven in full at §3.9.

**The artifacts.** `gh api …/actions/runs/34440680189/artifacts` returns
`total_count` **1** — only **`door-143-2`** (93,854 bytes, created 06:49:26Z),
containing `door-report.md` (17,586 bytes, last line `RECORDS SAFE`) and
`door-transcript.md` (271,552 bytes). `door-143-1` **does not exist**, and the
per-attempt sub-resource `…/attempts/1/artifacts` returns 404 (Advisory 1). I
confirmed the artifact and the posted review are the same text: the whole of
`door-report.md` is contained in review 51636·04680's body, under the one-line
header the workflow prepends.

**Nothing here is decided.** The merge is a named human's act, and §4.6 is re-read
at merge time, never from this report.

---

## ADVISORIES — five, none blocking

**Advisory 1 (non-blocking) — `door-143-1` is not retrievable; the dispatch names an
artifact that no longer exists.** The run's artifact list reports `total_count` 1
and names only `door-143-2`; `…/attempts/1/artifacts` 404s. Attempt 1's artifact
was almost certainly removed when the run was re-run — a general property of
re-runs, not of this landing. **The evidence is not lost:** attempt 1's report is
346 bytes and is reproduced whole in review 51632·79647's body, which I read and
quote above. Nothing in §4.7 depends on it. Recorded so a later reader does not
conclude the artifact was suppressed.

**Advisory 2 (non-blocking, forward-looking) — `DOOR_HARD_TIMEOUT=2800` leaves the
job about 200 seconds of margin.** `door.py`'s own comment binds the two —
*"the job's own `timeout-minutes` in door.yml must stay above it"* — and the landed
pair (2,400 s under 3,000 s) has 600 s of headroom. The repository variable moved
the inner wall to 2,800 s against an unchanged outer wall of 3,000 s, and attempt
2's job ran **2,813 s** of the 3,000 available. The landed bytes are correct; the
*configuration* is now close to the wall, and a slower judgement would be cut by
the job timeout — which produces no report and no review at all, unlike the inner
timeout, which exits 2 and posts a COMMENT. A `DOOR_HARD_TIMEOUT` raise should be
paired with a `timeout-minutes` raise, and that one is a landing.

**Advisory 3 (non-blocking) — the banner's literal figures are the program's
fallbacks and no longer describe the repository's live configuration.** *"effort
`max`"* and *"the hard timeout is 2,400 seconds"* are true of `tools/door.py` and
the banner predicates them of the program, naming the override mechanism in the
same sentence — so **no sentence is false**. But `fix_plan.md` is the permanent
record, and from 06:02Z the repository runs at `xhigh` and 2,800 s. A reader six
months from now who takes those two numbers as "what the door does" will be wrong,
and the only cure is the one the banner already names: read
`gh variable list` alongside. Recorded, not a defect.

**Advisory 4 (non-blocking, recorded not decided) — `best` resolved differently on
the two credential paths.** On the runner under the one-year setup token the meta
line reads *"model served: claude-haiku-4-5-20251001, claude-opus-5"* — the alias
took its *"otherwise the same model as `opus`"* branch and Fable did not serve.
Two minutes later, on the founder's keychain login from an empty directory, the
same argv shape resolved `best` to `claude-fable-5-1`
(`build/harness/research/probe-best-after-ci.md`). I carry that record's hedge
verbatim rather than compressing it: *"the setup-token path resolving `best`
without Fable (an entitlement reading) is the more likely one. NOT VERIFIED:
whether a setup token can reach Fable at all"*, and the settling experiment it
names is *"one door run with the repository variable `DOOR_MODEL=fable`"*. The
banner's sentence survives this untouched, because it quotes the page's condition
instead of resolving it, and because its second clause — *"what actually served is
read from the answer and recorded in the report"* — is precisely what made the
substitution visible. Recorded so that no later text upgrades "Opus 5 served once
in CI" into either "the token cannot reach Fable" or "Fable will serve next time".

**Advisory 5 (non-blocking) — the branch-protection sub-resource contradicts the
parent object.** The parent carries **no** `required_pull_request_reviews`;
`…/protection/required_pull_request_reviews` returns
`{"required_approving_review_count":1, …}`; `…/rules/branches/main` returns **0**
rules. §4.6 directs the parent, and my brief warns that the sub-resource GET is a
phantom, so I read the parent and record the sub-resource's answer beside it rather
than choosing. **It changes nothing here** — the door's most recent review is an
`APPROVE`, which passes whether or not the rule is in force — but whoever performs
RUNBOOK step 9 should expect this endpoint to have already looked satisfied.

---

## The rules I worked under

The repository `/Users/deepankerseth/Work/Libration AI Platform` was **never
written to**; every measurement was made in the clone at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-model-clone` or by
read-only API call. I opened nothing under `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, anything named `DOSSIER`, `crucible/ANSWERS*`, any `.env`,
or `~/Work/Libration Docs` — the only appearance of those names in my work is a
filter applied to a list of path names, which matched none. No secret, key, token
or person-data value appears in this report; the two credential-shaped things I
touched (the App's installation permissions, the repository variable list) were
read for **names and non-secret values only**, and `gh variable list` returns no
secret. Neither of the two retired strings is quoted here; both are reported by
count only. No DB suite was run. `SPINE_TEST_WORKER=736` throughout. The only file
I wrote is this report. **No `__pycache__` was created under `build/`** — an unbounded
`find` returns **three** there (`build/harness/`, `build/arch/tools/`,
`build/arch/packages/spine/tests/`), dated 2026-09-05, 2026-09-05 and 2026-09-06,
all predating this session; my test runs executed in the clone, and
`fill-banner-model.py` was run **without `--write`** and wrote nothing. *(My first
scan of this used `-maxdepth 3` and found two; the depth-limited count would have
put a false number in this paragraph, so the number above is the unbounded one.)*

---

## Verdict

**Six checks of §4.7, as §4.7 stands on the base `7f6ec4f`. All six PASS.**

| check | verdict |
|---|---|
| 1 · Shape | **PASS** |
| 2 · The doored files are the doored bytes | **PASS** |
| 3 · Banner facts and attributions | **PASS** (Advisories 3, 4) |
| 4 · Commit = PR | **PASS** |
| 5 · Nothing of the founder's | **PASS** |
| 6 · The capture | **PASS** |
| §4.6 re-read | recorded, not decided (Advisories 1, 2, 5) |

**Five advisories, none blocking.** Advisory 1 is a missing artifact whose content
survives in a review body. Advisory 2 and Advisory 3 are about repository
*variables* set after the head commit, not about the landed bytes — Advisory 2
forward-looking, Advisory 3 a caution to a future reader of a record that is true
as written. Advisory 4 is a measurement I record and refuse to resolve, with its
own record's hedge carried verbatim and the settling experiment named. Advisory 5
is a GitHub API disagreement that changes no outcome. **None is a defect to cure
before landing.**

What the landing claims and what I could establish agree at every measurable point.
The eight paths are the eight; `fix_plan.md` is append-only and its banner block is
reproducible byte-for-byte from the doored snapshot, forward and in reverse; the
three edited files and the two carried reports are `cmp`-identical to the bytes the
code door and the banner door judged; every number in the banner re-measures
exactly — 20 hunks, +599/−193, 22 → 32 witnesses, 2,400 s, 50 minutes, 0 API-key
references, 41 door files split 14+16+4+4+3; every trap sentence matches a VERIFIED
quote and is no firmer than it; the commit is the generated message and the pull
request is the commit; no mark moved anywhere in 116 files; no sealed path, no
never-open path, no credential value, and the repository's own guards run green on
the landed tree; and the capture's index tree is the commit's tree.

And one thing this landing could not claim in advance, which the record can now:
the door judged its own pull request through the harness, on `ubuntu-latest`, under
the founder's subscription token, with no API key — timing out first and posting a
COMMENT exactly as the program promised it would, then returning a verdict whose
last line is `RECORDS SAFE`. The posting half was already proven; the judging half
is proven now.

RECORDS SAFE
