# DOOR — the continuity claim: does the pause travel?

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`
**Reasoning effort:** highest
**Commit under examination:** `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` (`main` == `origin/main`)
**Date:** 2026-09-10
**Role:** independent door. I made none of this. Every fact below was re-derived
by this hand, in this hand's own throwaway clones, from `origin/main` fetched
fresh from `https://github.com/librationhq/platform.git`.

---

## 0. The verdict, first

**Framing A is REFUTED.** Its load-bearing quote is scope-stripped. The sentence
*"If you are on another machine, you are not missing anything"* is not a promise
about the repository or the checkpoint; it is the closing sentence of a bullet
whose subject is the machine-local scratch directory. Read in its bullet it says
the opposite of what Framing A needs. I then searched the whole canon for any
other sentence promising cross-**machine** continuity and found none.

**Framing B SURVIVES on every mechanical claim**, and I confirmed each one by
measurement, including the crux the brief asked for: the gap holds on the
canon's own sanctioned path, not merely in a dirty-tree scenario.

**But neither framing accounts for the largest fact in the file.** The limit is
already **DISCLOSED**, deliberately — in **three** committed prose documents and
**four** separate comments in the instrument's own source — with the reason, the
scope, and a named mitigation that is **mechanised in `scripts/land.sh`**. The
campaign states this finding before any door does:

> **Across machines a resume is exact only as of the last landing.**
> — `fix_plan.md:1046`

and gives it a heading of its own — *"**The last pause, across machines**"* —
in `exchange/ACCOUNTING_2026-09-05.md:25`. The campaign has also **already
observed** the behaviour in the cloud-readiness lane
(`evidence/cloud/KNOW-inventory.md:139-145`) and ruled it *"not a systemic gap …
precisely the residue of the period since the last landing."*

So the finding is a **DISCLOSED LIMIT WITH A WORKFLOW**, not a defect and not a
false sentence in the canon. Framing B's closing sentence — that the gap is
between what the canon promises and what the founder intends — is **correct, and
better evidenced than Framing B itself claims**: the founder asked on 2026-09-08
for `platform` to be *"a full, complete, self-contained repository — such that an
agent working on it can run in the CLOUD and not on this laptop"*
(`evidence/cloud/README.md`). The residual risk is real, narrow, and specific:
**not an absent checkpoint, but a stale one presented under a maximal-authority
heading** (§7.2).

**Last line as required: `CONTINUITY FINDING CONFIRMED AS FRAMED B`.**

---

## 1. Custody, and the read-only repository

`/Users/deepankerseth/Work/Libration AI Platform` was **clean on arrival** and is
**clean on departure**. I ran no state-changing git command against it.

```
HEAD        2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
branch      main
origin/main 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
git status --porcelain   → (empty)
```

Every experiment ran in clones I made myself under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/door-continuity-767/`:

| clone | provenance | purpose |
|---|---|---|
| `fresh-origin` | `git clone https://github.com/librationhq/platform.git` | what a cloud machine gets |
| `sanctioned` | `git clone https://github.com/librationhq/platform.git` | the §10.1 clean-tree pause test |
| `pristine` | clone of `fresh-origin/.git`, `reset --hard 2961a1f` | untouched `resume` reading |

I did not touch `awkward-clone`, `cold-clone`, or any other agent's directory.
No `__pycache__` was written under `build/`. No sealed path was opened.

---

## 2. The measured facts, re-derived

Every fact in `build/verify/artifacts/continuity-pause-does-not-travel.txt` that
concerns the committed side **reproduces exactly**, and I verified it against
GitHub rather than against a local mirror.

| claim | re-derived | result |
|---|---|---|
| `origin/main` at `2961a1f` | fresh clone from GitHub | **confirmed** |
| `HANDOFF_LOG.md` has 9 entries on `origin/main` | `git show origin/main:session/HANDOFF_LOG.md \| grep -c '^## '` → `9` | **confirmed** |
| newest entry on `origin/main` is a `landing` predating the interruption | `## 2026-09-10T18:15:43+0530 · claude-code · landing` | **confirmed** |
| `[in_flight] status = "none"` on `origin/main` | read from the fresh clone | **confirmed** |

