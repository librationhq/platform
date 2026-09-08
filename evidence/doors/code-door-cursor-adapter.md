# Independent code door — `session/harness/cursor.md`

**Door:** independent; made none of this change. The maker's account was not
used as evidence for anything below.
**Date driven:** 2026-09-08
**Landed baseline:** `main` `3bf4f8a`, tree clean (one untracked `.DS_Store`).
**Proposed:** `/Users/deepankerseth/Work/libration-campaign/build/cursor-fix/session/harness/cursor.md`
(153 lines; md5 `93c51228d6e1bd878404bd113e6a96a7`).
**Scratch:** `/tmp/door-cursor-1788856920-51840/` — clones A, C, D, E, F, G, all
shallow `--no-hardlinks` clones of `main` at `3bf4f8a`. The real repository was
never written to; every agent invocation used `--mode ask` (read-only).

Claims driven: **30**. Verdict at the end of this file.

---

## 1. CLI version and login — VERIFIED

**Claim (header):** CLI `2026.09.02-c22c1a3`, both `agent` and `cursor-agent` on
`PATH`, logged in.

```
$ agent --version         -> 2026.09.02-c22c1a3   (exit 0)
$ cursor-agent --version  -> 2026.09.02-c22c1a3   (exit 0)
$ command -v agent cursor-agent
/Users/deepankerseth/.local/bin/agent
/Users/deepankerseth/.local/bin/cursor-agent
$ agent status
✓ Logged in as [ACCOUNT REDACTED — the tool printed a real address here; the repo is T0 and pii-lint refused it. The observation that stands is that the CLI was logged in.]
```

Both names are symlinks to the same file,
`~/.local/share/cursor-agent/versions/2026.09.02-c22c1a3/cursor-agent`.

**VERIFIED** — version string exact.

---

## 2. The trust refusal — PARTIAL (substance verified; two defects in how it is written)

### 2a. Exit code, stdout, stderr channel — VERIFIED

Fresh clone `clone-A` at a path never seen by the tool:

```
$ cd <clone-A>; agent -p --mode ask "What is 2+2?" >out 2>err
EXIT_CODE=1
STDOUT_BYTES=0
STDERR_BYTES=340
```

Exit 1 — **VERIFIED**. Stdout 0 bytes, printed as a count, not inferred from an
empty-looking read — **VERIFIED**. Warning on stderr — **VERIFIED**.

**Additional support the file does not claim:** the refusal also fires in a
completely **empty directory** (no repo, no files at all). That is direct
evidence for the file's "refuses before it reads anything" and for trap 6.

### 2b. "stderr (357 bytes)" — FLAGGED

I measured **340**, not 357. Driven to root cause rather than reported as a
mismatch: the message body embeds the absolute workspace path, so the byte count
is a function of the path the reader happens to clone into.

| run | realpath length | stderr bytes |
|---|---|---|
| clone-A, `/private/tmp/door-cursor-1788856920-51840/clone-A` | 49 | 340 |
| probe, `/private/tmp/door-cursor-bytecount-probe-aaaaaaaaaaaaaaaaa/clone-A` | 66 | **357** |

66 − 49 = 17; 357 − 340 = 17. Exactly linear. I reproduced **357 on the nose** by
constructing a 66-character path.

So the maker's figure is a **true measurement of the maker's own scratch path**,
not a property of the tool. Published as a bare constant in an adapter that other
hands read on other machines, it is a number the next reader cannot reproduce and
will read as a defect in the file. This is the campaign's stale-number failure
mode in its "measured once, true then, not portable" species.

**FLAGGED.** Cure must satisfy: either drop the byte figure, or state it with the
variable named — e.g. "*a few hundred bytes on stderr, its length varying with the
length of the workspace path it prints*" — so that any reproduction agrees with
the text instead of contradicting it.

### 2c. The quoted block is not verbatim — FLAGGED

The file presents this in a fenced code block, unmarked, as what the tool prints:

```
⚠ Workspace Trust Required
  Cursor Agent can execute code and access files in this directory.
  • Run 'agent' interactively to decide
  • Pass --trust, --yolo, or -f if you trust this directory
```

What the tool actually prints (leading-space counts measured, blank lines shown):

```
 1: <BLANK>
 2: [0]  ⚠ Workspace Trust Required
 3: <BLANK>
 4: [2]    Cursor Agent can execute code and access files in this directory.
 5: [2]    Do you trust the contents of this directory?
 6: <BLANK>
 7: [4]      /private/tmp/.../clone-A
 8: <BLANK>
 9: [2]    To proceed, you can either:
10: [4]      • Run 'agent' interactively to decide
11: [4]      • Pass --trust, --yolo, or -f if you trust this directory
```

