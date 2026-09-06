# The maker's report on the cure of the mirrored pair and THE HANDOFF — 2026-09-05

*Written by the hand that made the changes. **This is a claim, not a check** —
nothing checks itself, and that includes this file. The verifications pasted
below were run by me; a door must re-run them.*

**Frames used throughout, stated once because the door that refused this
landing was burned by exactly this.** Four frames are distinguished everywhere:
`main` (`git -C <repo> ls-tree/show main`), `origin/main`, the real
repository's **working tree** (`ls`, `cat`), and the **staging tree** at
`/Users/deepankerseth/Work/libration-campaign/build/arch/` where the landing is
being assembled and where every file I own lives. At the moment of writing —
**2026-09-05, 20:35–21:08 IST** — `main` and `origin/main` are both `b677677`,
the real repository's `tools/` directory does **not exist in its working tree**
(it arrives with this landing), and `evidence/` exists in the working tree and
on **no** branch reachable from `main`.

I never `cd`'d into the real repository and never ran `git status` there.

---

## THE HEADLINE — the instrument that did not exist

### What the pair claimed, and what actually ran

`CLAUDE.md` / `AGENTS.md` said the mirror was *"enforced by an instrument, not
by memory: `python3 tools/session.py verify` … A landing that changes one file
and not the other does not go green."* Driven in the real repository's working
tree, 2026-09-05:

```
$ grep -c 'session.py' scripts/land.sh evals/run_evals.py
0
0
$ grep -n 'unittest\|discover' scripts/land.sh
(no output)
$ grep -n 'run_evals' scripts/land.sh
375:  python3 evals/run_evals.py  || die "land: ✗ RED — the oracle failed. Nothing committed."
```

Neither oracle called `session.py`. The claim had nothing behind it.

### What I built instead of softening it

**`packages/spine/tests/test_door_files.py`** (new, 185 lines, in the staging
tree). Nine tests, standard library only, no database, no network, no `gh`,
**0.001–0.003 s**.

- **Repository root from `__file__`, never the working directory.**
  `REPO = Path(__file__).resolve().parents[3]`. Every failure message prints
  both `__file__` and the resolved root, so a layout move produces a path a
  reader can see is wrong rather than a mystery.
- **`check_mirror` imported by path from `tools/mirror_check.py`**, via
  `importlib.util.spec_from_file_location`, loaded lazily in a helper so a
  missing instrument is a normal test failure with an actionable message
  instead of a module-level import error. **Never through `tools/session.py`**,
  which another maker is editing — and, independently, because a mirror check
  that can only run when the larger tool imports cleanly has a second way to go
  quiet.
