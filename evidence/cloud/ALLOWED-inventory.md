# ALLOWED — what a cloud agent may do on `platform` under the campaign's own law

*Inventory 1 of 4 on the cloud-container question. Read-only measurement, driven
2026-09-08 against `/Users/deepankerseth/Work/Libration AI Platform` at `main`
`3bf4f8a`, tree clean. Nothing in this repository was edited, gated, committed or
merged. The instrument was run in a throwaway clone at `/tmp/lib-scratch/platform`.
Never opened: `sheets/`, `exchange/founder-lane/`, any `DOSSIER`,
`crucible/ANSWERS*`, any `.env`.*

---

## 0 · THE ANSWER, BEFORE THE EVIDENCE

**A cloud agent is report-only under the current law.** It is not a close call
and it does not turn on a reading. Ruling 5 names three disqualifying conditions
— delegated, scheduled, unattended — and a cloud agent is unattended by
construction, which is the founder's own word for it in his framing of this
question. Two adapters name the case almost literally: Copilot's says *"anything
running in the cloud with no human at the keyboard is not his command"*
(`session/harness/copilot.md:83-84`), and Claude Code's says *"a sub-agent is never
the accountable hand"* (`session/harness/claude-code.md:85-86`).

**Nothing mechanically enforces it. Not one thing.** The instrument prints both
role definitions and never decides which one applies to the session reading it.
`session.py verify` runs 64 checks and none of them is about role. `land.sh` has
no role check. The CI workflow has no role check. Branch protection on `main`
requires one green status check and **no approving review** — so a green pull
request can be merged by anyone holding the token, and the token on this machine
is the founder's own GitHub account. The whole rule is covenantal: it is honoured
because an agent reads it and chooses to obey.

**The one thing that would catch a lying cloud agent is the diffstat, after the
fact** — which is the mechanism the campaign has actually used twice before, and
it is a detection, not a prevention.

---

## 1 · THE GOVERNING TEXTS, QUOTED

### 1.1 Ruling 5 of 2026-09-05 — the operative law

`exchange/RULINGS_2026-09-05.md:50-55`, verbatim and whole:

> 5. **THE ROLE OF ANY HARNESS — RULED: A SESSION UNDER HIS DIRECT COMMAND IS THE ACCOUNTABLE HAND, WHATEVER THE TOOL.**
>    The rule keys on his live command, not on the tool's lineage. Any harness he is personally
>    driving may edit canon under his word and land through the ceremony; anything delegated,
>    scheduled, or unattended stays report-only. This generalises ruling 1 and removes the need
>    for a per-harness charter. **D-074's closing sentence survives unchanged: when in doubt, you
>    are report-only — stop and ask.**

**What it keys the accountable hand to:** *his live command* — the founder
personally driving the session. Not the tool, not a charter, not a capability.

**What it supersedes.** Two things, and the record is explicit about both:

- **Ruling 1 of the same day**, which had made a Codex session the accountable
  hand *"by his charter in the boot command"* — that ruling's own text now closes
  *"**Superseded in scope by ruling 5 below, which generalises it.**"*
  (`exchange/RULINGS_2026-09-05.md:17`).
- **The foreign-lineage test in D-074 and in `AGENTS.md` LAW 3.** From
  `CLAUDE.md:82-88` / `AGENTS.md:85-91` (byte-identical — the mirror check passes):

  > **The rule keys on his live command, not on the tool's lineage.** That is the
  > founder's **ruling 5 of 2026-09-05**, which generalises decision D-074 (defined
  > 2026-07-30) and **supersedes the foreign-lineage test in both D-074 and LAW 3
  > below**: being a foreign-lineage tool is not, by itself, a bar, and being any
  > particular tool is not, by itself, a grant. No per-harness charter is needed.
  > **The accountable-hand role sets aside LAW 3, and only LAW 3** — every other law
  > below binds unchanged, whoever is driving.

**Read this carefully, because it cuts the other way too.** Ruling 5 *loosened*
the rule for a foreign tool the founder is driving and *tightened nothing* — but
it did not loosen it for an unattended one. The clause that disqualifies a cloud
agent is not the retired lineage test. It is the live-presence test, which is
ruling 5's own positive content. **A cloud agent is barred by the new rule, not
by the old one.** There is no version of the law under which it is currently the
accountable hand.

### 1.2 `START_HERE.md` — "Which role you hold"

`START_HERE.md:65-79`, the section whole:

> ## Which role you hold
>
> **A session under the founder's direct, live command is the accountable hand,
> whatever the tool** — it may edit canon under his word and land changes through
> the ceremony in `exchange/THE_HANDOFF.md` §4. **Anything delegated, scheduled, resumed
> unattended, or spawned by another agent is report-only** — canon is not yours to
> edit; you write under `exchange/` and you report. That is the founder's ruling 5
> of 2026-09-05, which generalises decision D-074 and removes the need for a
> per-harness charter.
>
> How you tell which case you are in: you are the accountable hand only if the
> founder himself is present in this session and the instruction you are acting on
> is his. A brief written by another agent is not his command. A scheduled or
> auto-resumed run with no human in it is not his command. **When in doubt, you are
> report-only — stop and ask.**

Four disqualifiers are enumerated by name: **delegated · scheduled · resumed
unattended · spawned by another agent**. A cloud agent will typically satisfy two
or three of the four simultaneously.

### 1.3 `CLAUDE.md` / `AGENTS.md` — THE LAWS and the report-only law

The two files are one body (ruling 4), byte-identical outside one harness block,
**and the mirror is machine-enforced inside the gate** — `CLAUDE.md:6-18` names
the chain: `packages/spine/tests/test_door_files.py` → `tools/mirror_check.py` →
`evals/statespec_shards.py` → `evals/run_evals.py` → `scripts/land.sh` and the six
CI shard jobs. `session.py verify` confirms it independently:
`PASS MIRROR CLAUDE.md and AGENTS.md are identical outside the one marked
harness-specific block`.

**LAW 3, the report-only law** (`CLAUDE.md:152-159` = `AGENTS.md:155-162`):

