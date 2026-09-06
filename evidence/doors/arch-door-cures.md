# The door on the architecture cures — 2026-09-05

**DO NOT LAND.** Four blocking defects, all cheap. Everything else in this
package survived being attacked, and most of it survived hard.

*Anchor: measured 21:15–21:35 IST against `build/arch/` and against a throwaway
clone of the platform repository at `cb20f4d`. The package moved under me twice
during the run; where it did, I re-measured and say so. Scratch:
`~/.claude/jobs/b731f75e/tmp/door/`. I changed nothing in
`~/Work/Libration AI Platform` or in `build/arch/`.*

---

## THE FOUR BLOCKERS

### B1 · The landing ships a founder rulings file that is missing a founder ruling

```
wc -c build/RULINGS_2026-09-05.md              -> 5304   ## Round x3
wc -c build/arch/exchange/RULINGS_2026-09-05.md -> 3790   ## Round x2
diff  arch/exchange/... build/...   -> 20 lines only in the build-root copy, 0 the other way
```

The staged copy stops at Round 2. The build-root copy carries **Round 3, ruling
6 — "THE FICTIONAL REGISTER AND THE EVIDENCE — RULED: PIN THE ONE ADDRESS UNDER
`evidence/` ONLY"**. The staged file was written 17:57:59; the fuller one
18:29:51. Nobody refreshed the package.

Why this is blocking and not cosmetic:

* `session/STATE.toml` names it — `pointers.rulings[2] = "exchange/RULINGS_2026-09-05.md"` —
  so this file becomes the repository's canonical record of the day's rulings,
  and `verify` will report `PASS` on it because the *path* exists.