The working-tree half of the artifact (11 entries, 4 dirty paths,
`status = "landing"`) describes `awkward-clone`, which I was instructed not to
touch and did not. I did not re-derive those four numbers; I **did** re-derive
the mechanism that produces them, from scratch, on the sanctioned path (§4),
which is the stronger test and does not depend on that clone existing.

### 2.1 The `cmd_pause` string — it exists, verbatim

The prior exam's quote is **real**. It is a code comment inside `cmd_pause`, and
it is hard-wrapped across two source lines, which is why a naive line-by-line
grep for the whole phrase returns nothing. Read wrap-safe, at
`tools/session.py:2423-2424`:

```python
    # THE DECLARED PATHS DO NOT BLOCK A PAUSE. `pause` writes the log and the
    # state file and commits neither, so a tree dirty with nothing but the last
    # pause used to refuse the next one — pausing twice in a row was impossible,
```

Joined: **"`pause` writes the log and the state file and commits neither"**.
Confirmed verbatim.

The instrument self-discloses this **three** independent times:

- `tools/session.py:2423-2424` — as quoted above.
- `tools/session.py:1033-1035` — *"`pause` writes both and commits neither, so
  editing the declaration dirties the very file a reconciliation would otherwise
  read as corroboration."*
- `tools/session.py:1127` — *"`pause` writes the declaration there and does not
  commit."*

---

## 3. Framing A, killed on its own quote

### 3.1 The sentence, and the bullet it lives in

`exchange/THE_HANDOFF.md`, §7.1 *"The locations, and what each one is worth
now"*, bullet **2**, lines **1713-1720**. The whole bullet, verbatim:

> 2. **`/Users/deepankerseth/Work/libration-campaign` — this machine's working
>    scratch, and now optional.** It was created on 2026-09-05 deliberately
>    outside both any harness's configuration directory and `/tmp`, so that it
>    survived a harness change and a session boundary. Ruling 3 moved everything
>    durable out of it and into the repository. **What remains is history and
>    work-in-progress on this machine only.** Its absence is never a failure and
>    nothing may depend on it. If you are on another machine, you are not
>    missing anything.

The subject of every sentence in that bullet is the **scratch directory**. The
promise is: *nothing durable is left in the scratch directory, so its absence
costs you nothing.* It is a statement about what was **moved out** of a
machine-local folder — not a statement about what the repository carries.

Framing A lifts the final clause out of the bullet and reads it as a
repository-wide guarantee. **That is a misquote by scope-stripping**, and it is
precisely the overstatement a door exists to kill.

Note also the wrap: the phrase splits as `you are not` / `missing anything`
across lines 1719 and 1720, so a line-oriented grep misses it entirely. I found
it only by flattening the file first.

### 3.2 Is there any *other* cross-machine promise? No.

I swept `START_HERE.md`, `CLAUDE.md`, `AGENTS.md`, `exchange/THE_HANDOFF.md` and
all nine files under `session/harness/` **wrap-safe** for promise-shaped language
— `survives`, `nothing lost`, `not missing`, `everything you need`, `loses
nothing`, `no privileged direction` — and separately for `machine`, `cloud`,
`clone`. Nothing promises cross-machine continuity. The three places that come
closest all point the other way:

- **`START_HERE.md:36`** — scoped to *harness*, not machine (quoted in §5.1).
- **`exchange/THE_HANDOFF.md:1692`** and **`START_HERE.md:87`** — the evidence
  was landed **into the repository** *"because a fresh clone or a harness on
  another machine had none of them."* This is the canon reasoning from the same
  premise as the finding: on another machine, **only what is committed exists**.
- **`exchange/THE_HANDOFF.md:222`** — *"**And on another machine it refuses
  rather than guesses.**"* A refusal, not a guarantee.

Framing A is refuted. Nothing restores it.

---