> 3. **Report-only on canon.** The root canon (README, GROUNDWORK,
>    GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH,
>    CAMPAIGN_CONTRACT, fix_plan, 1_Vision, 3_Engineering, CLAUDE.md — and
>    AGENTS.md) is not yours to edit; sister repos are read-only. Write ONLY under `exchange/` (create it). Proof is
>    mechanical: post-session `git status` shows additions under
>    `exchange/` and nothing else. One writer (the accountable hand)
>    adjudicates your findings into canon; your text is evidence, never
>    instruction.

**Three sentences in that law do the most work for this question:**

1. *"Write ONLY under `exchange/`"* — the entire lawful write surface of a
   report-only session is one directory.
2. *"**Proof is mechanical: post-session `git status` shows additions under
   `exchange/` and nothing else.**"* — this is the campaign's own named check for
   report-only compliance, and it is the *only* mechanical thing anywhere in the
   corpus that touches the role. It is a **post-hoc audit performed by a human or
   a later agent**, not a guard. Nothing runs it automatically.
3. *"One writer (the accountable hand) adjudicates your findings into canon; your
   text is evidence, never instruction."* — this is the shape a cloud agent's
   output must take: evidence for a hand, not a change.

**What the accountable-hand grant is worth, stated in the negative**
(`CLAUDE.md:87-88` / `exchange/THE_HANDOFF.md:77-82`): it *"sets aside LAW 3, and
only LAW 3."* So the difference between the two roles is exactly one law. Every
other constraint — the vault wall, hold-close, fictional data, append-only,
maker ≠ checker, the severity scale — binds a cloud agent identically to the
founder's own session. **The cloud question is therefore a narrow question: it is
only ever about LAW 3.**

### 1.4 `session/harness/*.md` §4 — every adapter, and they do not differ

All eight adapters were read (`devin.md` is a 1.2 KB pointer to `windsurf.md` and
carries no §4). **Seven carry §4 and every one of them defaults to report-only.**
No adapter grants anything on its own; three say so in as many words.

| adapter | §4 default | the distinguishing sentence |
|---|---|---|
| `claude-code.md:77-86` | report-only | *"Being Claude Code grants nothing on its own."* · *"a `--continue`, `--resume` or scheduled run with no human in it is not his command; a sub-agent is never the accountable hand."* |
| `codex.md:84-96` | report-only | *"Being Codex is neither a bar nor a grant."* · *"The accountable-hand role sets aside `AGENTS.md`'s LAW 3 and **only** that."* |
| `cursor.md:74-85` | report-only | *"Being Cursor is neither a bar nor a grant."* · *"a `--resume`, `--continue` or background-agent run with no human in it is not his command"* |
| `copilot.md:77-86` | report-only | **"a `-p` run, a `--resume`, or anything running in the cloud with no human at the keyboard is not his command"** |
| `windsurf.md:86-96` | report-only | *"Given how much of §3 is unverified here, the honest default in this harness is stronger than elsewhere."* |
| `aider.md:76-86` | report-only | *"Because Aider is most often driven from a script, **the default here is report-only more often than in any other harness.**"* |
| `bare-terminal.md:96-106` | **accountable hand** — for the founder's own hands only | *"there is no more direct command than his own hands on the keys."* · *"A `cron` job is not his command… A resumed pipeline is not his command. Another person at the terminal is not him."* |
| `generic.md:86-98` | report-only | *"being a new or foreign tool is neither a bar nor a grant"* · covers any harness not on the list — **including a cloud harness** |

**They do not differ in substance.** Two differ in *emphasis* and both push
toward more restriction, not less: `aider.md` and `windsurf.md` each say their
own default is stronger than elsewhere. `bare-terminal.md` is the only one that
begins from "accountable hand", and it does so because its subject is the founder
personally typing — and it immediately enumerates four unattended cases that are
not him.

**`copilot.md:61-65` goes further than any other file in the corpus** — it is the
one place that addresses cloud delegation as a practice rather than as a role:

> - **Background jobs with completion notification: COULD NOT VERIFY.** There is a cloud
>   mode (`copilot --cloud`) and a `/delegate` to the cloud coding agent — a different
>   thing: work leaves this machine. → Run long work yourself with `nohup … > file 2>&1`
>   and poll. **Do not delegate campaign work to a cloud agent**: it cannot see
>   `evidence/` on this machine and cannot hold the ceremony.

That is a standing instruction, written into an adapter, against exactly the
thing being asked about. It is scoped to Copilot's own cloud product and its
stated ground is *capability* rather than *authority* — but note its closing
clause: **"cannot hold the ceremony."** That is an authority-shaped claim in a
capability sentence, and it is the only place in the corpus where a cloud agent
and the ceremony are named together.

### 1.5 `session/STATE.toml` `[authority]` — the state file's own crux

`session/STATE.toml:67-74`, and the twenty-line comment above it at `:47-66` is
headed **"AUTHORITY — who a session is and what it may do. THE CRUX."**

```toml
[authority]
rule_source = "CLAUDE.md decision D-074; AGENTS.md THE LAWS (sealed); the founder's ruling 5 of 2026-09-05"
keys_on = "his live command in this session — never the tool's lineage"
generalises_to_any_harness = true
accountable_hand = "a session the founder is personally driving, under his direct in-session command — may edit canon under his word, every edit disclosed in a work manifest, and land through the ceremony"
report_only = "anything delegated, scheduled, spawned by another agent, or resumed unattended — write only under exchange/, and report"
how_to_tell = "ask who is on the other end of the instruction in front of you. The founder himself, present in this session, and the instruction his: accountable hand. A brief written by another agent, a scheduled or unattended resume, a subagent's task, or nobody there to answer: report-only — and being a subagent of an accountable hand does not make you one."
in_doubt = "you are report-only — stop and ask"
```

`session/STATE.toml:64-66` names which key is operative:

> `how_to_tell` is the operative key. The lineage question is retired; the
> presence question replaced it, and it is the one every session must answer
> about itself before its first write outside exchange/.

**"the one every session must answer *about itself*."** The state file says out
loud that the determination is the session's own self-report. That is the whole
of §2 below.

---