* The window withholds two reports **on the authority of ruling 6**, quoting it
  in its own comment ("*the founder ruled the narrowest possible pin on this
  exact question today and refused two wider ones*"). `evidence/makers/README.md`
  cites it too. **The landing acts on a ruling it does not land.**

Fix: `cp build/RULINGS_2026-09-05.md build/arch/exchange/RULINGS_2026-09-05.md`.

### B2 · The banner asserts a shard number that is false in the tree that lands

`banner-arch.txt` and `briefs-arch/banner-arch-as-doored.txt` both say
`test_door_files.py` "**lands in shard 6 of 6**". Driven with the runner's own
functions, in the applied clone:

```
python3 -c "import sys;sys.path.insert(0,'evals');import statespec_shards as s;
            mods=s.discover();print([(i,[m for m in ('test_door_files',) if m in x])
            for i,x in enumerate(s.partition(mods,6),1)])"
  -> test_door_files, test_adapter_sources, test_session_tool  ALL in shard 1 of 6
```

It is the **third species of stale number** — true when measured, made false by
another maker. `partition()` deals round-robin, so adding `test_adapter_sources.py`
moved it:

```
with all three new modules   : test_door_files -> shard 1
without test_adapter_sources : test_door_files -> shard 6
```

And the number is not stable anyway: CI pins `SPINE_SHARDS: 6`, the local gate
uses `min(6, cpus - 2)`, so on a smaller machine the partition is a different
width entirely. **The claim that matters — that the gate's own discovery collects
it, so both oracles run it — is TRUE and I drove it** (`discover()` returns 116
modules including all three; `check_complete` puts each in exactly one shard).
Only the shard ordinal is wrong.

Fix: say "one of the six CI shards" and drop the ordinal, or re-measure.

### B3 · Pair-door finding 9 is cured at one site and left standing at another, in the same file

`exchange/THE_HANDOFF.md` line 1207 (§4.10, *How to brief a maker*):

> "…because a provider limit **killed** four agents in one night and the only door
> whose work survived was the one that had already written its file."

`exchange/THE_HANDOFF.md` §6.4:

> "Four sub-agents were **stopped mid-work** by a provider limit on 2026-09-03…
> *(This paragraph said "killed" until 2026-09-05, and the landed record says
> otherwise…)*"

One file, two accounts of one event, and the second one explicitly retires the
verb the first still uses. This is §3.15 of the same document — *"the sentence
that introduces it is a second site that must change with it"* — broken inside
the cure of the finding that named it. Driven: `grep -n 'killed four agents'` →
one hit, line 1207. The cure report never mentions the site.

Related, for routing rather than blocking: `session/harness/codex.md:81` still
reads *"Whether a run **killed mid-turn by a rate limit** resumes with full
context is unverified"*, with none of §6.4's counterweight.

### B4 · The window writes an understated dirty-path count into the handoff log — the exact defect the instrument cured the same night

`free-tree-window-arch.sh`:

```sh
DIRTY="$(git status --porcelain | wc -l | tr -d ' ')"
TREE="clean at $HEAD_SHA when this landing opened; $DIRTY dirty path(s) at the
      moment this entry was written, all of them this landing's own"
```

Measured on a full dry run of the window against a clone at `cb20f4d` on a local
`main`:

```
what the window wrote into session/HANDOFF_LOG.md : "29 dirty path(s)"
git status --porcelain                            : 30
git status --porcelain --untracked-files=all      : 54
```

**It understates by 46%.** `git status --porcelain` collapses a wholly-new
directory into one row, and this landing creates five (`.cursor/`, `.devin/`,
`.windsurf/`, `session/`, `tools/`, plus `evidence/makers/`). This is mutation
**M19** from the instrument maker's own battery — *"A program whose only job is
honest measurement reported `1 path` for four hundred new files"* — cured inside
`session.py` by passing `--untracked-files=all`, and reintroduced hours later in
the script that fills that instrument's own log, in the one file whose format
note says every line of an entry is measured when it is written.

Fix: add `--untracked-files=all` to line 230. The window's read-back lines 285–286
have the same collapse but there it is harmless (they count `^ D` / `^D `).

---

## 1 · THE CHECKLIST

### `ROUNDTRIP_FINDINGS.md` — the instrument (1–12)

| # | verdict | what proves it |
|---|---|---|
| 1 `pause` never cleared `[in_flight]` | **CURED** | `set_in_flight(..., "none", ...)` now runs on the clean-pause branch. Mutation *"clean pause no longer clears in_flight"* → **KILLED, 2 failures.** |
| 2 stale declaration read `AGREE` | **CURED** | `declared_dirty_paths()` excludes `STATE.toml` from evidence; a branch is `ambient`, never corroborating. Four mutations of mine: reverting the exclusion → **KILLED (4)**; ambient→corroborating → **KILLED (2)**; dropping ambient from the `none` case → **KILLED (2)**; `fl["agree"]` row → `True` → **KILLED (1)**. |
| 3 renderer asserted three unmeasured facts | **CURED BY REMOVAL** | The literal is gone; the empty case prints *"NOTHING — the measurement did not come back."* Restoring the old string → **KILLED (2).** `test_the_default_string_does_not_exist_in_the_tool_at_all` pins the removal, not a guard. |
| 4 `status` exited 0 on a destroyed state file | **CURED** | Destroyed `session/STATE.toml`, ran `status` → **exit 2**, and it prints the unparseable-file line. |
| 5 `campaign.repo` checked as must-exist | **CURED, with the red relocated** | The row now asks whether it *names* this repository. A path not on this machine is a WARN. **But a second clone on the same machine is a hard FAIL** — my clone reds on it, and so would each of the ten `.libration-platform-worktrees/*`. The founder's stated scenario (another laptop) is fixed; the campaign's own everyday scenario (a throwaway clone here) now reds instead. The message is informative and arguably correct; I flag it because "reds for a reason unrelated to the tree's health" was the finding, and that property moved rather than left. **Not blocking.** |
| 6 `resolve_repo` fell back to a hardcoded path | **CURED** | `DEFAULT_REPO`/`DEFAULT_WORK` deleted; nothing resolves → refusal at exit 2. `--help` order now matches the code (env before parent), pinned by two tests. |
| 7 four surviving mutations | **CURED** — see §3 |
| 8 `--selftest` was a tautology | **CURED** | `verify --selftest` → exit 0, **12 falsifications each turning its own row red** in a repository built to be false, then it prints `SELFTEST_UNCOVERED` naming what it does *not* cover. That last part is the real cure. |
| 9 one test dead on every machine | **CURED** | `test_the_folded_in_mirror_check_is_the_siblings_verbatim` runs (0 skips, proved programmatically). Mutating the folded-in block → **KILLED**; mutating the sibling `tools/mirror_check.py` → **KILLED**; `check_mirror` returning `[]` → **KILLED (3).** |
| 10 `resume` never read the handoff log | **CURED** | `resume` prints `WHERE THE PEN WENT DOWN` verbatim. Suppressing the heading → **KILLED**; printing only the first line → **KILLED**. `START_HERE.md` step 1 runs `tail -40 session/HANDOFF_LOG.md`. |
| 11 `resume` wrote no log entry | **CURED on the human path, UNCURED on `--json`** | Human: `resume` → exit 0 and the log grows by `## 2026-09-05T21:29:34+0530 · claude-code · resume`. Removing the write → **KILLED (3 failures, 5 errors)**; changing the type to `pause` → **KILLED**. **But `cmd_resume` returns before `append_log` when `--json` is set:** measured, `resume --json` → exit 0, log md5 unchanged, and the JSON payload carries no field saying so. See §6. |
| 12 `gh` unreachable forced a false in-flight | **CURED** | `--no-open-pr` is the honest hatch, recorded as the hand's assertion. Removing the refusal → **KILLED**. `--in-flight` without `--kind` refuses rather than guessing. |

### `ROUNDTRIP_FINDINGS.md` — the adapters and rule files (13–22)

**All ten CURED**, driven by a sub-door against a pre-cure "before" it located
itself (`build/harness/`, mtimes 16:37–16:44), so the before-state was not taken
on the maker's word. Two I re-drove myself:

* 13 — `.devin/` and `.windsurf/` rules are now 887-byte files opening `trigger: always_on`, byte-identical to the fenced block in `windsurf.md`, and `cmp` against the adapter says "not the adapter".
* 15 — `grep -rn 'has no `.cursor/` directory\|neither `.devin/` nor `.windsurf/`' build/arch` → **exit 1**; the same grep over `build/harness/` → 2 hits. Replaced with conditional text plus an `ls` instruction, not deleted into vagueness.
* 19 — absolute paths 8 → **5**, and all five are boot lines that must be absolute.
* 21 — both overreaches replaced by **wider** admissions.

**No negative claim was lost.** `COULD NOT VERIFY` + `UNVERIFIED` per adapter,
wrap-safe, before → after: **18 → 26**. Every "before" limitation survives
verbatim or wider; the two rewordings both removed a false *positive absence*
and kept the negative, quoting their own retracted wording beside the correction.

### `PAIRDOOR_FINDINGS.md` — headline + 1–11

**All twelve CURED**, driven by a second sub-door and spot-verified by me. The
sharpest ones:

* **Headline** — the mirror claim is now true. `discover()` collects `test_door_files`; `unittest discover -p test_door_files.py` → 9 tests OK on **3.12.14 and 3.14.3** (the gate/CI split my memory warns about).
* **4 (the undisclosed LAW 3 edit)** — now disclosed at length, with the before and after text, the reason, **both sha256 digests**, and the span named. Driven: `main:AGENTS.md` LAWS = 1,938 B / `e11dd83b…`; staged CLAUDE.md and AGENTS.md = 1,938 B / `77e3d082…` both; **exactly one differing line**, `this file)` → `AGENTS.md)`.
* **5 (§22 attribution)** — `check_pins.section22_manifest()` returns exactly five, sha256 = `CANON_SECTION22_SHA256` exactly.
* **7** — `--help` prints six; the text now says five-beside-one, six in total, four rows because it merges `pause · resume`. All three right.
* **8** — 43 of 43 captures carry `Start at`; the sentence is now the narrower true one.
* **10** — the figure left the handoff entirely and lives in the pair's merge disclosure as 17, with both derivations, the definition, the clock and *"re-derive them, never quote these."* Already re-staled to 18 by PR #120, which was created and closed *after* the stated measurement — which is the correct behaviour of a dated measurement, not a defect.

**Byte-identity, my own comparison, not the repo's:** shared body **15,368 bytes
identical**, 0 differing lines, fences well formed with correctly substituted
guard lines and differing labels. Third witness: `verify` prints `PASS MIRROR`.

### `ARCH_FINDINGS_MINE.md` (1–6)

1 CURED · 2 CURED (see finding 5 above for the relocated red) · 3 CURED ·
**4 STILL OPEN, and I confirmed it is open** — see §2 · 5 REFUTED, correctly ·
6 CURED, and I drove it: the window uses plain `rm`, and the dry run's read-back
printed `deletions unstaged: 1 (expect 1)` / `deletions already staged: 0`.

### `CURE_VERIFICATION_MINE.md` — the coordinator's own claims

Every load-bearing one reproduced. Two corrections:

* It says **THE LAWS is 1,937 bytes**; the banner says **1,938** and names its span. Both are right under different boundaries and only the banner says which. `CURE_VERIFICATION_MINE.md` lands in `evidence/makers/`. One clause fixes it.
* Its line counts ("2,766 lines", "1,441", "100 tests") are stale — measured now, **2,817 / 1,638 / 112**. The makers kept working after it was written. Not a defect, but a document that lands should carry the last measurement.

---

## 2 · THE ATTACKS ON THE NEW CHECKS

### `packages/spine/tests/test_door_files.py` — holds, and holds loudly

Nine cases, mutated one at a time against a copy, restored between:

| mutation | result |
|---|---|
| baseline | GREEN, 9 OK |
| one line appended to `CLAUDE.md` shared body only | **RED** |
| one line appended to `AGENTS.md` shared body only | **RED** |
| a line changed **inside** one harness block only | GREEN — correct |
| `CLAUDE.md` deleted | **RED (2)** — not an error, not a skip |
| `AGENTS.md` deleted | **RED (2)** |
| both files emptied | **RED** |
| trailing whitespace on one shared-body line | **RED** |
| `tools/session.py` deleted | GREEN — **deliberate and documented**: it imports `check_mirror` from `tools/mirror_check.py`, not from `session.py`, *"a mirror check that can only run when the whole session tool imports cleanly is a check with a second way to go quiet"* |
| `tools/mirror_check.py` deleted | **RED (8 of 9)**, with a named cure |
| `mirror_check.py` made unimportable | **RED (8 errors)** |
| `check_mirror` renamed away | **RED (8 errors)** |
| the *same* wrong edit appended to **both** | GREEN — the module's own stated ceiling |

**No skip construct exists.** Five `grep` hits for `skip|except|ImportError|return`
and not one can silence a case: prose in the docstring, a memo `return`, two
f-strings, and `if not MIRROR_CHECK.is_file(): raise AssertionError(...)` — the
loud path, proved red. **This is the check the whole round was about and it does
not have the hole.**

### `packages/spine/tests/test_adapter_sources.py` — the blanket is gone, three narrower holes remain

The 4-of-8 / 22-of-39 blanket is **gone**. Printed from the module's own logic:
it asks for exactly the eight adapters, examines **38 rows individually**, and
`devin.md` is exempt by name with the exemption itself pinned by a test.
**38 of 38 source-strip mutations go RED**, one per row per file, with
`"<file>: no source beside this claim"`. Markup changes (`- **` → `* **`,
indenting every bullet, deleting section 3, renaming the heading, a new
unrecognised adapter) all go RED.

Three holes remain, all one root — **only text beginning `- ` at column 0 is ever
examined.** I reproduced two myself, independently:

```
inject a two-space-indented unsourced bullet into codex.md §3  -> Ran 11 tests OK   (GREEN)
inject an unsourced claim into codex.md's §3 preamble          -> Ran 11 tests OK   (GREEN)
```

An unsourced paragraph appended after the last bullet is absorbed the same way.
One-line fix: `re.split(r"\n(?=\s*[-*+] )", …)` plus asserting the preamble is
empty or itself sourced. Also escaping today: a `.markdown` file, and a file in
a subdirectory (`glob`, not `rglob`).

**A stale number inside the check whose job is stale numbers.** Its docstring
says the eight adapters carry `4, 4, 4, 5, 5, 5, 6, 6` — **39**, "Measured
2026-09-05". Counted with the module's own `rows()`, by me:

```
aider 5  bare-terminal 6  claude-code 4  codex 5  copilot 4  cursor 4  generic 5  windsurf 5  = 38
```

`aider.md` is 5 now, not 6. The figure was not re-measured after the edits it
justifies.

**And moving three of eight adapters into `EXEMPT` is a two-line diff no test
protests** — the witness class incidentally pins five by using them as fixtures;
`bare-terminal.md`, `claude-code.md` and `copilot.md` are not pinned.

### The `FILL` family — works, and its watch set is still the one the coordinator flagged

Two-sided and live: `verify` on the staged package reds
`FILL session/HANDOFF_LOG.md ... found __SHA__, __STAMP__, __TREE__` (those three
are filled by the window, correctly). Mutating the row to `True` → **KILLED (2).**

But `FILL_WATCHED` is still `("START_HERE.md", "session/HANDOFF_LOG.md",
"session/STATE.toml")`. Driven:

```
insert "> pull request __PR__ merged" into fix_plan.md
  python3 tools/session.py verify   -> the three FILL rows are unchanged, nothing names it
  132 tests                          -> OK
```

`__PR__` unfilled in `fix_plan.md` is caught by **nothing** — and `fix_plan.md`
is the file this landing writes its banner into, and an unfilled `__PR__` banner
has landed in this campaign before. `ARCH_FINDINGS_MINE.md` §4 records this as
"still open" and says adding the three files "costs nothing"; the instrument
report never mentions `fix_plan.md` or the watch set, so it was never routed.
**Not blocking** — the window sweeps `banner-arch.txt` and `land-msg-arch.txt`
for markers before inserting, so *this* landing is guarded. The durable
instrument is not.

### Nothing was left mutated

Three independent arguments, because the shared-file mutation window is the
disclosed hazard here:

1. **Every mutation site is intact.** `grep` for `deadbee` and friends → none;
   line 1472 is `w.head["short"]`, line 1690 `p["ok"]`, line 1681
   `os.path.exists(...)`, line 677 carries `--untracked-files=all`, line 1878
   `bad = sum(...)`.
2. **The suite is green at 132/132 with 0 skips** (counted programmatically, not
   by reading the banner line). Every one of the 22 disclosed mutations reds the
   suite; a green suite therefore carries none of them.
3. I re-synced from `build/arch/` twice during the run — at 21:15 and 21:30 —
   and the suite was green both times.

---

## 3 · THE MUTATION TABLE

Isolated copy at `~/.claude/jobs/b731f75e/tmp/door/mut/` — **not** the tree the
sub-doors were reading, for the reason the instrument maker disclosed. Restored
between every mutation, `__pycache__` cleared each time.

### The four the round trip found surviving

| mutation | round trip | now |
|---|---|---|
| `head()` returns a remembered commit | SURVIVED | **KILLED** — 132 tests, 1 failure |
| the in-flight renderer's reassuring fallback | SURVIVED | **KILLED** — 2 failures |
| every `PIN` row reports OK | SURVIVED | **KILLED** — 5 failures |
| every `SEALED` row reports OK | SURVIVED | **KILLED** — 2 failures |

### Eighteen of my own, chosen against sites the makers did not name

| mutation | result |
|---|---|
| `MIRROR` row always OK | KILLED (1) |
| `FILL` row always OK | KILLED (2) |
| `ABSENT` (phantom) row always OK | KILLED (1) |
| in-flight `agree` row always OK | KILLED (1) |
| `in_flight.status` vocabulary check always OK | KILLED (1) |
| STATE pointer path-exists always OK | KILLED (1) |
| schema-known row always OK | KILLED (1) |
| **both-TOML-readers-agree row always OK** | **SURVIVED** — *disclosed*, see below |
| `STATE.toml` counts as evidence again (defect 2 reverted) | KILLED (4) |
| ambient reclassified as corroborating | KILLED (2) |
| ambient dropped from the `declared none` case | KILLED (2) |
| `porcelain` drops `--untracked-files=all` | KILLED (1) |
| `verify` tally: `bad = 0` | KILLED (1) |
| `resume` stops printing the handoff-log section | KILLED (1) |
| `resume` writes no log entry | KILLED (3 fail, 5 err) |
| `resume` entry type reverts to `pause` | KILLED (1) |
| `resume` prints only the newest line | KILLED (1) |
| clean pause no longer clears `in_flight` | KILLED (2) |
| pause's status literal hardcoded to `landing` | KILLED (1) |
| pause's unknown-PR refusal removed | KILLED (1) |
| folded-in mirror block diverges from its sibling | KILLED (1) |
| `tools/mirror_check.py` altered | KILLED (1) |
| `check_mirror` returns `[]` | KILLED (3) |

**One survivor, and it is named in the instrument's own output.** Making the
`STATE both TOML readers agree` row always report OK survives the suite. The
maker's `SELFTEST_UNCOVERED` says so before I found it:

> *"the STATE both-readers-agree row — falsifying it needs a file the built-in
> reader and tomllib read DIFFERENTLY, and building one honestly is a research
> problem, not a fixture"*

A gap a check names in its own output is a different thing from a gap. I record
it as a survivor and not as a defect.

---

## 4 · THE TWO REFUTATIONS — I TRIED AND COULD NOT UN-REFUTE EITHER

### The merged-pull-request counts — the refutation is right, and now driven twice

Both handoff passages are explicitly dated narrations of an act of reading,
read wrap-safe rather than line by line:

* §3.7: *"Cost: an investor letter's central sentence, caught before it left the building **on 2026-09-04**. Reading ninety-eight merged pull-request subjects…"*
* §8 overclaims: *"**On 2026-09-04**, writing an investor update, I read ninety-eight merged pull-request subjects…"*

Neither is a claim about how many exist. And the pair's 102 carries its own
clock: *"the 102 pull requests merged into `main` since (**counted 2026-09-05**
two ways that agree…)"*. Driven by me:

```
gh pr list --repo librationhq/platform --state merged --limit 400 --json number,mergedAt
  total merged                       102
  merged strictly before 2026-09-05   98
  merged ON 2026-09-04                 0
```

A dated act (98) and a dated measurement (102), both exact, both dated **in the
text**. There is no contradiction to find. **Refutation stands.**

### The `@START_HERE.md` import directive — the refutation is right, and stronger than described

`session/harness/copilot.md`, sourced to `docs.github.com/en/copilot` fetched
2026-09-05, quotes the vendor verbatim on two facts: Copilot CLI loads
**`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`** and *"combines their instructions"*,
and it honours `@`-includes — *"use `@` followed by a relative path to include
another file … reads the referenced file immediately."* So the directive is not
inert in `AGENTS.md`, and moving it into a harness block would falsify
`copilot.md` §2 and `claude-code.md` §2. The pair now carries the reasoning
inline where a reader will meet it.

The honest caveat, which the package already carries: `copilot.md`'s own header
says *"Not installed here … nothing below was observed running."* The refutation
rests on vendor documentation, and the banner's word for it — *"one adapter
**records**"* — is the right verb. Carry it.

**And the other half of that finding was cured, not dropped.** Finding 11 named
two things outside the fence. The gstack section stayed in the shared body but
now says *"Where it lives, how to test for it, and whether your tool loads its
skills at all are **harness facts, not shared law**"*, with the harness-specific
halves moved into the two fences. Nothing false is left in the shared body.