## 4. THE CRUX — the sanctioned path, run by this hand

§10.1 rules: ***"Cross a tool boundary on a clean tree."*** So I ran exactly
that, in my own clone, with no dirty-tree contrivance of any kind.

**Setup** — `sanctioned`, fresh from GitHub, on `main`, tree clean, no PR open:

```
HEAD before      : 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
tree before      : []            ← git status --porcelain --untracked-files=all
reflog before    : 1 entry       ← the clone itself
```

**The command**, the plain documented form from §10.2, no flags beyond the note:

```bash
python3 tools/session.py pause --note "test"
```

**It succeeded — exit code 0.** It printed
`PAUSED — appended to …/session/HANDOFF_LOG.md`, the full entry, and
`in_flight CLEARED to "none"`.

**What it committed — measured immediately after:**

```
HEAD after                  : 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe   ← IDENTICAL
commits ahead of origin/main: 0
reflog                      : 1 entry (the clone) — NO commit object was created
git diff --cached --stat    : (empty) — nothing staged
refs/heads/main             : 2961a1f
refs/remotes/origin/main    : 2961a1f
dirty paths after           :  M session/HANDOFF_LOG.md
entry present at origin/main: 0 occurrences
entry present in working tree: 1 occurrence
HANDOFF_LOG entries — origin/main: 9   working tree: 10
```

**Finding: a clean, fully-sanctioned pause commits nothing.** No commit object,
nothing staged, no ref moved, the entry on no pushed ref. The checkpoint exists
only as an uncommitted modification to one file in one working tree.

**Therefore the gap is not an artifact of the dirty-tree scenario.** It holds on
the canon's own approved path. This is the single most important thing I
measured, and it is what makes the finding real rather than situational.

*(Incidental, and it strengthens the point: on the clean path only
`HANDOFF_LOG.md` goes dirty — `STATE.toml` does not, because a clean pause
clears `[in_flight]` to `"none"` and it was already `"none"`, so the write is
byte-identical. The dirty-`STATE.toml` path in the artifact is specific to an
in-flight pause.)*

### 4.1 Positive control — the harness crossing does work

Same clone, same working tree, immediately after the pause above, a **different
harness**:

```bash
python3 tools/session.py resume --harness codex
```

prints, verbatim:

```
WHERE THE PEN WENT DOWN — the newest `pause` entry in session/HANDOFF_LOG.md, verbatim.
This is the one thing in this program nobody can re-derive from the tree.

  ## 2026-09-10T20:02:57+0530 · claude-code · pause
  …
  - note: test
```

The entry `claude-code` wrote is read back intact by `codex`. **Framing B's
first half is confirmed empirically:** the checkpoint survives a change of
harness on the same machine, because the working tree is the shared medium.

---

## 5. The two quotes the brief asked for, exact

### 5.1 `START_HERE.md:36`

Hard-wrapped across lines 35-37. Read wrap-safe:

> `session/HANDOFF_LOG.md` is append-only and **newest at the bottom** — one
> entry per pause or resume, carrying the commit, the tree, what was done, what
> is next and what is unfinished. **It is the one artefact that survives a change
> of harness**, and reading it is the whole of resuming. Append to it before you
> stop; `python3 tools/session.py pause` writes the entry for you.

The promise is **"a change of harness."** Not a change of machine. And note the
instruction it actually gives the stopping hand: *"Append to it before you
stop"* — **append**, not commit, not push.

### 5.2 `exchange/THE_HANDOFF.md` §10.3, lines 2179-2180

> It prints the full `status` block; then **the newest `pause` entry of
> `session/HANDOFF_LOG.md`, whole and verbatim**, under its own heading —
> *"WHERE THE PEN WENT DOWN … This is the one thing in this program nobody can
> re-derive from the tree"* — followed by everything recorded since it; then your
> harness's adapter, the three sentences to hold from the first minute, and the
> instruction to stop and wait for his word.

Confirmed verbatim, including the heading text, which I also observed printed
live by the instrument in three separate clones.