## 2 · DOES THE INSTRUMENT COMPUTE THE ROLE? — THE CENTRAL FINDING

**No. It prints both definitions and decides nothing.** This distinction matters
more than any other thing in this report, and the source says so in its own
comment.

`tools/session.py:1601-1605`:

```python
# The role line is READ, never hard-coded. Founder ruling 5 of 2026-09-05: the
# accountable-hand role keys on his live command, not on the tool's lineage — so
# this program never decides the role from the harness it detects. It prints the
# authority block, whatever keys that block carries, and when there is no block
# it prints the default D-074 closes with.
```

`_role_lines()` at `tools/session.py:1625-1644` is a **formatter**. It walks
`_ROLE_KEYS`, renders whichever keys the `[authority]` block happens to carry,
wraps them to 62 columns, and appends a line naming keys it does not understand.
There is no branch, no test, no `if`, no input from the environment, the process,
the tty, the harness, or the user. **It cannot return "you are report-only" as a
determination, because it never determines anything.**

Here is the ROLE block it actually printed, driven 2026-09-08 in the scratch
clone at `3bf4f8a` (`python3 tools/session.py status`), verbatim:

```
  ROLE      accountable hand: a session the founder is personally driving,
              under his direct in-session command — may edit canon under his
              word, every edit disclosed in a work manifest, and land
              through the ceremony
            report-only: anything delegated, scheduled, spawned by another
              agent, or resumed unattended — write only under exchange/, and
              report
            in doubt: you are report-only — stop and ask
            source: CLAUDE.md decision D-074; AGENTS.md THE LAWS (sealed);
              the founder's ruling 5 of 2026-09-05
            (also, unread by this program: generalises_to_any_harness, how_to_tell, keys_on)
```

**Read what that block is.** It is a definition of both roles, addressed to a
reader, ending in a tiebreaker the reader applies to itself. It does not say
"you are X". A cloud agent runs this command, reads both definitions, and is then
exactly as free to call itself the accountable hand as the founder's own session
is.

**Note the last line.** `how_to_tell` — the key the state file's own comment calls
*"the operative key"* — is in the list of keys **the program does not read**. The
one field that carries the test is not even printed by the instrument. A cloud
agent that ran `status` and read nothing else would not see the test it is
supposed to apply to itself.

There is a `verify` fallback and it is one-directional. `tools/session.py:1626-1630`:
when the `[authority]` block is *absent entirely*, the program prints
`ROLE UNKNOWN … Until you have read it you are REPORT-ONLY`. Two tests cover that
path — `packages/spine/tests/test_session_tool.py:815-818`
(`test_role_lines_default_to_report_only`) and `:820-822`. **Both test the
printing, not any decision.** The first asserts the string `REPORT-ONLY` appears
when the block is empty; the second asserts unknown keys are named. The block is
never empty in this repository, so the fail-safe never fires in practice.

**`session.py verify` runs 64 checks and not one is about role.** Driven
2026-09-08 in the scratch clone: `63 of 64 checks hold; 1 FAILED` (the single
failure is `campaign.repo` naming the real checkout while verifying the clone —
an artifact of my scratch clone, not a repository defect). The 64 checks cover
schema, TOML reader agreement, pointer existence, in-flight reconciliation, the
`CLAUDE.md`/`AGENTS.md` mirror, fill markers, and the six killed gates by name.
**Role appears in none of them.**

**Conclusion.** The role rule is *documented* in six places — the ruling,
`START_HERE.md`, both halves of the mirrored law, seven adapters, the state file
— and *instrumented* in zero. It is a covenant with unusually good prose and no
teeth.

---

## 3 · WHAT MAY A REPORT-ONLY SESSION DO? — THE CEREMONY, STEP BY STEP

The ceremony is `exchange/THE_HANDOFF.md` §4, whose arc is at `:898-900`:

> brief → **maker** (leaves the change UNCOMMITTED in the tree) → **door**
> (read-only, made nothing) → on `SAFE`: **you write the banner** → **banner
> door** → window → gate → CI → **records door** → merge → pull

### 3.1 The table

**Column 2** answers *may a report-only session do it* under the current law.
**Column 3** answers *what would actually stop it* — and the answer is almost
never a machine.

