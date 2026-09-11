# CODE DOOR — "the door's model rule" (L4m)

**Judged by:** Claude Opus 5, 1M context — model id `claude-opus-5[1m]`, running as an
independent Claude Code subagent. **Effort: NOT VERIFIABLE FROM INSIDE THIS PROCESS.**
A running model cannot read its own `output_config.effort`; the harness sets it and does
not expose it to the turn. Stated as unverified rather than asserted, because this door's
whole subject is a claim about which model at which effort, and a fabricated self-report
here would be the exact species of sentence it exists to refuse.

**Package:** `/Users/deepankerseth/Work/libration-campaign/build/model/pkg/` (5 files)
**Against:** `/Users/deepankerseth/Work/Libration AI Platform` at `main = dac8ebf` (read-only; never written, never checked out)

> **THE TIP MOVED WHILE I JUDGED — checked, and the package is not stale.** The brief named
> `dac8ebf` and I judged against it. On finishing I re-read the repository: `main` is now
> **`2ab12f4`** ("vault: the tiers as measured … (#141)"), one commit ahead. `git diff
> --name-only dac8ebf..HEAD` returns thirteen files — all under `evidence/`, `exchange/`,
> `fix_plan.md` and `session/` — and **none of the five staged files**. Every diff, mutant
> and byte-comparison below therefore holds unchanged against the live tip. Recorded rather
> than left for a later reader to discover, per §4.10's state-the-tip rule.
**Clone under test:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/code-door-model-clone`
**Ruling:** `build/ruling/pkg/exchange/RULINGS_2026-09-08.md` Round 6, item 7 — read in full.
**Date:** 2026-09-10

**FINDINGS: 1 BLOCKING · 4 DEFECT · 6 ADVISORY.**
B1 (`max` effort vs the unreachable 16k ceiling) · D1 (`_clean_env` misses `DOOR_EFFORT`,
measured) · D2 (`router.py`'s comment goes false) · D3 (pre-existing: unstripped key reaches
a public review body) · D4 (ruling 7's third clause unlanded) · A1 duplicate loader ·
A2 effort literal pinned · A3 `output_config` clobber · A4 long lines (no lint config) ·
A5 hard timeout · A6 the org's retention configuration.

---

## 1. THE DIFF — every hunk against main

`git show dac8ebf:<path> | diff -u - <staged>` on all five files. Totals:
`128 insertions(+), 15 deletions(-)` across 5 files. Hunk by hunk:

**`tools/door.py`** — 4 hunks. (a) the D-015 comment replaced by the ruling-7 comment;
`MODEL_DEFAULT` `claude-opus-4-8` → `claude-fable-5-1`; `EFFORT_DEFAULT = "max"` added.
(b) `call_model` gains `effort: str | None = None`. (c) it forwards `effort=effort` to the
seam. (d) `--effort` argparse line; the transcript head line gains `effort: {a.effort};`;
`call_model(..., a.effort)`. **Every hunk serves the ruling. Nothing else.**

**`packages/spine/understand/provider.py`** — 3 hunks: the `effort` parameter, the
docstring paragraph, and the two-line guarded body field. **Serves the ruling. Nothing else.**

**`.github/workflows/door.yml`** — 4 hunks: three RUNBOOK renumberings and one `env:` line.
The renumberings are **CORRECT** — verified against `build/identity/RUNBOOK.md`, whose
founder's-steps section runs **1–7** (step 7 `**7. Delete the .pem**`, line 126) and whose
hand's-steps section (`## The hand's steps`, line 135) runs **8–10**, with
`**9. Flip platform.**` (line 147) being the branch-protection flip the comment cites.
`8→9` and `1–4 → 1–7` both land on the right step. **Serves the renumbering. Nothing else.**

**`packages/spine/tests/test_door_verdict.py`** — 4 hunks: the fake seam's `DOOR_FAKE_KW`
dump, the `_door()` loader, `_run_with_fake_seam(..., extra_env=None)`, and three tests.
**Serves the ruling.** (One reuse defect — see A1.)

**`packages/spine/tests/test_provider.py`** — 1 hunk: `ProviderEffortTest`, two tests.
**Serves the ruling. Nothing else.**

**No hunk does more than the ruling or the renumbering.** No `permissions` change, no
dependency added, no sealed path touched (§22's five sealed blocks are
`ai-code-gates.yml`, `.gitignore`, `run_evals.py`, `statespec_shards.py`, `loop.sh` —
none of the five staged files is among them).

---

## 2. THE API SHAPE — **CONFIRMED**

**Verdict: CONFIRMED, from Anthropic's own documentation, fetched live this session.**

`https://docs.anthropic.com/en/api/...` 301-redirects to `platform.claude.com`; I followed
it and read `/docs/en/build-with-claude/effort`. Quoting it:

> "Set `output_config.effort` on the request."

> "**Supported models:** `claude-fable-5-1`, `claude-mythos-5-1`, `claude-fable-5`,
> `claude-mythos-5`, `claude-mythos-preview`, `claude-opus-5`, `claude-opus-4-8`, …"

> "The top-level effort parameter is available on all supported models with **no beta
> header required**."

> Effort-levels table, top row: "`max` — Absolute maximum capability with no constraints on
> token spending. **Available on Claude Fable 5.1**, Claude Mythos 5.1, Claude Fable 5, …"

> "**Recommended effort levels for Claude Fable 5.1** — Claude Fable 5.1 supports all five
> effort levels."

And the page's own cURL example for per-message effort uses `"model": "claude-fable-5-1"`
with `"output_config": {"effort": …}` — the exact pair this package sends.

So: the field path is right, `max` is a valid level for `claude-fable-5-1`, `max` is the
**highest** of the five (`max` > `xhigh` > `high` > `medium` > `low`), and **no beta header
is required** — which matters, because `provider.py:133-137` sends only `x-api-key`,
`anthropic-version: 2023-06-01`, `content-type`. Nothing is missing.

Corroborated independently by the bundled first-party `claude-api` reference
(`/private/tmp/claude-501/bundled-skills/2.1.260/…/claude-api/SKILL.md`): "**Effort (GA, no
beta header):** `output_config: {effort: "low"|"medium"|"high"|"xhigh"|"max"}` — inside
`output_config`, not top-level".

**No installed SDK to cross-check** — `pip show anthropic` → "Package(s) not found";
`import anthropic` → ModuleNotFoundError. The docs are the source and they are unambiguous.

**The rest of the body is also correct for this model, measured.** I printed the real
request bytes (§6): `{"model", "max_tokens", "stream", "messages", "system",
"output_config"}` — and **no `thinking`, no `temperature`/`top_p`/`top_k`, no
`tool_choice`**. That matters: Fable 5.1 rejects `thinking: {type: "enabled"}` with a 400
(the extended-thinking page names `claude-fable-5-1` explicitly in that list), rejects
sampling params, and rejects forced `tool_choice`. The seam sends none of them. The model
swap does not break the request shape.

**The failure mode if I were wrong anyway, traced and confirmed LOUD AND SAFE.** An API
400 raises inside `call("records-door", …)`; `door.py:236-238` catches `Exception` and
re-raises `CouldNotJudge`; `main`'s `except CouldNotJudge` (`door.py:312`) returns
`could_not_judge(...)` = **exit 2**; the workflow's case statement (`door.yml:145-149`)
maps anything but 0/1 to `EVENT=COMMENT`; and the flip's pre-flight counts only
APPROVED/CHANGES_REQUESTED, so a COMMENT cannot satisfy the required review. Belt and
braces: `door.py:325-331` catches even `BaseException` and exits 2. **There is no path from
a wrong API shape to a false approval.**

---

## 3. IS `claude-fable-5-1` THE MOST CAPABLE MODEL AVAILABLE TODAY?

**Verified as far as read-only allows: YES, with two hedges named.**

The bundled first-party reference states it twice, verbatim: "**Claude Fable 5.1
(`claude-fable-5-1`) — most capable widely released model**" and "Claude Fable 5.1 is
Anthropic's most capable widely released model". Its model table lists it at the top at
$10/$50 per MTok, above Opus 5 and Opus 4.8 at $5/$25.

**Hedge 1 — `claude-mythos-5-1`.** The same reference lists `claude-mythos-5-1` at the
identical capability tier and price, marked "**Project Glasswing only**". A restricted
access program is not "available" to this repository's key absent enrolment, so
`claude-fable-5-1` is the correct fallback. If the founder is enrolled in Glasswing, that
is his fact to state and `vars.DOOR_MODEL` is where it goes — no landing required, which is
exactly the escape hatch ruling 7 designed.

**Hedge 2 — the reference's own cache date is 2026-06-24**, roughly eleven weeks stale as
of today. The live effort page I fetched today lists `claude-fable-5-1` first in its
supported-models line, consistent with it still being the top of the family, but I did not
find a live page that ranks capability. I cannot call the `GET /v1/models` API (no key).
**COULD NOT VERIFY, live, that nothing more capable shipped in the last eleven weeks.**
This is precisely the residue ruling 7 assigns to a human — see D4.

**The retention question, checked because D-015 is the reason the old pin existed —
CLEARED.** `DECISIONS.md:626-627` reads: "**escalation tier = claude-opus-4-8, pinned**
(standard retention; Fable-class models with the 30-day retention floor are **NOT in the
product runtime** — the D-004 note becomes a DPA footnote, not a live constraint)."
D-015 scopes its Fable exclusion **to the product runtime**, and the door is not the
runtime. The staged comment's sentence — "The product runtime's own pin … is untouched: the
door is not the runtime" — is **TRUE against its source**. See A6 for the one live unknown
this leaves.

---

## 4. THE WITNESSES, AND FIVE MUTANTS

**Baseline, on the clone with the package applied:**

```
SPINE_TEST_WORKER=736 python3 -m unittest packages.spine.tests.test_door_verdict packages.spine.tests.test_provider
Ran 39 tests in 22.753s
OK
```

**39 tests, green, as briefed.** (Python 3.14.3. Neither suite touches the DB; no other
suite was run; worker id 736 throughout.)

*Method note against my own hand:* my first mutant run reported a false GREEN because my
`grep -E "^OK$"` was blind to unittest's ANSI colour codes — the summary line is
`ESC[32mOK`, not `OK`. Every result below is from a re-run through `sed
's/\x1b\[[0-9;]*m//g'`. **A count I wrote the filter for is a claim like any other.**

