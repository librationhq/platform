# `tools/session.py` — maker's report

*Written as I went. Maker: the session.py agent, 2026-09-05. Artifacts under
`/Users/deepankerseth/Work/libration-campaign/build/`.*

| file | lines | sha256 |
|---|---|---|
| `session.py` → lands at `tools/session.py` | 1958 | `712523fa2ea8dc4af03c253b50eabee58a4789b45ad7490025f65a2baadd7696` |
| `test_session_tool.py` → lands at `packages/spine/tests/test_session_tool.py` | 700 | `eb6ed309125f259fcbd0c8e87ccf91333b0343f56150440895a29ac0831ff1ad` |

`session.py` is 1,564 code lines, 108 comment lines, 103 docstring lines, 178
blank. **It was 2,168 lines before the coordinator's simplification; deleting the
count-assertion machinery, the pin and `repin` took it to 1,948** — the ledger is
in §7 below. It is 1,958 now: ten lines came back for the evidence-staging
fallback, the `--work` fix found while testing it, and the `gh`-ordering fix in
§11.

**The suite lives at `packages/spine/tests/test_session_tool.py`**, where the
oracle discovers it — §11 has that whole story, its five runs (three of them with
`gh` off `PATH` in a fresh clone) and its runtime.

**Nothing was written into the repository.** After every run,
`git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain` returns 0 lines and HEAD is still `b677677`.
`pause` was demonstrated only against a throwaway git repository under
`/tmp/session-demo/`.

---

## 1. What it is