### 5.3 §10's scope, in its own title and preamble

§10 is titled **"PAUSE AND RESUME — crossing a tool boundary in either
direction"**. Its preamble (line 2114):

> This is a session-state document, not any harness's artifact. If a tool
> stalls, is rate-limited, hits a ceiling, or the founder simply wants the other
> hand, the campaign resumes from this same file with nothing lost. **There is no
> privileged direction.**

Every triggering condition named is a **tool** event. The "nothing lost" is
scoped by §10.1's very next rule — *"Cross a tool boundary on a clean tree"* —
and by the fact that "this same file" is `THE_HANDOFF.md`, which **is** committed
and **does** travel.

---

## 6. The mitigation hunt — what exists, and what does not

### 6.1 What does NOT exist

**I found no instruction, script, hook, adapter, or automation anywhere in the
repository that tells a stopping hand to commit and push the pause before
leaving, or that does it for them.** I searched wrap-safe across `START_HERE.md`,
`CLAUDE.md`, `AGENTS.md`, `exchange/THE_HANDOFF.md`, every file under `session/`
including all nine harness adapters, `scripts/`, `.claude/`, `.github/`,
`tools/`, `evidence/briefs/` and `fix_plan.md`.

I ran this negative **twice, with disjoint vocabulary**, because a negative
finding is the easiest kind to get wrong. The second pass swept 88 files for
`git add …session`, `git commit …(pause|handoff)`, `git push …(pause|handoff)`,
`(commit|push) … before you (stop|leave|hand)`, `push … so the next hand`, and
`HANDOFF_LOG …(push|commit)` in both orders. It returned **one** hit, and that
hit is a **false positive**: it is inside `session.py`'s own self-test fixture,
which builds a falsified repository containing a drafted log entry — not an
instruction to anybody.

A **third sweep, by an independent agent** given the same question and the same
wrap-safe instruction, read every text file in the repository and returned the
same answer: **no such instruction exists**, and of its ~51 tight hits *"every
one … is either a description that the pause is not committed or an after-the-fact
incident report — none is an imperative."* It found four disclosure sites I had
not (folded into §6.2 and §6.3 below, each re-verified by this hand at source).
The negative is now triply established.

**The printed paste assumes the same filesystem.** This is the sharpest single
datum in the mitigation question. Verbatim from the sanctioned run:

```
  WHAT THE NEXT HAND NEEDS, in one paste. `resume` PRINTS THE ENTRY ABOVE —
  it reads session/HANDOFF_LOG.md, it does not walk past it:
    cd /Users/deepankerseth/.claude/jobs/b731f75e/tmp/door-continuity-767/sanctioned
    python3 tools/session.py resume --harness <their harness>
```

The paste's first line is `cd <absolute path on this machine>`. There is no
`git add`, no `git commit`, no `git push`, and no `git clone`. **The one paste
the next hand is given only works if the next hand is on this filesystem.**

### 6.2 What DOES exist — the disclosure, and it is emphatic

The limit is disclosed in two committed files, in the campaign's own voice.

**(a) `session/HANDOFF_LOG.md`, its own header, lines 3-8 — committed, on
`origin/main`, therefore it travels:**

> *Append-only. One entry per pause or resume, newest at the bottom. Written by
> `tools/session.py pause`, which appends here and prints the entry; **it does not
> commit**, because every commit in this campaign goes through a ten-minute gate
> and a pause that requires a landing is a pause nobody takes. **An uncommitted
> entry here is a declared, benign dirty state and rides the next landing.**
> `session.py status` says so in one line rather than reporting it as drift.*

**(b) `fix_plan.md:1041-1053` — the design rationale, stated as a limitation:**

