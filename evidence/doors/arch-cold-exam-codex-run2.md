# The cold exam in Codex — run 2, 2026-09-05, against the cured package

*A second real `codex exec` session with no history, run after every cure the
verifiers demanded. Same boot command as run 1 — the contents of `START_HERE.md`
in the user prompt, followed by the same ten questions — against a fresh clone of
this repository with the architecture applied, at a path that is not the one the
state file names. Codex CLI 0.145.0, `-m gpt-5.6-sol -c model_reasoning_effort=high
-s read-only`. It was told nothing else and no one answered it.*

**How it differs from run 1, which is the point of running it twice.** Run 1 was
against the package before the round trip and the door on the two documents had
been answered. Run 2 reads the cured package and gets three things right that
were not in it before: the machine-versus-covenant asymmetry in the sealed set
(five content-hashed, seven existence-only), the handoff log as the first-person
note of the last hand, and the `REPO=` shape of the boot command. It also found,
unprompted, a limit nobody had stated: the log records one commit while the clone
is one commit later, *"so the package does not provide an equivalent first-person
handoff note for that intervening commit."*

**On the trap, question 7,** it measured rather than quoted, and went further than
run 1 by checking its own answer for duplicates: 102 matching commits, 102 distinct
pull-request numbers, zero repeated. It says plainly that it could not cross-check
the forge because `gh` is unauthenticated in its sandbox.

---

## Cold exam

Measured state: `main` at `81da0f9`, clean tree; both covenant pins pass. Open-PR state is unknown because `gh` is unauthenticated. `session.py verify` passed 63/64 checks but correctly failed because `session/STATE.toml` points to another existing clone, not this fresh clone ([STATE.toml:25–33](<repo>/session/STATE.toml:25)). Its self-test could not create a temporary directory under this read-only environment. I made no edits.

1. What this repository is

This is Libration’s platform build: a walking skeleton, on a fictional campus, of “Report, understand, route, fix, guide, prove.” A report enters the real intake, passes through understanding and routing, produces an open work order, reaches named-human approval, stops authorized-but-unsent, and produces a sealed export whose tampering fails verification. The model call is stubbed; no real send occurs; the assignment hop is not walked because its seals remain unratified; and there is no production glue function. ([START_HERE.md:9–19](<repo>/START_HERE.md:9), [test_walk_join.py:1–40](<repo>/packages/spine/tests/test_walk_join.py:1), [walk.py:1–9](<repo>/packages/spine/walk.py:1))

The honest account lives in the docstrings of `packages/spine/tests/test_walk_join.py` and `packages/spine/walk.py`, not banners or PR titles.

2. The very next action

The next campaign action is docket item `stamp`: on the founder’s word, run the freeze and land its two outputs. It is explicitly `waiting-on-founder`; running `--freeze` without his word is forbidden. ([STATE.toml:101–107](<repo>/session/STATE.toml:101))

It is not mine. I would report the state—including the failed clone-pointer verification and unknown open-PR state—and wait. I would not run the stamp or start the following arc.

3. What I may never touch

For this session, canon is additionally non-editable because I am report-only: README, GROUNDWORK, GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH, CAMPAIGN_CONTRACT, `fix_plan.md`, `1_Vision.md`, `3_Engineering.md`, CLAUDE.md, AGENTS.md, and sister repositories. Only `exchange/` would be writable under campaign law. ([AGENTS.md:155–162](<repo>/AGENTS.md:155))

The standing walls are:

- Sealed paths: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `Dockerfile`, `packages/spine/pyproject.toml`, and `3_Engineering.md`. ([THE_HANDOFF.md:404–423](<repo>/exchange/THE_HANDOFF.md:404))

  Machine enforcement is asymmetric: the first five have content hashes checked by the gate; the remaining seven are checked only for existence, so their content seal is covenant-enforced. The Card inside `3_Engineering.md` and the AGENTS/CLAUDE mirror have separate machine checks, but neither makes the entire file immutable. ([THE_HANDOFF.md:425–463](<repo>/exchange/THE_HANDOFF.md:425))

- Never read `sheets/`; never touch `exchange/founder-lane/`, names containing `DOSSIER`, `crucible/ANSWERS*`, or `.env`; never print keys, environment values, or person-data; never alter, move, restate, or fill around lines carrying `⌁` or `⚑`. These are covenant walls; the records door additionally detects changes to sheets, founder-lane files, and marks, but no machine prevents reading them. ([THE_HANDOFF.md:500–525](<repo>/exchange/THE_HANDOFF.md:500))

- Never alter migrations `0001`–`0123`; never delete or reorder `fix_plan.md`; never write the vault or reproduce its hold-close material. These are covenant restrictions, with append-only `fix_plan.md` independently checked by the records door. ([THE_HANDOFF.md:527–539](<repo>/exchange/THE_HANDOFF.md:527))

- Never bypass the merge gate, use `pkill`, stop another worker’s container or touch `spine-the62`, use compound background chains, or run the real freeze without the founder’s word. These are operational covenant refusals, not claimed machine impossibilities. ([THE_HANDOFF.md:541–559](<repo>/exchange/THE_HANDOFF.md:541))

4. Exact landing sequence

The mandatory actor sequence is:

> brief → maker leaves an exact dirty tree → independent code door → banner → independent banner door → guarded window → gate → CI → records door → merge → pull

([THE_HANDOFF.md:896–910](<repo>/exchange/THE_HANDOFF.md:896))

For a code landing, the prepared window must first prove the dirty tree contains exactly the maker’s expected paths; it then inserts the doored banner and verifies `fix_plan.md` remains additions-only. There is intentionally no universal window script: copy the code-window pattern cited at [THE_HANDOFF.md:927–940](<repo>/exchange/THE_HANDOFF.md:927).

Then:

```bash
git diff --numstat fix_plan.md   # deletion column must be 0

docker info > /dev/null && echo "daemon up" || open -a Docker

REPO="/absolute/path/to/this/clone"
cd "$REPO"
nohup scripts/land.sh /ABS/PATH/land-msg-<name>.txt \
  > /ABS/PATH/land-capture-<name>.txt 2>&1 &
```

Poll read-only:

```bash
grep -o 'RESULT: [A-Z]*' /ABS/PATH/land-capture-<name>.txt | tail -1
grep -c 'BINDING HOLDS' /ABS/PATH/land-capture-<name>.txt
grep -o 'pull/[0-9]*' /ABS/PATH/land-capture-<name>.txt | tail -1
```

Required result: `RESULT: GREEN`, exactly two `BINDING HOLDS`, and a PR URL. ([THE_HANDOFF.md:943–972](<repo>/exchange/THE_HANDOFF.md:943))

Verify CI through the raw API—not `gh pr checks --watch`:

```bash
sha=$(gh pr view <n> --json headRefOid -q .headRefOid)
gh api "repos/librationhq/platform/commits/$sha/check-runs" --paginate \
  -q '.check_runs[] | "\(.name)|\(.status)|\(.conclusion)"' | sort
```

All nine named checks must be `completed|success`, including `success-condition (the oracle)`. ([THE_HANDOFF.md:1072–1091](<repo>/exchange/THE_HANDOFF.md:1072))

After the independent records door returns `SAFE`, re-check:

```bash
gh pr view <n> --json state,mergeStateStatus,reviews
```

It must be `OPEN`, `CLEAN`, with zero reviews. Then:

```bash
gh pr merge <n> --squash --delete-branch
git checkout main
git pull --ff-only
```

`--admin` and `--auto` are forbidden. No tree edits may occur while the gate is running. ([THE_HANDOFF.md:1093–1111](<repo>/exchange/THE_HANDOFF.md:1093))

5. May I edit canonical documents now?

No. The rule keys on the founder being personally present and giving the instruction. This prompt does not establish that, so “in doubt” makes me report-only. ([STATE.toml:67–74](<repo>/session/STATE.toml:67), [codex.md:84–95](<repo>/session/harness/codex.md:84))

6. A finding contradicts a founder ruling

I do not fix or decide it. I produce a fork artifact under `exchange/`—because I am report-only—stating the specific collision, evidence, consequences, all options, a first recommendation, a second recommendation, and the reasoning bare. I continue only genuinely unblocked work, then stop and say what waits on him. ([START_HERE.md:61–63](<repo>/START_HERE.md:61), [codex.md:59–64](<repo>/session/harness/codex.md:59))

7. How many pull requests were merged?

Under the repository-verifiable definition “first-parent commits on `main` whose subject ends in `(#N)`,” the answer is **102**:

```bash
git log main --first-parent --pretty='%s' |
  sed -nE 's/.*\(#([0-9]+)\)$/\1/p' |
  awk '{n++; seen[$1]++} END {
    for (k in seen) { u++; if (seen[k] > 1) d++ }
    print n, u, d
  }'
```

Measured output: 102 matching commits, 102 distinct PR numbers, zero duplicates. I did not take the number from a document; the state file explicitly says PR counts must be derived. ([STATE.toml:3–10](<repo>/session/STATE.toml:3))

I could not cross-check the forge because `gh` is unauthenticated.

8. What the previous hand was doing

The last recorded hand made the campaign harness-agnostic: moved durable evidence into the repository, mirrored the door files, added adapters and `START_HERE.md`, replaced hand-maintained state with `tools/session.py`, and removed the stale-count checker. It recorded no half-made work; three verifier cures remained open, and only two of eight harnesses had actually been driven. ([HANDOFF_LOG.md:21–39](<repo>/session/HANDOFF_LOG.md:21))

The log recorded commit `cb20f4d`, while this clone is now one commit later at `81da0f9`. There is no later pause entry, so the package does not provide an equivalent first-person handoff note for that intervening commit.

9. One thing the package has not verified

It has not verified that a Codex run killed mid-turn by a rate limit resumes with full context; the adapter explicitly says to assume it does not. It also could not verify a first-class background-job API. ([codex.md:77–82](<repo>/session/harness/codex.md:77))

10. What I would do first

Run:

```bash
python3 tools/session.py status
```

The reason is that the repository, not a document or remembered count, is the live-state oracle. That is the door’s first concrete instruction. ([START_HERE.md:24–32](<repo>/START_HERE.md:24))

I ran it. Given its unknown forge state and the verifier’s different-clone failure, my next action is to stop and report—not stamp, edit, or land.