- **Reuse over re-implementation** (the ladder's rung 2): the file-reading path
  is `mirror_check.verify_mirror`, which already handles the absent-file case;
  I did not re-write it. The string cases use `check_mirror` directly.
- **Its ceiling is named in its own docstring:** it asserts that the two bodies
  AGREE, never that either says anything true. The same wrong edit made to both
  halves is green here, and should be.

### PROOF OF WIRING — that the gate's own discovery collects it

Two independent proofs. Both were run in scratch directories under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cure-handoff/`; **neither wrote
to the real repository, and no container, lock or database was touched.**

**Proof A — the discovery command, default pattern, from a root shaped like the
repo** (a sandbox holding the cured `CLAUDE.md`, `AGENTS.md`,
`tools/mirror_check.py` and the new module):

```
$ python3 -m unittest discover -s packages/spine/tests -t . -v
test_both_door_files_exist (…DoorFileMirror.test_both_door_files_exist) ... ok
test_the_pair_is_mirrored (…DoorFileMirror.test_the_pair_is_mirrored)
The whole point. Read the two files; require them to agree. ... ok
test_a_clean_pair_passes (…MirrorCheckGoesRed.test_a_clean_pair_passes)
The control. Without it, every case below is red for free. ... ok
test_a_duplicated_fence_goes_red ... ok
test_a_line_added_to_only_one_half_goes_red ... ok
test_a_missing_fence_goes_red ... ok
test_a_missing_file_goes_red_rather_than_crashing ... ok
test_one_byte_outside_the_block_goes_red ... ok
test_two_files_with_the_same_harness_label_go_red
Both halves claiming one harness means one harness reads neither. ... ok
----------------------------------------------------------------------
Ran 9 tests in 0.002s
OK
```

**Under BOTH oracles' interpreters** — this is §3.13's law, so it is not
assumed: `python3` here is **3.14.3** (what `scripts/land.sh` runs) and
`python3.12` is **3.12.14** (what `ai-code-gates.yml` pins). `Ran 9 tests … OK`
under each.

**Proof B — the gate's OWN runner, not a stand-in.** `scripts/land.sh` runs
`evals/run_evals.py`, whose `spine-statespec` row is
`python3 evals/statespec_shards.py`, which **replaces** discovery with a flat
glob. I imported that real file and pointed `SPINE_TESTS_ROOT` at a root
holding the whole real tests directory (symlinked) plus the new module:

```
runner              : evals/statespec_shards.py (the spine-statespec row)
GLOB                : test*.py
modules discovered  : 114 (the real tests dir, symlinked, + test_door_files)
test_door_files in? : True
check_complete(6)   : OK — every module in exactly one of the six CI shards
its shard           : 6 of 6
REAL_SUITE          : False (scratch root: no lock, no container, no sweep)
```

`check_complete` is the runner's own refusal-if-a-module-is-dropped guard, and
it passes with my module in the partition.

**The honest limit of these proofs, named rather than hidden.** I did **not**
run the real gate (`scripts/land.sh`) — that builds Postgres containers, takes
9–12 minutes, and my brief forbids a database test. What is proved is that the
module is *collected and assigned* by the exact runner both oracles use, and
that it passes under both interpreters. What is **not** proved by me is a full
green gate; that is the landing's own gate to run, and it must be run before
this claim is relied on.

**One dependency the next hand must not break:** the pair's new sentence is
true only if `packages/spine/tests/test_door_files.py` lands in the **same**
landing as `CLAUDE.md` and `AGENTS.md`. If the test is dropped and the pair
lands, the pair is lying again.

### PROOF OF FALSIFICATION — that it goes red

Two layers. **Layer 1**, inside the module, on strings (`MirrorCheckGoesRed`):
a clean-pair control plus six red cases. **Layer 2**, against the real pair on
disk in the sandbox, one mutation at a time, each restored after — this is the
one that matters, because it proves the *repository-reading* test turns red,
not merely the helper:

| mutation of the sandbox `AGENTS.md` | verdict | first line of the message |
|---|---|---|
| one byte outside the block (`READABLE`→`readable`) | `FAILED (failures=1)` | `the shared body differs on 1 line(s); first difference at shared line 120` |
| fence removed (`## END HARNESS BLOCK` renamed) | `FAILED (failures=1)` | `AGENTS.md: expected exactly one line '## END HARNESS BLOCK', found 0` |
| fence duplicated (a second start marker appended) | `FAILED (failures=1)` | `AGENTS.md: expected exactly one start marker …, found 2` |
| both files declare label `CLAUDE CODE` | `FAILED (failures=1)` | `both files declare the same harness block label 'CLAUDE CODE'` |
| `AGENTS.md` deleted | `FAILED (failures=2)` | `AGENTS.md is missing from the repository root: …` |

Every message names the resolved repository root, what to do, and closes with
*"Do not silence this by widening the fence."*

---

## THE OTHER ELEVEN

### 1 · §7.1 asserted a landing in the past tense

**Frame.** `git -C "<repo>" ls-tree -r --name-only main -- evidence/` → **0
paths**, at `main` `b677677`. `gh pr view 119` → `"state":"CLOSED"`,
`"mergedAt":null`. The working tree **does** hold `evidence/`. Two frames, two
answers — which is the whole finding.

**What I changed.** The sentence no longer picks a tense. It states the ruling
(*"the founder's ruling 3 … ruled that the evidence belongs here"*), then hands
the reader the command and tells them what each answer means:

```bash
git ls-tree -r --name-only main -- evidence/ | head
```

*"Nothing printed means the ruling stands and the landing is still ahead of you
— read the rest of this section as a plan, not a description. Paths printed
means it has landed and the plan is the description."* The last-driven state is
recorded with its clock and its tip, and the frame trap is named explicitly:
*"the working tree is not the frame that matters here and has already answered
this question wrongly once."* **This is true whether or not the evidence
landing merges while this is in flight.**

I replaced `git ls-files` with `git ls-tree -r … main` deliberately:
`ls-files` reads the index, which is the frame that misled the door.

### 2 · §2.1's "already spent"

**Driven, four ways.** `session/STATE.toml`'s `sealed-workflow` item →
`status = "ready"`. §1.4 → *"until it lands a local green is not a CI green."*
§3.13 → *"that change has not landed."* The workflow itself, in **both** frames
(`git show main:.github/workflows/ai-code-gates.yml` and the working tree) →
`python-version: "3.12"`, the pre-change value.

**Verdict: §2.1 was the wrong one, and the other three are right.** The
delegation is authorized and **unspent**. Changed to *"authorized, and NOT yet
spent"*, with the contradiction disclosed rather than quietly erased, the three
agreeing sources named, and two commands given (`grep -n 'python-version' …`
and `python3 tools/session.py docket`). No file I do not own needed changing.

### 3 · §3.14 quoted a mid-report tally as final

**Re-derived by me — twice, the second time after the coordinator routed a
correction — on the door's own file at
`/Users/deepankerseth/Work/libration-campaign/doors/banner-door-evidence.md`:**

```
$ grep -n 'VERDICT: \*\*BANNER' …      10 lines: 8 × BANNER REFUSED (455, 561, 696, 812,
                                       948, 1044, 1124, 1328) + BANNER SAFE at 1209
                                       (voided) + BANNER SAFE at 1444 (final)
$ grep -n '^#\{1,4\} REFUTED' …        ### REFUTED ⑪ at 1330, ### REFUTED ⑫ at 1356
$ (regex REFUTED [①-⑳], distinct)      12  → ①…⑫, no gaps; ⑪ and ⑫ after the first SAFE
```

**I first wrote this section around "eight", with nine mentioned beside it. That
was still picking a number, in the section about not picking numbers.** The
coordinator drove it independently and was right: **eight and nine are both
correct under different definitions, and neither source states its own
definition.** Eight counts passes whose verdict was `BANNER REFUSED`; nine
counts passes whose verdict did not stand — the eight, plus the `BANNER SAFE`
the door itself voided.

**§3.14 now leads with the number AND its definition in the same sentence:**
*"twelve refutations across nine passes whose verdict did not stand."* Nine is
the number used, because the thing being counted is a pass that did not hold and
**a SAFE the door voids cost exactly what a refusal cost**. And because the next
hand will grep and get eight, the text says so explicitly: *"If you grep and get
eight, the document is not stale; you have counted the other thing."* Both
commands are printed; both answers are printed.

**What voided the eighth pass, which is the part that earns its place.** Not the
door re-reading itself — **a machine.** Its ninth-pass heading, verbatim:
*"NINTH PASS — 2026-09-05, after the RED. My `BANNER SAFE` of the eighth pass is
VOID."* The door had read the vendor's no-reply address, reasoned about who it
reaches, classed it a safe prose hit and written CONFIRMED beside it, in a door
explicitly charged with that sweep; the coordinator's sweep cleared it twice
more; `pii-lint` refused it in nine minutes and was right. The door's verdict on
itself is quoted in §3.14: *"A door that reads a value and reasons about who it
reaches is doing the thing a machine check exists to outlast."*

**The two passages now point at each other**, on the coordinator's routing and
because it is the same argument twice: §3.14 ends by naming §9.2b's MIRROR row,
and §9.2b's MIRROR row — which made the same unbacked *"enforced by an
instrument"* claim the pair made, and which I therefore cured too — ends by
naming §3.14's `pii-lint` RED. A reasoning door and a machine check are
different oracles; neither substitutes for the other; that is why the headline
finding was cured by building an instrument rather than by softening a sentence.

**And the finding that outranks the arithmetic.** §4.8b of the same document
says *"two refusals of the same banner is a HOLD"* and *"three attempts at one
banner means the record is confused about the facts, not about the wording."*
Nine is **more than four times** the HOLD and **three times** the three-attempt
threshold, and the hold was never taken. That is in §3.14, after the void and
before nothing.

**Also verified and kept:** §3.14's own conditional — *"Its report belongs at
`evidence/doors/banner-door-evidence.md`. If it is not there, it did not
land"* — is the pattern §7.1 was failing to follow. Driven, it is absent from
**both** frames: absent from `main` (0 paths under `evidence/`) and absent from
the working tree's `evidence/doors/` (15 files, none of them it). I added that
measurement rather than removing the conditional.

### 4 · The undisclosed edit to LAW 3 under a "byte for byte" claim

**THE SPAN, NAMED FIRST, because the coordinator and I measured this section
and got different right answers.** The span is the `## THE LAWS (bind every
agent in this repo, every session)` heading through everything before the `#`
of the next `##` heading — **both trailing newlines included**. Driven on the
final files:

| frame | named span | stop one newline earlier | stop at the last law | sha256 of the named span |
|---|---|---|---|---|
| `git show main:AGENTS.md` | **1938 B / 32 newlines** | 1937 | 1936 | `e11dd83b66f66929d46cf20c581df432eee510b870e62b83d9fbe39166821780` |
| final `CLAUDE.md` | **1938 B / 32 newlines** | 1937 | 1936 | `77e3d0823c3554e711f269563322ae3d20d066092e78d11422f513d81c72b261` |
| final `AGENTS.md` | **1938 B / 32 newlines** | 1937 | 1936 | `77e3d0823c3554e711f269563322ae3d20d066092e78d11422f513d81c72b261` |

**Three boundaries, three totals, one unchanged section.** The coordinator's
fill script reported 1,937 and I reported 1,938; both were internally
consistent and neither had written down where it stopped. **The byte total is a
function of the boundary; the digest is not** — only the named span reproduces
it — which is why the disclosure now leans on the digests and the boundary is
spelled out in the text of both halves.

A unified diff of the two spans returns **exactly one changed line**:
`this file)` → `AGENTS.md)`. Nine characters for nine.

**What the disclosure now says**, in the pair itself: the change was necessary
(in a mirrored pair "this file" names a different file in each half, so the
law's own scope would silently differ); the byte **total** is unmoved and the
figure is printed; **the bytes moved and the digest with them**, both digests
printed in full. I also disclosed a **second** self-reference edit the door did
not name and I found while checking: the section heading read *"this file's
evolved form"* on `main` and now names `AGENTS.md`. That one sits outside THE
LAWS, where no byte claim covers it, and it is said so.

*I drove every figure here myself; none came from the brief.*

### 5 · The §22 sealed-set attribution

**Counted by me, three ways.**

```
$ grep -c 'EXECUTABLE: .* BEGIN' 3_Engineering.md            7    ← naive; WRONG
```
Two of those seven are the extractor's own regex source lines, at **840** (the
`awk` bootstrap) and **1192** (`_BEGIN = re.compile(...)` quoted inside the
canon). The extractor's own anchored regex answers **5**, at lines 847, 962,
1299, 1486, 1502. And the extractor itself, run:

```
$ python3 -c "…check_pins.section22_manifest()"
8212386c…  .github/workflows/ai-code-gates.yml
9abdd5c7…  .gitignore
adb83571…  evals/run_evals.py
581bd90c…  evals/statespec_shards.py
b80673ab…  loop.sh
manifest sha256: 631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983
CANON_SECTION22_SHA256: 631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983   (equal)
```

**Five of the twelve carry a content hash. Seven do not**, and I found the
attribution is worse than "existence only": **three of the seven —
`packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`,
`Dockerfile` — do not appear anywhere in `3_Engineering.md`** (`grep -c` → 0
each). So "sealed by the founder in `3_Engineering.md` at its §22 executable
manifest" was false for them in a second way the door did not name.

**What §2.1 now says:** the twelve are the sealed set carried in
`tools/session.py`'s `SEALED` constant; five carry a content hash re-derived
every gate run and compared to `CANON_SECTION22_SHA256`; the other seven are
existence-checked, and for them *"the protection is the covenant, this list,
and the fact that a hand reads it — not a hash."* Two of the seven carry a
different instrument and I named which: `3_Engineering.md`'s §0 Card is pinned
by `CARD_SHA256` in `evals/run_evals.py` (verified: it is there, at line 211,
and checked at 222); `evals/check_pins.py`'s own post-act sha is recorded
out-of-band in D-078 and is checked by nothing in this repository.

And I carried `check_pins.py`'s own limitation verbatim rather than letting
the section imply more than the seal does: *"the seal makes the motion VISIBLE
AND REVIEWABLE, not impossible … It is not an impossibility proof, and it must
never be sold as one."*

### 6 · §9.2b's "`check_handoff.py` is deleted in this landing"

**Frame.** `git ls-tree -r --name-only main -- exchange/check_handoff.py` →
**the path**, at `main` `b677677`. It is also still in the real working tree.

Same treatment as finding 1: the sentence now says the landing that carries
this document is the landing that removes it, hands over the `ls-tree` command
against `main`, says what each answer means, records the last-driven answer with
its clock and tip, and closes with *"Either way, do not run it."* True whichever
way it goes.

### 7 · §1.1's "Four other subcommands"

**Measured at 20:49 IST, against the staging tree's `tools/session.py`** — the
copy this landing carries, because `tools/` exists in neither `main` nor the
real working tree:

```
$ python3 tools/session.py --help
… {status,verify,doctor,docket,pause,resume} …
```

**Six subcommands; five sit beside `status`.** The table shows four rows only
because it merges `pause · resume`.

**What I changed, and the caution the brief asked for.** The text now says
*"Five other subcommands sit beside it"*, names all six, says the table shows
four rows for the six and why, and tells the reader to re-derive it with
`--help` *"rather than trusting this sentence — another hand may be moving
it."* **I measured the staging copy at 20:49 IST on 2026-09-05.** Another maker
owns that file and may change the surface after I measured; the sentence is
written so that a change makes the reader re-derive rather than makes the
document wrong.

### 8 · §4.3's "The captures themselves carry no wall-clock line"

**Driven against the real repository's working tree** (the only frame where
`evidence/captures/` exists at all):