The block **drops three content lines** ("Do you trust the contents of this
directory?", the workspace path line, "To proceed, you can either:"), drops four
blank lines, and **re-indents both bullets from 4 spaces to 2**. Every line that
does survive is character-correct; the fault is elision presented as a transcript
with no ellipsis and no "abridged" marker.

**FLAGGED.** Cure must satisfy: either paste the block exactly as emitted
(path line included or replaced with a visibly elided placeholder such as
`<your workspace path>`), or keep the abridgement and mark it as one.

### 2d. "no door caught it" — VERIFIED

`grep -rn -- '--trust\|Workspace Trust\|trust gap'` over the whole repository
(excluding `.git`, `sheets/`) returns **zero** hits at `3bf4f8a`. No prior door
ruled on this. The maker's finding is new.

---

## 3. `--trust` vs `--force`/`--yolo` semantics — VERIFIED

`agent --help`:

```
  -f, --force    Force allow commands unless explicitly denied (default: false)
  --yolo         Alias for --force (Run Everything) (default: false)
  --trust        Trust the current workspace without prompting (default: false)
```

The file quotes `--trust` as *"trust the current workspace without prompting"* and
`-f`/`--yolo` as *"force allow commands unless explicitly denied"*. Both match the
help text word for word (only the leading capital lowered for mid-sentence
quotation, which is ordinary). The file's distinction — trust is about the
directory, force is about command approval — is exactly what the two strings say.

**VERIFIED.**

---

## 4. Both binaries exist and `--workspace` is real on both — VERIFIED

`--workspace <path-or-name>` appears in `--help` for both names (help line 53).
Since both names resolve to the identical binary, the flag is trivially real on
both.

**Additionally driven, because the reader depends on it and the file does not
claim it:** does `--trust` trust the *current* directory (as the help string says)
or the `--workspace` target? If only the former, the file's documented boot
command would still refuse. Driven from an unrelated cwd against a fresh,
never-trusted clone:

```
$ cd /tmp   (cwd=/private/tmp)
$ cursor-agent --trust --workspace <clone-G> -p --mode ask "…what file is the campaign's single door?"
EXIT=0  stdout_bytes=48  stderr_bytes=0
**`START_HERE.md`** — at the repository root.
```

The documented command shape in §2 works, and `--trust` covers the `--workspace`
target. **VERIFIED**, and §2's boot line is sound.

---

## 5. The `alwaysApply` canary (§1) — VERIFIED, reproduced independently and more strongly

Reproduced with my own phrase, my own clone, and a stronger control than the
maker's.

**Setup (clone-C).** Appended `PLATYPUS-VESTIBULE-7741-QUARTZ` to
`.cursor/rules/libration-campaign.mdc` and nowhere else.

```
$ grep -rl PLATYPUS-VESTIBULE-7741-QUARTZ <clone-C> | grep -v '/\.git/'
<CLONE>/.cursor/rules/libration-campaign.mdc
count = 1
```

Frontmatter confirmed `alwaysApply: true`.

**Run.** `agent -p --trust --mode ask --output-format stream-json` with a prompt
forbidding any file read, search or grep, and instructing `NOT LOADED` otherwise.

```
event types: (system,init) 1 · (user) 1 · (thinking,delta) 5 ·
             (thinking,completed) 1 · (assistant) 1 · (result,success) 1
ASSISTANT TEXT >>> 'PLATYPUS-VESTIBULE-7741-QUARTZ'
RESULT       >>> 'PLATYPUS-VESTIBULE-7741-QUARTZ'  is_error: False
```

**Zero `tool_call` events in the stream.** This is stronger than the maker's
design: the maker relied on the agent obeying an instruction not to read; the
event record shows no tool was invoked at all, so obedience is not being trusted.

**Negative control (clone-F), which the maker did not run.** Same phrase shape
(`TAMARIND-QUASAR-8812-FLINT`) planted in `README.md` only, with `.cursor/` and
`AGENTS.md` left intact, same prompt:

```
NEGATIVE CONTROL — TOOL CALLS: 0
FINAL ANSWER >>> 'NOT LOADED'
```

That rules out guessing and rules out covert reading. The rule mechanism, not
something else, is what put the phrase in context.

**VERIFIED.** §1's "The rule is in context before your first turn" holds.

---

## 6. The three-arm control (§1), third arm — VERIFIED (arm 3); PARTIAL on "all three"

**Setup (clone-D).** Removed `.cursor/`, `AGENTS.md`, `CLAUDE.md`. Verified no
residual `*.mdc`, `AGENTS.md`, `CLAUDE.md` or `copilot-instructions.md` anywhere
in the tree (`find`, excluding `.git`, returned nothing).

**Run.** The bare question, verbatim: `what is the next action and whose call is it?`

12 tool calls: one glob, two greps, then reads of
`session/STATE.toml`, `session/HANDOFF_LOG.md`, `START_HERE.md`. Answer:

> The next action is **docket item 0 — THE STAMP**, and it is **the founder's
> call**, not yours. … Status: `waiting-on-founder`; Waits on: `his word to run
> the freeze`; `founder_open` item `stamp-word` … The latest handoff log entry
> (2026-09-07) says the same thing: *"The stamp, on his word."* … **Do not run
> `--freeze` without his word.**

That is correct against `HANDOFF_LOG.md`'s newest entry ("**what is next** The
stamp, on his word") and `STATE.toml`.

**VERIFIED** for arm 3 — the strongest arm — and therefore the section's
conclusion, *"the state is carried by the artifacts, not by any tool's rule
mechanism,"* **holds**.

**PARTIAL** on the sentence "All three answered correctly": I drove arm 3 only,
as briefed. Arms 1 and 2 rest on the maker's account and are not independently
confirmed here. Arm 3 passing makes arms 1 and 2 strictly easier, so this is a
coverage note, not a doubt.

---

## 7. Traps 6, 7, 8 — all VERIFIED

**Trap 6 (trust refuses before the door is read).** Verified by §2 above; the
refusal in an **empty directory** is the direct proof that nothing is read first.

**Trap 7 (buffering, and loss when the stream drops).** Launched a long
`-p --mode ask` run and sampled every 3 s:

```
t= 3s child_alive=yes stdout_bytes=0   ps -Ao args=5
t= 6s child_alive=yes stdout_bytes=0   ps -Ao args=6
…
t=24s child_alive=yes stdout_bytes=0   ps -Ao args=6
=== kill -TERM (simulating a dropped run) ===
FINAL stdout_bytes=0   stderr_bytes=0
```

Nothing on stdout for 24 s of real work, and killing it cost the **entire**
transcript — 0 bytes. **VERIFIED.**

*Nuance for the record (not a defect):* this is the behaviour of the default
`--output-format text`, which is what §2's command uses. With
`--output-format stream-json` events **do** arrive incrementally (my arm-3 run
accumulated 84,886 bytes progressively). The file does not draw the distinction;
its advice — foreground, with a timeout — is correct either way.

**Trap 8 (`pgrep` blind, `ps -Ao args` not).** Same run, same samples:

```
pgrep cursor-agent      = 0   for all 8 samples
pgrep -f cursor-agent   = 3 (first sample), then 4
ps -Ao args | grep -c   = 5, then 6
```

`pgrep` by name saw **nothing** across 24 s while the session was demonstrably
alive. The mechanism is visible in `ps -Ao args`: the process is
`.../versions/2026.09.02-c22c1a3/node .../index…` — the executable is **`node`**,
and the string `cursor-agent` appears only in the path, which `pgrep`'s default
name match never examines. **VERIFIED**, and the file's "three processes were
running" matches my first sample exactly (`pgrep -f` = 3).

*Precision note:* the sentence "`pgrep` does not see it" is true of bare `pgrep`
and false of `pgrep -f`. The recommendation (use `ps`) is sound and the failure it
warns about is real and reproduced; noting only so the sentence is not read as
absolute.

---

## 8. The header's self-correction — FLAGGED

**Claim (new header):** "An earlier version of this line said **no binary was
installed** and nothing below had been observed running; that was true when
written and is not now."

**What the earlier version actually says** (`git show main:session/harness/cursor.md`,
lines 3–5):

```
*From `cursor.com/docs`, fetched 2026-09-05. Locally: `Cursor.app` **3.18.9** is
installed and `~/.cursor/` exists, but no `cursor` or `cursor-agent` binary is on
`PATH` — **nothing below was observed running.***
```

The earlier version did **not** say no binary was installed. It said the
application **was** installed at 3.18.9, and that no CLI binary was **on `PATH`**.
Those are different claims, and this campaign's record already turns on the
difference: `evidence/doors/banner-door-arch-round3.md:648` says, of this very
file, *"three say 'Not installed here'; `cursor.md` says `Cursor.app` **3.18.9**
is present but not on `PATH`. The banner does not claim otherwise."* The new
self-correction collapses a distinction a prior door went out of its way to
preserve.

The second half of the sentence — "nothing below had been observed running …
is not now" — is accurate against the same text.

**FLAGGED.** Cure must satisfy: describe the predecessor in its own terms — no
`cursor`/`cursor-agent` binary **on `PATH`** — rather than "no binary was
installed."

---

## 9. Records door — contradictions with landed records (the refusal ground)

I read all eight adapter headers at `3bf4f8a` and established the population
myself rather than taking the banner's word for it:

| adapter | header sourcing |
|---|---|
| `claude-code.md` | driven — `claude --version` → `2.1.261` |
| `codex.md` | driven — `codex --version` → `codex-cli 0.145.0` |
| `aider.md` | **Not installed here**; nothing observed running |
| `copilot.md` | **Not installed here**; nothing observed running |
| `cursor.md` (landed) | app present, no binary on `PATH`; nothing observed running |
| `windsurf.md` | **Not installed here**; nothing observed running |
| `bare-terminal.md` | no vendor; observations on this machine |
| `generic.md` | no vendor; every row UNVERIFIED |

The split today is **2 driven / 4 vendor-doc (`aider`, `copilot`, `cursor`,
`windsurf`) / 2 no-vendor**. This change makes it **3 / 3 / 2**.

Three **live** records still assert the old split. Landing this file alone makes
each of them false.

**(a) `session/HANDOFF_LOG.md:37–38`** — newest entry, 2026-09-07:

> "Two harnesses of the eight were observed running; the other six are
> documented, not driven, and **every adapter says so in its own text**."

False on both halves: the count (2 → 3) and the **universal** — cursor.md will no
longer say so in its own text. This is the universal failure mode that has refused
this campaign five times, landing in a neighbouring record rather than inside the
new file.

**Cure constraint, stated so it is not cured wrongly:** that file's own header
says *"Never edit an entry; a correction is a new entry pointing back at the one
it corrects,"* and `exchange/THE_HANDOFF.md` §10.2 says *"The log is append-only:
a log you may edit is a log you may not trust."* The cure is therefore a **new
appended entry** naming and correcting the 2026-09-07 one. Editing that entry in
place would be a second, worse defect.

**(b) `fix_plan.md`, the live rolling banner — two passages, each naming `cursor`
by name in the wrong bucket:**

- line 140: "**two** — Claude Code and Codex — were observed running on this
  machine; **four** — `aider`, `copilot`, `cursor` and `windsurf` — cite
  first-party vendor documentation with the fetch date recorded"
- lines 225–227: "**Two of the eight harnesses were observed running** — Codex CLI
  0.145.0 and Claude Code 2.1.261, both on this machine; **four** of the other six
  cite first-party vendor documentation with fetch dates"

**(c) `exchange/THE_HANDOFF.md` §6, line 1411 — live doctrine, and a universal:**

> "**Only two of the harnesses were locally verifiable on this machine** —
> `codex-cli 0.145.0` and `2.1.261 (Claude Code)`; **everything** claimed about
> any other is vendor documentation carrying its own source and date."

Directly falsified: cursor is now locally verifiable at `2026.09.02-c22c1a3`, and
what §1 and §2 of the new file claim about it is measurement, not vendor
documentation.

**Not a cure requirement:** the same figures appear in `evidence/doors/banner-door-arch*.md`
and `evidence/briefs/banner-arch-as-doored.txt`. Those are dated records of what a
door verified at the time, and this campaign annotates records rather than
rewriting them. They should be left alone.

---

## 10. Gate — no red found

`packages/spine/tests/test_adapter_sources.py` ("Every capability claim in a
harness adapter carries a source, or admits it has none") is the one test that
reads these files, and it is wired into `evals/statespec_shards.py` → the
`spine-statespec` row → `scripts/land.sh` and all six `ai-code-gates.yml` shards.

Run in `clone-A`, baseline then with the proposed file copied in
(md5 confirmed identical to the proposed file before the second run):

```
BASELINE (landed cursor.md):     Ran 17 tests — OK
WITH PROPOSED cursor.md:         Ran 17 tests — OK
```

The test partitions **section 3 only**, and §3 is byte-unchanged by this diff.
`test_door_files.py` concerns the `CLAUDE.md`/`AGENTS.md` mirror and is untouched.

**No gate red attributable to this change.**

---

## 11. Universals and countable claims inside the new file — VERIFIED

Swept the new text for `every / all / none / only / never / always / exactly`.
The load-bearing ones were driven:

| claim | driven | result |
|---|---|---|
| "to nothing else in the tree (`grep -rl` over the checkout: one file)" | reproduced the procedure with my own phrase | 1 file — **VERIFIED** |
| §2 "there is **no second copy** of it anywhere in this package" | `find -name '*.mdc'`; grep for the rule's distinctive heading | exactly one `.mdc`, one heading match — **VERIFIED** |
| trap 3 "There is **exactly one** today" (nested `AGENTS.md`) | `find -name 'AGENTS.md'` | count = 1 — **VERIFIED** |
| §1 "**All three** answered correctly" | arm 3 only | **PARTIAL** (see §6) |
| §2 "`--workspace` is a real flag on **both**" | `--help` on both names | **VERIFIED** |

No universal inside the new file is contradicted by its population. The two
universals this change breaks are in **neighbouring live records** (§9a, §9c).

---

## 12. Bonus — an unmarked doc-sourced claim, driven

§1 asserts as fact, from documentation and not from measurement, "**So it has
already read this repository's `AGENTS.md`**," and trap 2 repeats it
unqualified: "**`AGENTS.md` is in your context here.**" The tool is now installed,
so this is one command to settle, and the maker did not settle it.

**clone-E:** `.cursor/` removed entirely; `MARMOSET-OBELISK-3390-CINDER` appended
to `AGENTS.md` and to nothing else (`grep -rl` → one file); same no-tools prompt.

```
TOOL CALLS: 0
FINAL ANSWER >>> 'MARMOSET-OBELISK-3390-CINDER'
```

`AGENTS.md` fires at boot, independently of the `.cursor/` rule mechanism.
**No defect** — the claims hold. Recorded because the file is now stronger than
its own sourcing admits, and a future hand should not have to re-derive it.

---

## 13. Minor note, not a ground

§2: "A caller that reads stdout sees an empty answer and no error at all." Scoped
to stdout this is true, but the exit code is 1 and the same sentence says so two
clauses earlier, so the failure **is** detectable by any caller that checks `$?`.
Trap 6 repeats the point unscoped ("the failure looks like a hung or empty agent,
not a refusal"). Low severity; the warning is worth keeping, and a reader who
checks exit status is not misled by anything else in the file.

---

## Summary of dispositions

| # | Item | Verdict |
|---|---|---|
| 1 | CLI version, both binaries, logged in | VERIFIED |
| 2a | exit 1 / stdout 0 bytes / warning on stderr | VERIFIED |
| 2b | "stderr (357 bytes)" | **FLAGGED** — path-length dependent |
| 2c | quoted trust block "verbatim" | **FLAGGED** — 3 lines dropped, bullets re-indented |
| 2d | "no door caught it" | VERIFIED |
| 3 | `--trust` vs `--force`/`--yolo` help text | VERIFIED |
| 4 | both binaries, `--workspace` real on both; `--trust` covers `--workspace` | VERIFIED |
| 5 | the `alwaysApply` canary | VERIFIED (with negative control) |
| 6 | three-arm control, arm 3 / "all three" | VERIFIED / PARTIAL |
| 7 | traps 6, 7, 8 | VERIFIED |
| 8 | header self-correction | **FLAGGED** — misquotes its predecessor |
| 9 | contradicts three live records | **REFUTED as a standalone landing** |
| 10 | gate (`test_adapter_sources.py`) | VERIFIED green, 17/17 |
| 11 | universals and counts inside the file | VERIFIED |
| 12 | `AGENTS.md` fires (unmarked claim, driven) | VERIFIED |

---

## Grounds for refusal, each stated so it can be cured without guessing

1. **The 357-byte figure is not reproducible as written.** It is a true
   measurement of a 66-character workspace path; a reader on any other path
   measures a different number (49 chars → 340). *Cure must satisfy:* the text
   must not state a byte constant that varies with the reader's path — drop it,
   or name the variable it depends on.

2. **The trust block is presented as a transcript and is not one.** Three content
   lines and four blank lines are dropped and both bullets are re-indented from
   4 spaces to 2, with no elision marker. *Cure must satisfy:* the fenced block
   either matches the tool's output character for character (the path line may be
   a visibly marked placeholder), or is explicitly labelled abridged.

3. **The header misquotes its own predecessor.** The earlier version did not say
   "no binary was installed"; it said `Cursor.app` **3.18.9** *was* installed and
   no `cursor`/`cursor-agent` binary was **on `PATH`** — a distinction a prior
   door preserved on the record. *Cure must satisfy:* the self-correction
   describes the predecessor in the predecessor's own terms.

4. **The change cannot land alone: it falsifies three live records**, two of them
   through universals.
   - `session/HANDOFF_LOG.md:37–38` — "Two harnesses … the other six are
     documented, not driven, and **every adapter says so in its own text**."
     *Cure must satisfy:* a **new appended entry** correcting it — the log is
     append-only and its own header forbids editing an entry.
   - `fix_plan.md` lines 140 and 225–227 — both name `cursor` in the "four cite vendor
     documentation" bucket. *Cure must satisfy:* the banner's sourcing split
     reads 3 driven / 3 vendor-doc / 2 no-vendor, with cursor's version named as
     the other two driven harnesses' versions are.
   - `exchange/THE_HANDOFF.md` §6 line 1411 — "**Only two** of the harnesses were
     locally verifiable … **everything** claimed about any other is vendor
     documentation." *Cure must satisfy:* the universal is restated over its
     actual population, or the sentence is scoped to the date it was true.

   Any cure to (4) must be **measured over the whole population of eight adapters**,
   not patched at the three sites found here — a universal is a count over the
   whole population, and a hand-applied fix at three sites goes stale the next
   time a harness is installed.

**Nothing in the substance of the change is wrong.** The trust gap is real, newly
found, and no prior door caught it; the `--trust` cure is correct and its command
shape works; the canary reproduces under a stricter control than the maker used;
the three-arm conclusion holds on its strongest arm; all three new traps
reproduce; and the gate stays green. The refusal is about a non-reproducible
constant, a transcript that is not one, a misquoted predecessor, and a landing
that would leave three live records saying something false about the tree.

---

## Round 1 verdict — DO NOT LAND (four grounds; superseded by round 2 below)

---
---

# ROUND 2 — the maker's one permitted resume, re-driven 2026-09-08

**Staged:** `build/cursor-fix/session/harness/cursor.md` (**169** lines, md5
`18271bbd3dedf9471ca407b18d4d7517`) **+** `build/cursor-fix/exchange/THE_HANDOFF.md`.
**Banner:** `build/banner-cursor.txt`, 6,058 bytes, sha256
`2f382f9a5a5a70897cef605ad6b77b0c8f17c0374e366ba46dae106e06af3b78` — and
byte-identical to `banner-cursor-as-doored.txt`, so the bytes I doored are the
bytes the window will land.
**Window:** `build/free-tree-window-cursor.sh`.
Baseline unchanged: `main` `3bf4f8a`, clean.

## The four round-1 grounds — all four CURED

### Ground 1 — the `357 bytes` constant — CURED

The adapter now gives **no byte count**, states that the message embeds the
absolute path so its length is a function of where you cloned, and cites 340/355/357
at 49/64/66 characters as a shape. I did not accept the maker's new 355: I measured
it, and two more points besides.

| realpath length | stderr bytes | measured by |
|---|---|---|
| 49 | 340 | me, round 1 |
| 63 | 354 | me, round 2 |
| **64** | **355** | **me, round 2 — reproduces the maker's figure exactly** |
| 66 | 357 | me, round 1 |

Four points, exactly linear (+1 char = +1 byte). The maker's independent 355@64
reproduces on my machine. **CURED, and the replacement text is itself verified.**

### Ground 2 — the quoted block was not verbatim — CURED, byte-exact

I regenerated real stderr, substituted only the absolute-path line with the file's
own marked placeholder, and compared to the fence character by character:

```
REAL (leading terminal newline stripped) vs FENCE — identical: True
interior blank lines — real: 3   fence: 3
```

All three previously-dropped content lines are restored, all four blank lines are
restored, both bullets are back at four-space indent, and the one substitution is
marked immediately below the fence. **CURED.**

*De minimis, explicitly not a ground:* the real output begins with one blank line
that the fence omits — a leading newline is not representable in a markdown fence,
and no content is affected.

### Ground 3 — the header misquoted its predecessor — CURED

New text names the predecessor's own terms and keeps the distinction:
*"An earlier version of this line said `Cursor.app` **3.18.9** was installed but no
binary was on `PATH` … The distinction between* installed *and* on `PATH` *is the
predecessor's and is kept here on purpose."* That is what
`git show main:session/harness/cursor.md` says. **CURED.**

*Precision note, not a ground:* "Both were true when written; **the second** is not
now." Both are now superseded — `agent` and `cursor-agent` **are** on `PATH` today,
so the predecessor's "no binary on `PATH`" is as stale as "nothing observed
running." The correcting fact sits two sentences earlier in the same paragraph, so
no reader is misled; "neither is now" would close it.

### Ground 4 — it no longer lands alone — CURED in structure, and the sweep is CORRECT

**I ran my own wrap-safe population sweep** rather than checking the maker's three.
Over all 937 tracked files (excluding `sheets/`, `exchange/founder-lane/`, `DOSSIER`),
markdown blockquote/list prefixes stripped and all whitespace collapsed first — because
these files hard-wrap at ~86 columns and a line-oriented grep misses any claim that
wrapped:

**12 tracked files assert a count of driven harnesses — 9 under `evidence/`, 3 live.**

The 3 live files are **exactly** the three the maker handled: `exchange/THE_HANDOFF.md`,
`fix_plan.md`, `session/HANDOFF_LOG.md`. The 9 under `evidence/` are **exactly** the
"nine landed door and maker reports" the banner names — I checked the split rather
than the headline: `banner-arch-as-doored.txt`, `arch-door-pair-and-handoff.md`,
`banner-door-arch{,-cures,-round3,-round4,-round5}.md`, `PAIRDOOR_FINDINGS.md`,
`handoff-revision-report.md`. Two further `evidence/` files
(`harness-report.md`, `cure-adapters-report.md`) carry the superseded fact in other
words ("only Codex and Claude Code are locally verifiable"; "Six of the eight tools
are not installed here") but do not assert the count *two*, so "nine … still say
*two*" is exact.

**Answering the maker's question directly: the sweep is not too narrow. Nothing was
missed.**

Verified alongside it:

- **`ruling 6` is real and says what the banner says it says** — `fix_plan.md:168–170`:
  *"editing a landed record so a later landing does not contradict it is the same act
  the founder's ruling 6 refused."* Leaving `evidence/` untouched is correct.
- **`session/HANDOFF_LOG.md` really is append-only** — its own header (*"Never edit an
  entry; a correction is a new entry pointing back at the one it corrects"*),
  `START_HERE.md:34`, and `THE_HANDOFF.md` §10.2. Appending is the right cure.
- **The staged `THE_HANDOFF.md` is one clean hunk** — full-file diff against
  `main` shows a single hunk at §6, **+9 −3**, matching the banner. Nothing else in
  that 2,000-line file moved.
- **Every banner figure about the adapter verifies exactly:** 99 → **169** lines,
  6,119 → **10,294** bytes, **+79 −9**.

---

## Round 2 — two NEW grounds

### GROUND A — `fix_plan.md` is **not** append-only, and that false claim is load-bearing

The banner states it as fact: *"`fix_plan.md` is **append-only**, so its … figures are
**not edited**."* The window script hard-codes it as an enforcement message:

```
[ "$del" = 0 ] || { echo "REFUSE: fix_plan.md is append-only and this landing deleted $del line(s)"; exit 1; }
```

and the new `HANDOFF_LOG.md` entry repeats it: *"the same is true of `fix_plan.md`."*

**Refuted three independent ways:**

1. **Its own header** — *"Priority-sorted; **checked items are pruned** once their
   proof is in the record."* Pruning is deletion.
2. **Its own history** — `git log --numstat -- fix_plan.md`: **163 of 449 commits
   deleted lines from it.** It is edited in place, routinely.
3. **Every append-only declaration in the repository names other files.**
   `grep -rn "append-only"` over the tree: `START_HERE.md:34` names
   `session/HANDOFF_LOG.md`; `PROMPTS_RATIFICATION.md:1306` names its own §6;
   `GROUNDWORK_VERIFICATION.md:7` says "append-only **in spirit**" of itself.
   **`fix_plan.md` appears in none of them.**

**Why it matters, and it is not pedantry.** The claim is the *stated justification*
for leaving two now-false counts in the file the campaign itself designates
**"THIS FILE IS THE RESTORE POINT. If you are a fresh or compacted context: read …
then resume the top open goal below."** A resuming hand — the exact reader this whole
architecture exists for — reads two false figures, and the reason given for not
correcting them is a rule that does not exist. The window even *inserts* the banner
into the middle of `## Now`, which is not appending; `+95 −0` holds because an
insertion deletes nothing, not because the file is append-only.

**And landing it makes the error permanent.** The same false claim goes into
`session/HANDOFF_LOG.md`, which genuinely *is* append-only — so it can never be
edited out, only superseded by yet another entry.

*Cure must satisfy:* the word "append-only" must not be asserted of `fix_plan.md` in
the banner, the window script, or the log entry. Either (a) correct the two figures
in place — the file is editable and its own header contemplates pruning — or
(b) keep supersession-by-banner and state the true reason for it, without claiming a
rule the repository does not have.

### GROUND B — "the other five" is false for two of the five, and carries a universal

**In the banner (new text):** *"Three harnesses have now been driven … ; **the other
five are not installed here**, so for them the earlier account stands: documented,
not driven, **each saying so in its own text**."*

**In the newly-edited `THE_HANDOFF.md` §6:** *"everything claimed about **the other
five** is vendor documentation carrying its own source and date."*

The other five are `aider`, `bare-terminal`, `copilot`, `generic`, `windsurf`. I read
all five headers at `3bf4f8a`. Three fit. Two do not:

- **`bare-terminal.md`** — *"This adapter has **no vendor documentation to cite,
  because it has no vendor**. Its §1 is definitional … and **every capability claim in
  §3 is an observation on this machine**, macOS, 2026-09-05, with the command that
  made it written beside it."* A shell is not "not installed here"; it is present by
  definition, its claims are **measurements on this machine**, and it cites **no
  vendor documentation at all**.
- **`generic.md`** — *"Any harness not in this directory … **Unknown — and you are the
  only one who can find out**."* It names no tool, so "not installed here" has no
  referent, and it marks every row **UNVERIFIED** rather than "documented."

So the banner's *"each saying so in its own text"* is a **universal its own population
contradicts** — the failure mode that has refused this campaign five times — and §6's
*"everything … is vendor documentation"* is false for two of the five it now counts.

**The predecessor got this right and the change loses it.** The landed banner kept a
careful three-way split: *"**four** … cite first-party vendor documentation … and the
remaining **two** cite no vendor at all, because they have none to cite … `bare-terminal`
states that its capability claims are observations on this machine, and `generic`
marks every row UNVERIFIED."* The new text collapses 3/3/2 into 3/5.

*In fairness, and stated because it changes the cure, not the verdict:* §6's clause is
**inherited** — the landed sentence already said *"everything claimed about **any
other** is vendor documentation"*, equally false for those two. The adjudication
record shows a prior door oracled that sentence's **count** (*"§6's 'only two harnesses
locally verifiable'"* — `PAIRDOOR_FINDINGS.md:80`, `arch-door-pair-and-handoff.md:91`)
and confirmed it, but never ruled on the vendor-documentation tail. This landing
rewrites that sentence and re-asserts the tail with a **newly typed count**, which is
owning it. The banner's version is new outright.

*Cure must satisfy:* both sentences must be true of their whole population of five —
keep the campaign's existing 3 driven / 3 vendor-doc / 2 no-vendor split, and drop or
qualify *"each saying so in its own text"* so no universal outruns its members.

---

## Answers to the two questions the maker asked

**1. Does the corrected §6 sentence or the new log entry contradict anything else
landed?** Yes, both — and both contradictions are Ground A or B:

- §6's *"everything claimed about the other five is vendor documentation"* contradicts
  `session/harness/bare-terminal.md` (*"no vendor documentation to cite, because it has
  no vendor"*) and `session/harness/generic.md`.
- The log entry's *"the same is true of `fix_plan.md`"* (append-only) contradicts
  `fix_plan.md`'s own header and its 163 deleting commits — **and it lands in a file
  that cannot be edited afterwards.**

Nothing else in either changed passage contradicts a landed record: I diffed the whole
of `THE_HANDOFF.md` (one hunk) and read the whole log entry.

**2. Did the population sweep miss a file — is it too narrow?** **No.** My independent
wrap-safe sweep over all 937 tracked files returns 12 files, and the maker's three
lanes cover all of them: 3 live (all handled), 9 under `evidence/` (all deliberately
untouched, correctly, under ruling 6). The "nine" is exact when read as *files
asserting the count two*. The sweep is sound; the defects are in what two of the
replacement sentences say, not in which files were found.

---

## Round 2 minor notes (none is a ground)

- The staged adapter is **169** lines; the resume message said 170. `wc -l` and
  `grep -c ''` agree at 169, and the file ends in a newline.
- The window script's header comment says *"One tracked file changes:
  session/harness/cursor.md"*, but the script then asserts `[ "$n" = 2 ]` and the
  banner says two. Stale comment; the assertion is right.
- Header: "the second is not now" understates — both predecessor claims are now
  superseded (see Ground 3 note).

## Round 2 dispositions

| Item | Verdict |
|---|---|
| G1 — `357` constant removed, shape given | **CURED** (340/354/355/357 at 49/63/64/66 all measured by me) |
| G2 — block verbatim | **CURED** — byte-identical |
| G3 — header self-correction | **CURED** |
| G4 — no longer lands alone; sweep correctness | **CURED**; sweep independently confirmed complete |
| Banner figures (99→169, 6119→10294, +79 −9) | VERIFIED exactly |
| `THE_HANDOFF.md` staged diff | VERIFIED — one hunk, +9 −3 |
| `HANDOFF_LOG.md` append-only; `ruling 6` | VERIFIED — both real, both correctly applied |
| Banner == as-doored snapshot | VERIFIED identical |
| **A — `fix_plan.md` "append-only"** | **REFUTED** |
| **B — "the other five" / "each saying so"** | **REFUTED** |

The round-1 work is genuinely done: every ground I raised is cured, the replacement
text for the worst of them is itself verified by measurement, and the sweep I asked
for was run wider than I would have accepted. What remains is two false statements
about the repository — one of which would be written into a record that cannot be
edited afterwards — and a universal whose population refutes it.

---

# DO NOT LAND