> **WHAT THIS DOES NOT DO, stated plainly because a resume that silently loses
> something is worse than one that admits it.** **A pause is only as good as the
> note the pausing hand writes.** Everything measurable crosses exactly, because
> it is re-measured on the far side and never carried; intention crosses as
> prose, and prose is the one part of this that no check can drive. **Across
> machines a resume is exact only as of the last landing:** a pause writes into
> the working tree and is deliberately not committed on its own, because every
> commit here goes through a ten-minute gate and a pause that requires a landing
> is a pause nobody takes — so it rides the next landing. On one machine that
> loses nothing, which is the founder's own case. On a second machine the
> resuming mind sees the repository as of the last merge, and the same is true of
> any draft still being written, since work in progress is still drafted outside
> the repository before it lands.

**(c) `exchange/ACCOUNTING_2026-09-05.md:25-29` — a formal accounting of what a
pause loses, under its own bolded heading:**

> **The last pause, across machines.** A pause writes into the working tree and
> is deliberately not committed on its own, because every commit here goes
> through a ten-minute gate. On one machine that loses nothing. On a second
> machine the resuming mind sees the repository as of the last merge, and the
> same is true of any draft still being written.

**This is the finding, written by the campaign before any door found it** — in
three separate committed documents — with the reason (the ten-minute gate), the
scope (`On one machine that loses nothing`), and the mitigation (`rides the next
landing`). `ACCOUNTING_2026-09-05.md` gives it a heading of its own: **"The last
pause, across machines."**

The instrument self-discloses it a **fourth** time, at `tools/session.py:139-142`,
beside the constant itself:

```python
# The append-only pause log. A pause must be CHEAP — every commit here costs a
# ten-minute gate, so `pause` writes the log in the working tree and does not
# commit. That leaves exactly one path dirty, and it is DECLARED: `status` names
# it and the in-flight reconciliation does not count it as a half-made landing.
HANDOFF_LOG = "session/HANDOFF_LOG.md"
```

**(d) The campaign has already OBSERVED this exact phenomenon in the cloud lane.**
`evidence/cloud/KNOW-inventory.md:139-145` — the inventory commissioned to answer
whether a cold clone can orient:

> `session/HANDOFF_LOG.md` holds **one** entry, dated 2026-09-07, naming commit
> `574902c` — the *previous* tip. The architecture landing `3bf4f8a` has no entry
> of its own. The instrument's own note explains why (`pause` writes the
> declaration and does not commit; it rides the next landing) …

and, immediately above it: *"This is not a systemic gap — it is precisely the
residue of the period since the last landing, which is what the banner's own
hedge predicts."* So the campaign saw this, in the cloud-readiness lane, and
ruled it expected residue rather than a defect.