```
$ ls evidence/captures/land-capture-*.txt | wc -l                    43
$ grep -l 'Start at' evidence/captures/land-capture-*.txt | wc -l    43
```

**43 of 43**, e.g. `   Start at  01:17:47`. The rest of the sentence holds: the
only `elapsed` string in the captures is a test name.

The paragraph now says the captures carry a wall-clock **start and no elapsed
total**, so a duration must be *computed*, gives both commands, records 43 of
43, and discloses the old claim in a parenthetical — and it now explains why
the three attested durations came from file timestamps rather than the files'
own text, which is what makes the section coherent.

### 9 · §6.4's "killed" versus the landed record

**Both sources read.** The handoff said four sub-agents were *killed* and that
resumption with full context is *"unverified in every harness surveyed."* The
landed banner says, verbatim — and I confirmed it is **on `main`**, inside
`fix_plan.md` (`git show main:fix_plan.md | grep -c 'stopped once by the
session'` → 1):

> *"Four sub-agents were stopped once by the session's API limit and resumed
> by message with their context intact, none restarting — **the coordinator's
> own record, carried by no capture**."*

**Which the record supports, and why.** The **verb** goes to the landed record:
a run that resumed by message was not killed. Landed text on `main` outranks an
unlanded draft, and it is first-hand and specific.