| # | Mutation | Result | Test that RED-ed |
|---|---|---|---|
| a | remove `if effort is not None` (send `output_config` always) | **RED (1)** | `test_provider.ProviderEffortTest.test_no_effort_means_no_output_config_key_at_all` |
| b | drop the `output_config` line entirely | **RED (1)** | `test_provider.ProviderEffortTest.test_effort_rides_as_output_config_effort` |
| c | `door.py` passes `effort=None` | **RED (3)** | `test_the_defaults_reach_the_seam_as_the_fallbacks_the_ruling_names`, `test_the_repository_variables_re_point_both_without_a_landing`, `test_an_empty_variable_is_the_fallback_not_an_empty_string_on_the_wire` |
| d | `EFFORT_DEFAULT = ""` | **RED (1)** | `test_the_defaults_reach_the_seam…` — caught by its literal `assertEqual(_door().EFFORT_DEFAULT, "max")` |
| e | `MODEL_DEFAULT` reverted to `claude-opus-4-8` | **GREEN — 39/39** | none |

Every file was restored from the package after each mutant; the final `git diff --stat`
matched the package exactly (`128 insertions(+), 15 deletions(-)`).

**(a) and (b) confirm the package's own sabotage claim verbatim.** `test_provider.py:524-525`
asserts: "SABOTAGE DRIVEN: dropping the `if effort is not None` guard REDS the second test
on the stray key; dropping the field REDS the first." **Measured true, both halves.**

**(e) is the right answer, not a gap.** No test pins the literal string `claude-fable-5-1`.
The two tests that touch the model assert it **relative to the constant** —
`assertEqual(kw["model"], _door().MODEL_DEFAULT)` and (pre-existing, line 423)
`assertIn(f"_model: {door.MODEL_DEFAULT};", …)`. A test asserting the literal name would be
the wrong test: ruling 7 says "**No file may pin the door's model as a permanent fact**",
and a witness demanding a specific name is such a pin, enforced. The witnesses correctly
prove *the default reaches the seam* and leave *which name* to the hand and the variable.
**This is the one place the package is most obviously right, and it is right on purpose.**

---

## 5. THE LOOPBACK TRIPWIRE — HOLDS

`packages/spine/tests/__init__.py` patches `socket.socket.connect`. Positive control, run
under the armed guard:

```
TRIPWIRE FIRED: RuntimeError THE TEST SUITE MAY NOT LEAVE THIS MACHINE —
  connect to ('2607:6bc0::10', 443, 0, 0) was REFUSED.
loopback ALLOWED (refused by kernel, not the guard): [Errno 61] Connection refused
```

The new test points at loopback: `test_provider.py:531-535` passes
`host="127.0.0.1", port=server.port, tls=False` to `provider.make_anthropic_call`. It reaches
the local `_FakeAnthropic` and nothing else. **CONFIRMED.**

---

## 6. THE RUNTIME CALLERS — BYTE-FOR-BYTE UNCHANGED, MEASURED

**One runtime caller exists.** `packages/spine/understand/router.py:199`:

```python
return make_anthropic_call(max_tokens=max_tokens, **kw)
```

A `**kw` splat, so a symbol grep is not proof — I read what builds it. `router.py:191-195`
constructs `kw` explicitly from `model, api_key, first_progress_seconds,
hard_timeout_seconds, host, port, tls`. **There is no `effort` key and no path by which one
could arrive**, so every runtime call takes the `None` default.

**Proven by bytes, not by reading.** I loaded main's `provider.py` (from
`git show dac8ebf:…`) and the staged one side by side into one process and compared the raw
bodies the fake server received for identical inputs:

```
main   bytes: 193
staged bytes: 193
IDENTICAL (effort omitted): True
staged w/ effort: {"model": …, "max_tokens": 1024, "stream": true, "messages": […],
                   "system": "…", "output_config": {"effort": "max"}}   (+36 bytes)
```

**The absent key is absent, byte for byte.** The 39 green tests include the pre-existing
provider recordings that assert the older body shape; they pass unchanged.

---

## 7. THE WORKFLOW — CLEAN

**The `or` idiom, read at `door.py:268`:**

```python
p.add_argument("--effort", default=os.environ.get("DOOR_EFFORT") or EFFORT_DEFAULT,
```

`os.environ.get(k)` returns `""` for a set-but-empty variable and `or` treats `""` as
falsy, so an unset `vars.DOOR_EFFORT` (which Actions exports as `""`) falls through to
`EFFORT_DEFAULT`. It mirrors `--model` on line 267 exactly, and the comment above both
(lines 264-266) records why: "a code door measured `model=""` going to the wire."
`test_an_empty_variable_is_the_fallback_not_an_empty_string_on_the_wire` witnesses it for
both variables at once. **CONFIRMED.**

**`permissions` unchanged** — still `contents: read` (`door.yml:46-47`), and the comment
above it about a removed write permission is untouched.

**No untrusted input added to a `run:` line.** `DOOR_EFFORT: ${{ vars.DOOR_EFFORT }}` lands
in the Judge step's `env:` mapping (`door.yml:106`) — a value, never interpolated into
script text. Repository *variables* are set by a repository admin, not by a pull request
author, so they are not attacker-controlled the way `github.event.*` is. It is the same
shape `DOOR_MODEL` has carried since `dac8ebf`. **No new surface.**

---

## 8. THE TRANSCRIPT HEAD LINE — NO READER AFFECTED

`door.py:299` now writes `_model: {a.model}; effort: {a.effort}; brief written before the
call, per §4.10_`.

**Writers:** `tools/door.py` alone. **Readers, repo-wide** (`grep -rn "_model:"`): exactly
one — `test_door_verdict.py:423`, which matches on `f"_model: {door.MODEL_DEFAULT};"`. The
inserted text lands **after** that semicolon, so the match survives; proven by the green 39.

**The workflow never reads it.** `door.yml:161` posts `door-report.md`, and the report is
built at `door.py:308` as `head_line + "## THE DOOR'S REPORT\n\n" + meta + …` — the head
line there is the bare `# Records door — <base>..<head>` from line 276. **The model/effort
line exists only in the transcript, which is an upload-artifact, never a review body.**
The comment at `door.yml:150-154` guarding "THE REVIEW BODY IS THE REPORT, NEVER THE BRIEF"
still holds. **Unaffected.**

---

## 9. THE PROSE — IS ANY SENTENCE FALSE?

| Sentence | Verdict |
|---|---|
| door.py: "the highest effort it offers" (of `max`) | **TRUE** — `max` is the top of the five-level table on the live effort page |
| door.py: "the most capable Anthropic model known when this file was last landed" | **TRUE as scoped**, hedged on §3's two hedges |
| door.py: "The product runtime's own pin (DECISIONS.md D-015 …) is untouched: the door is not the runtime" | **TRUE** — D-015 itself scopes the exclusion to the runtime (`DECISIONS.md:626-627`) |
| door.py `--effort` help: "the founder's ruling names the highest or second-highest" | **TRUE** — the ruling's words |
| provider.py: "carried as `output_config.effort` and ABSENT from the body when None — the shape every existing recording was made against" | **TRUE** — measured, 193 == 193 bytes (§6) |
| provider.py: "the runtime's own callers pass nothing and are unchanged" | **TRUE** — `router.py:191-195` builds `kw` with no `effort` |
| test_provider.py: the SABOTAGE DRIVEN claim | **TRUE** — mutants (a) and (b) reproduce it exactly |
| test_door_verdict.py: "Actions exports an unset variable as ''— a code door measured model='' reaching the wire once" | **TRUE** — corroborated at `evidence/doors/code-door-door-identity.md:155` |
| door.yml: the three RUNBOOK step numbers | **TRUE** — verified against `build/identity/RUNBOOK.md` |

**No false sentence in the staged prose.** One sentence *outside* the package becomes
false-under-the-wide-reading because of it — see D2.

---

# FINDINGS

## BLOCKING

### B1 — `max` effort against an unchanged 16,000-token hard ceiling, and it is the one knob no variable can re-point

`tools/door.py:85` — unchanged by this package:

```python
MAX_TOKENS = 16_000
```

Anthropic's live effort page, in the section headed **"Recommended effort levels for Claude
Fable 5.1"**, says:

> "At `high` and above, **set a large `max_tokens`. It's a hard limit on total output
> (thinking plus response text).**"

and, for the Opus family at the same levels:

> "When running … at `xhigh` or `max` effort, set a large `max_tokens` so the model has room
> to think and act … **Starting at 64k tokens** and tuning from there is a reasonable default."

This landing moves the door **two steps at once** — `claude-opus-4-8` at the API's implicit
`high` default, to `claude-fable-5-1` at explicit `max` — and both steps increase thinking
spend against a ceiling that counts thinking. The door's workload is the shape the docs
describe as the deepest: a whole landing diff (up to `MAX_DIFF_BYTES = 800_000`), a
six-check rubric read from canon at run time, and an order to produce a reasoned report
ending in one verdict line. At `max`, 16,000 tokens of *total* output is well under the
documented guidance, and thinking is billed against it first.

**The failure is loud and safe, and that is not enough.** A truncated reply's last line is
neither `RECORDS SAFE` nor `RECORDS REFUSED`, so `parse_verdict` → `exit_code` →
`could_not_judge("the reply's last line was not …")` → **exit 2** → COMMENT → the flip's
pre-flight refuses. **No false approval is possible.** But a door that cannot reach a
verdict is a door that refuses every landing, and this landing exists to make that door
*work* at the founder's ruled setting.

**Why BLOCKING rather than DEFECT — the decisive asymmetry.** Every other knob this change
makes load-bearing is re-pointable by the hand without a landing: `DOOR_MODEL`,
`DOOR_EFFORT`, both read through the `or` idiom, both wired to `vars.*` in the workflow.
`MAX_TOKENS` is **a module constant with no CLI flag and no environment read**
(`grep add_argument tools/door.py` returns eight flags, none of them a token cap), and the
workflow's argument list is fixed. So the one parameter this change silently makes critical
is the one parameter the ruling's own escape hatch does not cover. If it is wrong in CI,
the cure is a landing — and the landing will need this same door.