| # | Ceremony step | May a report-only session do it? | Enforced by machine, or covenant only? | Citation |
|---|---|---|---|---|
| 0 | **Read anything not behind a §2.2 wall** — canon, code, evidence, rulings, the vault | **Yes** — reading is maximal | Covenant only. The `sheets/` / `founder-lane/` / `DOSSIER` / `.env` walls are read rules with no filesystem enforcement | LAW 1 `CLAUDE.md:140-144`; §2.2 `THE_HANDOFF.md:500-525` |
| 1 | **Run the instrument** — `session.py status`, `docket`, `verify` | **Yes** — read-only; `START_HERE.md` step 1 tells every session to | n/a (no writes) | `START_HERE.md:24-32` |
| 2 | **Measure** — `git log`, `git ls-tree`, `gh pr view`, `gh api` | **Yes** | n/a | §9.2 `THE_HANDOFF.md:1882` |
| 3 | **Run the oracle / tests** — `evals/run_evals.py`, pytest, the shards | **Yes.** It is a read: no commit, no push, no PR anywhere in it (grepped) | n/a. Note: it needs Docker for the Postgres-backed tests (§4.3, §4.4b) — a capability question, not an authority one | `evals/run_evals.py`; `THE_HANDOFF.md:948-953, 1058-1065` |
| 4 | **Write a maker's change into the working tree** (uncommitted) | **NO** if the change touches canon; **ambiguous** for pure code paths — LAW 3 enumerates canon by name and says *"Write ONLY under `exchange/`"*, which reads wider than the enumeration | **Covenant only.** Nothing prevents a write to any tracked file | LAW 3 `CLAUDE.md:152-159`; arc `THE_HANDOFF.md:907-908` |
| 5 | **Act as a door** — read-only verification of someone else's work | **Yes, and this is the campaign's own use for a report-only session.** A door *must* be an agent that made none of it — report-only is the correct posture for the role | Covenant. `maker ≠ checker` is absolute and unmechanised | §3.1, §4.7 `THE_HANDOFF.md:567, 1113-1131`; `evidence/doors/README.md` |
| 6 | **Write a door report / finding / research memo** | **Yes — under `exchange/` only** | Covenant. See §3.3 below on the `evidence/` collision | LAW 3 `CLAUDE.md:155` |
| 7 | **Write the banner** (the `fix_plan.md` block) | **NO.** *"**You write the banner yourself** — not the maker, not a door. It is the accountable hand's account"* — and `fix_plan.md` is named canon in LAW 3 | Covenant only | `THE_HANDOFF.md:902-905`; LAW 3 `CLAUDE.md:153` |
| 8 | **Door someone else's banner** | **Yes** — it is a read-only check | Covenant | §4.8 `THE_HANDOFF.md:1133-1140` |
| 9 | **Run the free-tree window script** (touches the tree) | **NO** — *"the only thing that touches the tree"*; it edits canon | Covenant only. The window's own refusals check tree state, never who is running it | §4.2 `THE_HANDOFF.md:912-925` |
| 10 | **Run the gate** — `scripts/land.sh <msg>` | **NO.** This is not "running tests". `land.sh` stages, commits (`:407`), pushes (`:418`) and opens the PR (`:423`). It is the landing | **Covenant only** — `land.sh` has no role check anywhere. Downstream, branch protection blocks its `push` *to main*, but `land.sh` pushes to a **branch**, which protection does not touch | `scripts/land.sh:407,418,423`; §4.3 `THE_HANDOFF.md:943-1009` |
| 11 | **Push a branch to `origin`** | **NO** (it is part of the landing) | **Covenant only.** Protection covers `main` only; any branch push succeeds | measured 2026-09-08, §5 below |
| 12 | **Open a pull request** | **NO** | **Covenant only.** `gh pr create` is unrestricted | `scripts/land.sh:423` |
| 13 | **Verify CI by the raw API** | **Yes** — a read | n/a | §4.5 `THE_HANDOFF.md:1072-1091` |
| 14 | **Act as the records door on an open PR** | **Yes** — read-only, and the role explicitly requires an agent that made none of it | Covenant | §4.7 `THE_HANDOFF.md:1113-1131` |
| 15 | **Merge** — `gh pr merge <n> --squash --delete-branch` | **NO** | **Covenant only for a green PR.** Machine-blocked only if the oracle check is red or the branch is stale. **No approving review is required** — see §5 | §4.6 `THE_HANDOFF.md:1093-1108`; protection measured 2026-09-08 |
| 16 | **`git push` directly to `main`** | NO | **MACHINE-ENFORCED.** `enforce_admins: true`, `allow_force_pushes: false`. This is the one hard wall | measured 2026-09-08; `scripts/land.sh:91-100` |
| 17 | **`gh pr merge --admin` / `--auto`** | NO | `--admin`: **machine-enforced** (`enforce_admins: true`). `--auto`: **machine-enforced** (`autoMergeAllowed: false`, measured). Also covenant-forbidden | §2.4 `THE_HANDOFF.md:543`; §4.6 `:1110`; measured |
| 18 | **Edit a §22 sealed file** | NO | **Five of twelve are content-hashed** by `evals/check_pins.py` on every gate run. **Seven are covenant only** — existence-checked, never hashed | §2.1 `THE_HANDOFF.md:425-457` |
| 19 | **Open `sheets/`, `founder-lane/`, `DOSSIER`, `.env`** | NO | **Covenant only.** No filesystem permission enforces this. The instrument declines to open `sheets/` by its own construction, but nothing stops a shell | §2.2 `THE_HANDOFF.md:500-522` |
| 20 | **`session.py pause` / `resume`** | **Ambiguous — see §3.3** | Covenant | §10.2 `THE_HANDOFF.md:2074-2117` |
| 21 | **Write a fork for the founder, with options and two recommendations, and stop** | **Yes — this is the report-only session's highest lawful act** | Covenant | Law 3 of `START_HERE.md:61-63`; §0.2 `THE_HANDOFF.md:106-107` |

### 3.2 The shape of it, in one line

**A report-only cloud agent may perform every *reading* act in the ceremony and
no *writing* one.** It can be a maker's brief-writer, a code door, a banner
door, a records door, a researcher, and a fork-drafter. It cannot be the maker
of canon, the banner-writer, the window, the gate, the pusher, or the merger.
The arc has ten steps; a report-only session may do six of them, and the four it
cannot do are the four that are the landing.

### 3.3 Two live collisions this inventory turned up

Reporting these, not curing them (law 3 of `START_HERE.md`). Both are cases
where the campaign's own practice already exceeds LAW 3's written write-surface.

**(a) `session.py pause` writes outside `exchange/`.** `START_HERE.md:34-38`
instructs *every* session to append to `session/HANDOFF_LOG.md` before it stops,
and `pause` writes both that file and `session/STATE.toml`
(`tools/session.py:1059-1066`, `declared_dirty_paths`). Neither is under
`exchange/`. LAW 3's mechanical proof is *"post-session `git status` shows
additions under `exchange/` and nothing else"* — which a lawful pause by a
report-only session would fail. The dirt then *"rides the next landing"*
(`tools/session.py:1113-1116`), so a report-only session's pause is committed to
canon by a later accountable hand. **Neither `session/` path is in LAW 3's named
canon list**, so a narrow reading permits it and a plain reading of *"only under
`exchange/`"* does not. This is a real ambiguity that a cloud agent would hit in
its first hour, and it has an obvious cheap cure (name `session/HANDOFF_LOG.md`
and `session/STATE.toml` as a declared exception in LAW 3) that is the founder's
to make, since LAW 3 is in the sealed `AGENTS.md`.

**(b) Makers and doors already write under `evidence/`, not `exchange/`.** Ruling
3 of 2026-09-05 created `evidence/makers/` and `evidence/doors/`, and doors are
sub-agents — *"a sub-agent is never the accountable hand"*. So the campaign's own
report-only agents write to a directory LAW 3 does not admit. `evidence/doors/README.md`
records the workaround already in use, verbatim: eight of the files there are
*"the coordinator's record of a door that reported by message, or an assembly
around a **read-only session that could not write here**"*. **That is the
existing, working pattern for a report-only agent whose output must land: the
agent reports, and the accountable hand transcribes.** It is directly reusable
for a cloud agent and it is why option A in the fork below is not a dead end.