The **verification status** is not a clean win for either, and I refused to
report it as one. The landed record carries **its own hedge in its own
sentence** — *"the coordinator's own record, carried by no capture"* — so it is
one person's memory of one session in one harness, with no capture behind it.
That does not make the vendors' documentation exist. §6.4 now says:
*undocumented* in every harness surveyed (which is what was actually
established), **plus** this campaign's one first-hand observation quoted whole
with its hedge intact (§3.5 — carry the hedge, name the competitor), plus
*"it resumed once, here. **Assume nothing about your harness**"*. **The
operational instruction — checkpoint findings to a file as you find them — is
unchanged, because it is right either way.** No limitation was deleted.

### 10 · The closed-unmerged figure

**Re-derived at 20:35 and again at 20:49 IST, two ways for the merged half:**

```
$ gh pr list --state merged  →  102
$ git log --first-parent --format='%s' main | grep -cE '\(#[0-9]+\)$'  →  102
$ diff of the two number sets  →  IDENTICAL SETS
$ gh pr list --state all --json number,state,mergedAt
    all 119 | merged 102 | closed-unmerged 17 | open 0
```

**16 → 17.** The seventeenth is #119. The pair now says **17**, gives the
definition (*"state `CLOSED` and `mergedAt` null"*), gives the command, gives
the total (119, none open) and the clock, and says *"Both totals move with the
next landing: re-derive them, never quote these."* The 102 was re-driven and is
still correct.