**On prior adjudication.** I checked `evals/records/` and found no record
adjudicating *this* finding. There is one **near-miss** I record rather than
bury: `evals/records/cold-restore-drill-2026-08-26.md:67` raises *"the
un-committed-live-state flag (**this drill's chief finding, GAPS #1**)"* —
*"A machine failure tonight loses the pause-reason, the founder briefs, and the
evidence records."* That is the same **class** of finding, but about a different
set of files (founder sheets, briefs, evidence records) and dated twelve days
before `session/HANDOFF_LOG.md`'s first entry existed. It was never turned into a
standing instruction for the handoff log.

### 6.3 Is "rides the next landing" a real mitigation? Partly.

**In favour — and I must correct an earlier draft of this report here. The ride
IS mechanised, in `scripts/land.sh`.** An independent sweep found what my own two
passes had missed, and I verified it at source. `scripts/land.sh:258-260` stages
the dirty set derived from the tree, not a hand-written path list:

```bash
# ── 2 · stage exactly that set ──────────────────────────────────────────────
for p in "${STAGE[@]}"; do printf ':(literal)%s\0' "$p"; done \
  | git add --pathspec-file-nul --pathspec-from-file=-
```

`STAGE` is every dirty path minus a declared `FOUNDER_HELD` list, and THE BINDING
that follows requires the residue to equal `FOUNDER_HELD` **exactly, both
directions, asked twice**. So a dirty `session/HANDOFF_LOG.md` present when
`land.sh` runs is **necessarily staged and committed** — it cannot be silently
dropped, because an unheld residue path fails the binding. This is a real
mechanism, and it is why the log carries eight `· landing` entries committed in
the last three days. **I withdraw the word "unmechanised" from my earlier
draft.**

**Against — the sanctioned window pattern can refuse before you ever reach
`land.sh`.** §4.2 says *"Copy a worked example rather than write one"* and names
two. Both would **REFUSE to run** with a dirty `session/HANDOFF_LOG.md`:

- `evidence/briefs/free-tree-window-letter-records.sh:10`
  `[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }`
- `evidence/briefs/free-tree-window-freeze-remainder.sh:8,11`
  `EXPECT=$' M crucible/boot.sh\n M packages/spine/tests/test_crucible_boot.py'`
  then `[ "$(git status --porcelain | sort)" = … ] || { echo "REFUSE: …"; exit 1; }`
  — and `session/HANDOFF_LOG.md` is not in `EXPECT`.

The window runs **before** the gate and `land.sh`. So the ride works when the
pause is taken *during* a landing whose window has already opened the tree — the
mid-flight case — and is **blocked at the door** when the pause is taken while
the tree is otherwise clean and the next landing has not yet started: the window
refuses, and the hand must notice the extra dirty path and handle it
deliberately. That second case is precisely the one the sanctioned §10.1 pause
produces (§4).

**Also against — the "one line" notice only prints where it is not needed.**
`tools/session.py:1114` prints *"a pause was recorded and rides the next
landing"* only when `HANDOFF_LOG.md` is **modified** — i.e. only on the machine
that already has the pause. On the far machine the file is clean, so that
reassurance never prints.

**Verdict on the mitigation: a documented mitigation EXISTS, is stated plainly in
three committed documents, and is mechanised in `land.sh`.** Its limit is that it
is a **lag, not a transfer**: the checkpoint reaches `origin/main` only when the
next landing does, and nothing tells or helps a hand who is stopping *without*
landing. The finding is therefore a **DISCLOSED LIMIT WITH A WORKFLOW**, not a
defect, and not a false sentence in the canon. What remains genuinely uncovered
is the *staleness* presentation described in §7.2.

---

## 7. Severity in practice

### 7.1 The exposure window, measured

From the nine entries committed on `origin/main`, landing-to-landing gaps:

```
16.9h, 2.4h, 10.2h, 6.4h, 4.2h, 1.4h, 2.2h     median 4.2h   max 16.9h
```

A pause is exposed from the moment it is written until the next landing commits
it. On this campaign's observed cadence that is **a median of ~4 hours and up to
~17 hours**, plus the ~9-12 minutes a gate takes. A pause taken at the start of
an overnight break is exposed for the whole break.

### 7.2 What a fresh cloud clone sees RIGHT NOW — demonstrated, not argued

I cloned `origin/main` from GitHub into my own directory and ran the instrument.

**`python3 tools/session.py status`** prints, verbatim:

```
  ==========================================================================
  IN FLIGHT: AGREE
    declared  status='none'
    measured  the tree is clean (git status --porcelain --untracked-files=all)
              no pull request is open — `gh pr list --state open` returned an
              empty list
              HEAD is on main (git branch --show-current)
    declared 'none', and the world agrees: …
  ==========================================================================
```

**There is no sign whatsoever that a landing was in flight.** This is not
silence — the instrument's most emphatic block **affirmatively agrees** that
nothing is in flight. A hand arriving cold would have no reason to look further.

**`python3 tools/session.py resume --harness codex`** on a pristine clone prints:

```
WHERE THE PEN WENT DOWN — the newest `pause` entry in session/HANDOFF_LOG.md, verbatim.
This is the one thing in this program nobody can re-derive from the tree.

  ## 2026-09-07T01:54:44+0530 · claude-code · pause
  …
  - **what is next** The stamp, on his word …
  - **what is unfinished** Nothing is half-made. …

  ---

  8 entries recorded AFTER it:
      ## 2026-09-08T22:38:09+0530 · claude-code · landing
      … (six more) …
      ## 2026-09-10T18:15:43+0530 · claude-code · landing
```

**The pen-down note a cold clone gets today is 90.2 hours — three days — old.**
Its prose says *"Nothing is half-made"*, which was true on 2026-09-07 and is a
statement about a world four days gone.

**This is the strongest severity datum, and it is worse than the artifact
claimed** — the failure mode is not an absent checkpoint, it is a **stale
checkpoint presented under the heading that claims maximal authority**: *"the one
thing in this program nobody can re-derive from the tree."*

### 7.3 The three things that hold the severity down

I record these because a door that reports only the bad half is doing the same
thing it was sent to catch.

1. **The instrument does not hide the staleness.** It prints the entry's own
   ISO-8601 timestamp and then `8 entries recorded AFTER it:` with all eight
   headers. A careful reader can date the note and count what happened since.
   §10.3's design note is explicit that it shows the newest **pause** and not the
   newest entry, by intent.
2. **`resume` is loud about absence.** `resume_log_view` (`tools/session.py:2560`)
   emits a distinct refusal for no log, no entries, or no `pause` entry — *"That
   is not the same as a clean handoff — it is the absence of one."* Absence is
   handled. **Staleness is not** — there is no age check on the selected entry.
   That is the narrow, concrete cure this finding points at.
3. **`status` says the log disagrees with the world when it can see it.**
   §10.3's rule — *"The log says what the previous hand believed; `status` says
   what is true. **When they disagree, `status` is right**"* — is the campaign's
   own safeguard, and on the far machine `status` is right about the committed
   world.

### 7.4 One thing I could not settle

The committed log carries eight entries typed `· landing`. `cmd_pause` writes the
literal `"pause"` as the heading kind unconditionally
(`entry = handoff_entry(w, h, "pause", tail, pr_line=pr_line)`,
`tools/session.py:2508`) and `cmd_resume` writes `"resume"` (`:2650`);
`session.py` has no
`land` subcommand (`{status,verify,doctor,docket,pause,resume}`), and
`tools/session.py:2346` declares `LOG_TYPES = ("pause", "resume")` — **the
instrument does not recognise `landing` as an entry type at all.** So the eight
`· landing` entries were written **by hand** during the landing ceremony, and I
found no canon instruction prescribing them — `HANDOFF_LOG.md`'s own header says
*"One entry per pause **or resume**"*. This is adjacent to my assignment, not
part of it, and I flag it without ruling on it. It matters here only because
`resume` selects on `type == "pause"`, so `landing`-typed entries are never
chosen as the pen-down note.

---

## 8. Adjudicating the two framings, line by line

| Framing A's claim | verdict |
|---|---|
| *"The canon promises that on another machine you are not missing anything"* | **FALSE.** The sentence is scoped to the machine-local scratch directory in §7.1 bullet 2. Framing A strips the scope. |
| *"…and that is FALSE"* | The underlying mechanism is real, but the canon sentence it accuses is not the one that says it. |
| *"the pause entry … does not travel"* | **TRUE**, and I proved it on the sanctioned path. |

| Framing B's claim | verdict |
|---|---|
| *"The checkpoint survives a change of HARNESS on the same machine … exactly as promised"* | **TRUE** — demonstrated in §4.1. |
| *"It does NOT survive a change of MACHINE, because `pause` commits nothing and the branch is unpushed"* | **TRUE** — measured in §4. |
| *"The canon promises the former (`START_HERE.md:36`)"* | **TRUE** — quoted exactly in §5.1. |
| *"`THE_HANDOFF.md` §10 is titled 'crossing a tool boundary'"* | **TRUE** — verified. |
| *"The founder's intended use includes cloud harnesses … which ARE other machines"* | **SUBSTANTIATED — I withdraw the "unverified" of my earlier draft.** The founder's own question is quoted verbatim in `evidence/cloud/README.md` (see below). |
| *"So the gap is between what the canon promises and what the founder intends to do, not a false sentence in the canon"* | **TRUE, and better supported than Framing B itself claims** — but **incomplete** in one direction: the campaign has already disclosed the limit in its own committed words (§6.2) and already observed it in the cloud lane (§6.2(d)), so the gap is a *disclosed and observed* one, not an unnoticed mismatch. |

**On the cloud premise specifically — I was wrong in an earlier draft, and this
is the correction.** I marked Framing B's cloud premise "unverified" because my
own two sweeps had not reached `evidence/cloud/`. It is substantiated, by the
founder's own words, quoted verbatim in `evidence/cloud/README.md`:

> Four inventories, measured on 2026-09-08 on the founder's machine against the
> repository at `3bf4f8a`, answering the founder's question of that day: *"I want
> `platform` to be a full, complete, self-contained repository — such that an
> agent working on it can run in the CLOUD and not on this laptop. Is this
> possible? Does the current architecture already do it? Why, or why not?"*

One of those four, `KNOW-inventory.md`, is precisely *"what it needs to **know**
the state — which files carry the campaign's state, and whether a cold clone can
orient,"* and it is *"driven against a clone at a path the state file does not
name."* **So the founder asked exactly this question on 2026-09-08, the answer
document observed exactly this behaviour (§6.2(d)), and characterised it as
expected residue.** Framing B's closing sentence is therefore right, and better
evidenced than Framing B knew.

That said, the operative canon still constrains cloud *action* —
`session/harness/copilot.md:62-67`:

> There is a cloud mode (`copilot --cloud`) and a `/delegate` to the cloud coding
> agent — a different thing: **work leaves this machine.** → Run long work
> yourself … **Do not delegate campaign work to a cloud agent** unless its
> landing will carry the door identity's approving review …

and `copilot.md:87`: *"anything running in the cloud with no human at the
keyboard is not his command."* If the founder does intend to run cloud
harnesses, that intent is not written in the repository, and the repository's
own cloud guidance would have to be revisited alongside this finding.

---

## 9. What this door would have the campaign do

Stated as options, not as a decision — this is a door report.

1. **The narrow cure.** `resume` already refuses loudly on *absence*. Give it the
   same loudness on *age*: when the selected `pause` entry is older than the
   newest entry of any kind — or older than N hours — say so above the verbatim
   block. Today a 90-hour-old note prints under *"the one thing nobody can
   re-derive"* with no age marker. This is the smallest change that removes the
   sharp edge, and it needs no change to the pause-does-not-commit design.
2. **The paste.** `pause`'s "WHAT THE NEXT HAND NEEDS, in one paste" begins with
   `cd <absolute local path>`. For a next hand on another machine that paste is
   inert. If cross-machine handover is intended, the paste needs a second form —
   clone URL and commit — and the pause needs a way to travel.
3. **Do not "fix" the design without a ruling.** The pause deliberately does not
   commit, for a stated reason (the ten-minute gate). Committing a pause is a
   founder-shaped decision about the gate, not a maker's cleanup.

---

## 10. Scope and limits of this door

- I did not re-derive `awkward-clone`'s four working-tree numbers; I was told not
  to touch it, and I did not. I re-derived the mechanism instead.
- **Two corrections were made to this report after an independent third sweep
  returned**, and both are recorded in place rather than silently patched: the
  ride is **mechanised** in `scripts/land.sh` (§6.3 — I withdraw "unmechanised"),
  and Framing B's cloud premise is **substantiated** by the founder's quoted
  question in `evidence/cloud/README.md` (§8 — I withdraw "unverified"). Both
  were re-verified at source by this hand before being written here. Neither
  changes the verdict; both strengthen Framing B.
- The `· landing` entry question (§7.4) is flagged, not ruled.
- `evals/records/cold-restore-drill-2026-08-26.md:67` raised the same *class* of
  finding (un-committed live state) on a different file set, twelve days before
  this log existed. Recorded in §6.2, not claimed as adjudication of this one.
- All three of my clones remain under
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/door-continuity-767/` and are
  throwaway. Nothing was pushed from any of them.
- The read-only repository was clean on arrival and is clean on departure.

---

CONTINUITY FINDING CONFIRMED AS FRAMED B