**I did not measure a live truncation** (no key in this environment), so the *quantity* is
inference from Anthropic's own sizing guidance, not from a run. What is measured is that
the ceiling is 16,000, that it is unreachable from the workflow, and that the docs
explicitly pair `max` effort with "a large `max_tokens`". Named as inference, not as
measurement.

**Cures, any one of which is small** (naming them, not choosing): raise `MAX_TOKENS` toward
the documented 64k; or give it the same treatment the other two knobs got —
`os.environ.get("DOOR_MAX_TOKENS") or MAX_TOKENS_DEFAULT` plus one `env:` line, which keeps
it re-pointable and costs four lines; or set `EFFORT_DEFAULT = "xhigh"`, which ruling 7
expressly permits ("the highest **or the second to highest**") and which the same docs page
calls "the recommended starting point for coding and agentic work". The founder's ruling
does not require the top level — it requires one of the top two.

---

## DEFECT

### D1 — `_clean_env()` strips `DOOR_MODEL` but not `DOOR_EFFORT`; the new fallback witness is env-fragile. MEASURED.

`packages/spine/tests/test_door_verdict.py:79-80`, unchanged by the package:

```python
def _clean_env():
    return {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "DOOR_MODEL")}
```

The package adds a variable to the door and does not add it here. Measured, both arms:

```
SPINE_TEST_WORKER=736 DOOR_EFFORT=low  python3 -m unittest …test_door_verdict
  FAIL: test_the_defaults_reach_the_seam_as_the_fallbacks_the_ruling_names
  AssertionError: 'low' != 'max'                          → FAILED (failures=1)

SPINE_TEST_WORKER=736 DOOR_MODEL=some-other-model python3 -m unittest …test_door_verdict
  Ran 25 tests … OK
```