### 11 · The gstack block and `@START_HERE.md` outside the fence

**Two questions, and they came out differently. I got the second one wrong
first — see MY OWN ERRORS.**

**gstack — moved, partly.** The shared body's test command named
`~/.claude/skills/gstack/bin` and told the reader to **STOP and not proceed**
if it was absent. In `AGENTS.md` that is an instruction to a Codex agent to
halt the campaign on a Claude-directory path — while that file's own harness
block says gstack loading in Codex is *"unverified — never depend on a skill."*
A file contradicting itself across its own fence.

*Split by what is actually shared law.* The **requirement** stays in the shared
body: gstack is required, this repo is in team-required mode, do not skip
skills or work around a missing gstack, and if it is missing STOP and give the
user the install instruction. The **mechanics** moved into each harness block:
`CLAUDE.md`'s block gains the `~/.claude/skills/gstack/bin` test, the global
path and the skill list including *"use `/browse` for all web browsing"*;
`AGENTS.md`'s existing bullet gains its own test,
`test -d ~/.codex/skills/gstack` — **driven on this machine: present** — and
the sentence that the `~/.claude/…` path *"is not a test for you."* The shared
body now points at *"your harness block above if your tool has one, and
`session/harness/<yours>.md`, which every surveyed harness has"*, because six
of the surveyed harnesses have no block in either file. **Nothing was deleted.**

**`@START_HERE.md` — I moved it, then reverted it, and the revert is the
answer.** The door's premise was that it is *"a Claude Code import directive
and is inert text in `AGENTS.md`."* That premise is false, and
`session/harness/copilot.md` §1 says so verbatim, from the vendor docs:
Copilot CLI reads **`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**, is *"the only
one holding both, with no defined precedence"*, and *"honours `@`-includes"*.
So the line is a live mechanism for **two** harnesses, one of which reads the
half where it was called inert. Moving it into the `CLAUDE CODE ONLY` block
would have put a directive Copilot depends on under a guard line telling
Copilot to ignore it, and would have falsified `session/harness/copilot.md`'s
own sentence (*"in the shared body of the mirrored pair, so both files carry it
and either resolves it"*) and `session/harness/claude-code.md`'s (*"one line in
`CLAUDE.md`'s shared body"*) — two files I do not own.

**It stays in the shared body.** What was missing was not placement but
disclosure, and that is what I added: which two harnesses honour it, that it is
inert-but-harmless in the rest, and that *"it is a convenience, never a
substitute — read `START_HERE.md` yourself."* `AGENTS.md`'s block gained one
line saying the directive is inert for Codex and how Codex gets the door
instead. **Both adapters' sentences are true again**, verified after the
revert.

### 12 · The routed item — two shapes of one boot command

Routed mid-task by the coordinator, from the adapters maker.

**Read, not edited:** `session/harness/codex.md` §2 uses
`REPO="…"   # substitute your own checkout` on its own line, then
`codex --cd "$REPO" … "$(cat "$REPO/START_HERE.md")"`, and carries the reason:
*"A boot command is run before you are anywhere, so it must name an absolute
path. Name it once, in the shell you will launch from."*

**Decision: the handoff adopts the adapter's shape, because the adapter is
already named as the authority** in §11's own first sentence (*"There is one
command per harness, and it lives in that harness's adapter"*). A copy that
diverges from its own declared authority is the defect; the literal-path
argument is real but the adapter already makes it, and making it twice in two
shapes is what the routed item objects to.

- **§11** now carries the `REPO=` assignment plus the command, says it is the
  same shape as `session/harness/codex.md` §2 and that **the adapter wins if
  they ever differ**, keeps the absolute-path argument in the adapter's own
  terms, and closes: *"Do not 'fix' this back to two literals: a reader who
  copies one shape and a reader who copies the other get different things and
  neither of them knows. (This document carried the two-literal form until
  2026-09-05; the divergence is recorded here so nobody re-opens it.)"*
