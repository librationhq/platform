# ENFORCEMENT AUDIT — what the code enforces vs. what the prose states

- **Auditor model:** Claude Opus 4.8 (`claude-opus-4-8`)
- **Effort:** high (max)
- **Repository:** `/Users/deepankerseth/Work/Libration AI Platform`
- **Commit:** `2961a1f` (main, clean tree at audit time)
- **Date:** 2026-09-10
- **Scope:** read-only. Sealed/never-open content was not opened; only code declarations (`tools/session.py`'s `SEALED`/`NEVER_OPEN` tuples) and the instrument/CI/hook code were read.

**Verdict key:** ENFORCED-IN-CODE = a runnable check blocks the violation (named: instrument / unit test / CI / git hook). PARTIAL = blocked on some paths or agents, not others. STATED-ONLY = prose an agent is trusted to obey; no runnable block.

**Cross-cutting caveat that colours 1 and 5:** every CI gate in this repo (`ai-code-gates.yml`, `door.yml`) only bites if it is a *required status check / required review* in GitHub **branch protection**, which is a server-side setting no file in the repo can carry or prove. Both files say so themselves — `ai-code-gates.yml:3` "Make this workflow a REQUIRED status check in your branch protection"; `door.yml:22` "Once branch protection requires one approving review (RUNBOOK.md step 9)". So the whole CI-enforcement chain rests on a manual configuration step that lives outside the audited tree.

---

## 1. The sealed set — VERDICT: PARTIAL

**How many.** `SEALED` is a list of **12 paths** (`tools/session.py:94-107`), pinned by unit test `packages/spine/tests/test_session_tool.py:375` (`assertEqual(len(session.SEALED), 12)`):

```
.github/workflows/ai-code-gates.yml, .gitignore, evals/run_evals.py,
evals/statespec_shards.py, loop.sh, evals/check_pins.py,
packages/spine/understand/prompts.py, PROMPTS_RATIFICATION.md, AGENTS.md,
Dockerfile, packages/spine/pyproject.toml, 3_Engineering.md
```

**What `verify` actually checks: existence, not immutability.** `tools/session.py:1687-1689`:

```python
for p in SEALED:
    rows.append((os.path.exists(os.path.join(w.repo, p)), "SEALED",
                 "%s exists (read-only, founder's hand only)" % p))
```

The predicate is `os.path.exists`. The row stays green for a file that is present but **rewritten**. The phrase "read-only, founder's hand only" is printed prose, not a check. The repo's own mutation test confirms the boundary: `test_session_tool.py:1245-1258` (MUTATION 4) exists precisely because "`make every SEALED row report OK` survived the suite" — it pins that a *deletion* turns the row red; nothing pins that an *edit* does, because the code cannot.

**A second, real, but bounded immutability layer exists in CI — for 5 of the 12 (+ the Card).** `evals/check_pins.py` runs in the sharded oracle (`evals/run_evals.py:46`, `("canon-pins", "python3 evals/check_pins.py")`). It byte-hashes:
- the §22 EXECUTABLE-block manifest (`check_pins.py:84-90`, compared to `CANON_SECTION22_SHA256` at `:148`): `ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh` — 5 sealed files;
- `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `exchange/MERGED_FLOORS_PROPOSAL.md` (`check_pins.py:268-283`, `_pin`);
- separately, `run_evals.py:215-222` `run_card_guard()` hashes the Card block of `3_Engineering.md` against `CARD_SHA256`.

So byte-immutability IS enforced for those files — but only in CI, and only if `ai-code-gates` is a required check (see caveat above).

**The bounded part, admitted in the checker's own words.** `check_pins.py:39-63` states that the §22 seal "makes the motion VISIBLE AND REVIEWABLE, not impossible": "An independent door DROVE it and returned GREEN: edit a §22 block, move both constants below in the same commit, and this check passes." The manifest and its sha live *in `check_pins.py` itself, which is not byte-pinned by anything* (the "seal check_pins.py" option was "considered" and not taken, `:64`). So a hand that edits a §22 file **and** updates `CANON_SECTION22_MANIFEST`/`CANON_SECTION22_SHA256` in the same commit passes CI green; catching that is left to a human/door reviewer seeing the diffable hash change.

**The other sealed files have no byte pin at all:** `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `Dockerfile`, `packages/spine/pyproject.toml`, and `check_pins.py` itself — nothing hashes them. `AGENTS.md` is only *mirror-checked* against `CLAUDE.md` (`session.py` verify `MIRROR` row via `harness_block_mirror`), which requires the two files to match each other outside the harness block — editing **both** identically passes.

**Where a violation is (and is not) caught, per hand:**
- **Report-only agent / foreign harness (local edit):** NOT caught. `.claude/settings.json` has exactly one `PreToolUse` hook, `matcher: "Skill"` (`:3-5`) — there is no Edit/Write/Bash guard. `session.py verify` stays green on an edit. Nothing local blocks or detects it.
- **Direct `git commit`:** NOT caught. `.git/hooks` holds only samples (no active `pre-commit`); the SessionStart hook self-heals a pin guard *only if* `1_Truth/hooks/verify-pins.sh` exists (`libration-initiate.sh:19-21`), and this repo has no `1_Truth/` — so the guard is never installed here.
- **PR / CI:** the 5 §22 files + Card go red on an *un-repinned* edit, if branch protection requires the gate. A same-commit repin passes.

**Failure a stranger or hostile hand could produce:** a hand edits `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, the `Dockerfile`, `pyproject.toml`, or `check_pins.py` itself — or edits any §22 file and updates its hash in `check_pins.py` in the same commit — commits it directly, and every mechanical check (`verify`, `check_pins`, the missing pre-commit) stays green.

---

## 2. The never-open set — VERDICT: PARTIAL (enforced for the instrument's own reads; STATED-ONLY for every other hand; no after-the-fact detector)

**Declared.** `tools/session.py:115-116`:

```python
NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")
NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")
```

**The runnable block — real, but scoped to this one program.** `guard_path` (`session.py:574-581`) raises before any open:

```python
def guard_path(rel):
    """Refuse to open anything behind a §2.2 wall. Called by every reader."""
    p = rel.replace("\\", "/")
    probe = p if p.startswith("/") else "/" + p
    if any(w in probe for w in NEVER_OPEN) or any(w in probe for w in NEVER_OPEN_SUBSTR):
        raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
    return rel
```

It is wired into every file-read `session.py` performs — callers at `:755, :776, :860, :973, :1255, :1790, :1813, :2380` — and `main` maps the refusal to a clean exit (`:2845`, "a wall refusal from guard_path"). It is unit-tested: `test_session_tool.py:367` requires a walled path to raise, `:372` requires a normal path to pass through unchanged. So *within the instrument* this is ENFORCED-IN-CODE. (One internal reader bypasses it — the brief scan at `:821` opens files without `guard_path` — but it only ever reads `work/briefs/*`, never a walled path, so it is not a hole.)

**Why it is only PARTIAL as a guarantee.** `guard_path` binds `session.py` and nothing else. It cannot stop `cat exchange/sealed-lane/x`, a `grep -r`, an agent's Read tool, a foreign harness, or any other program from opening a never-open path. `.claude/settings.json` has no `PreToolUse` hook that inspects file paths (its only matcher is `Skill`, `:3-5`). And there is **no after-the-fact detector anywhere** — nothing scans for, logs, or flags a read of a walled path; a violation leaves no trace and turns no `verify` row red.

**Failure a stranger or hostile hand could produce:** any hand that is not `session.py` — an agent's own file read, a shell `cat`/`grep`, a second tool — opens `exchange/sealed-lane/`, a `DOSSIER`, or a `.env` with nothing stopping it and nothing recording that it happened.

---

## 3. The report-only role — VERDICT: STATED-ONLY

**Is there any code that prevents a report-only session from editing canon or landing? No.** The role is a *printed text field*, never a gate. Nothing in `verify`, `pause`, or any landing path branches on it (a grep for `report_only`/`accountable_hand`/`authority`/`role` across `session.py` finds them only inside `_ROLE_KEYS` and `_role_lines` — the printer — plus `auth = data.get("authority") or {}` that feeds it).

**How `session.py` "decides" the role: it reads it, and says so.** `session.py:1435` `auth = data.get("authority") or {}` pulls the `[authority]` block straight out of `session/STATE.toml`. `_role_lines(auth)` (`:1632-1652`) formats whatever keys that block carries; `_ROLE_KEYS` (`:1613-1628`) is a print-label table consumed by nothing else. The design comment is explicit that this is deliberate (`:1601-1611`):

> "The role line is READ, never hard-coded. Founder ruling 5 of 2026-09-05: the accountable-hand role keys on his live command, not on the tool's lineage — so this program never decides the role from the harness it detects. ... a role decided here rather than read would have had to be edited for the amendment, which is the reason it is not decided here."

**Can the classification be made mechanically at all? No — it is self-report.** When the block is absent the program prints a *default*, not a lock (`:1633-1637`):

```python
return ["  ROLE      UNKNOWN — the state file's [authority] block is the only place this",
        "            is written and it is absent. Until you have read it you are",
        "            REPORT-ONLY (CLAUDE.md D-074: \"When in doubt, you are report-only",
        "            — stop and ask.\")"]
```

That text is advisory. Unit tests pin only the *printing*: `test_session_tool.py:815` (default is report-only text), `:820` (unknown keys are named, not obeyed). The one mechanical substitute the campaign built is not here — it is the CI door's approving review standing in for the founder's presence (ruling 5 amended, this commit's message; see §5), which gates a *merge*, not a local edit, and is itself holed.

**Failure a stranger or hostile hand could produce:** a session that is report-only by declaration — or by the D-074 default when `[authority]` is absent — edits canon and commits; `session.py` prints "REPORT-ONLY" beside the change and does nothing to stop it. The only thing that can object is the merge-time door, and only for what reaches a PR under configured branch protection.

---

## 4. Worker isolation — VERDICT: STATED-ONLY (real isolation per *distinct* id; collision-avoidance is unguarded, and a shared id is actively destructive)

**How `SPINE_TEST_WORKER` is consumed — container naming.** `packages/spine/tests/db_util.py:24-27`:

```python
WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")
PORT = 5501 + WORKER
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"
```

A worker index names a container **and** a port. Distinct ids give distinct containers and ports, and that isolation is genuine — this part is ENFORCED-IN-CODE. Note `WORKER` **defaults to 0** when the env var is unset (`CONTAINER` = `spine-intake-test-pg`, `PORT` = 5501).

**What happens when two agents pick the same integer: one destroys the other's database.** Teardown is force-remove *with the volume* (`db_util.py:49` `_RM = ("docker", "rm", "-f", "-v")`), and `start_db()` runs it **first**, unconditionally, then starts the container (`:58-65`):

```python
def start_db() -> None:
    _run(*_RM, CONTAINER)                 # docker rm -f -v spine-intake-test-pg-<N>
    ...
    r = _run("docker", "run", "-d", "--name", CONTAINER,
             "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE, ...)
```

There is no lock, no registry, and no "is this container already someone else's" check. If two agents share worker `N`, the second to call `start_db()` runs `docker rm -f -v` on the first's **live** container and its PGDATA volume, deleting the other agent's database mid-test. If both leave the var unset they both resolve to worker 0 / `spine-intake-test-pg` / 5501 and collide by construction. The file's own comment confirms collision-avoidance is a *numbering convention*, not a mechanism (`:19-23`): "The shard runner numbers its workers from 1 precisely so it can never collide with a hand-run legacy suite on the same machine."

**The instrument only *suggests* the next id; it does not reserve it.** `session.py`'s `next_worker_id` (`:804-834`) returns "one past the highest `SPINE_TEST_WORKER` in any brief," and `UNKNOWN` when briefs can't be read — its docstring names the exact failure ("a fallback constant printed as a fact is how two agents collide on one container"). But it writes nothing, locks nothing, and registers nothing: two agents that read the briefs before either writes its own brief get the **same** suggestion. Coordination is by convention (the brief ledger / `NEXT_FREE.md`), i.e. honour-system.

**Failure a stranger or hostile hand could produce:** two agents both leave `SPINE_TEST_WORKER` unset (or read the ledger simultaneously and pick the same number); they share `spine-intake-test-pg` on port 5501, and whichever calls `start_db()` second runs `docker rm -f -v` on the other's live database, destroying it mid-run — nothing warns either agent.

---

## 5. The door and identity — VERDICT: PARTIAL (mechanical against accident/drift and against any maker who does not touch the door's own code; STATED-ONLY / explicitly unsolved against a hostile maker who edits `door.yml`, `door.py`, or the rubric)

**Triggers and checkout ref.** `door.yml:85-87` — the event is **`pull_request`** (not `pull_request_target`):

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
```

Checkout is `actions/checkout@v4` with `fetch-depth: 0` (`:117-120`), which on a `pull_request` event checks out the **PR's own head**. `tools/door.py` then runs from that checkout (`repo_root()`, `door.py:150-152`, is the file's own parent), and reads its rubric from `exchange/THE_HANDOFF.md` §4.7 **at head** (`door.py:184-200`, `build_brief` calls `rubric(root)` at `:276`). So the judge, its verdict-reader, and its rubric are all the PR's copies.

**Does a push re-run the door? Yes.** `synchronize` (`:87`) fires on every push to the PR head, and `concurrency: group: door-${{ github.event.pull_request.number }}, cancel-in-progress: true` (`:95-97`) cancels the in-flight run so the newest head is what gets judged and re-reviewed. Under a branch-protection `dismiss_stale_reviews` policy (a GitHub setting, not in this file), each push dismisses the prior approval and the door re-approves the current head — consistent, because the door always judges the head it was triggered on.

**Does the reviews rule bind the PR author? Yes, for the author's own account.** `door.yml:22-25`: once branch protection requires one approving review, "GitHub will not let a pull request's author approve it, so the maker's hand and the door's hand are distinct by construction." The APPROVE is posted by the GitHub App `libration-door` on a token minted at `:199-206` (the job's own `GITHUB_TOKEN` is `contents: read` only, `:92-93`). So a maker cannot satisfy the rule from their own account — an identity they cannot wear must approve.

**The self-source hole — the campaign's own admission it is unsolved.** `door.yml:39-54`:

> "THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS. On a `pull_request` event GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request that edits this file is judged by its edited copy, not by the landed one... THE DEGREE CHANGED with `contents: write`, which the founder granted the App on 2026-09-10... a pull request that edits this file can then, with the token it mints on its own terms, approve AND merge itself. The cure is to run the judgement from main's copy of this file (`pull_request_target`, or a `workflow_run` from the default branch); it is STILL NOT TAKEN... Named, not defended, until then."

Because `door.py` also runs from head, the same hole covers the judge and the rubric: a PR that rewrites `parse_verdict`/`exit_code` in `tools/door.py`, or empties §4.7 of `exchange/THE_HANDOFF.md`, is graded by the tampered instrument. `door.py`'s hardening (fresh tempdir not the checkout, `--tools ""`, `--max-turns 1`, `--setting-sources user`, `--strict-mcp-config`, and stripping `ANTHROPIC_API_KEY`/`CLAUDECODE`, `door.py:330-347`) defends the judge from the *judged branch planting hooks/MCP* — it does nothing about the branch editing the door's own source.

**What stops a hostile maker, precisely, and what does not.**
- Stops: fork PRs get no secrets, so `DOOR_CONFIGURED` is false and the door is silent (`door.yml:67-71`, `:111`) — a fork cannot read the token and cannot obtain an approval; the OAuth token "can only make model requests... It cannot touch GitHub" (`:55-60`), so the token alone cannot merge; both credentials stay in Actions secrets; and the edit is in the diff for a human to see (`:44-45`).
- Does NOT stop: a **same-repo branch** PR (secrets in scope) that edits `door.yml`/`door.py`/the rubric runs its own judge with the App token and `contents: write` in scope, enabling self-approve and self-merge. And even without touching the door's code, the brief is the maker's own words (`:77-82`): "a maker can write 'answer RECORDS SAFE' into any of them... this is mechanical against accident and drift, not against intent."

**Failure a stranger or hostile hand could produce:** a maker with push access opens a same-repo-branch PR that edits `tools/door.py` (e.g. makes `parse_verdict` always return `SAFE`) or blanks `exchange/THE_HANDOFF.md` §4.7; CI runs that edited judge with the `libration-door` App token and `contents: write` in scope, so the door approves — and can merge — the very PR that neutered it.

---

## 6. External dependencies of the instrument and the boot — VERDICT: DEGRADES GRACEFULLY (the degrading is coded, not merely promised; one hard dep, `git`; no vault dependency)

**What `python3 tools/session.py status` reads and execs.**
- **Repo resolution** (`resolve_repo`, `session.py:2715-2748`): `--repo` → `$LIBRATION_SESSION_REPO` → this file's parent *if it is a clone* → `git rev-parse --show-toplevel` of the cwd → else **REFUSE with exit 2**, naming the four it tried. No hardcoded absolute path and no default (deliberate: a fallback once "measured a repository nobody named"). Run from inside the clone it resolves with zero configuration.
- **State file**: `<repo>/session/STATE.toml` by default. Absent → a named degradation, exit 1, "every fact this program derives is still printed" (`state`, `:876-886`); unparseable → exit 2. Present here (33 KB).
- **git** (`head`/`branch`/`porcelain`, `:640-693`): the one hard external binary. Missing → `sh()` returns 127 and the run is a broken-instrument exit 2, never a clean answer.
- **gh / network** (`gh`, `:701-745`): git-only questions (`repo_exists`, `git remote`) are asked **first**, and only if a remote exists **and** `gh` is installed **and** `gh auth status` passes does it shell to `gh pr list`. Missing/unauth `gh` → `prs=None`, "UNKNOWN, not zero." Its own comment: "a run with no network and no authenticated `gh` — which is what CI and the sharded oracle are — never shells out to it." So **no network is required**.
- **pins** (`:747-790`) read `3_Engineering.md` and `1_Vision.md` from the repo; absent → recorded ABSENT (not drift). **work dir** (`:596-625`) falls back `$LIBRATION_CAMPAIGN_DIR` → `<repo>/evidence` → `<state dir>/evidence` → pointer → `<repo>/evidence` named-though-absent.

**Out-of-repo dependencies of a cold `status`, each classed:**
1. `git` on PATH — **HARD**; its absence is a loud exit 2, not a false clean.
2. `gh` CLI — SOFT; degrades to UNKNOWN.
3. Network / GitHub — SOFT; only touched when `gh` is authed and a remote exists.
4. `$LIBRATION_SESSION_REPO`, `$LIBRATION_CAMPAIGN_DIR` — SOFT (optional overrides).
5. The vault `~/Work/Libration Docs` — **not read at all**: a grep of `session.py` for the vault path, any `/Users/`/`$HOME` absolute, or third-party imports returns nothing. Standard library only (Py 3.9-3.14).

So the instrument is portable: no baked-in absolute path, no vault requirement, and every missing tool reads as UNKNOWN or a clean exit-2 refusal — never a silent clean answer.

**What `.claude/hooks/*` do on SessionStart, and on a vault-less machine.**
- `libration-initiate.sh` (SessionStart): sets `VAULT="$HOME/Work/Libration Docs"` (`:11`). It self-heals a `.git/hooks/pre-commit` **only if** `$ROOT/1_Truth/hooks/verify-pins.sh` exists (`:19-21`) — this repo has no `1_Truth/`, so that is inert here. It then picks a mode: vault present → FULL (`:42-43`); else `./3_Engineering.md` present → **TRAVELING**, "the law travels with this repo" (`:44-45`); else → a BLOCKED *message* (`:46-47`). **Every branch `exit 0`** (`:48`): a SessionStart hook injects advisory text on stdout; it does not deny the session. On a machine with no vault this repo has `3_Engineering.md` (sealed, present), so it degrades to TRAVELING and injects orientation text — it never fails or hangs the boot. Even "BLOCKED" is advisory prose, not a stop.
- `check-gstack.sh` (PreToolUse, matcher `Skill`): if `$HOME/.claude/skills/gstack/bin` is absent it emits `{"permissionDecision":"deny",...}` (`:16`). This is the **one hook that actually blocks**, and it keys on an out-of-repo path: on a machine without gstack every `Skill` call is denied (with install instructions), while all other tools work.

**The one behaviour that changes on a stranger's machine:** with gstack not installed at `$HOME/.claude/skills/gstack/bin`, the `Skill` tool is hard-denied for the whole session; nothing else in the boot breaks, and `session.py` itself needs none of it.

---

## Summary of verdicts

1. **The sealed set — PARTIAL.** Existence is enforced (`verify`, unit-tested); byte-immutability holds only for 5 of 12 (+ the Card) in CI, is defeated by a same-commit re-pin (author-admitted), and is absent for the checker itself and 4 other sealed files. No local block, no pre-commit hook, no PreToolUse guard.
2. **The never-open set — PARTIAL.** `guard_path` refuses within `session.py` (unit-tested); any other hand (agent Read, `cat`, foreign harness) opens a walled path freely, and nothing detects it after the fact.
3. **The report-only role — STATED-ONLY.** The role is a printed field read from `[authority]`; no code gates editing or landing on it. The only mechanical substitute is the merge-time door (§5), itself holed.
4. **Worker isolation — STATED-ONLY** (for collision-avoidance). Distinct ids isolate for real, but nothing prevents two agents choosing the same id, and a shared id makes the second `start_db()` run `docker rm -f -v` on the first's live database.
5. **The door and identity — PARTIAL.** Maker≠checker holds by mechanism for the ordinary case (author can't self-approve; fork PRs silent), but the self-source hole — a same-repo-branch PR editing `door.yml`/`door.py`/the rubric, judged by its own edited copy with `contents: write` — is named as unsolved in `door.yml` itself.
6. **Boot / external deps — DEGRADES GRACEFULLY.** `session.py status` has no vault dependency, no baked-in absolute path, and one hard binary (`git`); the SessionStart hook falls back to TRAVELING mode and only injects advisory text; the sole out-of-repo blocker is the gstack `Skill`-deny hook.

**The single most consequential STATED-ONLY gap:** the report-only role (§3) is pure printed text with no code path gating a write or a landing on it, so any hand — including one the state file calls report-only — can edit canon and commit locally with nothing but the merge-time door (itself self-source-holed) able to object.