An ambient `DOOR_EFFORT` — exactly what the hand would export while testing the door it
just changed — reds the one witness that guards ruling 7's fallback. CI is unaffected
(`ai-code-gates.yml` exports no `DOOR_EFFORT`; only `door.yml`'s Judge step does), and the
failure is loud and self-explaining. **Cure: one word**, `"DOOR_EFFORT"` added to that tuple.
The line already exists for precisely this reason.

### D2 — `router.py:195-197`'s comment becomes false, and the package does not touch it

```python
    if spec.wire == "anthropic":
        # the reasoning control is OpenAI-compat-only today; Anthropic's
        # thinking surface is a different ruled param and is not taken.
        return make_anthropic_call(max_tokens=max_tokens, **kw)
```

After this landing the Anthropic seam **does** take a reasoning control, and it is
`output_config.effort` — not a "thinking surface". The sentence survives only under the
narrow reading "the *router* does not route one", which is not what it says. It sits three
lines above the call site whose signature this package changes. **Cure: one clause**, saying
the seam now takes `effort` and the router does not yet pass it. Left as-is it is the kind
of sentence a later reader trusts and a later door refuses.

### D3 — PRE-EXISTING, NOT INTRODUCED: `door.py` does not `.strip()` the key, and its error text is posted publicly

`tools/door.py:213` (inside `call_model`, a function this package changes):

```python
key = os.environ.get("ANTHROPIC_API_KEY", "")
```

`router.py:186-189` does the same read **with `.strip()`**, and says exactly why:

> "a trailing newline in an env var otherwise reaches the stdlib header check, which raises
> **with THE KEY VERBATIM in the exception string** — and the likelier failure is a silent 401."

`door.py` has no such strip. If the `ANTHROPIC_API_KEY` secret ever carries a trailing
newline, `http.client`'s header validation raises with the key in `str(e)`;
`door.py:237-238` folds `str(e)` into `CouldNotJudge`; `could_not_judge` writes it to
`door-report.md`; and `door.yml:158-163` `head -c 60000`s that file into `review-body.md`
and POSTs it as a **public pull-request review**. Actions' secret masking covers workflow
**logs**, not a body handed to `gh api`.

**Not introduced by this landing and not worsened by it** — it is identical at `dac8ebf` —
but it lives inside the one function this package re-signs, and requires a malformed secret
to fire. **Cure: `.strip()`**, mirroring `router.py:189`. Reported because a code door that
reads a function and stays silent about a key-leak path in it has not read it.

### D4 — ruling 7 is landed in two of its three clauses; the third is untouched and unowned

The ruling names three mechanisms: (i) repository variables `DOOR_MODEL`/`DOOR_EFFORT`
re-pointed by the hand — **landed**; (ii) "the program's fallback set to the most capable
model known when the program was last landed **and named as such — a fallback, not a pin**"
— **landed**, and the comment says exactly that; (iii)

> "and **every records door checking, as one of its facts, that the variable names the most
> capable model available on the day**."

`exchange/THE_HANDOFF.md` §4.7's six checks (lines 1117-1131) contain no such fact, and the
package does not touch that file. So the currency of the fallback is enforced by nothing —
which is also why mutant (e) is green, and why §3's hedge 2 has no owner. That is
consistent by design (a test must not pin the name) but it means **the only clause that
keeps the fallback honest over time did not land.**

Whether §4.7 belongs in this landing's scope is the maker's and the founder's call, not
mine — `THE_HANDOFF.md` is doored canon and this package's scope is the seam. **Named so it
is not lost**, not asserted as this landing's obligation.

---

## ADVISORY

**A1 — `_door()` re-implements `_load()`, 84 lines below it.** `test_door_verdict.py:129-135`
is byte-equivalent to `_load()` at lines 45-49 (only the `spec_from_file_location` name
differs, which has no effect — `module_from_spec` registers nothing in `sys.modules`), and
it opens with `import importlib.util`, already imported at line 32. Delete `_door`, call
`_load`. Six lines and one redundant import.

**A2 — the effort fallback is pinned by a literal where the model fallback deliberately is
not.** `test_door_verdict.py:229-231` asserts `assertEqual(_door().EFFORT_DEFAULT, "max")`.
That is what makes mutant (d) red, so it earns its place — but ruling 7 permits "the highest
**or the second to highest**", and this witness forbids the second. A future landing moving
to `xhigh` (which the ruling allows and B1 proposes) must edit a test whose message says the
ruling requires the highest. Asymmetric with the model, where the package is scrupulously
relative. Softening it to a membership check over the top two would keep mutant (d) red.

**A3 — `body["output_config"] = {"effort": effort}` assigns the whole key.**
`provider.py:156-157`. `output_config` is also the home of structured outputs
(`output_config.format`) and task budgets (`output_config.task_budget`). No caller wants
either today, so this is correct as written; it becomes a silent clobber the day one does.
A one-line note, or `setdefault` + assign, when a second field arrives. Not now.

**A4 — two new lines exceed 99 characters** (`door.py:299` at 121; `test_door_verdict.py:108`
at 101). **No gate risk: the repository has no lint configuration at all** — no `.flake8`,
`pyproject.toml`, `setup.cfg`, `tox.ini` or `ruff.toml`, a fact a prior door already
measured and recorded at `evals/records/door-the-fifth-arm-2026-09-01.md:279-280`. The
files already carry 113- and 117-character lines. Style only.

**A5 — `HARD_TIMEOUT_SECONDS = 1200.0` against a model documented as taking longer turns.**
`door.py:84`. The first-party reference notes for Fable 5.1: "single requests on hard tasks
can run many minutes (plan timeouts/streaming/progress UX)". Twenty minutes may hold; it is
a second, weaker instance of B1's shape and shares B1's cure if `MAX_TOKENS` becomes
overridable. **`FIRST_PROGRESS_SECONDS = 60.0` is *not* at similar risk**: on Fable 5.1
`thinking.display` defaults to `"omitted"`, which still streams thinking blocks (with empty
text), so SSE events flow during reasoning and `on_progress` ticks. Hedged — I did not
measure a live stream.

**A6 — the one live unknown on retention.** §3 clears D-015 because D-015 scopes its Fable
exclusion to the product runtime. What that cannot clear is the **organisation's** Anthropic
retention configuration: Fable-class models are Covered Models requiring a 30-day retention
floor, and a request from a ZDR-configured org returns `400 invalid_request_error`
regardless of payload. If the founder's account is ZDR-configured, the door 400s on its
first live call. **Loud and safe** (exit 2 → COMMENT → flip refuses, per §2), and
**re-pointable without a landing** via `vars.DOOR_MODEL`. Named as the one fact only the
founder can check, not as a defect in the package.

---

# THE VERDICT

The package is small, honest, and well-witnessed. Its diff serves the ruling and the
renumbering and nothing else; its prose contains no false sentence; its five mutants behave
exactly as its own comments claim, including the one that must stay green; the runtime is
byte-for-byte untouched, proven by bytes; the tripwire holds; the workflow gains one `env:`
line and no new surface; and the API shape it bets on is **CONFIRMED** against Anthropic's
own documentation, fetched today, down to a cURL example naming this exact model with this
exact field.

It is refused on one thing. Raising the effort to `max` and the model to the most
token-hungry in the family, while leaving a 16,000-token hard ceiling that counts thinking
first, is a change whose own documentation says to raise that ceiling — and that ceiling is
the single knob in this design that **no repository variable can re-point**. Every other
lever here was carefully built so the hand could move it without a landing. This one was
left where a landing is the only cure, and the landing would need the door it may have just
disabled.

The cure is four lines in the same idiom the file already uses, or one word in
`EFFORT_DEFAULT` that the founder's own ruling expressly permits.

CODE REFUSED

---

# ROUND 2

**Same door, same judge:** Claude Opus 5, 1M context (`claude-opus-5[1m]`). Effort still
**NOT VERIFIABLE FROM INSIDE THIS PROCESS** — a running model cannot read its own
`output_config.effort`, and I will not assert one.

**Package:** now **SIX** files — `packages/spine/understand/router.py` joined for my D2.
**Against:** `main = 2ab12f4` (the tip moved again while round 1 was written; I re-fetched
it into the clone and re-diffed all six against **2ab12f4**, not `dac8ebf`). `git diff
--name-only dac8ebf..2ab12f4` touches none of the six, so round 1's measurements carry.

**ROUND 2 FINDINGS — all NEW this round: 1 BLOCKING · 0 DEFECT · 5 ADVISORY.**
(The `### D1, D3` and `### D4` headings below are round-1 findings being *verified as cured
or routed*, not new defects. Round 2 raises no new defect.)
B2 (the 64k figure is misattributed to Fable 5.1 in three places — my own round-1 hedge,
dropped in relay) · A7 (D2 cured to a narrower but still-scoped sentence) · A8 (the
`prove-on-throwaway.sh` claim is true of the fallback only) · A9 (`_door()` duplicate
stands) · A10 (a 149-char line) · A11 (banner undercounts outside the paragraph I was asked
about).

**Round 1's BLOCKING and all four DEFECTs are CURED — verified, not accepted.**

---

## THE SIX DIFFS, RE-DRIVEN AGAINST `2ab12f4`

`183 insertions(+), 22 deletions(-)` across six files. Every hunk:

**`tools/door.py`** (7 hunks) — the ruling comment + `MODEL_DEFAULT`/`EFFORT_DEFAULT`;
`HARD_TIMEOUT_SECONDS`→`HARD_TIMEOUT_DEFAULT` and `MAX_TOKENS`→`MAX_TOKENS_DEFAULT = 64_000`
with their comments; `call_model` gains `effort`/`max_tokens`/`hard_timeout` **and the
`.strip()`** (D3); the seam call forwards all three; three new argparse flags; the head line;
the call site. **Serves the ruling and my findings. Nothing else.**

**`packages/spine/understand/provider.py`** — **byte-identical to round 1**, three hunks.
**`packages/spine/tests/test_provider.py`** — **byte-identical to round 1**, one hunk.

**`packages/spine/understand/router.py`** — **one hunk, comment only, zero code.** Confirmed:
the `return make_anthropic_call(max_tokens=max_tokens, **kw)` line is untouched. **Serves D2.**

**`.github/workflows/door.yml`** (4 hunks) — the three RUNBOOK renumberings (unchanged from
round 1, re-verified) plus **three** `env:` lines. `permissions:` is still `contents: read`
(re-read at lines 46-47). No `run:` line gains untrusted input: all three are `vars.*` —
admin-set repository variables — landing in an `env:` mapping as values, the identical shape
`DOOR_MODEL` has carried since before this campaign.

**`packages/spine/tests/test_door_verdict.py`** (5 hunks) — `_clean_env` (D1), the kw dump,
`_door()`, `extra_env`, and four tests. **Serves the ruling and my findings.**

**No hunk does more.** No sealed §22 path touched; no dependency added; no `permissions`
change.

---

## THE THINGS I WAS ASKED TO DRIVE

### `int("" or 64_000)` — the `or` runs before the cast. PROVEN BY EXECUTION, not by reading.

```
absent       -> 64000
empty        -> 64000
set 128000   -> 128000
padded ' 96000 ' -> 96000        (int() strips whitespace)
float empty  -> 1200.0
garbage 'lots' -> ValueError
bare newline -> ValueError       (a newline is TRUTHY, so `or` does not fire)
```

`or` is evaluated as the argument expression before `int`/`float` is applied, so an Actions
variable that is unset (exported as `""`) reaches the fallback and never the cast. **Confirmed.**

**Where a malformed variable lands, measured end to end** — because the cast is new and it
can raise:

```
$ DOOR_MAX_TOKENS=lots python3 tools/door.py --base HEAD --head HEAD --out … --dry-run
exit=2
-- could not judge: escaped ValueError: invalid literal for int() with base 10: 'lots'
```

The `ValueError` fires at argparse-default time, **outside `main()`'s `try`** — and lands on
the `except BaseException` wall at `__main__` (`door.py:325-331`), which exits 2. So a
fat-fingered repository variable is **exit 2 → COMMENT → the flip refuses**, never a false
approval, and the workflow's `if [ ! -s door-report.md ]` branch supplies the review body
since the program dies before writing one. **Loud and safe.** The one asymmetry worth
knowing: `DOOR_MAX_TOKENS` set to a bare newline fails loud (exit 2) where `DOOR_MODEL` set
to a bare newline would go to the wire — the numeric knobs are strictly safer than the string
ones here, not weaker.

### The fallback cap against the guidance I quoted — the number is right, its provenance is not

`MAX_TOKENS_DEFAULT = 64_000` satisfies the Fable 5.1 guidance I quoted in round 1 ("At
`high` and above, set a large `max_tokens`") and matches the figure the page gives elsewhere.
**The value is well chosen and I do not contest it.** Its stated source is wrong — see **B2**.

### Mutants — the new witness genuinely guards all three properties

| Mutation | Result | Test |
|---|---|---|
| `EFFORT_DEFAULT = ""` | **RED** | `test_the_defaults_reach_the_seam…` (the `assertTrue` guard) |
| `EFFORT_DEFAULT = "xhigh"` | **GREEN** | none — **A2 is cured**: the ruling's second-highest is now permitted |
| `MODEL_DEFAULT` → `claude-opus-4-8` | **GREEN** | none — still no name pin, still correct |
| `MAX_TOKENS_DEFAULT = 16_000` | **RED** | `test_the_output_cap_is_a_fallback…` (the 64k floor) |
| `call_model(max_tokens=MAX_TOKENS_DEFAULT)` — ignore the flag | **RED** | same test (the re-point half) |
| `hard_timeout_seconds=HARD_TIMEOUT_DEFAULT` — ignore the flag | **RED** | same test |

**A2's cure is exactly the right shape**, and the two mutants prove it as a pair: `""` still
reds (the fallback must exist), `"xhigh"` is now green (the ruling says "the highest **or the
second to highest**", and the witness no longer forbids the second). Round 1's over-constraint
is gone without losing the guard.

**40 tests green** on a clone at `2ab12f4` with all six files applied — `Ran 40 tests in
22.204s / OK`. Door tests 22→26, provider 12→14, as claimed. Every mutant was restored by
`cp` from the package and the final six-way `cmp` is byte-clean.

### The router comment against `provider.py` as staged — see A7. Narrow reading true; one word short.

### D1, D3 — cured and verified

```
$ SPINE_TEST_WORKER=736 DOOR_EFFORT=low DOOR_MAX_TOKENS=999 DOOR_HARD_TIMEOUT=7 \
    python3 -m unittest packages.spine.tests.test_door_verdict
Ran 26 tests … OK
```

Round 1's measured red (`AssertionError: 'low' != 'max'`) is gone, and the two new variables
were added to `_clean_env` before they could repeat it. **D1 cured.**

`door.py:229` now reads `os.environ.get("ANTHROPIC_API_KEY", "").strip()` with a comment
naming the reason. **D3 cured**, and cured at the read rather than at the report, which is the
right place.

### The runtime is still byte-identical, re-proven against the new tip

```
main(2ab12f4) bytes: 193 | staged bytes: 193 | IDENTICAL: True
```

`router.py`'s one hunk is a comment, so the runtime path is unchanged twice over.

### D4's routing — **ACCEPTED**

Ruling 7's third clause (every records door checking that the variable names the most capable
model available on the day) belongs with the ruling text, and the banner draft says the
ruling text itself lands in phase 4: "The record of that ruling, in his words, lands with
phase 4 in `exchange/RULINGS_2026-09-08.md` (ruling 7)". So the rubric fact and the words it
enforces land in the same act, against the same doored file. That is better than splitting
them, not merely convenient. **Accepted as routed**, on the coordinator's statement that it is
tracked in that landing's task — which is the one part of this I cannot verify from here, and
say so rather than imply I checked.

---

## BLOCKING

### B2 — the 64k figure is attributed to a section of the effort page that does not contain it, in three places. My own hedge, dropped in relay.

`tools/door.py:89-91`:

> `# response text)"; 64k is its documented starting point for Claude Fable 5.1).`

`packages/spine/tests/test_door_verdict.py:254-256`:

> `"Anthropic's effort page names 64k as the starting point for Claude Fable 5.1 at high effort and above"`

and the banner draft's MECHANISM paragraph: "the cap Anthropic's effort page names as the
starting point at that effort".

**The page does not name a number for Claude Fable 5.1.** Its Fable 5.1 section reads, whole:

> "Claude Fable 5.1 supports all five effort levels. **Start with `high`, the default.** Step
> up to `xhigh` or `max` … At `high` and above, **set a large `max_tokens`. It's a hard limit
> on total output (thinking plus response text).** The same recommendations apply to Claude
> Mythos 5.1."

The "64k" sentence — "Starting at 64k tokens and tuning from there is a reasonable default" —
appears **only** in the **Claude Opus 4.7, Opus 4.8 and Opus 5** sections, each scoped to
"When running *Claude Opus N* at `xhigh` or `max` effort".

My round-1 report quoted it correctly and scoped it: *"and, **for the Opus family** at the
same levels: …"*. The cure moved the number onto Fable 5.1 and dropped the four words that
made it true. **A hedge did not survive the relay, and I am the one it came from** — which is
why I am naming it rather than letting it pass as substantially right.

**Why BLOCKING and not DEFECT.** Two of the three sites are code comments and I would take
those as a DEFECT. The third is the **permanent banner**, and §4.8's banner door checks
"every count against its evidence, every quotation for being verbatim". A banner sentence
attributing a figure to a page section that does not carry it fails that check on evidence —
and the banner is the record that outlives everyone who can remember which section it came
from. This landing exists to stop a file from asserting a model fact it cannot support; it
should not ship asserting a documentation fact it cannot support.

**The cap value is not in question.** `64_000` satisfies the Fable 5.1 guidance ("set a large
`max_tokens`"), is the figure Anthropic gives for the sibling frontier models at the same
effort levels, and the ≥64k floor in the witness is a good floor. **Nothing needs re-testing.**

**Cure — wording only, three places, zero code, zero re-run.** Say what the page says:
*for Claude Fable 5.1 the page says to set a large `max_tokens` because the cap counts
thinking plus response text, and names 64k as the starting point for the Opus models at the
same effort levels.* That sentence is true, keeps the number, and keeps the reason.

---

## ADVISORY

**A7 — D2 is cured to a narrower sentence that is true under its own scope, and one word short
of unambiguous.** `router.py:196-200` now reads: "the ROUTER passes no reasoning control on
the Anthropic wire today: the seam takes `effort` … and **the runtime's ruled params do not
include it**, so it is not passed from here." Checked against `provider.py` as staged: the
seam does take `effort`; it does ride as `output_config.effort`; the router does pass no
reasoning control on that wire. All true. But **the runtime does have a ratified reasoning
control** — `worker.py:1432-1436` passes `reasoning_effort="medium"` under a comment reading
"FOUNDER-RATIFIED 'medium' for the understand steps (D-137 ruling 2, 2026-08-26) — **a
reasoning control**, not a sampling param". Read narrowly ("it" = `effort`, under the opening
"on the Anthropic wire today"), the sentence is true and I do not refuse it. Read as a reader
will, it collides with `worker.py`'s own words three files over. **This lands one notch below
round 1's D2 on purpose**, and I want the standard stated rather than assumed: the old comment
lacked any scoping clause and was contradicted by the seam it sat on; this one carries
"on the Anthropic wire today" and the collision is in a subordinate clause under that scope.
**Cure: name the wire in the clause too** — "the runtime's ruled reasoning control
(`reasoning_effort`, D-137 ruling 2) rides the OpenAI-compat arm only".

**A8 — the new `prove-on-throwaway.sh` claim is true of the fallback and false of the variable
it advertises.** `door.py:84-87`: "prove-on-throwaway.sh waits longer than this before giving
up." Verified: `build/identity/prove-on-throwaway.sh:145` is `wait_run door door-run 100 15`
= 100 × 15s = **25 minutes**, against `HARD_TIMEOUT_DEFAULT = 1200.0` = 20 minutes. **True as
written, for the default.** But the whole point of the hunk is that `DOOR_HARD_TIMEOUT`
re-points it without a landing — and the package's own new test uses `DOOR_HARD_TIMEOUT:
"2400"` (40 minutes) as its example, at which value the waiter gives up 15 minutes early. A
sentence asserting a standing relationship, in the comment that introduces the variable that
breaks it. Consequence is small: the proof script is RUNBOOK step 5 with the founder's hand on
it, not a merge gate, and it cannot mint an approval. **Cure: one clause** — "waits 25 minutes;
raise it alongside `DOOR_HARD_TIMEOUT`". *Separately:* that same script's line 145 comment
still names `HARD_TIMEOUT_SECONDS`, the constant this landing deletes. The coordinator's "grep
→ 0" is **correct for the repository** (I re-ran it: the only two hits at `2ab12f4` are
`tools/door.py:84` and `:227`, both rewritten here) and misses this one because
`prove-on-throwaway.sh` lives in `build/identity/` and **is not in the repository** — I
confirmed it is absent from `git ls-tree -r 2ab12f4`. So nothing stale lands; the campaign's
own kit carries a name that no longer exists.

**A9 — `_door()` still duplicates `_load()`** (round 1's A1, uncured, still an advisory).
`test_door_verdict.py:131-137` is byte-equivalent to `_load()` at 45-49 and re-imports
`importlib.util` already imported at line 32. Six lines and one import.

**A10 — `door.py:321` is now 149 characters** (the head line, which gained `max_tokens`).
Long-line counts, measured with the same filter on both sides after I got it wrong once:
`door.py` 1→2, `test_door_verdict.py` 6→8, the other four unchanged. **No gate risk** — the
repository has no lint configuration at all, a fact a prior door recorded at
`evals/records/door-the-fifth-arm-2026-09-01.md:279-280`. Style only, but 149 is the longest
line in the file by 49 characters and it is an f-string that would split cleanly.

**A11 — the banner paragraph I was asked about is sound; its neighbours undercount.** Taking
"WHAT IS VERIFIED BY READING" sentence by sentence against my own round-1 reading: "the code
door read Anthropic's effort page" **TRUE**; "the field is `output_config.effort`" **TRUE**
("Set `output_config.effort` on the request"); "the level `max` is available on
`claude-fable-5-1`" **TRUE** (the levels table's `max` row names Claude Fable 5.1 explicitly);
"no beta header is needed" **TRUE** ("available on all supported models with no beta header
required" — and true *of what the door does*, top-level effort; per-message effort is a beta,
which the door does not use); "the cap at that level must be large because it counts thinking"
**TRUE in substance**, though "must" is firmer than the page's "set a large `max_tokens`" —
the API accepts a small cap and truncates, so "should" is the honest verb; "the reason the cap
is now a fallback of 64,000" — **this is B2**. The exit-path sentences ("exits 2, posts a
COMMENT and fails its job … the flip refuses, because its pre-flight counts only a verdict")
are **TRUE and I traced every step of that path myself in round 1**. *Outside the paragraph I
was asked about, and flagged only because I read them:* the MECHANISM paragraph names **three**
variables and "the new variable" (singular) where the workflow now exports **four**
(`DOOR_HARD_TIMEOUT` appears nowhere in the banner), and THE WITNESSES paragraph's "four
tests" is right but describes three properties for a witness that guards four. Placeholders
will fill the counts; these are prose words, not placeholders. **The banner door's, not mine
— passed along, not adjudicated.**

---

# THE VERDICT

Every round-1 finding I raised as BLOCKING or DEFECT is cured, and cured at the root rather
than at the symptom: the cap and the timeout became variables in the same idiom as the model
and the effort, so the ruling's escape hatch now reaches every knob the effort makes
load-bearing; the key is stripped at the read; `_clean_env` grew the three names before they
could repeat D1; and A2's literal pin came out without losing the guard that made it worth
having — proven by the `""`/`"xhigh"` mutant pair. The new witness is real: three separate
mutations red it, and it is the first test in this suite that measures the request's *budget*
rather than its *names*. 40 green at the current tip. The runtime is still byte-identical, at
193 bytes, re-proven against `2ab12f4`.

It is refused on one sentence, in three copies. The cure attached a real number to the wrong
half of the page — and the words it dropped were mine, written in round 1 precisely because I
had noticed the Fable 5.1 section gives no figure. A landing whose entire subject is that a
file must not assert a model fact it cannot support should not ship asserting a documentation
fact it cannot support, least of all in the banner, which is the copy that outlives the memory
of where the number came from.

No code changes. No re-test. Three sentences, and the number stays.

CODE REFUSED

---

# ROUND 3

**Same door:** Claude Opus 5, 1M context (`claude-opus-5[1m]`); effort not readable from
inside this process and therefore not asserted.
**Against:** `main = 2ab12f4`, all six re-diffed. `189 insertions(+), 22 deletions(-)`.

**ROUND 3 FINDINGS — all NEW this round: 0 BLOCKING · 1 DEFECT · 1 ADVISORY.**
D5 (`router.py`'s cure states a false universal about its own callers) · A12 (the effort
level a scope-word is attached to, in two places).

**B2 and A8 are CURED. A7's cure introduced D5.**

---

## NOTHING ELSE MOVED — CONFIRMED

Hunk counts against `2ab12f4` are identical to round 2 in every file: `door.py` 7,
`provider.py` 3, `router.py` 1, `door.yml` 4, `test_door_verdict.py` 5, `test_provider.py` 1.
The stat moved `183+ → 189+` (deletions unchanged at 22) — **+6 lines, all comment or
assertion-message text.**

I extracted every changed **code** line in `door.py` (stripping comment and blank lines from
the diff) and it is byte-for-byte the set I cleared in round 2: the two constant renames,
`MODEL_DEFAULT`/`EFFORT_DEFAULT`, `call_model`'s three parameters and the `.strip()`, the
seam-call forwarding, the three argparse flags, the head line, the call site. **No new code.**

`router.py`: filtering the diff to non-comment lines returns **nothing** — comment-only,
mechanically confirmed, not eyeballed.

**40 tests green** on the clone at `2ab12f4` with all six applied (`Ran 40 tests in 24.370s /
OK`), as claimed for a wording-only change.

---

## THE THREE SENTENCES

### The effort page, quoted once more so the record carries both — verbatim, from the page I fetched in round 1 (`platform.claude.com/docs/en/build-with-claude/effort`, reached via the `docs.anthropic.com` 301)

**The Fable line**, the whole of what its section says about the cap:

> "**Recommended effort levels for Claude Fable 5.1** — Claude Fable 5.1 supports all five
> effort levels. **Start with `high`, the default.** Step up to `xhigh` or `max` for the most
> capability-sensitive agentic and coding work, and step down to `medium` or `low` for routine
> or latency-sensitive work once your evals show quality holds. **At `high` and above, set a
> large `max_tokens`. It's a hard limit on total output (thinking plus response text).** The
> same recommendations apply to Claude Mythos 5.1."

**The Opus-family line**, which carries the number (this instance from the Claude Opus 4.8
section; the Opus 4.7 and Opus 5 sections carry the same sentence):

> "When running Claude Opus 4.8 at `xhigh` or `max` effort, set a large `max_tokens` so the
> model has room to think and act across subagents and tool calls. **Starting at 64k tokens
> and tuning from there is a reasonable default.**"

**No number appears in the Fable 5.1 section. The number appears only in the Opus sections.**

### B2 — **CURED at every site.** Verified by grep, not by reading the cover note.

`grep -rn "Fable\|fable"` over the six staged files returns **three** hits, and `64k|64_000`
returns **four**. Every one checked:

| Site | Says | Verdict |
|---|---|---|
| `door.py:90-95` | "tells Claude Fable 5.1 callers only to 'set a large max_tokens' ('a hard limit on total output (thinking plus response text)') and names 64k as the starting point for **the Opus family** … that figure is **carried over** here" | **TRUE** — both quoted fragments verbatim; "only" is accurate |
| `test_door_verdict.py:255-258` | "names 64k … for **the Opus family** … and tells Fable 5.1 callers only to set a large cap; the fallback **carries that figure over**" | **TRUE** |
| banner, MECHANISM | "the cap … names as the starting point for **the Opus family** at that effort, **carried over for Fable 5.1**, which the page tells only to set a large cap" | **TRUE** |
| banner, VERIFIED BY READING | "**the page's own figure is 64k, named for the Opus family**" | **TRUE** |
| `land-msg-model-draft.txt:16-17` | "64k is the effort page's starting point for **the Opus family**, carried over" | **TRUE** |
| `land-msg-model-draft.txt:36-37` | "a large cap because it counts thinking (64k **named for the Opus family**; hence …)" | **TRUE** |

The four words I dropped in relay are back in all six places, and the carry-over is named as a
carry-over rather than as the page's own advice for this model. **B2 closed.**

### A8 — **CURED.** `door.py:85-88` now reads "prove-on-throwaway.sh waits longer than this
**FALLBACK** before giving up; **a hand that raises the variable must raise that wait too.**"
True (25 min > the 1200s fallback) and it names the coupling the variable creates. The stale
`HARD_TIMEOUT_SECONDS` mention lives in `build/identity/prove-on-throwaway.sh`, which I
confirmed in round 2 is **not in the repository** — routing it to that script's own door is
correct and nothing stale lands here. **Accepted.**

---

## DEFECT

### D5 — `router.py`'s new sentence states a universal about its own callers that a grep of those callers refutes

`packages/spine/understand/router.py:196-201`, the cure for A7:

```python
    if spec.wire == "anthropic":
        # the ROUTER passes no reasoning control on the Anthropic wire today:
        # the seam takes `effort` (carried as output_config.effort, for the
        # door under the founder's ruling of 2026-09-10), and no runtime caller
        # on this wire passes one, so none is passed from here. (The
        # OpenAI-compat wire below carries its own ruled `reasoning_effort`.)
```

**"no runtime caller on this wire passes one" is FALSE.** `packages/spine/worker.py:1408-1436`:

```python
    if model is None:
        provider, model = route.provider, (route.model_id, route.model_version)
    else:
        provider = HEALTH_PROVIDER
    …
        call=build_call(
            provider=provider, model=model[0],
            …
            # FOUNDER-RATIFIED "medium" for the understand steps
            # (D-137 ruling 2, 2026-08-26) — a reasoning control, not a
            # sampling param; …
            reasoning_effort="medium"),
```

`reasoning_effort="medium"` is passed **unconditionally**, and the claim fails on **both**
branches of the provider choice:

- **the `else` branch** — `HEALTH_PROVIDER` is literally `"anthropic"`
  (`packages/spine/understand/health_store.py:69`), so this path is a runtime caller on this
  wire passing a reasoning control;
- **the `if` branch** — `route.provider` comes from a ratified routing row, and `"anthropic"`
  is a legal value: it is the first entry in `PROVIDERS` (`router.py:51`), and `build_call`
  raises only for names *absent* from that dict.

Either way the value reaches `build_call`, takes the `spec.wire == "anthropic"` branch, and
is **silently dropped** — no log, no raise, no mention.

**Why this is worse than what it replaced, and why I am refusing on a comment.** Round 1's
D2 was ambiguous under a wide reading. Round 2's A7 was narrowly true under its own scoping
clause, which is why I graded it an advisory and did not refuse. This one is a **universally
quantified, checkable claim with no reading that saves it** — one `grep build_call` over the
spine refutes it. And it is a regression in substance as well as truth: the original
round-1 comment at least gestured at the drop ("is not taken"), where this one denies that
there is anything to drop. A door reading `router.py` next year will believe no caller passes
a reasoning control on that wire, and will be wrong.

**The lazy cure is deletion, not a better clause.** The comment needs no claim about callers
at all. "The router does not forward a reasoning control on this wire; a caller's
`reasoning_effort` is dropped here, because Anthropic's control is `output_config.effort`,
which the seam now takes" is true, shorter, and documents the silent drop instead of denying
it. Two lines. No code, no re-test.

**The pattern, said once because it is the durable part.** Three rounds, three findings, and
all three are the same species: **a sentence about another file's behaviour, written from
memory instead of from a grep.** D2 (what the seam takes), B2 (what a docs page says about
which model), D5 (what the runtime's callers pass). The code in this package has been correct
since round 1 and every mutant has behaved as advertised. What keeps failing is prose that
asserts a fact about something outside the file it sits in. Round 4 is one comment — but the
method fix is the one worth keeping: **if a comment names another file, run the grep and paste
the result before writing the sentence.**

---

## ADVISORY

**A12 — the effort levels a scope-word is attached to, in two places.** `door.py:93-94` says
the page names 64k "for the Opus family **at the same levels**", and
`test_door_verdict.py:256` says "for the Opus family **at high effort and above**". The
Opus 64k sentences are scoped to "**at `xhigh` or `max` effort**"; it is the *Fable* sentence
that is scoped "**At `high` and above**". So both sites hand the Opus figure the Fable
section's scope, which is one level wider than the page grants it. **Nothing acts on it** —
the door runs at `max`, inside both scopes, and the figure's owner is now correctly named,
which was B2's whole substance. Naming it because I was asked to check these sentences and it
is the residue of the same imprecision; **it is not a repeat of B2** and I would not refuse on
it. Cure, if taken: "at `xhigh` and `max`".

---

# THE VERDICT

B2 is closed at all six sites, verified by grep rather than by trusting the summary, and the
two effort-page lines are now quoted in this record so no future round has to re-derive which
section owns the number. A8 is closed and names the coupling it created. Nothing else moved:
hunk counts identical in all six files, the +6 lines are all prose, and filtering the diffs to
non-comment lines returns the round-2 code set unchanged in `door.py` and literally nothing in
`router.py`. 40 green.

It is refused on one clause. A7's cure replaced a narrowly-true sentence with a false one, and
the falsity is not subtle: `worker.py` passes a founder-ratified reasoning control into
`build_call` on every call, `HEALTH_PROVIDER` is `"anthropic"`, and `"anthropic"` is a legal
ratified route — so a runtime caller on that wire does pass one, and this branch quietly
throws it away. The comment now denies the existence of the very behaviour a reader most needs
to know about.

One comment. No code, no re-test. And the shortest correct version is shorter than what is
there.

CODE REFUSED

---

# ROUND 4

**Same door:** Claude Opus 5, 1M context (`claude-opus-5[1m]`); effort not readable from
inside this process and therefore never asserted in four rounds.
**Against:** `main = 2ab12f4`, all six re-diffed. `189 insertions(+), 22 deletions(-)`.

**ROUND 4 FINDINGS — all NEW this round: 0 BLOCKING · 0 DEFECT · 0 ADVISORY.**

**D5 and A12 are CURED. No new finding.**

---

## THE FOUR CHECKS

### 1. The router sentence, against `worker.py:1408-1436` and both branches

`packages/spine/understand/router.py:196-202`:

```python
    if spec.wire == "anthropic":
        # The router does not forward a reasoning control on this wire; a
        # caller's `reasoning_effort` is dropped here, because Anthropic's
        # control is `output_config.effort`, which the seam now takes (for the
        # door, under the founder's ruling of 2026-09-10) and the router does
        # not yet map to.
        return make_anthropic_call(max_tokens=max_tokens, **kw)
    return make_openai_compat_call(max_completion_tokens=max_tokens,
                                   path=spec.path,
                                   reasoning_effort=reasoning_effort, **kw)
```

Clause by clause:

- **"The router does not forward a reasoning control on this wire"** — **TRUE.** The
  anthropic branch passes `max_tokens=max_tokens, **kw`, and `kw` (`router.py:191-195`)
  holds only `model, api_key, first_progress_seconds, hard_timeout_seconds, host, port, tls`.
- **"a caller's `reasoning_effort` is dropped here"** — **TRUE**, and this is the sentence
  D5 asked for. `worker.py:1436` passes `reasoning_effort="medium"` into `build_call`
  unconditionally, and reaches this branch on **both** provider paths: the `else` branch,
  where `provider = HEALTH_PROVIDER` and `HEALTH_PROVIDER = "anthropic"`
  (`health_store.py:69`); and the `if` branch, where `route.provider` may legally be
  `"anthropic"`, the first entry in `PROVIDERS` (`router.py:51`). The comment now **states**
  the drop where round 3's version denied it.
- **"because Anthropic's control is `output_config.effort`, which the seam now takes … and
  the router does not yet map to"** — **TRUE.** The seam takes `effort` and carries it as
  `output_config.effort` (`provider.py:111`, `:156-157`); the router maps nothing onto it.
  "not yet" is the honest word: unmapped, not impossible.
- **No claim about callers remains** — confirmed by reading, and by the sweep below: the
  comment names no other file at all. **The cure was deletion of the cross-file claim, not a
  better version of it.** That is the right shape, and it is shorter than what it replaced.

### 2. The two scoped sentences, against the page lines this record already carries

`door.py:90-95` — "The output cap counts THINKING as well as the answer **at `high` effort and
above**. Anthropic's effort page tells Claude Fable 5.1 callers only to 'set a large
max_tokens' ('a hard limit on total output (thinking plus response text)') and names 64k as
the starting point for the Opus family **at `xhigh` and `max`**; that figure is carried over
here."

`test_door_verdict.py:255-258` — "names 64k as the starting point for the Opus family **at
xhigh and max**, and tells Fable 5.1 callers only to set a large cap; the fallback carries
that figure over".

Against the two lines quoted verbatim in round 3: the Fable section is scoped **"At `high` and
above, set a large `max_tokens`. It's a hard limit on total output (thinking plus response
text)"**, and the Opus 64k sentence is scoped **"When running Claude Opus 4.8 at `xhigh` or
`max` effort … Starting at 64k tokens"**. Both sites now attach **"high and above" to the
counts-thinking clause only** — the Fable section's own scope — and **"xhigh and max" to the
64k figure** — the Opus sections' own scope. **A12 cured; both scopes are now the page's.**

### 3. The non-comment diff of `door.py` and `router.py` — unchanged from round 3

`router.py`: filtering the diff to non-comment lines returns **nothing**. Comment-only,
mechanically confirmed for the second round running.

`door.py`: **31 changed code lines** (md5 of the code-only diff
`20685527630139714caef9aaf1c3a049`), and 31 is exactly the set I enumerated line by line in
round 3 — the two constant renames (4), `MODEL_DEFAULT`/`EFFORT_DEFAULT` (3), `call_model`'s
signature and the `.strip()` (7), the seam-call forwarding (4), the three argparse flags (9),
the head line (2), the call site (2). **No code moved in rounds 3 or 4.**

### 4. Nothing else moved

Hunk counts against `2ab12f4` identical to rounds 2 **and** 3 in every file — `door.py` 7,
`provider.py` 3, `router.py` 1, `door.yml` 4, `test_door_verdict.py` 5, `test_provider.py` 1
— and the stat is byte-for-byte round 3's `189+ / 22−`. `provider.py` and `test_provider.py`
remain byte-identical to round 1.

**40 tests green** (`Ran 40 tests in 21.795s / OK`). **`py_compile` clean** on all five Python
files, run myself rather than accepted.

**The runtime is still byte-identical**, re-proven against `2ab12f4` for the fourth time:
`runtime body — main: 193 staged: 193 IDENTICAL: True`.

---

## THE SWEEP — every remaining cross-file claim in the package, since three of four findings were that species

`grep -rnoE` over all six files for references to another file returns **25 hits**, and every
one has been verified in this record:

| Reference | Sites | Verified |
|---|---|---|
| `RULINGS_2026-09-08.md` ruling 7 | `door.py:59`, `test_door_verdict.py:215` | round 1 — read in full |
| `DECISIONS.md` D-015 | `door.py:66` | round 1 — `DECISIONS.md:626-627`, exclusion scoped to the runtime |
| `prove-on-throwaway.sh` | `door.py:87` | round 3 — `wait_run door door-run 100 15` = 25 min > the 1200s fallback |
| `router.py` (the `.strip()` reason) | `door.py:229` | **re-checked now**: `router.py:187-190` says near-verbatim what `door.py:229-232` attributes to it |
| `RUNBOOK.md` steps 9 / 1–7 | `door.yml:11, 19, 65` | round 1 — against `build/identity/RUNBOOK.md` |
| `THE_HANDOFF.md`, `tools/door.py` self-refs | 11 sites | pre-existing docstring and fixture text, untouched by this package |

`router.py`'s cured comment appears in none of them, because it no longer names another file.

---

# THE VERDICT — **SAFE**

Four rounds. The code has been correct since round 1 and never moved after round 2: the same
31 changed lines in `door.py`, comment-only in `router.py`, byte-identical `provider.py`, and
a runtime request that is 193 bytes on both sides of the diff every time I have measured it.
Every witness earns its place — six mutations across the rounds RED the right tests, and the
two that must stay GREEN (`MODEL_DEFAULT` reverted, `EFFORT_DEFAULT = "xhigh"`) do, because
the ruling forbids pinning the name and permits the second-highest effort.

The ruling is honoured in mechanism, not in assertion: four repository variables re-point the
model, the effort, the output cap and the hard timeout without a landing, each through the
same empty-means-unset idiom, each witnessed; the fallbacks are named as fallbacks; no file
pins the model as a permanent fact; and the one knob that round 1 refused for being
unreachable is now reachable. The API shape is confirmed against Anthropic's own page, and
where it could still be wrong on the wire, the path is exit 2 → COMMENT → the flip's
pre-flight refuses, which I traced end to end and which no mutation could turn into an
approval.

The three findings that took four rounds were all one species — a sentence about another
file's behaviour written from memory — and all three are now cured by grep or by deletion. The
last one was cured by deleting the claim, which is the right answer and the shorter one.

**Still open, and none of it refusal-grade for the code:** `_door()` still duplicates
`_load()` (A1/A9, six lines); `output_config` is assigned as a whole key (A3, no caller wants
a second field yet); two long lines in a repository with no lint configuration (A4/A10); the
organisation's Anthropic retention setting, which only the founder can check and which fails
loud and re-points without a landing (A6); ruling 7's third clause, routed to phase 4 and
accepted (D4). **And one that belongs to another door, restated so my verdict is not read as
clearing it:** the banner draft still says "the **three** variables" and names
`DOOR_HARD_TIMEOUT` nowhere, though the workflow now exports four (A11). **That is the banner
door's to refuse or pass, not mine.**

CODE SAFE

---

# ROUND 5

**Same door:** Claude Opus 5, 1M context (`claude-opus-5[1m]`); effort not readable from
inside this process and never asserted.
**Against:** `main = 2ab12f4`, all six re-diffed. `199 insertions(+), 23 deletions(-)`.

**ROUND 5 FINDINGS — all NEW this round: 0 BLOCKING · 1 DEFECT · 1 ADVISORY.**
D6 (the deferral's stated reason is the half that does not hold; the half that does was
dropped from the ruling record in relay) · A13 (the hole is narrower than the paragraph
implies, and saying so would strengthen it).

**The decision to keep `pull_request` is CORRECT and I confirm its technical premise below.
The reason written into the tree and the banner is not the reason that holds.**

---

## 1. ONLY `door.yml` MOVED, AND ONLY ITS COMMENTS — CONFIRMED

Per-file insertions against `2ab12f4`, round 4 → round 5: `door.py` 62 → **62**,
`provider.py` 11 → **11**, `router.py` 7 → **7**, `test_door_verdict.py` 91 → **91**,
`test_provider.py` 31 → **31**, `door.yml` 9 → **20**. Hunk counts identical everywhere
except `door.yml` (4 → 5, the comment block becoming its own hunk). `door.py`'s code-only
diff md5 is **`20685527630139714caef9aaf1c3a049`** — byte-for-byte round 4's.

**`door.yml`'s non-comment diff against main is exactly four lines**, and it is round 4's
reading unchanged:

```
-        run: echo "…(RUNBOOK.md steps 1-4); no verdict, no review."
+        run: echo "…(RUNBOOK.md steps 1-7); no verdict, no review."
+          DOOR_EFFORT: ${{ vars.DOOR_EFFORT }}
+          DOOR_MAX_TOKENS: ${{ vars.DOOR_MAX_TOKENS }}
+          DOOR_HARD_TIMEOUT: ${{ vars.DOOR_HARD_TIMEOUT }}
```

**The trigger block is byte-identical to main** — `on: pull_request` with
`types: [opened, synchronize, reopened, ready_for_review]`. No `pull_request_target`, no
`workflow_run`. **`permissions:` is still `contents: read`.** **`concurrency:` unchanged.**
**Step count 10 in the package and 10 at main** — the fetch step is gone, as declared.

**40 tests green** (`Ran 40 tests in 22.879s / OK`). **`py_compile` clean** on all five
Python files, run myself.

---

## 2. THE PARAGRAPH'S CLAIMS

### (a) Under `pull_request` the workflow runs from the pull request's ref — **CONFIRMED**

GitHub's own documentation, fetched this session
(`docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows`):

> "**pull_request**: The workflow file comes from the pull request's head branch."
> `GITHUB_REF`: "PR merge branch `refs/pull/PULL_REQUEST_NUMBER/merge`".

Independently corroborated inside the repository at
`evidence/doors/banner-door-door-identity.md:776` and `:1055` — "runs the workflow from the
pull request's ref". *(A correction to the brief I was given: I did not measure this in
rounds 1-4, and I am not letting a measurement be attributed to me that I did not make. It is
confirmed here, now, from the documentation and from that door's record.)*

### (b) With `contents: write` + `pull_requests: write`, such a pull request can approve **and** merge — **CONFIRMED**, and here is what the merge needs

The App's token is minted by `create-github-app-token` and carries the **App's installation
permissions**, which are independent of this workflow's `permissions: contents: read` (that
governs `GITHUB_TOKEN` only). So a pull request that edits `door.yml` runs its own edited
workflow, mints that token, and can call any endpoint the installation allows. To merge it
needs, and now has:

1. **The required approving review** — satisfied by the App's own `APPROVE` via
   `POST /repos/{repo}/pulls/{n}/reviews`, which needs `pull_requests: write` (the App
   already holds it; it is how the door posts verdicts at all). GitHub's bar on
   self-approval binds the pull request's *author*, and the App is not the author.
2. **`contents: write`** for `PUT /repos/{repo}/pulls/{n}/merge` — granted 2026-09-10.
3. **Any required status check green** — and the same edited workflow can make its own job
   green trivially, since it is the thing being edited.

The parenthetical "its approval did not count without it — measured on a throwaway" is
**TRUE** and evidenced: ruling item 9 records `required_approving_review_count: 1`,
`enforce_admins: true`, the App's `APPROVED` posted, `reviewDecision` staying
`REVIEW_REQUIRED`, the merge refused, and the rollback clean, at
`evidence/identity/proof-run-20260909T213121Z.txt`.

### (c) `pull_request_target` / `workflow_run` attach the check run to the base commit — **CONFIRMED**

From the same documentation page, verbatim:

> "This event runs in the context of the default branch of the base repository, rather than in
> the context of the merge commit, as the `pull_request` event does."

and the environment table for `pull_request_target`:

> `GITHUB_SHA`: "**Last commit on default branch**" · `GITHUB_REF`: "**Default branch**"

A workflow run's check run is created against its `GITHUB_SHA`. For `pull_request_target`
that is the default branch's tip, not the pull request's head. **The deferral's technical
premise is CONFIRMED — so the decision to keep `pull_request` is right, and I would have
reached it too.** What it is *because of* is the subject of D6.

### (3) The register — **CORRECT, and nothing claims the hole is closed**

The paragraph sits under the file's existing heading **"WHAT THIS DOES NOT DEFEND AGAINST"**;
it states the hole in the active voice ("can now … approve AND merge itself, and no key need
leak"), says the cure "is NOT taken here", and closes **"Named, not defended, until then."**
I grepped the six staged files for any claim of closure or mitigation of this class and found
none. The banner draft matches ("named there and **not taken here**"). **Register accepted —
this is the right way to ship a known hole.**

### (4) py_compile and the 40 tests — done, above.

---

## DEFECT

### D6 — the deferral rests on §4.5's count, which does not count the door; the reason that *does* hold was written in the ruling record and dropped on the way into the tree

The staged `door.yml` comment:

> "…it is NOT taken here, because those triggers attach the check run to the base commit
> rather than the pull request's head, **which the ceremony's §4.5 count reads** — an
> experiment on a throwaway must settle that first."

I ran the grep the process commitment calls for. `exchange/THE_HANDOFF.md` §4.5, verbatim:

> "**All nine runs must read `completed|success`.** The nine, by name:
> `AI code review (advisory)` · `console witnesses (vitest)` · `success-condition (the
> oracle)` · `shard 1 of 6` … `shard 6 of 6`"

and §4.6's merge condition 2:

> "The raw API shows **nine check runs**, every one `completed|success`."

**The door's check run is not among the nine, and the ceremony counts nine, not ten.** If the
door's run moved to the base commit, all nine named runs would still sit on the head, still
green, and §4.5 and §4.6.2 would both still pass. **§4.5's count is not what the move puts at
risk.** *(The brief I was given calls it "the ceremony's §4.5 'ten check runs on the head'
count". There is no ten: `grep -riE "all ten|ten check runs"` over `THE_HANDOFF.md` returns
nothing.)*

**The reason that does hold is one clause away, and its author already wrote it.** The ruling
record's item 9, same hand, same day:

> "…attach the workflow's check run to the base commit rather than the pull request's head,
> which the ceremony's §4.5 count **and any required status check** read from"

**That second half is the operative one.** RUNBOOK step 9 flips branch protection; if the
door's job becomes a required status check on the head — which is exactly the alternative
route ruling item 9 names — a check run attached to the base commit never appears on the head
and the pull request becomes permanently unmergeable. That is decisive, unlike §4.5. **The
workflow comment and the banner draft both kept the half that fails and dropped the half that
holds.**

**Why I am refusing on a comment.** The paragraph's whole job is to justify not closing a
self-approval-and-self-merge hole. A justification whose operative link does not hold is worse
than a shorter one: the next reader checks §4.5, finds nine names without the door, concludes
the deferral was unfounded, and the change that follows is `pull_request_target` — the
pwn-request shape, on a workflow that runs `python3 tools/door.py` out of a checked-out tree.
**A wrong reason for a right decision is how the right decision gets reversed.**

**And this is the fourth instance of the one species this record has named three times** —
D2, B2, D5, now D6: a sentence about another file's content written from memory. Round 4
recorded the commitment that "a sentence in this package that names another file's behaviour
is preceded by the grep and its result." This paragraph is the first sentence added *after*
that commitment, it names another file, and one `grep -n "### 4.5" -A 22 exchange/THE_HANDOFF.md`
would have caught it. Said once, without moralising: **the commitment is right and it was not
run on the sentence that most needed it.**

**Cure — four words, already written, in two places.** Copy the ruling record's own phrasing
into `door.yml` and the banner: "…which the ceremony's §4.5 count **and any required status
check** read from". Better still, since §4.5's nine do not include the door: drop §4.5 from
the clause and keep the required status check, which is the true reason on its own. **No code,
no re-test.**

---

## ADVISORY

**A13 — the hole is narrower than the paragraph implies, and saying so costs one clause.**
Secrets are not passed to workflow runs triggered by pull requests **from forks**, so the
self-approval path requires a branch **in the repository itself** — i.e. a principal who
already has push access. That is exactly the "maker that controls its own source" class the
surrounding paragraph says was already outside the defended set, so nothing here contradicts
the text; but a reader who does not know the fork rule will read the hole as open to any
contributor. Naming the bound would make the disclosure *more* credible, not less, and it
costs a clause: "the path needs a branch in this repository — a fork's pull request gets no
secrets." **Strengthening, not a correction. Not a reason to refuse.**

---

# THE VERDICT

The delta is exactly what was declared: only `door.yml` moved, only its comment block, the
trigger and `permissions` and `concurrency` blocks are byte-identical to main, the fetch step
is gone, the step count is back to 10, the other five files are untouched with `door.py`'s
code-only diff at the same md5 as round 4, 40 green, `py_compile` clean. Declaring the delta
rather than letting me find it was the right call and it is what let this be a narrow read.

The security judgement is right, and I confirmed its premise rather than taking it: GitHub's
documentation says `pull_request` runs the workflow file from the head branch, and says
`pull_request_target` runs "in the context of the default branch … rather than … the merge
commit" with `GITHUB_SHA` as the default branch's last commit — so the check run does attach
to the base. Keeping `pull_request` and naming the hole is the correct call, and the register
it is named in — under "WHAT THIS DOES NOT DEFEND AGAINST", ending "Named, not defended, until
then" — is the right one. Nothing in the package claims the hole is closed.

It is refused on the reason, not the decision. The clause that justifies deferring rests on
§4.5, and §4.5 counts nine runs by name with the door among none of them — so the thing the
comment says is at risk is not at risk. The thing that *is* at risk is a required status check
on the head, and the ruling record says so in the same sentence, four words that did not
survive the trip into the tree and the banner.

Four words, in two files. The decision stands; only its reason needs to be the true one.

~~CODE REFUSED~~ — **SUPERSEDED by the correction below; see "ROUND 5 — CORRECTION". The round-5 verdict is CODE SAFE.**

---

## ROUND 5 — CORRECTION, BY EXTENSION. **D6 IS WITHDRAWN.**

**Everything above this line stands as written, because it is what I judged and how. It was
wrong, and the correction is here rather than in place of it.**

**How I found it.** My closing integrity sweep runs `git status --porcelain` on the platform
repository, which has read `0` in every round. This time it read **7**. A landing is in
flight in that repository's index — `evidence/doors/README.md`, `banner-door-vault.md`,
`records-door-141.md`, **`exchange/THE_HANDOFF.md`**, `fix_plan.md`, `session/HANDOFF_LOG.md`,
`session/harness/copilot.md` — staged, uncommitted, **HEAD still `2ab12f4`**.

**What the staged `THE_HANDOFF.md` says.** Two hunks, 17 changed lines, and both are §4.5 and
§4.6:

```
-**All nine runs must read `completed|success`.** The nine, by name:
+**All ten runs must read `completed|success`.** The ten, by name:
-2. The raw API shows **nine check runs, every one `completed|success`**.
+2. The raw API shows **ten check runs, every one `completed|success`** (§4.5).
```

and the staged list of the ten ends:

```
AI code review (advisory)      console witnesses (vitest)     success-condition (the oracle)
shard 1 of 6   …   shard 6 of 6
the door (libration-door)
```

**The tenth is the door's own check run, named, and required `completed|success` on the head.**

**So D6's premise is false against the tree this package lands into.** Once that landing
lands, §4.5's count *does* read the door's check run on the pull request's head, and moving
it to the base commit under `pull_request_target` *would* break §4.5 and §4.6 condition 2
exactly as `door.yml`'s comment says. **The comment's reason is right. My refusal was not.**

**What I actually got wrong, said exactly.** I judged §4.5 against `2ab12f4`, which is the
tip I was instructed to judge against and which is still HEAD — and against that commit every
sentence of D6 is true: §4.5 does say nine, §4.6.2 does say nine, and the door is in neither.
What I did not do was ask whether the ceremony text the comment describes was itself in
flight. **The brief's phrase "the ceremony's §4.5 'ten check runs on the head' count" was
correct and I called it a false count.** It was reporting the ceremony as amended; I checked
the ceremony as committed, found nine, and did not consider that a comment written today might
describe a §4.5 that lands today. **A door that keys on a tip must ask whether the thing it is
checking is one of the things moving** — the same class of error as reading a row that cannot
distinguish two states and picking one.

**D6 is WITHDRAWN. It was not a defect.**

**What survives, and it is small:**

**A14 (ADVISORY) — the ordering is a real dependency and nothing names it.** `door.yml`'s
comment and the banner both describe §4.5 as it will be, not as it is at `2ab12f4`. If the
ceremony landing lands first the comment is true on arrival; if this landing lands first, it
describes a §4.5 one landing ahead of itself for as long as that gap lasts. The ruling record
carries the same forward reference, so this is a campaign-ordering matter and not a defect in
the package — **named so the ordering is a decision and not an accident.** It costs nothing to
land them in the stated order.

**A15 (ADVISORY, demoted from D6) — the dropped clause is now merely less complete.** The
ruling record's item 9 reads "which the ceremony's §4.5 count **and any required status
check** read from"; `door.yml` and the banner keep only the §4.5 half. With the staged §4.5
naming the door, **that half now carries the reason on its own**, so the drop no longer breaks
anything — it just says less than its source. Worth the four words on any future touch of the
paragraph; not worth a landing.

**Nothing else in this record moves.** The in-flight landing touches **none of the six**
staged files, and **§4.7 — which `tools/door.py` reads at run time to build its rubric — is
untouched** by it. Every measurement in rounds 1-5 stands.

---

# THE VERDICT, CORRECTED

The delta is exactly what was declared and I verified all of it: only `door.yml` moved, only
its comment block, the trigger and `permissions` and `concurrency` blocks byte-identical to
main, the fetch step gone, the step count back to 10, the other five files untouched with
`door.py`'s code-only diff at round 4's md5, 40 tests green, `py_compile` clean.

The security judgement is right and its premise is confirmed from GitHub's own documentation
rather than taken on trust: `pull_request` runs the workflow file from the head branch;
`pull_request_target` runs "in the context of the default branch of the base repository,
rather than in the context of the merge commit", with `GITHUB_SHA` as the default branch's
last commit — so the check run attaches to the base, and with the door now a named required
run on the head, that breaks the ceremony. Keeping `pull_request`, naming the hole under
"WHAT THIS DOES NOT DEFEND AGAINST", and closing "Named, not defended, until then" is the
correct shape, and nothing in the package claims the hole is closed. The disclosure of the
changed degree — approve *and* merge, no key leaking — is accurate, evidenced by the throwaway
proof, and I confirmed what the merge needs and that the App now holds it.

My one refusal this round rested on a §4.5 that is being amended in the same breath, by a
landing sitting in the index while I read the commit. I found it myself, in the last sweep,
and the finding is withdrawn in the open rather than quietly dropped.

Five rounds. All BLOCKING and DEFECT findings raised across them are cured, verified, or —
in this one case — withdrawn by the door that raised them. What remains is advisory: a
duplicate six-line helper, a whole-key `output_config` assignment with no second caller, two
long lines in a repository with no lint configuration, the organisation's Anthropic retention
setting that only the founder can check and that fails loud and re-points without a landing,
ruling 7's third clause routed to phase 4 and accepted, the landing-order dependency above,
four words that would make one clause match its source, and — **belonging to the banner door,
not to me** — a banner that still says "the *three* variables" and names `DOOR_HARD_TIMEOUT`
nowhere, though the workflow exports four.

CODE SAFE