- **Verified byte-identical** to the adapter, both lines:
  `cmp` on the extracted `codex --cd "$REPO" …` line → **IDENTICAL**; `cmp` on
  the `REPO="…"   # substitute your own checkout` line → **IDENTICAL**.
- **The four `cd` lines** (§1.1, §4.3, §9.1, §9.2) now use the same
  assignment-then-`cd "$REPO"` shape. Each block keeps its own assignment so it
  stays copy-pasteable in a 2,100-line document people jump into; the rule is
  stated once, at §1.1: *"every command block in this file that names the
  repository assigns it exactly this way — the shape `session/harness/codex.md`
  section 2 uses."*
- **What I deliberately left literal:** §7.1's two prose paths (the repository
  and the campaign working directory). Those are the durability section
  *naming where things live*, not commands to run, and turning a location into
  a variable there would defeat the section's purpose.

`grep -n '/Users/deepankerseth' exchange/THE_HANDOFF.md` now returns **five
`REPO=` assignment lines and the two §7.1 prose paths** — one shape, no
divergence.

---

## 13 · THE INSTRUMENT MOVED UNDER THE DOCUMENT — six references, re-driven

Routed by the coordinator from the maker of `tools/session.py`, which is now
**2,817 lines** (`sha256 407c8dd67c760d0c…`). **I drove every item against the
file and against the running program, not against the routing message.** Two of
the six are mine to add on top of what was routed.

**a · §10.2 — the boot paste would have REFUSED in a resuming hand's terminal.**
The highest-priority item, and it is now proved both ways against the throwaway
repo at `…/tmp/cure-handoff/fakerepo` (nothing real touched):

```
$ session.py --repo <throwaway> pause --in-flight "the maker holds route/apply.py; the door is out"
REFUSE: --in-flight was given but --kind was not, and nothing measured settles
        it. … Being on a branch does NOT settle it: a branch carries an arc
        and a door as readily as a landing … Pass --kind landing|arc|door.

$ session.py --repo <throwaway> pause --kind arc --in-flight "…"
PAUSED — … - **IN FLIGHT (arc):** the maker holds route/apply.py; the door is out
```

The paste now carries `--kind arc`. The text says the old one would have
refused, quotes `pause --help` verbatim on why a branch settles nothing, and
carries the design reason: **deriving a status literal from a proxy is the
defect the instrument exists to remove, and it would have been committed inside
the cure.**

**b · §10.2 — `--no-open-pr` documented, with the distinction that matters.**
From its own `--help`: *"the log records it as YOUR assertion, never as a
measurement, and a measurement that contradicts it refuses the pause."* §10.2
now says the log carries **two kinds of claim** and §10.3 closes by repeating
it: *"Never read the second as the first."*

**c · §9.2b — `--selftest` described the weaker half.** Run against the
throwaway repo, its own closing line: *"**SELFTEST OK — all 12 falsifications**
listed above turned their own row red in a repository built to be false, and the
one falsified row turned the report red with nothing else moving."* The section
now has both layers — **(A)** the predicates re-run against a false world built
in a temp directory, **(B)** one passing row's boolean overwritten to prove a
red propagates — and, the half worth reading, **what it prints as NOT covered**:
the STATE both-readers-agree row, the FILL missing-file branch, and
*everything outside `verify`*, with `test_session_tool.py` named as what doors
those. It closes: **"Do not take the count from this page; run it."**

**d · §9.2b and §1.1 — the exit-code contract, in both places it appears.**
Driven from the source: `cmd_verify` ends `return 0 if bad == 0 else 1`;
`status_rc()` (line 1413) returns **2** when the repository is absent *or* the
state file will not parse, **1** when the state file is absent, **0**
otherwise; `cmd_resume` does `rc = cmd_status(w, args)` … `return rc`, so it
inherits. **§1.1 said "the same in every subcommand", which is now the false
part** — the values coincide, their meanings do not. Both sections corrected,
with the function's own reason quoted: it *"used to return 0 over a destroyed
state file, printing a RESUMED block with the three things a resuming hand most
needs silently missing."*

**e · §10.3 — `resume` superseded.** It now prints the newest **pause** entry
whole and verbatim under *"WHERE THE PEN WENT DOWN"*, names what came after,
**caps at `LOG_ENTRY_MAX_LINES = 60`** (driven from the source) with the `sed`
command to read the rest, and is loud on absence. All three caveats are in the
text, each with the program's own words, including why it shows the newest
*pause* rather than the newest *entry* — `resume` now writes entries of its own.

**f · §1.1 — the deleted fallback, which was the routed judgment call.** Driven:
`grep -c 'DEFAULT_REPO\|DEFAULT_WORK' tools/session.py` → **0**;
`grep -c '/Users/' tools/session.py` → **0**. Run from `/tmp`, the program
prints the four places it looked and **exits 2** (real exit code captured, not
inferred through a pipe). I carried its own sentence: *"There is deliberately NO
fifth step. A hardcoded fallback here once made this program measure a
repository nobody named, and reach GitHub about it, from a directory that was
not a clone."*