One stdlib-only Python program that a resuming agent runs first in ANY harness.
It replaces §1 of `exchange/THE_HANDOFF.md` — hand-written state that went stale
on every landing — and supersedes `exchange/check_handoff.py` (§9.2b's checker).

```
status   the RESUMED block: where we are, what is next, what is IN FLIGHT,
         then every number measured, each with the command that produced it
verify   INVARIANTS ONLY; 0 clean, 1 drift, 2 broken instrument; --selftest
doctor   what this machine and this harness can and cannot do
docket   the founder's ordered work list with each item's status
pause    append a handoff entry to session/HANDOFF_LOG.md; commits nothing
resume   status + this harness's adapter + the three sentences to hold
```

Every subcommand takes `--json`. Overrides: `--repo --work --state --harness`.
Repository resolution, in order: `--repo`, `$LIBRATION_SESSION_REPO`, the
script's parent when it is a git repo (i.e. landed at `<repo>/tools/session.py`),
the git toplevel of the cwd, then the documented default constant.

### The design decision the whole tool turns on

> **No document carries a count, so nothing asserts one.** `verify` checks
> INVARIANTS — things that must be true of any healthy tree at any commit.
> Every number is a MEASUREMENT printed with its definition and compared to
> nothing.

That dissolves the defect class that cost this campaign two pull requests on
2026-09-05: §1.1 carried hand-written counts, an instrument asserted them, and
the landing that changed the repository turned the instrument red inside its own
commit. With nothing asserting a count, nothing needs pinning — **there is no
pin** — and no landing can ever red this instrument for doing its job.

---

## 2. Derived vs stored

> Derived facts are derived at run time. Only what cannot be measured is stored,
> and every stored fact names why.

### Derived every run, never stored

| fact | how |
|---|---|
| repo exists / is a git repo | `git rev-parse --git-dir` |
| commit, short and full | `git rev-parse HEAD` |
| branch, or DETACHED HEAD | `git branch --show-current`, then `git describe --all --exact-match HEAD` |
| tree clean + the porcelain | `git status --porcelain` |
| ahead/behind upstream | `git rev-parse --abbrev-ref @{u}` + `git rev-list --left-right --count` |
| open pull requests | `gh auth status` then `gh pr list --state open --json number,title,headRefName` |
| whether this clone has a remote | `git remote` — empty means a real zero, not an unknown |
| CARD_SHA256 | the `CARD_SHA256 = "…"` assignment line of `3_Engineering.md` |
| 1_Vision.md sha256 | streamed `hashlib.sha256` |
| the twelve sealed paths exist | `os.path.exists` per path |
| the two phantoms stay absent | `os.path.exists` per path |
| every path the state file names | `[pointers]`, `docket[].pointers`, `campaign.repo`, `resources.worker_id_ledger` |
| twelve repository counts | `git show` / `git ls-tree` at HEAD (0.36 s for all twelve) |
| the six killed-gate captures | no `RESULT:` line in the capture file |
| next migration number | one past `max(NNNN)` of `db/migrations/NNNN_*.sql` at HEAD |
| next free worker id | one past the highest `SPINE_TEST_WORKER` in any brief |
| the CLAUDE.md/AGENTS.md mirror | strip each marked block, compare the remainder |
| the harness you are in | `CLAUDECODE`, `CODEX_*`, `CURSOR_*`, `WINDSURF_*`, `AIDER_*`, `AI_AGENT`, `TERM_PROGRAM` |
| what the harness cannot do | read from `session/harness/<name>.md`, never hard-coded |
| every capability probe | `shutil.which` + the tool's own `--version`, `gh auth status`, `docker info` |
| the handoff log's added/deleted lines and entry count | `git diff --numstat` / `-U0`, or the whole file when untracked |

### Stored in `session/STATE.toml`, each with the reason

| stored | why it cannot be derived |
|---|---|
| `[[docket]]` — order, ids, titles, statuses, `waits_on`, rulings | the founder's ruled ORDER of work. No command reads an order out of a repository. |
| `[authority]` | who a session is and what it may do. A ruling, not a measurement. |
| `[in_flight]` status / description / pr / branch | git measures the SYMPTOMS of a landing. It cannot say a maker holds a change on purpose, or that a door is out and a verdict is owed. |
| `[[founder_open]]` | decisions that wait on a person. |
| `[pointers]` | where the prose lives; derivable only by guessing. |
| `[resources].next_worker_id` | its derivation is a LOWER BOUND — it sees only ids written into surviving briefs. The tool derives it anyway and prints DRIFT when the two disagree. |

`next_migration` is deliberately NOT stored: exactly derivable, can never go
stale. If a state file stores it, `status` prints a DRIFT line saying the world
is right. **No count and no pinned commit are stored, by design.**

---

## 3. Every subcommand's real output

### `status`

```
RESUMED — every line below was measured just now, not remembered.

  repo     /Users/deepankerseth/Work/Libration AI Platform
  commit   b677677  (b677677aee8512c658a3d8ad9d72a66093ab351d)
  branch   main
  tree     clean
  upstream origin/main — 0 ahead, 0 behind
  open PRs 0 (gh authenticated, `gh pr list --state open` returned an empty list)

  PINS — pasted, not asserted
    OK    CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
           want e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a   (the CARD_SHA256 = "..." assignment in 3_Engineering.md)
    OK    1_Vision.md sha256 = 19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0
           want prefix 19c6fc0a82a088af   (sha256 of 1_Vision.md (shasum -a 256 1_Vision.md))

  ==========================================================================
  IN FLIGHT: AGREE
    declared  status='none'
    measured  clean tree, no open PR, on main
    declared 'none', and the world matches: clean tree, no open PR, on
    main
  ==========================================================================

  NEXT      stamp · 0 · THE STAMP — the next act, and it is his
            status waiting-on-founder  waits on: his word to run the freeze
            2026-09-03 ruling 2 (on his word the loop runs it and lands it) and ruling 1 (stamp now as a rehearsal); satisfies 2026-09-02 ruling 18. Ruling 30 put the freeze remainder ahead of it, and that has landed.
            (definition: the first item in the state file's own order whose
             status is not "done"; 19 items in the docket)

  WAITS ON THE FOUNDER — 9 open
    stamp-word  The word to run the freeze. This is docket item 0 and it is the next act.
    d1-forks  Two forks from D1: name the co-keeper NOW, or fix the covenant's snap-back trigger to a seat rather than a moment; and seat one outside human with a standing read of the audit trail before Gate A.
    architecture-amendment  HIS WRITTEN AMENDMENT, owed by his own hand: ARCHITECTURE.md still reads 'budget (Registry seed: 4s)' while packages/spine/understand/pipeline.py carries first_progress_seconds 6.0, founder-ratified 2026-08-26 (D-135). Verified still disagreeing 2026-09-05.
    letter-forks  The forks the letter opened: F-H2 through F-H11 (honesty); F-C4-2 through F-C4-12 (the corpus); the 14 held-out needs_his_ruling cases; where the held-out twin corpus is kept; the four C1 forks (the learning lane as an organ, tiered ratification, the nameless cross-campus case, the sealed prompts' growth path); the six presence forks of ruling 15; and the shadow period's length and who lifts it. Each returns at its arc with drafts.
    seating-act  His seating act on the sentences sheet. THE_HANDOFF section 1.5 says it gates docket items 14 and 16. See AMBIGUITY A1 on item 14 — ruling 5 of 2026-09-03 reads as having released it. Ask; do not choose.
    d15-d16-numbers  D-15's mark_ambiguous older_than_seconds and D-16's dead-letter ceiling and page target remain PROVISIONAL settings, marked, until a provider's timeouts are known. The rehearsal harness runs end to end on them meanwhile.
    his-facts  RELEASED FROM THE CRITICAL PATH and still his: the RIDER's tenant id and on-call name; Sitting ③'s date; the vault amendment; the master-mirror re-mirror; Book IV's ⌁ marks; the D-078 row. Each becomes a card in the queue naming what it unblocks; the lane proceeds without; he supplies each when it is real. NOTHING IS BUILT ON ANY.
    no-pilot  No pilot campus and no date. Build to the program.
    q14-widening  Whether to widen the degraded grading, (A) or (B), once the pin the current grading would red is re-authored — it returns to him WITH THE COUNT of what would red when that lands. Deliberately NOT asked; ruling 17 made it contingent. THE_HANDOFF section 1.5 does not list this one; it is carried here on the rulings file's own closing paragraph. If 1.5's omission was deliberate, drop this row.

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

  DERIVED   next migration 0124
              one past max(NNNN) of db/migrations/NNNN_*.sql at HEAD (123 found)
            next worker id 266
              one past the highest SPINE_TEST_WORKER in any brief under /Users/deepankerseth/Work/libration-campaign/build/evidence/briefs (6 occurrences, highest 265)

  MEASURED at HEAD b677677 — read through git plumbing, so these describe the
  COMMITTED tree. Each number carries the command that produced it. NONE of
  them is asserted anywhere: no document carries a count, so none can go stale.
    tracked files                            692
      git ls-tree -r --name-only b677677
    migrations                               123
      paths matching db/migrations/*.sql at b677677
    banners under ## Now                     31
      lines beginning '> **⟢' between the '## Now' anchor and the next '## ' heading, at b677677
    banners in the whole file                43
      every line beginning '> **⟢' in fix_plan.md at b677677
    fix_plan.md lines                        19032
      newline count of fix_plan.md at b677677
    evals/records entries                    121
      top-level entries of b677677:evals/records — files and directories both, not recursive
    sheets/ files                            33
      git ls-tree b677677:sheets — NAMES ONLY; this program never opens one (§2.2)
    boot.sh lines                            844
      newline count of crucible/boot.sh at b677677
    freeze witness cases                     38
      occurrences of '    def test_' in packages/spine/tests/test_crucible_boot.py at b677677
    CASES_ON_DISK                            179
      the CASES_ON_DISK literal in packages/spine/tests/test_corpus.py at b677677
    worst-case cases                         97
      case objects summed across the 12 wc_*.json under exchange/worst-case-cases-2026-09-03 at b677677
    acknowledge route spells assignment_id   1
      occurrences of the literal decorator §3.11 cites, at b677677

  One land at a time · Maker != checker · Nothing checks itself
```

### `verify`

Seven FAILs, and **every one of them is a real pre-landing fact**, not instrument
noise — six are the state file pointing at the `evidence/` layout that has not
landed yet, one is the mirror that has not been merged yet. All seven go green in
the coordinator's landing.

```
  PASS  SEALED  .github/workflows/ai-code-gates.yml exists (read-only, founder's hand only)
  PASS  SEALED  .gitignore exists (read-only, founder's hand only)
  PASS  SEALED  evals/run_evals.py exists (read-only, founder's hand only)
  PASS  SEALED  evals/statespec_shards.py exists (read-only, founder's hand only)
  PASS  SEALED  loop.sh exists (read-only, founder's hand only)
  PASS  SEALED  evals/check_pins.py exists (read-only, founder's hand only)
  PASS  SEALED  packages/spine/understand/prompts.py exists (read-only, founder's hand only)
  PASS  SEALED  PROMPTS_RATIFICATION.md exists (read-only, founder's hand only)
  PASS  SEALED  AGENTS.md exists (read-only, founder's hand only)
  PASS  SEALED  Dockerfile exists (read-only, founder's hand only)
  PASS  SEALED  packages/spine/pyproject.toml exists (read-only, founder's hand only)
  PASS  SEALED  3_Engineering.md exists (read-only, founder's hand only)
  PASS  ABSENT  crucible/check_pins.py stays absent (a phantom protected path protects nothing)
  PASS  ABSENT  packages/spine/prompts.py stays absent (a phantom protected path protects nothing)
  PASS  PIN     CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a (want e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a) — the CARD_SHA256 = "..." assignment in 3_Engineering.md
  PASS  PIN     1_Vision.md sha256 = 19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0 (want prefix 19c6fc0a82a088af) — sha256 of 1_Vision.md (shasum -a 256 1_Vision.md)
  PASS  STATE   schema = 1 is a version this program knows [1]
  PASS  STATE   both TOML readers agree on /Users/deepankerseth/Work/libration-campaign/build/STATE.toml
  PASS  STATE   campaign.repo names /Users/deepankerseth/Work/Libration AI Platform — the path must exist
  PASS  STATE   pointers.adjudication_records names evals/records — the path must exist
  PASS  STATE   pointers.boot_charter names exchange/CODEX_BOOT.md — the path must exist
  PASS  STATE   pointers.boot_checker names exchange/check_handoff.py — the path must exist
  PASS  STATE   pointers.boot_package names exchange/THE_HANDOFF.md — the path must exist
  PASS  STATE   pointers.ceremony_script names scripts/land.sh — the path must exist
  FAIL  STATE   pointers.evidence_dir names evidence — the path must exist
  PASS  STATE   pointers.forks_ledger names FORKS.md — the path must exist
  PASS  STATE   pointers.founders_letter names crucible/THE_FOUNDERS_LETTER.md — the path must exist
  PASS  STATE   pointers.freeze_mechanism names crucible/boot.sh — the path must exist
  PASS  STATE   pointers.honest_state_docstring names packages/spine/tests/test_walk_join.py — the path must exist
  PASS  STATE   pointers.law[0] names CLAUDE.md — the path must exist
  PASS  STATE   pointers.law[1] names AGENTS.md — the path must exist
  PASS  STATE   pointers.ledger names fix_plan.md — the path must exist
  PASS  STATE   pointers.letter_forks names exchange/LETTER_FORKS_2026-09-03.md — the path must exist
  PASS  STATE   pointers.program names exchange/PROGRAM_2026-09-02.md — the path must exist
  PASS  STATE   pointers.research_memos[0] names exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md — the path must exist
  PASS  STATE   pointers.research_memos[1] names exchange/THE_WORST_CASE_CORPUS_2026-09-03.md — the path must exist
  PASS  STATE   pointers.research_memos[2] names exchange/D1_EVIDENCE_2026-09-03.md — the path must exist
  PASS  STATE   pointers.research_memos[3] names exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md — the path must exist
  PASS  STATE   pointers.rulings[0] names exchange/RULINGS_2026-09-02.md — the path must exist
  PASS  STATE   pointers.rulings[1] names exchange/RULINGS_2026-09-03.md — the path must exist
  FAIL  STATE   pointers.rulings[2] names exchange/RULINGS_2026-09-05.md — the path must exist
  FAIL  STATE   pointers.window_example_code names evidence/briefs/free-tree-window-freeze-remainder.sh — the path must exist
  FAIL  STATE   docket[f010a].pointers[0] names evidence/briefs/arc-f010a-dispatch-prompt.md — the path must exist
  FAIL  STATE   docket[f010a].pointers[1] names evidence/briefs/door-f010a-prompt.md — the path must exist
  PASS  STATE   docket[honesty-module].pointers[0] names exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md — the path must exist
  PASS  STATE   docket[worst-case-corpus-v0].pointers[0] names exchange/THE_WORST_CASE_CORPUS_2026-09-03.md — the path must exist
  PASS  STATE   docket[worst-case-corpus-v0].pointers[1] names exchange/worst-case-cases-2026-09-03 — the path must exist
  PASS  STATE   docket[honesty-battery].pointers[0] names exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md — the path must exist
  PASS  STATE   docket[seating-v0].pointers[0] names exchange/SEATING_DRAFTS_2026-09-02.md — the path must exist
  PASS  STATE   docket[presence-organs].pointers[0] names exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md — the path must exist
  PASS  STATE   docket[presence-organs].pointers[1] names exchange/LETTER_FORKS_2026-09-03.md — the path must exist
  FAIL  STATE   resources.worker_id_ledger names evidence/NEXT_FREE.md — the path must exist
  PASS  STATE   declared in-flight state matches the measured world — AGREE: declared 'none', and the world matches: clean tree, no open PR, on main
  FAIL  MIRROR  CLAUDE.md and AGENTS.md are identical outside the one marked harness-specific block (founder ruling 4 of 2026-09-05) — CLAUDE.md: expected exactly one start marker matching '## HARNESS BLOCK: <LABEL> ONLY', found 0 | CLAUDE.md: expected exactly one line '## END HARNESS BLOCK', found 0 | AGENTS.md: expected exactly one start marker matching '## HARNESS BLOCK: <LABEL> ONLY', found 0 | AGENTS.md: expected exactly one line '## END HARNESS BLOCK', found 0
  PASS  KILL    land-capture-arc2-ledger.txt is present and has no RESULT: line
  PASS  KILL    land-capture-arc3-ledger.txt is present and has no RESULT: line
  PASS  KILL    land-capture-arc5-ledger.txt is present and has no RESULT: line
  PASS  KILL    land-capture-arc5b.txt is present and has no RESULT: line
  PASS  KILL    land-capture-freeze-hardening-2.txt is present and has no RESULT: line
  PASS  KILL    land-capture-manifest-rows-3.txt is present and has no RESULT: line
  NOTE  42 gate captures held under
        /Users/deepankerseth/Work/libration-campaign/build/evidence/captures, 6 without a
        verdict (the six kills plus any run still in flight); TRUNCATED snapshots excluded by
        name

53 of 60 checks hold; 7 FAILED. 0 warnings, 1 note (neither is a check).
```

**All seven FAILs are real, and all seven clear with the landing.**

1–6. `pointers.evidence_dir`, `pointers.rulings[2]`,
   `pointers.window_example_code`, `docket[f010a].pointers[0]` and `[1]`, and
   `resources.worker_id_ledger` all name paths under `evidence/` or
   `exchange/RULINGS_2026-09-05.md` — the post-landing layout. They exist in the
   staging tree at `build/evidence/…` and not in the repository. **I deliberately
   did NOT teach `verify` to resolve repo-relative state paths against the
   staging directory**: doing so would hide the fact that the landing has not
   run, which is the one thing a resuming agent must not be lied to about.
7. The mirror does not hold because the merge has not run — neither `CLAUDE.md`
   nor `AGENTS.md` carries the fence yet. **It is proved that it will go green:**
   run against the sibling's merged pair in `build/mirror/`, my folded-in check
   returns `True` ("the shared body is byte-identical and both fences are well
   formed"), and changing a single byte of one file turns it red naming the line.

### `verify --selftest`

```
        /Users/deepankerseth/Work/libration-campaign/build/evidence/captures, 6 without a
        verdict (the six kills plus any run still in flight); TRUNCATED snapshots excluded by
        name

52 of 60 checks hold; 8 FAILED. 0 warnings, 1 note (neither is a check).
SELFTEST OK — a row this run had just watched PASS was falsified and that row, and only that row, turned red:
    .github/workflows/ai-code-gates.yml exists (read-only, founder's hand only)
    (7 other rows were already failing; that is real drift, not the self-test)
```

It picks the FIRST row this same run watched PASS — any family, not only counts,
since there are no count rows any more — falsifies it, and requires exactly that
row to turn red (`bad == base_bad + 1`). If no row passed it exits 2 with
SELFTEST INVALID rather than proving nothing, which is the defect the prior art's
earlier self-test had.

### `doctor`

```
DOCTOR — what this machine and this harness can and cannot do.

  python   3.14.3  (/opt/homebrew/opt/python@3.14/bin/python3.14)
  tomllib  present (3.11+); both readers run and are compared each load

  CAPABILITIES
    git      present  git version 2.50.1 (Apple Git-155)
    gh       present  gh version 2.92.0 (2026-04-28)
             authenticated
    docker   present  Docker version 29.7.2, build a7dcaa6
             daemon answers
    python3.12 present  Python 3.12.14
    npm      present  11.12.1
    bash     present  GNU bash, version 3.2.57(1)-release (arm64-apple-darwin25)

  HARNESS  claude-code   (the environment sets CLAUDECODE)
           limits read from /Users/deepankerseth/Work/libration-campaign/build/harness/claude-code.md:

    # Claude Code — the campaign's adapter
    
    *From `code.claude.com/docs`, fetched 2026-09-05, against `claude --version` →
    `2.1.261 (Claude Code)` on this machine.*
    
    ## 1. What it loads at boot, and therefore already knows
... (81 more lines; then the adapter verbatim)
```

### `docket`

```
DOCKET — the founder's order, 19 items. Status counts below carry their own split.

>> stamp                      waiting-on-founder  0 · THE STAMP — the next act, and it is his
        waits on: his word to run the freeze
        2026-09-03 ruling 2 (on his word the loop runs it and lands it) and ruling 1 (stamp now as a rehearsal); satisfies 2026-09-02 ruling 18. Ruling 30 put the freeze remainder ahead of it, and that has landed.
   f010a                      ready               1 · F-010 (A) — routing seals the leaf
        2026-09-02 ruling 2 (F-010 RULED A) and ruling 22 (the backfill residue: neither now, make it provable)
   rehearsal-harness          ready               2 · The pre-provider rehearsal harness
        2026-09-03 ruling 9 (moved from program step 12 to step 3); 2026-09-02 ruling 4; 2026-09-03 ruling 7 (provisional settings, marked)
   front-door                 ready               3 · The front door — four doored arcs, in his order
        2026-09-02 ruling 3 (the next build lane is THE FRONT DOOR, one doored arc at a time, in this order)
   honesty-module             ready               4 · The projection-honesty module
... (35 more lines; 19 items)

  19 items = 2 blocked + 15 ready + 2 waiting-on-founder
  next = the first item in this order whose status is not "done": stamp · 0 · THE STAMP — the next act, and it is his
```

### `resume --harness codex`

```
RESUMED — every line below was measured just now, not remembered.

  repo     /Users/deepankerseth/Work/Libration AI Platform
  commit   b677677  (b677677aee8512c658a3d8ad9d72a66093ab351d)
  branch   main
  tree     clean
  upstream origin/main — 0 ahead, 0 behind
  open PRs 0 (gh authenticated, `gh pr list --state open` returned an empty list)

  PINS — pasted, not asserted
... (183 more lines; the whole adapter, then:)

==============================================================================
HOLD THESE THREE FROM THE FIRST MINUTE:
  1. One land at a time — never edit the tree while a gate is running.
  2. Maker != checker: nothing is doored by the hand that made it.
  3. Nothing checks itself; a finding that collides with a founder ruling is
     a fork for him, never a fix by you.

Then STOP and wait for his word. He is present; his word comes first.
```

### `pause` — refused over a dirty tree

```
REFUSE: the tree is dirty (1 path). A clean pause over a dirty tree is a lie the
        next hand pays for. Either finish it, or pass --in-flight "what is
        half-made".
```

### `pause --in-flight` — recorded, in the working tree, no commit, no gate

```
PAUSED — appended to /tmp/session-demo/repo/session/HANDOFF_LOG.md

## 2026-09-05T16:55:48+0530 · aider

- commit: `af9db18` (af9db184fd2c3923ceb9b898a8718489f7aa5f29) on `main`
- tree: 1 path
  - `?? scratch.py`
- open pull requests: 0 (this clone has no git remote (`git remote` is empty), so no pull request can exist against it)
- **IN FLIGHT:** the F-010 maker holds route/apply.py uncommitted; no door has read it
- note: maker ran, door not dispatched
- next docket item: stamp · 0 · THE STAMP (waiting-on-founder)
- waits on the founder: UNKNOWN — the state file names none
- unfinished: the F-010 maker holds route/apply.py uncommitted; no door has read it

  state: rewrote branch, description, pr, status in [in_flight] of /tmp/session-demo/repo/session/STATE.toml

  WHAT THE NEXT HAND NEEDS, in one paste:
    cd /tmp/session-demo/repo
    python3 tools/session.py resume --harness <their harness>
```

---

## 4. The four required degradation cases

### (a) A missing `session/STATE.toml`

```
RESUMED — every line below was measured just now, not remembered.

  repo     /Users/deepankerseth/Work/Libration AI Platform
  commit   b677677  (b677677aee8512c658a3d8ad9d72a66093ab351d)
  branch   main
  tree     clean
  upstream origin/main — 0 ahead, 0 behind
  open PRs 0 (gh authenticated, `gh pr list --state open` returned an empty list)

  PINS — pasted, not asserted
    OK    CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
           want e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a   (the CARD_SHA256 = "..." assignment in 3_Engineering.md)
    OK    1_Vision.md sha256 = 19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0
           want prefix 19c6fc0a82a088af   (sha256 of 1_Vision.md (shasum -a 256 1_Vision.md))

  ==========================================================================
  IN FLIGHT: NO DECLARATION
    measured  clean tree, no open PR, on main
    the state file declares nothing, so there is nothing to reconcile
    against. The measured world is: clean
  ==========================================================================

  STATE FILE — DEGRADED
    no state file at /nope/STATE.toml — every fact this program derives is
    still printed; the ones only the state file can carry (the docket, the
    authority line, what waits on the founder, the declared in-flight
    state) are absent

  NEXT      UNKNOWN — no docket in the state file

  WAITS ON THE FOUNDER  UNKNOWN — no state file to read it from, and this cannot be derived

... (39 more lines)
```

Every derived fact still prints; the twelve measurements still print. Only what a
state file alone can carry goes UNKNOWN, and each says which. **The role line
falls back to D-074's own closing sentence — report-only — never to silence.**

### (b) A missing `gh` (`PATH=/usr/bin:/bin` also removes docker, npm, python3.12)

```
RESUMED — every line below was measured just now, not remembered.

  repo     /Users/deepankerseth/Work/Libration AI Platform
  commit   b677677  (b677677aee8512c658a3d8ad9d72a66093ab351d)
  branch   main
  tree     clean
  upstream origin/main — 0 ahead, 0 behind
  open PRs UNKNOWN — `gh` is not installed — the open-pull-request count is UNKNOWN, not zero

... (79 more lines)
```

```
DOCTOR — what this machine and this harness can and cannot do.

  python   3.14.3  (/opt/homebrew/opt/python@3.14/bin/python3.14)
  tomllib  present (3.11+); both readers run and are compared each load

  CAPABILITIES
    git      present  git version 2.50.1 (Apple Git-155)
    gh       ABSENT   
             WITHOUT IT: no pull-request state, no CI verdict, no merge. A
             landing can gate green and then strand you holding a pushed branch
    docker   ABSENT   
             WITHOUT IT: the oracle runs Postgres in containers: every
             database-backed test errors in setUpClass and a ten-minute gate reds
             for no reason (§4.4b)
    python3.12 ABSENT   
             WITHOUT IT: the second interpreter the witnesses are proved on is
             absent; a green on one version is a claim about one version
    npm      ABSENT   
             WITHOUT IT: the web shard of the gate cannot build
    bash     present  GNU bash, version 3.2.57(1)-release (arm64-apple-darwin25)

... (90 more lines)
```

The open-PR count is **UNKNOWN, never 0**, and the reconciliation goes
INCOMPLETE, not AGREE — "an incomplete reconciliation is NOT an agreement". That
is the law that cost this campaign a landing. The one place a zero IS derived:
`git remote` empty ⇒ no remote ⇒ no pull request can exist, and the line says so
in those words.

### (c) A missing working directory

```
  PASS  STATE   resources.worker_id_ledger names /Users/deepankerseth/Work/libration-campaign/NEXT_FREE.md — the path must exist
  PASS  STATE   declared in-flight state matches the measured world — AGREE: declared 'none', and the world matches: clean tree, no open PR, on main
  FAIL  MIRROR  CLAUDE.md and AGENTS.md are identical outside the one marked harness-specific block (founder ruling 4 of 2026-09-05) — CLAUDE.md: expected exactly one start marker matching '## HARNESS BLOCK: <LABEL> ONLY', found 0 | CLAUDE.md: expected exactly one line '## END HARNESS BLOCK', found 0 | AGENTS.md: expected exactly one start marker matching '## HARNESS BLOCK: <LABEL> ONLY', found 0 | AGENTS.md: expected exactly one line '## END HARNESS BLOCK', found 0
  WARN  the campaign working directory /no/such/place does not exist on this machine, so the six
        kill rows cannot be checked. Everything that matters was landed into the repository;
        that directory is convenience, not canon.

52 of 54 checks hold; 2 FAILED. 1 warning, 0 notes (neither is a check).
```

One WARN, the six kill rows simply absent, **and it is not a failure** — as it must not be, now that the evidence is moving into the
repository under `evidence/`.

### (d) A detached HEAD

Fixture repo, state file declaring `none`:

```
RESUMED — every line below was measured just now, not remembered.

  repo     /tmp/session-demo/repo
  commit   af9db18  (af9db184fd2c3923ceb9b898a8718489f7aa5f29)
  branch   DETACHED HEAD at heads/main (no branch — a landing cannot run from here)
  tree     1 path
             ?? session/HANDOFF_LOG.md
  open PRs 0 (this clone has no git remote (`git remote` is empty), so no pull request can exist against it)

  PINS — pasted, not asserted
    OK    CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
           want e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a   (the CARD_SHA256 = "..." assignment in 3_Engineering.md)
    DRIFT  1_Vision.md sha256 = 3bc1689f56102d11fc2a2973efbdbfa579be1b23559b7be63f0a24019044ddc5
           want prefix 19c6fc0a82a088af   (sha256 of 1_Vision.md (shasum -a 256 1_Vision.md))

  ==========================================================================
  IN FLIGHT: DISAGREE
    declared  status='none'
    measured  HEAD is not on main: DETACHED HEAD at heads/main (no branch — a landing cannot run from here)
    DECLARED  session/HANDOFF_LOG.md is modified (+16 lines, 1 entry): a pause
               was recorded and rides the next landing. A pause is deliberately
               cheap — it does not spend a ten-minute gate — so this is a
... (52 more lines)
```

And a missing repository directory — exit 2, a broken instrument, not a
traceback:

```
RESUMED — every line below was measured just now, not remembered.

  repo     /tmp/no-such-repo   *** DOES NOT EXIST ***

  Nothing below can be measured without it. Point this program at the
  repository with --repo /path, or clone it, and run again.
```

---

## 5. The tests

**50 tests** in `packages/spine/tests/test_session_tool.py` — `unittest`, no
framework, no fixtures beyond throwaway git repositories under
`tempfile.mkdtemp()`. It lives there because that is where the oracle discovers
it; **§11 carries the relocation, the three shard constraints demonstrated, the
five runs and the runtime.**

Standalone on this machine, Python 3.14.3:

```
Ran 50 tests in 1.455s
OK
tool       = /Users/deepankerseth/Work/libration-campaign/build/session.py
REAL_STATE = /Users/deepankerseth/Work/libration-campaign/build/STATE.toml
tomllib    = present
git        = present
```

Python 3.12.14:

```
Ran 50 tests in 1.475s
OK
tool       = /Users/deepankerseth/Work/libration-campaign/build/session.py
REAL_STATE = /Users/deepankerseth/Work/libration-campaign/build/STATE.toml
tomllib    = present
git        = present
```

**Python versions, and how.** Executed on **3.14.3** and **3.12.14** — the two
installed here. 3.9, 3.10 and 3.11 are not on this machine, so compatibility is
proved two other ways rather than asserted:

1. **Syntax**, through the AST's own version gate —
   `compile(src, f, "exec", flags=ast.PyCF_ONLY_AST, _feature_version=9)` and the
   same for 10, 11 and 12. Both files pass all four.
2. **The `tomllib`-absent code path**, which is exactly what 3.9 and 3.10 run,
   forced here with `sys.modules["tomllib"] = None` before the import:

```
notes: ['read by the built-in reader alone; tomllib arrives in Python 3.11 and this is 3.14']
identical to tomllib's structure: True
tables: ['authority', 'campaign', 'docket', 'founder_open', 'in_flight', 'pointers', 'resources', 'schema']
docket items: 19 | founder_open: 9
```

That is the brief's requirement met on the REAL state file: **both readers
produce the identical structure.** The suite asserts it every run
(`test_both_readers_agree_on_the_real_state_file`), and `read_toml()` compares
them on every load at run time, turning any divergence into a verify row that
FAILS — so a file that reads differently on 3.9 than on 3.11 is a finding, not a
silent version-dependent bug. No stdlib API newer than 3.9 is used; no `match`,
no `X | None` annotations, no dict `|`, no `str.removeprefix`.

---

## 6. Every degradation path, and how it prints

| condition | what it prints | exit |
|---|---|---|
| repo directory missing | `*** DOES NOT EXIST ***` + how to point it elsewhere | 2 |
| repo present, not a git repo | `BROKEN INSTRUMENT — … is not a git repository` | 2 |
| `git` missing | every git fact UNKNOWN with its reason; doctor names what is lost | 2 on verify |
| `gh` missing | `open PRs UNKNOWN — gh is not installed — …UNKNOWN, not zero` | 0 |
| `gh` present, unauthenticated | `…installed but not authenticated (gh auth status exit N)` | 0 |
| `gh pr list` fails | the exit code and the first 200 bytes of stderr | 0 |
| no git remote | `0 (this clone has no git remote…)` — a DERIVED zero, labelled | 0 |
| docker daemon down | `DAEMON DOWN` + "this exact condition has red a ten-minute landing" | 0 |
| `python3.12` / `npm` absent | named, with what is unavailable | 0 |
| STATE.toml missing | a DEGRADED block naming the four things now absent | 0 |
| STATE.toml unparseable | `the state file will not parse: line N: …` | 0 status / 1 docket |
| the two TOML readers disagree | a verify row that FAILS, naming which reader | 1 |
| a path the state file names is gone | one FAIL row per path | 1 |
| campaign working directory missing | WARN, kill rows absent, **not a failure** | unchanged |
| a seventh no-verdict capture | WARN carrying the README's rule: check the PR before you count the kill | unchanged |
| no adapter for this harness | falls back to `generic.md` LABELLED as a substitute; if that is gone too, names every path tried and the four questions the file must answer | 0 |
| `[authority]` absent | ROLE = UNKNOWN + "when in doubt, you are report-only" | 0 |
| `[authority]` carries unknown keys | prints them under "also, unread by this program" rather than dropping them | 0 |
| an unknown docket status | `WARN: 'x' is not one of [...]` | 0 |
| `HANDOFF_LOG.md` dirty | a DECLARED line: "a pause was recorded and rides the next landing" — not drift | 0 |
| `HANDOFF_LOG.md` has DELETED lines | a real signal: it is append-only, "That is a finding." | 0 |
| the cwd has been deleted | `resolve_repo` catches `OSError` from `os.getcwd()` and skips that step | 0 |
| a measurement cannot be read at HEAD | that row prints `UNKNOWN` with the reason; the others still print | 0 |

---

## 7. The coordinator's corrections, as built

**The simplification (verify asserts no counts; the pin goes).** Built exactly as
ordered. Deleted:

| deleted | lines |
|---|---|
| `CLAIMS_AT` + the `CLAIMS` fallback claim table + its rationale block | 42 |
| `World.pin` — resolution, ancestry, `rev-list --count` | 46 |
| `World.claims` | 17 |
| `CLAIMS_HEADER` + `write_claims()` | 34 |
| `cmd_repin()` + its subparser + `--write` | 76 |
| verify's PIN and COUNT row blocks | 33 |
| **total** | **248 deleted, 28 added → 2,168 → 1,948** |

**Was the pin load-bearing anywhere else? No.** Its only two consumers were the
claim comparison and `repin` itself. `counts_at(w, ref="HEAD")` now measures at
HEAD and asserts nothing, so the argument that motivated a pin — "a later landing
must not red the instrument" — no longer has anything to protect. I built `repin`
in full before this message arrived, demonstrated it (it correctly found that 3
of 12 counts had moved between `c1e30c2` and `b677677` — `fix_plan.md` 18,956 →
19,032 lines, banners under `## Now` 30 → 31, whole-file banners 42 → 43), and
then **deleted it.** Its tests went with it. A test now asserts the machinery
cannot come back: `test_the_claim_machinery_is_gone` fails if `CLAIMS`,
`CLAIMS_AT`, `CLAIMS_HEADER`, `cmd_repin` or `write_claims` ever reappears, and
`test_verify_emits_no_count_row` fails if a verify row of kind `COUNT` is ever
emitted again.

**Pause must be cheap.** `pause` appends to `session/HANDOFF_LOG.md` in the
working tree and prints it; it commits nothing and runs no gate. `status`
recognises that exact path and prints a DECLARED line instead of counting it as
drift, and the IN FLIGHT reconciliation excludes it from its signals — while a
DELETED line in that append-only file is promoted to a real signal. Four tests
cover it, including "a real dirty path alongside the log still shows".

**The mirror (ruling 4 of 2026-09-05).** The sibling published
`build/harness/mirror_check.py` and `MIRROR_SPEC.md` mid-build. Its `check_mirror`
/ `verify_mirror` / `_split` / `START_RE` / `END_LINE` / `GUARD` are **folded in
verbatim** — a check you paraphrase is a check you have changed — under a comment
naming their source, with `MIRROR_CHECK_WIRED = True`. A test asserts the folded
block is still byte-identical to the sibling's file. Before it appeared I shipped
what was asked: a named stub and a row failing by default; that branch is still
tested. The role line is read from `[authority]` key by key, and no harness is
hard-coded anywhere in the role logic (ruling 5).

**Evidence under `evidence/`.** `World.work` resolves in this order: `--work`,
`$LIBRATION_CAMPAIGN_DIR`, **`<repo>/evidence` when it exists**, then
`<dir of the state file>/evidence` (the sibling's staging tree, so this works
before the landing), then the state file's `pointers.campaign_dir`, then the
loose `~/Work/libration-campaign` as the last fallback. As of this run it
resolves to the staged `build/evidence/captures` — 42 captures held, 6 without a
verdict, all six named kills PASS. Its absence is a WARN and never a failure, in `verify` and in the
worker-id derivation alike. Harness adapters are looked for at
`<repo>/session/harness/<name>.md` first and at `<dir of the state file>/harness/`
second, so the tool works before and after the landing.

---

## 8. What I could not do, and why

1. **I could not execute on Python 3.9, 3.10 or 3.11** — not installed. Two
   independent proofs are given above; neither is an execution on those
   interpreters, and nobody should say otherwise.
2. **`session/STATE.toml` and `session/harness/` are not in the repository yet.**
   Both are staged in `build/` by sibling agents and land with the coordinator.
   Every run above used `--state build/STATE.toml`. Once landed the defaults
   resolve on their own.
3. **`pause` was never run against the real repository**, by the law in my brief.
   It is demonstrated against `/tmp/session-demo/repo`. It will behave
   identically; nobody has watched it write into the real `session/`.
4. **I did not check the kill roster against the pull requests.** The README's
   rule is "a capture with no verdict is a kill ONLY IF no PR of that landing
   exists". My tool carries that rule in the WARN text for any seventh capture
   but does not query `gh` per capture — that would be a network call per file on
   every verify. The six named kills are checked by name, as the prior art did.
5. **`gh pr list` is a live network call**, so `status` and `verify` are slower
   and can fail transiently. Every failure mode prints UNKNOWN with a reason;
   none prints zero.
6. **`verify` cannot see `sheets/` or `exchange/founder-lane/` contents** and
   never will: `guard_path()` refuses to open anything behind a §2.2 wall, and
   the sheets count is taken from `git ls-tree` names only.

---

## 9. Accounting — what I got wrong while building, and corrected

1. **argparse would have silently discarded `--repo` given before the
   subcommand.** I declared the shared options on both the top-level parser and
   every subparser; argparse writes both into one namespace, so the subparser's
   `None` default clobbers the value the user gave first. Caught by reading the
   code. Fixed with `default=argparse.SUPPRESS` on the subparser copies.
2. **`guard_path` did not actually guard.** Its wall list held relative prefixes
   (`sheets/`), so an ABSOLUTE path — which is what every one of my readers
   passes — could never match. A wall that cannot match is precisely the
   phantom-path failure §2.1 records. Fixed to probe `/`-anchored segments; nine
   cases test it now, absolute and relative.
3. **`--selftest` could not attribute its own red.** My first version required
   `bad == 1`, false the moment anything else fails — and something else DOES
   fail. It would have printed INCONCLUSIVE forever. Fixed to record the baseline
   failure count and require exactly `base_bad + 1`.
4. **I told the truth in a way that made `pause` unusable.** A repo with no
   remote made `gh pr list` fail → PR count UNKNOWN → `pause` refused. Correct by
   the letter and wrong in substance: a pull request lives on a remote and there
   is none, so zero is DERIVED. Two of my own tests caught it. Fixed by probing
   `git remote` first and labelling that zero with its derivation.
5. **`repin --json` returned 0 on a refusal.** Caught by its own test. (The whole
   subcommand is now deleted.)
6. **The uncommitted handoff log reported `+0 lines`.** `git diff --numstat` says
   nothing about a file git has never seen, and the log's first entry is
   untracked. Fixed to count the whole file in that case.
7. **I wrote `HEAD (1 behind the pin)` when HEAD was 1 commit AHEAD.** Caught by
   reading my own demo output.
8. **`_wrap` ate a literal.** It splits on whitespace, so the definition
   `occurrences of '    def test_'` printed as `' def test_'` — a definition
   silently altered, which is the exact sin "define what you count" exists to
   prevent. Definitions are now printed unwrapped, with a comment saying why.
9. **I let zsh eat a variable.** `git show $P:evals/records` — zsh read `:e` as a
   history modifier and produced `Not a valid object name vals/records`. My own
   brief warned me to quote every glob and never put a command in a variable; I
   put a REVISION in one. Cost: one wasted measurement round. Nothing in the
   shipped tool builds a shell string — every call is an argv list.
10. **I assumed the state file's shape from my brief.** The brief sketched
    `[authority] rule/ruling`; the real file carries `rule_source`,
    `accountable_hand`, `report_only`, `settled_case_*`, `in_doubt`,
    `charter_travels_in`, and the sibling renamed two of them mid-session. My
    first role renderer would have printed nothing. Fixed to render whatever keys
    are present in a fixed order AND to list unknown keys under "also, unread by
    this program" — which is what surfaced the rename to me at all.
11. **`World.gh` asked `gh` before it asked git.** Eleven tests shelled out to
    `gh auth status` on every run — slow, and fatal the moment the suite moved
    into a gate with no authenticated `gh`. The root cause was ordering, not the
    tests: a repository with no remote can have no pull request, and git alone
    settles that. Reordered to ask the two certain, local questions first. The
    suite went from 4.5 s to 1.44 s as a side effect.
12. **`--work` was short-circuited by its own default.** `main()` passed
    `DEFAULT_WORK` whenever `--work` was absent, so `World.work`'s resolution
    chain — which prefers `evidence/` — could never run and the kill roster was
    always read from the loose out-of-repo directory. Found only because I
    checked the NOTE line after adding the evidence fallback and it named the old
    path. Fixed to pass `None` and let the property resolve, with a comment
    saying why.
13. **I built `repin` and the whole claim architecture before being told the
    claims were going away.** It was a correct build of the brief I had and it is
    now 248 deleted lines. Its one lasting contribution is the measurement that
    proved the coordinator's case: 3 of 12 counts had already moved one commit
    past the pin.

---

## 10. Two things for the coordinator, outside my lane

1. **`pointers.rulings[2]` fails.** `session/STATE.toml` names
   `exchange/RULINGS_2026-09-05.md`, which is staged at
   `build/RULINGS_2026-09-05.md` and not yet in the repository. Either it lands
   in the same change as the state file, or the pointer is premature. `verify`
   will stay red until then, which is correct.
2. **The state file's `[authority]` block contradicts ruling 5.** It still reads
   `settled_case_harness = "codex"`, `settled_case_generalises = false`,
   `every_other_harness = "report-only until he says otherwise"`, while the
   sibling's own `harness/START_HERE.md` carries the generalised text — a session
   under his live command is the accountable hand whatever the tool. My tool
   prints that block verbatim and does not editorialise, so as it stands a
   resuming agent in Cursor reads "report-only" from the state file and the
   opposite from `START_HERE.md`. That contradiction belongs to the state file's
   maker.

---

## 11. The suite lives where the oracle discovers it

`tools/test_session.py` would have been collected by nothing.
`evals/statespec_shards.py` runs
`python3 -m unittest discover -s packages/spine/tests -t .`, so the suite is now
`packages/spine/tests/test_session_tool.py` and it is discovered automatically.
**`evals/statespec_shards.py` was read and never touched** — it is sealed, and it
needs no edit: `partition()` computes its shards from `discover()`'s own
traversal, so a new file joins a shard by existing. That is how
`test_crucible_boot.py` grew from 26 cases to 38.

**The discovery spelling, checked rather than assumed.** Line 140 of that file
reads `GLOB = "test*.py"`, and its comment at lines 134–137 says verbatim:
*"`test*.py`, NOT `test_*.py`. That is `unittest discover`'s OWN default pattern,
and the one-character gap `test_suite_integrity.py` was written about: a
`testfoo.py` is RUN by discovery and MISSED by the narrower spelling."*
`test_session_tool.py` matches both, so it is collected either way.

The import is computed from `__file__`, never hard-coded:

```python
_HERE  = os.path.dirname(os.path.abspath(__file__))       # <repo>/packages/spine/tests
_REPO  = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
_TOOLS = os.path.join(_REPO, "tools")
```

with a fallback to `_HERE` so the same file also runs standalone from the
campaign build directory before the landing. It prints which one it imported.

### The three constraints, demonstrated rather than asserted

I built a **fresh clone** at `/tmp/freshclone` — `tools/session.py`,
`packages/spine/tests/test_session_tool.py`, the three `__init__.py` files, a
`git init`, and **nothing else**: no `evidence/`, no `session/STATE.toml`, no
campaign directory — then made the tree dirty and ran the oracle's own command
with `gh` and `docker` off `PATH`.

**1 · No database, no container, no `SPINE_TEST_WORKER`.** The suite's entire
import list is `contextlib, io, json, os, shutil, subprocess, sys, tempfile,
unittest` plus `session`. `db_util`, `psycopg` and `corpus_harness` appear
nowhere except in the docstring sentence that says they appear nowhere. Nothing
starts a container; every git case builds a throwaway repo under
`tempfile.mkdtemp()` and removes it in `tearDown`.

**2 · No network and no `gh`.** This forced a real fix in the tool, not just in
the suite: `World.gh` used to call `gh auth status` before asking git anything,
so eleven tests shelled out to `gh` on every run. **The order is now
cheapest-and-most-certain first** — repo exists? then `git remote`? — and a clone
with no remote returns a DERIVED zero without touching `gh` at all. No test now
reaches `gh auth status` or `gh pr list`; the one case that exercises the
`gh`-missing branch hides `gh` from `shutil.which` first. Runs 1, 2 and 5 below
had no `gh` binary on `PATH` at all.

**3 · No dependence on the working directory or a clean tree.** Every path comes
from `__file__`; the runs below happen in a directory that is not my repository,
with a dirty tree, and the five cases that want the campaign's own repository or
state file **skip with their reason printed**.

### The five runs

```
RUN 1  fresh clone · `python3 -m unittest discover -s packages/spine/tests -t .`
       · gh and docker OFF PATH · dirty tree · Python 3.14.3
       Ran 50 tests in 1.419s — OK (skipped=4)

RUN 2  the same, Python 3.12.14
       Ran 50 tests in 1.433s — OK (skipped=4)

RUN 3  this machine, everything present, standalone, Python 3.14.3
       Ran 50 tests in 1.443s — OK

RUN 4  this machine, standalone, Python 3.12.14
       Ran 50 tests in 1.449s — OK

RUN 5  fresh clone AND LIBRATION_SESSION_REPO=/nope — nothing of mine reachable
       Ran 50 tests in 1.068s — OK (skipped=5)
```

Runs 1, 2 and 5 were executed with `-W error::ResourceWarning`, so a leaked file
handle would have failed the run rather than printing noise into the gate's log.
Fixing that was a real change: the suite reads through a `read()` helper that
closes, and every subcommand's stdout is swallowed by a `quiet()` context
manager — a test that prints its subject's whole output makes a 968-test log
unreadable.

The five skips in RUN 5, each with the reason it printed:

```
skipped 'the campaign repository is not on this machine'
skipped 'mirror_check.py is not on this machine'
skipped 'needs the real STATE.toml and tomllib (3.11+)'
skipped 'the real STATE.toml was not found'      (x2)
```

### Runtime — the disclosure

**1.44 s on this machine, 50 tests.** Against ~968 tests six ways parallel, that
is a real but small addition to one shard. Where it goes, measured per class:

| class | tests | seconds |
|---|---|---|
| `TestAgainstRealGit` | 8 | 0.985 |
| `TestNoCountIsAsserted` | 3 | 0.426 |
| `TestToml` | 7 | 0.016 |
| `TestDegradation` | 6 | 0.016 |
| `TestTargetedWrites` | 4 | 0.003 |
| `TestPieces` | 9 | 0.002 |
| `TestInFlight` | 10 | 0.000 |
| `TestWalls` | 3 | 0.000 |
| **total** | **50** | **~1.44** |

**98% of the time is `git` subprocess spawns** in the two classes that build
throwaway repositories — `git init`, `add`, `commit`, plus the tool's own
`rev-parse`/`status`/`diff` per case. There is no database, no container and no
network in any of it. It got 3× faster during this change (4.5 s → 1.44 s) purely
from the `gh`-ordering fix, which removed eleven `gh auth status` spawns. If a
shard budget needs it lower, the honest lever is a shared class-level fixture
repo instead of one per test; I did not do that because per-test isolation is
what makes the dirty-tree and detached-HEAD cases trustworthy.

---