---

## 5 · YOUR THREE ADDITIONS, ATTACKED

### `build/free-tree-window-arch.sh` — it runs end to end, and four of its claims are worth a look

I ran it in full against a clone with a local `main` at `cb20f4d`,
`LIBRATION_DRYRUN=1`. It completed:

```
-- package: 25 file(s) copied — 22 new, 3 overwritten
-- makers: 13 report(s) into evidence/makers/     (2 withheld, named)
-- doors: 7 new report(s)  -- briefs: 3
-- doors README re-measured and re-classified: 21 files across 5 kinds
-- removed exchange/check_handoff.py, deletion left UNSTAGED for the gate
   banner present in fix_plan, whole and wrap-safe: True
   fix_plan: +185 -0        deletions unstaged: 1   deletions already staged: 0
```

**Claim: "the file list is derived, never enumerated."** True — I verified the
`find` against the 25-file package and against `main`, and the three-name
`EXPECTED_OVERWRITE` is exactly right: `CLAUDE.md`, `AGENTS.md` and
`exchange/THE_HANDOFF.md` are the only package paths that exist on `main`.

**Claim: the classifier refuses on a name it cannot place.** True, driven — I
planted `evidence/doors/some-new-kind-of-door.md`:

```
REFUSE: evidence/doors holds files this window cannot classify: ['some-new-kind-of-door.md']
        Name a door report for its kind, or teach the classifier.
exit=1
```