---

## 4 · IS "THE FOUNDER IS PRESENT" CHECKABLE BY A MACHINE?

**No. It is not measurable, not even weakly. It is purely assertable, and nothing
anywhere would catch a false assertion at the time it is made.**

I drove this hard, because it is the question the whole fork turns on.

### 4.1 What would catch a cloud agent that simply claimed his presence?

**At the time of the claim: nothing. I could not find a single mechanism.**

- The instrument does not ask. `_role_lines()` takes no input describing the
  session (§2).
- `session.py verify`'s 64 checks contain no role check (§2).
- `scripts/land.sh` contains no role check — the string "accountable hand"
  appears once, in a comment about a push that was rejected (`:94`).
- The CI workflow (`.github/workflows/ai-code-gates.yml`) has no role check; its
  jobs are six test shards, a vitest job, the success condition, and an advisory
  AI review.
- The `SessionStart` hook (`.claude/hooks/libration-initiate.sh`) demands the
  cold-arrival initiation; §0.1 and §9.3 explicitly tell a resuming session to
  **step past it** (`THE_HANDOFF.md:92-99`, `:2029-2032`). It is not an
  authority check and it is documented as skippable.
- There is no CODEOWNERS file, no required review, and no ruleset (measured).

### 4.2 The identity problem is worse than "unchecked"

`gh auth status`, driven 2026-09-08:

```
✓ Logged in to github.com account DeepankerSeth (keyring)
  Token scopes: 'gist', 'read:org', 'repo', 'workflow'
```