**g · MINE, not routed — §9.2b's row enumeration was short by one.**
`cmd_verify`'s docstring says **"Seven row kinds, every one of them named
here"** and includes a **FILL** family — three watched files
(`START_HERE.md`, `session/HANDOFF_LOG.md`, `session/STATE.toml`), any
`__LIKE_THIS__` token reds the row — that §9.2b did not list at all. I found it
sweeping every `session.py` claim in the package wrap-safe after applying the
five routed edits. The bullet is added, with the seven-versus-five arithmetic
made explicit (`SEALED`/`ABSENT`/`PIN` are three of the seven) and a standing
instruction: *"If `verify` prints a kind this list does not name, this document
is behind the instrument: believe the instrument and say so."* **KILL is still
six** — re-checked, not assumed.

---

## WHAT I COULD NOT FIX, AND WHAT IT WOULD TAKE

**1. `session/harness/copilot.md` and `session/harness/claude-code.md` — no
longer broken, but only because I reverted.** Reported so the adapters maker
knows the constraint exists: **any future move of `@START_HERE.md` out of the
shared body falsifies a sentence in each of those two files.** Both currently
read true.

**2. `START_HERE.md` (not mine) carries finding 1's defect.** Line 82–84:
*"Gate captures, door reports, drafted briefs and the makers' own reports live
in the repository under `evidence/`. Read them there…"* — present tense about a
landing that, at `main` `b677677`, has not happened (`ls-tree … main --
evidence/` → 0 paths). **Cure:** the same conditional shape §7.1 and §9.2b now
use — state the ruling, hand over the `ls-tree` command against `main`, say
what each answer means. Route to whoever owns `START_HERE.md`.

**3. `3_Engineering.md` §22, sealed canon — a stale count in the founder's own
hand.** Its bootstrap paragraph says *"That materializes the **four** files
below"* while the extractor finds **five** blocks (`loop.sh`,
`evals/run_evals.py`, `.github/workflows/ai-code-gates.yml`, `.gitignore`,
`evals/statespec_shards.py`). Found while driving finding 5. **It is the
founder's hand only, and a change moves `CANON_SECTION22_SHA256`** — the
five-block manifest is hashed from the block *contents*, but the prose sits
inside §22 and any edit there is his act with a same-act re-seal. **This is a
fork for him, not a fix by a hand.** Not touched.

**4. The full gate was not run.** Named above under the wiring proof. Collection
and pass-under-both-interpreters are proved; a green gate is not, and must be.

**5. The `main` frame is a moving target.** Every conditional I wrote is
designed to survive #119 merging mid-flight. But the *last-driven* parentheticals
(`main` `b677677`, 20:35–21:08 IST) will go stale by definition. They are dated
and labelled as measurements, never as state, which is §1's own doctrine.

**6. Three claims in §2.1's byte table I did not re-drive.** The eleven `wc -c`
figures were doored as exact and are outside my findings; I left them and the
paragraph that already says they have no oracle. `AGENTS.md`'s row still reads
*"measure it"* — correct, and now more so, since I changed the file.

---

## MY OWN ERRORS, IN MY OWN WORDS

**1. I moved `@START_HERE.md` into the Claude Code harness block before reading
the harness I was making a claim about.** I wrote, in the pair, that it *"is
inert text in `AGENTS.md`, so it is not shared-body law"* — carrying the door's
premise forward without driving it, which is §3.4 and §3.6 in one. It survived
about ten minutes, until a wrap-safe sweep of the staging tree turned up
`session/harness/copilot.md` and I read it: **Copilot CLI reads both halves and
honours `@`-includes.** My edit would have put a directive one harness depends
on under a guard telling that harness to ignore it, and falsified sentences in
two files I do not own. I reverted it. *The lesson is the one already in this
campaign's memory under "adoption is not reach" — I checked what the line was
for in one harness and concluded what it was for in all of them.*

**2. I wrote a shard claim that was accurate and would have been misread.** My
first draft of the pair's opening said the check is what *"each of the six
`ai-code-gates.yml` shard jobs runs"*. Parsed strictly the antecedent is
`evals/run_evals.py`, which every job does run — but a tired reader takes it as
"the mirror check runs six times," and it runs **once**, in whichever shard the
partition assigns it. I re-read it as a stranger (§3.15) and tightened it to
*"one shard of the module partition per job, so the check runs once per gate
and once per CI run, never zero times"* — in the pair **and** in the test's own
docstring, which had the same shape.

**3. I wrote "Eight is nearly three times that threshold."** Eight against
three is 2.67, and "nearly three times" reads as a rounded-up flourish in a
section whose entire subject is not rounding. Corrected to the exact arithmetic
against both of §4.8b's thresholds: *"four times the HOLD and more than twice
the three-attempt threshold."* Caught by my own read-back, and the same
read-back caught an unbalanced `**` in that sentence that would have rendered
as a stray asterisk in a landed file.