All eight names in `doors-arch/` classify correctly, including my own
`arch-door-cures.md` → *architecture doors*.

**Claim: plain `rm`, not `git rm`.** True, and the read-back proves it.

**Claim: the doors README count is re-measured.** True — 14 + 7 = 21, and the
table sums.

Four things I would fix, none blocking:

1. **B4 above** — the collapsed dirty count written into the handoff log.
2. **Refusals after line 79 are not atomic.** The classifier refusal fired after
   the package, the reports, the accounting, the doors and the briefs were
   already copied: the tree was left with **26 dirty paths** and no rollback and
   no cleanup line. The next run then refuses correctly on "the tree is not
   clean", so nothing compounds — but the operator has to know to
   `git checkout . && git clean -fd`. One `echo` on each late refusal.
3. **The read-back prints a `verify` tally it knows will read FAILED.** In my dry
   run: `62 of 64 checks hold; 2 FAILED`, and on the real tree it will be
   `1 FAILED` — the in-flight `DISAGREE`, which is *correct*: mid-landing the
   tree is dirty and `in_flight.status = "none"`. But `tail -3` hides which row
   failed, and the next line printed is `READY — gate with:`. Pipe through
   `grep '^  FAIL\|checks hold'` and say the expected one on the line.
4. **`banner present in fix_plan, whole and wrap-safe: True`** is printed, never
   asserted. It is the one read-back line in the script that can print `False`
   and continue.