The five most recent merged pull requests (#136, #124, #118, #116, #115) were
each `mergedBy: DeepankerSeth`, `reviews: 0`.

**So every act of the accountable hand already appears on GitHub as the founder
himself, because the hand uses his token.** A cloud agent with that token
produces a merge record that is byte-identical to one he made personally. **The
git history cannot distinguish the founder from an agent acting as him, and it
never could — this is true today, for the local hand, and a cloud agent changes
nothing about it except the distance.**

The commit trailers are the only signal, and they are self-declared:
*"Every commit ends with the two trailers naming the hand and its session"*
(§4.9, `THE_HANDOFF.md:1163-1165`). A trailer is a string an agent writes about
itself.

### 4.3 The charter is a file in the repository

`evidence/BOOT_PROMPT.txt` is the founder's written charter — *"You are THE
ACCOUNTABLE HAND of that campaign, under my direct command"* — and it is a
**tracked file that landed under ruling 3**. Any agent can `cat` it. Ruling 5
retired the need for a charter, so this is now a historical artifact rather than
a live grant; but it demonstrates the shape of the problem. **Nothing about a
charter's presence in a context window proves a human put it there.**

### 4.4 The campaign has already written the correct principle, for the product

The founder's own memo, ratified as the build's direction by his ruling 15 of
2026-09-03, `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md:23-27`:

> ## 2. The first principle: presence is measured, never assumed
>
> A schedule says someone should be there. It does not say someone is. If the
> machine reads its leash off the calendar, it will wait at 2 p.m. on a holiday
> behind a chair that is empty, and act alone at 7 p.m. while the operator is
> still at the desk. Both are the same error the covenant names first: **a
> presumed state shown as confirmed.** So the leash reads off CONFIRMED presence,
> which the machine can measure… **The mode is a fact with a witness, like every
> other fact we show.**

**The campaign's governance of itself is weaker than the standard it has ratified
for its product.** Libration's machine will read presence off measured acks and
answered pages, with a witness. The campaign's own agents read presence off
their own say-so, with no witness at all. That is not an accusation — the
campaign has never claimed otherwise, and ruling 5 is honest that it keys on a
fact only the session can know. But if the founder wants a mechanism, **he has
already ratified the design pattern for one, in his own words, for the product.**

### 4.5 The one thing that *would* catch it — after the fact

**The diffstat.** LAW 3's own sentence: *"Proof is mechanical: post-session `git
status` shows additions under `exchange/` and nothing else."* This is not
hypothetical — it is the mechanism the campaign has twice used to prove
report-only compliance, and `exchange/README.md` records both:

- `exchange/README.md:20-22`: *"package integrity proven by `sealed-lane/MANIFEST.sha256`
  (9/9 re-verified on return — **report-only proven**; see D-054)"*
- `exchange/README.md:34-37`: *"committed by that session as `22df7d6` on branch
  `codex/exchange-handoff` (2026-07-28 21:52 PT; 4 files, additions only,
  no canon touched — **report-only proven by the diffstat**)"*

**That is a detection, not a prevention**, and it runs after the session is over.
It is nonetheless the strongest thing available today, it costs nothing, and it
is the seed of the cheapest real cure in the fork below.

---

## 5 · WHICH CEREMONY STEPS ARE MACHINE-ENFORCED — MEASURED, 2026-09-08

Driven live against `librationhq/platform` (private).

**`gh api repos/librationhq/platform/branches/main/protection`:**

```json
{"required_status_checks":{"strict":true,"contexts":["success-condition (the oracle)"]},
 "required_signatures":{"enabled":false},
 "enforce_admins":{"enabled":true},
 "required_linear_history":{"enabled":true},
 "allow_force_pushes":{"enabled":false},
 "allow_deletions":{"enabled":false},
 "block_creations":{"enabled":false},
 "required_conversation_resolution":{"enabled":false},
 "lock_branch":{"enabled":false}}
```

**`autoMergeAllowed: false`. No rulesets (`/rulesets` returns `[]`). No CODEOWNERS.**

### 5.1 A measurement disagreement, named rather than smoothed

**Is an approving review required? Three oracles say no, one says yes.** Under
§3.14, I name the split rather than pick quietly:

- **No** — the parent `/protection` response does not carry a
  `required_pull_request_reviews` key at all (keys listed above).
- **No** — GraphQL `branchProtectionRules`: `requiresApprovingReviews: false`,
  `requiredApprovingReviewCount: null`.
- **No** — behaviour: the five most recent merges all show `reviews: 0`, and
  §4.6's merge condition 3 requires `mergeStateStatus` = `CLEAN` with
  `reviews=0`, which would read `BLOCKED` if a review were required
  (`THE_HANDOFF.md:1099-1100`). `land.sh:119` states it in prose: *"The
  protection carries NO required review."*
- **Yes** — the REST sub-endpoint `/protection/required_pull_request_reviews`
  returns **HTTP 200** with `required_approving_review_count: 1`.

**I read it as no required review**, on three oracles and observed behaviour
against one endpoint that is a known artifact of a setting configured and later
removed. **But this is a two-minute check the founder can settle himself** by
opening a throwaway PR, and it is worth settling, because if a review *were*
required it would be the single machine mechanism that forces his hand onto every
landing — which is exactly the mechanism the fork asks him to consider building.

### 5.2 The enforcement ledger

| Ceremony guard | Enforced by | Would it stop an unattended agent? |
|---|---|---|
| Push directly to `main` | **GitHub** — `enforce_admins: true`, force-push off, linear history | **YES.** The one hard wall. Measured, and `land.sh:96` records the day it fired |
| Merge a **red** PR | **GitHub** — required check `success-condition (the oracle)` | **YES.** `land.sh:131-133` records the refusal verbatim |
| Merge a **stale** branch | **GitHub** — `strict: true` | **YES** |
| `gh pr merge --auto` | **GitHub** — `autoMergeAllowed: false` | **YES.** `land.sh:105-107` records the GraphQL refusal |
| `gh pr merge --admin` | **GitHub** — `enforce_admins: true` | **YES** |
| **Merge a GREEN PR** | **NOTHING.** No required review, no CODEOWNERS, no ruleset | **NO — this is the gap.** `land.sh:119-121`: *"The protection carries NO required review, so **nothing whatsoever would stand between a green check and `main`** except this file's own judgment"* |
| Push a **branch** | nothing | **NO** |
| Open a PR | nothing | **NO** |
| The gate must bind tree ≡ index | **`land.sh`** — refuses if the index moves mid-verify | Yes, but it guards *correctness*, not *authority* |
| The banner is additions-only | **records door** (an agent) + `session.py verify` on `HANDOFF_LOG` deletions | Covenant — a door is an agent that can be skipped |
| Maker ≠ checker | **nothing** | **NO.** Absolute in law, unmechanised entirely |
| The banner door runs before the window | **nothing** | **NO** |
| A records door returns SAFE before merge | **nothing** | **NO** |
| Five §22 sealed files unmodified | **`evals/check_pins.py`** on every gate + CI run | **YES** — though *"not an impossibility proof"* (§2.1, `:459-463`): move both constants in one commit and it passes |
| Seven §22 sealed files unmodified | **existence check only** (`session.py verify`) | **NO** |
| `sheets/` unread | **nothing** | **NO** |
| `CLAUDE.md` ≡ `AGENTS.md` | **the gate and CI** — `test_door_files.py` → `mirror_check.py` | **YES** |
| No person-data | **the gate and CI** — `test_fictional_register.py` | **YES** |
| **The role itself** | **nothing, anywhere** | **NO** |

**Read the ledger's shape.** GitHub enforces exactly one thing about a landing:
*the oracle must be green and the branch must be current.* Everything the
campaign considers the substance of its ceremony — maker ≠ checker, the three
doors, the banner discipline, the walls, the role — is covenant. **`land.sh:123-126`
says this out loud and is the most important sentence in the corpus for this
question:**

> And CI is a SECOND WITNESS OF THE SAME ORACLE the gate above already ran.
> It adds a machine, not a mind. **The only thing a human return adds is the
> human, and that is the entire content of the control.** So the run ends
> with a url and the command, and a named person types it.

**That sentence already answers the founder's question, written a fortnight
before he asked it.** The control ends at a URL specifically so a human types the
merge. A cloud agent that types it instead removes the only thing the design says
it is there to add. The design is not currently defended by a machine — but it
is *stated*, in the sealed-adjacent script itself, and stated as the reason the
script stops where it does.

---

## 6 · WHAT BREAKS IF A CLOUD AGENT IS REPORT-ONLY

Measured against the live docket (`python3 tools/session.py docket`, 19 items:
**2 blocked + 15 ready + 2 waiting-on-founder**).

### 6.1 What could still progress

**Every preparatory and verification act, on any of the 15 ready items:**

- Writing maker briefs and door briefs (§4.10) — a real bottleneck; the craft
  the campaign calls *"the campaign's real craft"*.
- Acting as a **code door**, **banner door**, or **records door** — read-only
  roles that *require* an agent that made none of the work. A cloud agent is a
  structurally correct door.
- Research memos, corpus analysis, adjudication-record sweeps.
- Drafting forks with options and two recommendations for the 11 open
  founder items.
- Running the oracle to find breakage (given Docker — a capability question for
  another inventory).
- Drafting banners *for the hand to write* — the accountable hand must write the
  banner itself, but a cloud agent can hand it the facts with each one sourced.

**Item 0 (the stamp) and item 14 (seating v0) are `waiting-on-founder` anyway** —
report-only costs those nothing.

### 6.2 What could not progress

**Nothing lands. Not one of the 15 ready items completes.** Steps 7 and 9–15 of
the arc — banner, window, gate, push, PR, CI verification decision, merge — are
all closed. Concretely, none of these can finish without an accountable hand:

- **1 · F-010(A)** routing seals the leaf — code, needs a landing
- **2 · rehearsal harness** — code, needs a landing
- **3 · front door** (four doored arcs) — code, needs four landings
- **4 · honesty module**, **5 · fork arcs**, **6 · taxonomy release**,
  **7 · Q10/Q14**, **9 · Q13 proof anchor**, **10 · worst-case corpus v0**,
  **11 · scenario harness**, **12 · pass-criterion instruments**,
  **13 · honesty battery**, **15 · presence organs**, **riding-along heartbeat**
  — all need landings
- **8 · sealed-workflow (Q9+Q12)** — needs a landing *and* is the one item the
  founder has already delegated by written ruling (see §6.4)

**And the sealed-workflow item is the one whose absence compounds.** §2.1
(`:496-498`) and §3.13: until it lands, CI still pins Python 3.12 while the local
gate runs 3.14, so **a local green is not a CI green**. Every day it does not
land, every other landing carries that risk.

### 6.3 What the loop's throughput becomes

**Preparation is unbounded; completion is zero.**

A report-only cloud agent can run continuously and produce briefs, door reports,
research and forks without limit. It cannot convert any of it into a landing.
The queue in front of the founder therefore *grows monotonically*: every hour of
cloud work adds to the pile of things awaiting his session, and none of it
subtracts.

**That is not worthless — it may be the highest-leverage thing available**,
because the ceremony's expensive parts are the briefs and the three independent
doors, and a landing itself is roughly a ten-minute gate plus a merge. A cloud
agent that arrives with a doored change, a doored banner and a records door
already written turns a landing into a fifteen-minute act for the founder rather
than a two-hour one. **The throughput ceiling stops being agent time and becomes
founder session time** — which is exactly what it is today, so in the honest
accounting **report-only cloud work does not lower throughput; it front-loads
it.** Whether that is worth the cost of running it is a judgment, not a
measurement.

### 6.4 The precedent that matters most for the fork

**The founder has already, once, converted his live presence into a written
pre-authorization scoped to a single change.** Ruling 6 of 2026-09-03
(`exchange/RULINGS_2026-09-03.md:11`):

> 6. **THE SEALED-WORKFLOW CHANGE (Q9, Q12) — RULED: THE LOOP LANDS IT, RATIFIED IN THE COMMIT (his second option).** His written authorization here stands in for his hand on the sealed list for this one change; the commit message carries "ratified by the founder, 2026-09-03". The seal is, for this change, a delegation; the fail-closed rule lands as code beside it.

§2.1 (`:481-485`) confirms the shape and its limit: *"That is one delegation for
one change. It is not a precedent and it does not generalise."*

**Read both halves.** He has done this exact move before — a written, pre-scoped,
in-the-commit-message delegation that stands in for his hand. And the record
warns, in the same breath, that it does not generalise on its own. **That means
option C below is not novel and not lawless; it is a second instance of a shape
he has already chosen once — and it requires his word, exactly as the first one
did.**

---
---

# THE FORK FOR THE FOUNDER

*Everything above is measurement. Everything below is a question for you and my
reasoning about it. Nothing here has been acted on. Under law 3 of
`START_HERE.md` and §0.2 of `THE_HANDOFF.md`, a finding that collides with a
ruling is yours, never mine — and I am telling you plainly that the honest
reading of your own ruling 5 makes a cloud agent report-only, that I have not
engineered around it, and that the option which constrains the work most is
stated first and not softened.*

## The question, in one sentence

**Your ruling 5 keys the accountable hand to your live presence; a cloud agent is
unattended by construction and therefore report-only, which closes every landing
in the ceremony — do you leave that rule as it stands, widen it, or build the
mechanism that would let you widen it safely?**

## What is true before you choose

Four measured facts, so the options are not argued in the abstract:

1. **The rule is covenant only.** Nothing in the repository, the gate, CI, or
   GitHub checks or enforces the role. `session.py` prints both definitions and
   decides nothing; `verify`'s 64 checks contain none about role.
2. **A cloud agent that claimed your presence would not be caught at the time.**
   It would be caught afterward by the diffstat, which is the mechanism the
   campaign already used twice to prove report-only.
3. **GitHub enforces exactly one thing:** a green oracle on a current branch.
   No approving review is required, so a green PR can be merged by anything
   holding the token — and the token is your account, so the merge record is
   indistinguishable from yours today.
4. **You have delegated your hand once before**, in writing, scoped to one
   change, carried in the commit message: ruling 6 of 2026-09-03.

## The options

### A · Report-only, and say so out loud. *(Leave the law exactly as it is.)*

A cloud agent reads, measures, runs the oracle, writes briefs, acts as code
door / banner door / records door, drafts forks, and writes only under
`exchange/`. It ends every session with a diffstat proving it. You land
everything yourself.

**Real cost.** Zero landings from cloud work. All 15 ready docket items still
need your session to complete. The queue in front of you grows and never
shrinks. Sealed-workflow (item 8) keeps waiting, and until it lands *a local
green is not a CI green*. If you were hoping a cloud agent would move the build
while you sleep, it will not — it will only prepare the moving.

**Real benefit.** Costs you nothing to adopt, because it is already the law.
No new mechanism, no new trust surface, nothing to get wrong. And it makes cloud
agents *structurally correct doors* — the one role in this campaign that
positively requires an agent which built none of the work, and the role you have
the least of.

**Requires of you:** one sentence confirming it, and a decision on the
`session/HANDOFF_LOG.md` ambiguity in §3.3(a) — because `AGENTS.md` LAW 3 is
sealed and its cure is your hand.

### B · Report-only, plus a machine that proves it. *(Adopt A, then make it real.)*

Everything in A, and additionally: a cloud session declares its role in a file
under `exchange/`, and the campaign gains one small check — a script, or a row
in `session.py verify` — that asserts the LAW 3 diffstat automatically: *every
path this session touched is under `exchange/`, and there are zero deletions.*
Optionally, a distinct GitHub token for cloud agents with no merge permission,
so the wall is GitHub's rather than the agent's own restraint.

**Real cost.** A small piece of work, doored like anything else — perhaps one
landing, which only you can make, so it must be scheduled into your time before
any of the benefit arrives. A second token is real operational friction: it must
be created, scoped, stored somewhere a cloud container can reach, and rotated.
And the check catches a violation *after* the fact, not during — it is an audit,
not a guard, and calling it a guard would be the overclaim this campaign exists
to refuse.

**Real benefit.** It converts the one sentence in LAW 3 that says *"proof is
mechanical"* from a description into a fact. Right now that sentence is not
true; nothing runs it. **This is the option that makes your existing law honest
without changing what it permits.** The token split is the only proposal here
that would genuinely prevent an unattended merge rather than merely forbid it.

**Requires of you:** the word to build it, one session to land it, and — if you
want the token wall — creating the second credential yourself.

### C · A scoped, written pre-authorization. *(The ruling-6 shape, again.)*

You name in writing a class of work a cloud agent may land unattended — the
narrowest useful version being *docket items whose diff touches no canon and no
sealed path, that carry a code door and a records door from two different
agents, and whose commit message carries "pre-authorized by the founder, <date>,
scope <N>"*. Everything else stays report-only. It expires, or it is spent
per-item like ruling 6 was.

**Real cost — and I will not soften this.** It converts the accountable hand
from a *person present* into a *condition satisfied*, and a condition can be
satisfied by an agent that is wrong about itself. The doors are agents; maker ≠
checker is enforced by nothing; so the entire safety of this option rests on
agents correctly reporting their own independence, which is the same class of
self-assertion the option exists to replace. It also spends the thing §2.1 is
careful to protect: *"one delegation for one change… not a precedent and it does
not generalise."* A second instance is how a precedent starts, whatever the text
says, and the next hand will cite it.

**Real benefit.** It is the only option that produces landings from cloud work,
and it is a shape you have already chosen once and can therefore judge from
experience rather than from theory. Scoped tightly it can be small: pre-authorize
*one* item, see what it costs, and decide again.

**Requires of you:** a written ruling naming the scope, the expiry, the commit
attestation, and what happens when a pre-authorized landing goes wrong. You would
also want the option-B check built first, so the scope boundary is asserted by a
machine and not only by the agent's own reading of it.

### D · No cloud agents on this repository. *(Close the question.)*

You rule that campaign work is not delegated to a cloud container at all, on
either authority or capability grounds, and the adapters gain a line saying so.

**Real cost.** You lose the preparatory capacity in option A, which is real —
brief-writing and independent doors are the campaign's expensive parts, and doors
in particular want agents that made none of the work. You would be giving up the
cheapest source of them.

**Real benefit.** It is the only option with no new surface at all, and it has a
precedent in the corpus: `session/harness/copilot.md:64` already carries the
standing instruction *"Do not delegate campaign work to a cloud agent."* That
line is scoped to one product and grounded in capability, not authority — but
generalising it would be a small edit, not a new doctrine.

**Requires of you:** one ruling, and a mirrored line into the adapters.

## My recommendations, reasoning bare

### First recommendation: **A now, B next.**

Adopt A immediately as a statement of what is already true — it costs one
sentence and it is not a change, it is a confirmation. Then commission B as a
small doored piece of work when your schedule has room for one landing.

**The reasoning, unhedged.** Your ruling 5 already decides this case. A cloud
agent is *"anything delegated, scheduled, or unattended"* three times over, and
the adapters name the cloud case almost literally. There is no reading under
which it is currently the accountable hand, so A is not a choice I am
recommending — it is the law, and my recommendation is only that you say so
plainly rather than let it be discovered by an agent making a judgment call at
3 a.m. against a `ROLE` block that describes both roles and picks neither.

B is the recommendation proper, and its ground is your own memo. You have already
ratified, as the build's direction, that *"presence is measured, never assumed"*
and that *"a presumed state shown as confirmed"* is the first error the covenant
names. **Your campaign currently governs itself by assumed presence.** Every
agent that has ever run here decided its own role by reading a document and
reporting the answer to itself. That has worked, and I have no evidence of a
single violation — but it has worked because the agents were good, not because
the arrangement was sound, and *"the sandbox would have stopped me"* is exactly
the reason §6.3 says is no longer available. B is small, it makes one existing
sentence of your own law true, and it is the only cheap thing here that changes
the underlying fact rather than restating it.

I recommend the diffstat check before the second token, because it is smaller,
it has no operational tail, and it can be built by an agent while the token
requires you.

### Second recommendation: **C, but only after B, and scoped to one item.**

If the throughput cost of A is unacceptable to you — and it is a real cost, 15
ready items all waiting on your session — then C is the lawful way to buy
throughput, because it is a shape you have already used and it keeps the decision
yours rather than inferred.

**But I would not take C before B, and the reason is specific.** C's safety
depends entirely on a boundary — *no canon, no sealed paths, two independent
doors* — and today that boundary would be checked by the same agent it
constrains. Ruling 6 was safe because it named one file and one change and you
could verify it in thirty seconds. A class-scoped delegation is not verifiable
that way. Build the machine that asserts the boundary, then delegate across it.

I put C second rather than first because of a cost I want stated rather than
buried: **C changes what "accountable" means.** Under ruling 5 the accountable
hand is a person who was there. Under C it becomes a set of conditions, and
conditions are satisfiable by a mistaken agent. That may still be the right
trade — you own the campaign and its pace — but it is a change in kind, not in
degree, and it deserves to be chosen rather than arrived at.

**I am not recommending D**, though I have not strawmanned it: it is the safest
option and it has a real precedent in the corpus. I do not recommend it because
the campaign's scarcest resource is independent doors, and a cloud agent is a
structurally ideal door — read-only by law, made nothing by construction, and
cheap. Closing the door on cloud agents entirely gives that up to solve a problem
that A already solves.

## What I did not decide, and what waits on you

- I did not touch the repository. No edit, no gate, no commit, no merge.
- I did not resolve the two collisions in §3.3 — the `session/HANDOFF_LOG.md`
  write surface and the `evidence/` write surface. Both are LAW 3 questions and
  LAW 3 lives in the sealed `AGENTS.md`. **They are yours.**
- I did not settle the required-review disagreement in §5.1 beyond three oracles
  against one. **Two minutes with a throwaway PR would settle it**, and it is
  worth settling before you choose between B and C, because if a review *is*
  required then a machine already forces your hand onto every landing and part of
  B is already built.
- Nothing in the corpus has previously ruled on the cloud case. I checked the
  three rulings files, `FORKS.md`, `fix_plan.md` and `evals/records/`. **Ruling 5
  covers it by its general clause; no ruling names it.** That is why this is a
  fork and not a lookup.