**4. I cured a mid-report tally by picking a different partial number, in the
section about exactly that — and I needed the coordinator to catch it.** The
brief said eight; my own `grep -c` said eight; the door's own closing says nine.
I noticed the disagreement and thought carrying both discharged it. It did not:
my draft still *led* with eight and treated nine as a footnote, when **eight and
nine are both right and neither source states its definition**. The coordinator
drove it independently and routed the correction. §3.14 now leads with the
number and its definition in one sentence, says which one a grep will return and
why that is not staleness, and prints both commands. *The lesson is narrower
than "carry the hedge": when two honest counts exist, the defect is the missing
definition, and carrying both numbers without one just moves the ambiguity into
my sentence.*

**5. I did not notice, on my first pass, that §9.2b made the same false claim I
was curing in the pair.** Its MIRROR row said the mirror is *"ruling 4 enforced
by an instrument rather than by memory"* — the same sentence, the same missing
instrument, in a file I own, four hundred lines from where I was working. I
found it only when the coordinator's routing sent me back into §9.2b for the
cross-reference. *A claim is not cured where you first read it; it is cured
everywhere it is restated (§3.15), and I did not sweep for restatements of the
headline claim until I was pushed back into the file.*

---

## THE RECORD OF WHAT CHANGED

**Files changed (staging tree
`/Users/deepankerseth/Work/libration-campaign/build/arch/`), measured
2026-09-05 21:08 IST, after the instrument re-drive:**

| file | lines | bytes | sha256 |
|---|---|---|---|
| `CLAUDE.md` | 282 | 16710 | `b290425ce81d3514afdc6b84a4ed6492d2baed5d4adc46c33be0fe4a076b0a4f` |
| `AGENTS.md` | 285 | 16856 | `9a513ab0e02f800d99a1997fd26fe936a11b04f6c0383ed88c59629fad4b796e` |
| `exchange/THE_HANDOFF.md` | 2236 | 122218 | `cfd02a3314956409d9c5329a380a76d6f32523755e98e1561b5fa85a62ffa7d0` |
| `packages/spine/tests/test_door_files.py` *(new)* | 185 | 8740 | `9e03e4ba3549940d5c728a97043280a47c5d27fd2a52c3dcef6933851f761212` |

*(`THE_HANDOFF.md` measured **1,951 lines** by `wc -l` when I received it —
I did not measure its bytes then, so no before-byte figure is given rather than
one reconstructed, and the pre-edit staging copy is overwritten. The 1,636-line
copy at `~/Work/libration-campaign/THE_HANDOFF.md` and the one on `main` are the
*previous* revision, not the one I was handed. The growth to 2,236 is
disclosure: eighteen cured passages, each carrying the command that re-derives it
and the frame it was measured in.)*

**Files I did NOT touch, hashed as a control:** `tools/mirror_check.py`
(`1f1ed6b0a0310225…`), `tools/session.py` (`aaa744ff8309ff9c…`),
`START_HERE.md` (`ef423d0d96674df6…`), `session/STATE.toml`
(`00e6849b6be818ae…`), everything under `session/harness/`, `.cursor/`,
`.devin/`, `.windsurf/`, and `packages/spine/tests/test_session_tool.py`.

**7. I published a byte figure for THE LAWS without saying where the span
stops** — in the one sentence in this package that asserts the founder's laws
survived unchanged, which is exactly the place a measurement may not be
ambiguous. My 1,938 and the coordinator's 1,937 are the same section measured
to different boundaries, and both were right. Neither of us had written the
boundary down, so a later hand who re-measured and got the other value would
have read the document as stale. The span is now named in both halves, all
three totals are given (1938 / 1937 / 1936), and the disclosure leans on the
digests, which only the named span reproduces. *"Define what you count or
report no number" is a rule I quoted at a reader two sections earlier while
breaking it here.*

**And an eighth, caught while writing this table.** I typed a before-byte figure
for `THE_HANDOFF.md` that I had never measured — I measured its lines on
arrival and not its bytes — and only caught it re-reading my own accounting.
It is removed above rather than reconstructed. *A number invented inside the
report about not inventing numbers is the cheapest possible version of this
campaign's own defect, and it is recorded because the errors ledger is the part
of a maker's report that is worth anything.*

**`check_mirror` on the final pair:**

```
$ python3 -c "from mirror_check import verify_mirror; print(verify_mirror('.') or 'MIRROR HOLDS')"
MIRROR HOLDS — [] failures

$ python3 tools/mirror_check.py
mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)

$ python3 -m unittest packages.spine.tests.test_door_files      # 3.14.3, the gate's interpreter
Ran 9 tests in 0.001s — OK
$ python3.12 -m unittest packages.spine.tests.test_door_files   # 3.12.14, CI's pin
Ran 9 tests in 0.002s — OK
```

**Nothing in the real repository was written, and no database, container or
`gh` mutation was run by me.**