Sound-by-ordering, worth knowing: `test -d evidence/doors` is presented as "the
evidence landing has merged" but is a disk check. It is only sound because the
clean-tree guard runs eleven lines earlier. (Measured 21:33: the real repository
is now on `main` at `b677677` with **165 dirty paths** — the evidence landing is
in the working tree and unmerged, so the window correctly refuses today.)

### `exchange/FORK_SECTION22_2026-09-05.md` — every claim drives

```
sed -n '845p' 3_Engineering.md
  -> "That materializes the four files below, byte-for-byte. …"
grep -n '<!-- EXECUTABLE: .* BEGIN -->' 3_Engineering.md
  -> 840 (.+$/  — the extractor's own regex), 847 loop.sh, 962 run_evals.py,
     1192 ((\S+)$" — ditto), 1299 ai-code-gates.yml, 1486 .gitignore,
     1502 statespec_shards.py
git cat-file -e HEAD:<each of the five>   -> all five tracked
check_pins.section22_manifest()           -> exactly 5, sha256 == CANON_SECTION22_SHA256
```

Seven matches, two of them the extractor's own source, five real, **all five
below line 845**. The reading that would save the sentence does not hold. The
fork is sound and correctly routed rather than fixed. It is byte-identical to
`build/FORK_FOR_THE_FOUNDER_2026-09-05.md`, so that file landing nowhere costs
nothing.

### The `[[founder_open]]` row — and a correction I owe you

At 21:15 I measured **10** rows and no `pii-report-gap`, against a banner saying
11 and a `makers-README.md` citing `founder_open` id `pii-report-gap`. I had a
finding drafted. At 21:30 I re-measured before writing it:

```
grep -c '^\[\[founder_open\]\]' -> 11    tomllib -> 11, last id 'pii-report-gap'
wc -l session/STATE.toml        -> 395   (was 391 at 21:15)
```

**You wrote the eleventh row while I was counting the tenth.** The banner's
"395 lines" and "11 open questions" are now correct, and `pii-report-gap`
resolves. The row itself is well formed, parses under both readers, and
`session.py status` prints `WAITS ON THE FOUNDER — 11 open`. Nothing wrong with
it. This is my error, not yours, and it is the reason I re-measured everything
before writing.

One residue of that window: **`land-msg-arch.txt` (21:12) still says "One fork
goes to the founder with this landing", while `banner-arch.txt` (21:20) says
"Two questions go to him".** The state file now agrees with the banner. The
commit message does not.

---

## 6 · THE `resume` OVERRULE — MY ANSWER

**Do not overrule on the exit code. Overrule on `--json`.**

On the exit code the maker is right, and for the reason it gives. Driven:

```
chmod -w session/HANDOFF_LOG.md; python3 tools/session.py resume
  exit=0
  NOT RECORDED — could not append to …/session/HANDOFF_LOG.md: [Errno 13]
  Permission denied. This resume is not in the log; the next hand will not see
  that you picked the pen up.
```

That is not silence. It is a loud, named, correct failure in the output a human
reads, and `resume`'s primary job — telling a resuming mind where the pen went
down — completed. Failing the whole command would make `resume` unusable on a
read-only clone, which is finding 5's defect in a new costume, and it would
overload one integer with two different questions (`cmd_status`'s measured
verdict, and whether a side-effect write landed).

But the same decision applied to `--json` **is** silence:

```
python3 tools/session.py resume --json
  exit=0    session/HANDOFF_LOG.md md5 unchanged    payload: no field about it
```

`cmd_resume` returns before `append_log` whenever `--json` is set. So the cure
for finding 11 — *"pausing twice with no resume between is now visible in the
file rather than silent"* — **does not apply on the machine-readable path**, and
a machine consumer is told nothing. No adapter recommends `resume --json` today,
so the exposure is small; the shape is not. Move the write above the `--json`
return and put `"handoff_log_entry": {"written": bool, "error": …}` in the
payload. Then the human path keeps exit 0 with a loud line, and the JSON path
stops lying by omission.

If you want the narrower refinement as well: `errno.EROFS` distinguishes "this
clone is read-only" (the case the maker argued for) from "a writable tree
refused the write" (which is a real fault). The code returns 0 for both.

---

## 7 · THE COPY RULES, ENUMERATED RATHER THAN READ — AND THE PATTERN

### What lands, and what does not

Rules, as of the 346-line version (`md5 addaad03…`, 21:25): `build/arch/**`
(derived) · `makers-README.md` → `evidence/makers/README.md` · `build/*-report.md`
+ four named files, minus two `WITHHELD` → `evidence/makers/` ·
`build/ACCOUNTING.md` → `exchange/ACCOUNTING_2026-09-05.md` ·
`doors-arch/*.md` minus `WITHHELD` → `evidence/doors/` · `briefs-arch/*.md` →
`evidence/briefs/` · `banner-arch.txt` → `fix_plan.md` · `land-msg-arch.txt` →
the commit message.

Enumerated by listing `build/` against those rules rather than by reading them:
**30 files directly under `build/`, 18 placed, 12 land nowhere.** Triaged:

| lands nowhere | judgment |
|---|---|
| `session.py`, `STATE.toml`, `test_session_tool.py` | pre-cure snapshots, superseded by `arch/`. **Correct.** |
| `banner-arch-draft.md` | superseded by `banner-arch.txt`, whose content lands. **Correct.** |
| `banner-evidence.txt`, `land-msg-evidence.txt`, `free-tree-window-evidence.sh` | the previous landing's. **Correct**, its own window's business. |
| `HANDOFF_LOG.template.md` | the log itself lands. **Correct.** |
| `FORK_FOR_THE_FOUNDER_2026-09-05.md` | byte-identical to the staged `FORK_SECTION22`. **Correct.** |
| `RULINGS_2026-09-05.md` | **NOT correct — this is B1.** It is not a duplicate; it is the fuller one. |
| **`free-tree-window-arch.sh`** | **A gap.** `evidence/briefs/` on `main` holds **fourteen** previous window scripts and five window-edit `.py` files, and `STATE.toml` pins one as `pointers.window_example_code`. This landing's window is the first not to land. |
| **`fill-banner-arch.py`** | **A gap of the same kind.** It is the instrument that makes the banner's figures measured rather than typed — it refuses to write a figure it did not measure, and it is the reason the LAWS byte count got corrected. Nothing records how it worked. |
| `briefs-arch/banner-arch-as-doored.txt` | **A gap** — the briefs loop is `*.md`, so a `.txt` in that directory is silently skipped. |

Nothing lands that nobody meant to land; the `*-report.md` glob catches only the
ten makers' reports, none of which collide with anything on `main`.

**One more, in the same family.** `briefs-arch/banner-arch-as-doored.txt`
(12,173 B, 21:08) differs from `banner-arch.txt` (13,091 B, 21:20) in at least
four measured figures and an entirely rewritten closing paragraph. **The banner
under door is not the banner that lands.** Whatever the banner door returns will
be about a different text. That is a process fact, not a defect in the file, but
it wants saying out loud before you read that door's verdict.

### The pattern — my judgment, since you asked for it from someone who did not write the script

**A list of names is the right mechanism. It is pointed the wrong way.**

Today's list enumerates *what lands*, so forgetting a name **silently drops a
record** — and it has now done exactly that twice, the second time to a founder
ruling (B1) that the same script quotes as its authority.

The fix is not "refuse when a file under `build/` matches no rule". That fires
on `session.py`, `STATE.toml`, the drafts, the snapshots and the previous
landing's leftovers — twelve files today — and a checker that cries wolf on
twelve legitimate files is a checker somebody comments out inside two landings.
That is the same reasoning your own line 51 comment already applies to the
marker sweep, and it is right.

The lazy shape that actually holds is **one more list, spelling the other
choice**:

```sh
NOT_LANDED=$'session.py\nSTATE.toml\ntest_session_tool.py\nbanner-arch-draft.md\n…'
for f in "$W/build/"*; do
  [ -f "$f" ] || continue
  b="$(basename "$f")"
  placed "$b" || printf '%s\n' "$NOT_LANDED" | grep -qxF "$b" \
    || { echo "REFUSE: $b is under build/ and matches no copy rule and is not on"
         echo "        NOT_LANDED. Say which it is. A record that lands nowhere has"
         echo "        happened twice, once to a founder ruling."; exit 1; }
done
```

Eight lines. The maintenance burden is identical to today's — you touch a list
when you add a file — but **the failure direction is inverted**: forgetting a
name now stops the landing at the window instead of dropping a record into an
untracked directory. And it is the *same discipline the `WITHHELD` list already
embodies*: withholding is safe there precisely because it is spelled, named in
the output, and routed to the founder. Give "not landing" the same treatment as
"withheld" and the class closes.

Cost, honestly: twelve entries today, one line each; a false refusal the first
time somebody drops a scratch file in `build/`, cured by adding a name or by
putting scratch in a subdirectory. I think that is worth it — you are at two
misses out of two chances, and the second one was a ruling.

---

## 8 · SMALLER THINGS, FOR ROUTING

* **`session/STATE.toml:266` names `exchange/tools/session.py`**, a path that does not exist and never did. `verify` cannot catch it: STATE path rows come from `pointers.*` and `docket[*].pointers[*]`, never from `what = "…"` prose. This is §2.1's own phantom-path argument turned on the state file.
* **Nothing enforces the rule-file identity.** The 887-byte fenced block in `windsurf.md` and the two installed rule files are byte-identical *today*, hand-compared. Driven: change `trigger: always_on` → `trigger: manual` inside the fence, or append a line to `.devin/rules/…`, and the whole suite stays **exit 0** both ways. Three copies of one text with no oracle between them is defect 13's exact class — the cure fixed the instance and reproduced the shape. A `mirror_check`-shaped test in the same swept directory is about fifteen lines.
* **`evidence/captures/README.md:97`** speaks of `exchange/check_handoff.py` in the present tense, as an instrument the campaign uses. It is not in this package (it is the evidence landing's file), so it wants routing to whoever owns that landing.
* **§4.3 counts 43 captures; `session.py` counts 42** (it excludes `TRUNCATED` by name). Both internally consistent; under the document's own "define what you count", one clause reconciles them.
* **The refutation-count command as published (`grep -o 'REFUTED [①-⑫]' | sort -u | wc -l`) returns 1, not 12,** on this machine — `grep -o` byte-mangles the multibyte glyph. The number 12 is right (Python confirms 12 unique ①–⑫); the pipeline printed beside it is not portable. This campaign publishes commands to be re-run; this one does not re-run.

---

## 9 · WHAT I COULD NOT CHECK

* **A green gate.** I proved collection with the runner's own `discover()` and `partition()`, and proved the three modules pass under 3.14 and (via a sub-door) 3.12. I did not run `evals/run_evals.py`: it builds Postgres containers and I was told to run no database test. Collection and pass are proved; a green gate is not.
* **Whether any rule file fires at boot.** Six of eight harnesses are not installed. Every claim about them is vendor documentation, which the adapters say themselves.
* **Cure-only attribution in `THE_HANDOFF.md`.** No snapshot of the pre-cure *revised* handoff exists on disk, so the 568-removed / 1,168-added line counts cover revision and cure together. Where a removal is disclosed I can attribute it; where it is silent I cannot.
* **The window against the real tree.** By the walls, and correctly — it would refuse today anyway.

---

## 10 · MY OWN ERRORS, IN MY OWN WORDS

1. **I nearly reported the eleventh `founder_open` row as missing.** At 21:15 I measured ten rows, a banner saying eleven, and a README citing an id that did not resolve — three artifacts disagreeing, a clean finding. At 21:30 I re-measured before writing and found the coordinator had written the row while I counted. **A harness note is a claim about state; measure, read, then write.** I have been wrong this way before and only avoided it here by making re-measurement a step rather than an instinct.

2. **I misread an exit code by reading a pipe's status** — `python3 tools/session.py verify 2>&1 | tail -40; echo "EXIT=$?"` printed `EXIT=0` for a run that exits 1. That is the round-trip verifier's own recorded error, made again by me an hour after reading it. Re-driven without the pipe: exit 1.

3. **I measured THE LAWS at 1,921 bytes** and briefly had it as a contradiction of the banner's 1,938. My span started at the first occurrence of the string "THE LAWS" — a mention, not the heading. The banner names its span and is right; I had not read the span before measuring against it.

4. **My first mutation of `--in-flight` without `--kind` produced a syntax error**, and my harness reported it as `KILLED`. A mutation that does not parse proves nothing. I dropped it from the table rather than count it.

5. I read the window script at 285 lines, it became 306, then 346. I re-read and re-ran it at each version I report on, and every window measurement above is from the 346-line file, `md5 addaad03…`.

---

## THE HONEST SUMMARY

**A cure I could not break is worth more than a defect I found, so: the cures
mostly held, and the two hardest ones held completely.** The mirror check is real
and cannot be made quiet — I gave it thirteen mutations including four different
ways to remove its dependency, and it fails loudly on every one. The stale
declaration cannot be made to validate itself. Twenty-two of my own mutations
died and the one survivor was named in the instrument's own output before I found
it. The adapters' negatives got *wider*, not narrower — 18 admissions to 26 —
which is the outcome I was told to fear the opposite of. Both refutations
survived my attempt to un-refute them, and the pull-request one I drove myself
rather than accepting.

The four blockers are all the same species and none is a bad cure: a stale
number the makers' own parallelism invalidated (B2), a second site the cure did
not follow to (B3), a file nobody refreshed (B1), and a defect fixed in the
instrument and reintroduced in the script that feeds it (B4). Every one is
minutes of work. **But B1 is a founder ruling, and B4 is the campaign's own
lesson written down at 20:00 and broken at 21:00 by the hand that wrote it
down** — which is the shape this whole round exists to catch, so I will not wave
either through.
