# KNOW — what a cloud agent can know of this campaign's state, and where the evidence stops

*One of four parallel inventories on the question "could the `platform` repository be
worked on by an agent in a cloud container". This one measures **state**: what a
resuming mind needs to know, whether a bare `git clone` carries it, and what it
silently gets wrong when it does not.*

**Everything below was driven.** No claim of any document about itself is repeated
here without a command beside it. Where my own script was the claim, it was wrong
once and the correction is recorded in §7.

- Repository: `/Users/deepankerseth/Work/Libration AI Platform`, `main` `3bf4f8a`,
  clean, 937 tracked files. Never edited, gated or committed.
- Scratch clones: `$HOME/.claude/jobs/b731f75e/tmp/{clone1,clone2,clone3,cloud}`.
- Nothing under `sheets/`, `exchange/founder-lane/`, any `DOSSIER`,
  `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs` was opened. Where those
  appear below it is by filename or by a count over names only.

---

## 1 · The table

**"Survives"** means: present and correct in a tree produced by
`git clone --branch main <url>` on a machine that has never seen this laptop.

| fact a resuming agent needs | where it lives | survives a bare clone | what it degrades to | command driven |
|---|---|---|---|---|
| tip, branch, tree state, ahead/behind | git objects | **yes, exact** | — | `python3 tools/session.py status` |
| the next action, and whose call it is | `session/STATE.toml` docket order | **yes, exact** | — | `python3 tools/session.py status` → `NEXT stamp · 0 · THE STAMP` |
| the 19 docket items and each status | `session/STATE.toml` | **yes** — but *stored*, a hand's claim, not a measurement | — | `python3 tools/session.py docket` → `19 items = 2 blocked + 15 ready + 2 waiting-on-founder` |
| the 11 things waiting on the founder | `session/STATE.toml` `[[founder_open]]` | **yes** — stored | — | `status` → `WAITS ON THE FOUNDER — 11 open` |
| 12 sealed paths / 2 phantom paths | measured against the tree | **yes, exact** | — | `python3 tools/session.py verify` (12 `SEALED` rows, 2 `ABSENT` rows) |
| the two pins (`CARD_SHA256`, `1_Vision.md` sha256) | measured from tracked files | **yes, exact** | — | `verify` → both `PASS PIN` |
| every headline count (937 tracked, 123 migrations, 33/45 banners, 121 records, 33 sheets, 38 freeze witnesses, 179 corpus cases, 97 worst-case cases) | measured live at HEAD via git plumbing | **yes, exact** — each row prints the command that made it | — | `status` → `MEASURED at HEAD 3bf4f8a` block |
| next migration number | `ls db/migrations` at HEAD | **yes, exact** | — | `status` → `next migration 0124` |
| **next free worker id** | derived over `evidence/briefs/`, floor stored in `STATE.toml` | **yes — and WRONG.** prints `266`; 266, 267 and 268 are spent | *nothing.* It prints as a fact with its driver | `status` → `next worker id 266`; see §4 |
| open pull requests / "is a landing in flight" | `gh pr list` → GitHub | **no** | `UNKNOWN`, and the reconciliation is declared `INCOMPLETE`. **Honest** | `GH_CONFIG_DIR=<empty> python3 tools/session.py status` |
| `pause` may be written at all | `gh pr list` | **no** | **refuses, exit 1, writes nothing** | `GH_CONFIG_DIR=<empty> python3 tools/session.py pause` |
| the last hand's note | `session/HANDOFF_LOG.md` | **yes** — one entry, naming `574902c`, one commit behind the tip | — | `git show main:session/HANDOFF_LOG.md \| grep -c '^## 20'` → `1` |
| the six recorded gate kills | `evidence/captures/` | **yes** | the *seventh* candidate needs `gh` → warned, not counted. **Honest** | `verify` → 6 `PASS KILL` rows + 1 `WARN` |
| `campaign.repo` = this laptop's path | `session/STATE.toml:25` | **yes**, and correctly treated as a note | **`WARN`, not `FAIL`; verify exits 0.** Correct for a cloud box | §5 |
| the campaign's doctrine, ceremony, laws, worked adjudications | `exchange/THE_HANDOFF.md` (122,727 bytes) | **yes** | — | `git show main:exchange/THE_HANDOFF.md \| wc -c` |
| eight harness adapters + the door | `START_HERE.md`, `session/harness/*.md` | **yes** — 9 adapter files | — | `ls session/harness/` |
| the three architecture suites still pass | code | **yes** — 142 OK, 6 OK, mirror 10/10 | — | `python3 -m unittest packages.spine.tests.{test_session_tool,test_door_files,test_adapter_sources}` |
| **the vault's content** (`~/Work/Libration Docs`) | outside, never reproduced | **no** | 263 unfollowable citations across 66 tracked files. Named as unfollowable in the two places it is load-bearing. **Honest** | §6 |
| **the landing machinery** (windows, banner drafts, fill scripts, staged packages) | `~/Work/libration-campaign/build/` | **no** | 79 of 320 files exist nowhere in the tree | §2 |
| **the COORD records after `3bf4f8a`** | `build/COORD-*.md` | **no** — 4 of 17 unlanded, all dated ≥ 2026-09-07 | *nothing.* No trace in the repo | §3 |
| **a landing staged but not yet opened** | `build/` only | **no** | `STATE.toml` says `in_flight = "none"` and the instrument agrees | §3 |
| the `pii-pin` maker + door reports | `build/`, **excluded by the repo's own guard** | **no**, permanently | named and priced in `evidence/makers/README.md` and as `founder_open` `pii-report-gap`. **Honest** | §4 |

---

## 2 · What exists only outside the repository

`~/Work/libration-campaign/build/` — **332 files = 12 `__pycache__` + 320 content files.**
Measured against `git ls-tree -r --name-only main`, by basename then byte-comparison:

| class | files | meaning |
|---|---:|---|
| byte-identical to a file at `main` | 241 | already landed; a clone loses nothing |
| a file of that basename is at `main`, **content differs** | 24 | the build copy is a newer draft or a stale one — a clone gets the landed version |
| **no file of that basename anywhere at `main`** | 55 | lost entirely |
| **total** | **320** | 241 + 24 + 55 = 320 |

The 55, grouped: **26** at build root · **23** `pii-pin/` · **2** `harness/` ·
**1** `exams/` · **1** `doors-cursor/` · **1** `doors-arch/` · **1** `cloud/`
(the last is a sibling inventory of this same sweep, written while I measured — the
directory is live).

The 24 that differ, grouped: **9** `harness/` · **6** `evidence/` (README files) ·
**4** build root · **2** `mirror/` · **2** `cursor-fix/` · **1** `arch/`.

**The exclusion is deliberate and the repository says so.** `evidence/MANIFEST.md`
line 9: the migration's source was *"`/Users/deepankerseth/Work/libration-campaign`
(216 files, 4,407,587 bytes, **excluding `build/`** and `.DS_Store`)"*. `build/` was
never in scope. So this is a stated boundary, not a leak — but the founder should
know what sits on the far side of it.

The rest of `~/Work/libration-campaign/` (outside `build/`) is almost entirely landed:
`briefs/` 45 files / 0 unlanded · `records-2026-09-03/` 68 / 0 · `doors/` 16 / 1 ·
`captures/` 76 / 25 · `handoff-sections/` 13 / 13 (the section drafts of
`THE_HANDOFF.md`, superseded by the assembled file).

**Three landed, executable scripts hardcode the external directory** —
`evidence/briefs/fill-banner-arch.py:17`, `free-tree-window-arch.sh:19`,
`free-tree-window-handoff.sh:5`, all `= "/Users/deepankerseth/Work/libration-campaign"`.
They **refuse loudly**: `test -d "$A" || { echo "REFUSE: the staged package $A is not
there"; exit 1; }`. `scripts/land.sh` references no path outside the repo. The one
window `STATE.toml` names as the pattern to copy —
`pointers.window_example_code = evidence/briefs/free-tree-window-freeze-remainder.sh` —
contains no external path at all. So the ceremony itself is portable; three archived
windows are not, and they say so.

---

## 3 · The handoff's own limit — driven, and it is live right now

The working tree adds nothing: `git status --porcelain -uall` is empty, and
`--ignored` shows only `__pycache__/`, `.env`, `.gstack/`, `web/dist`,
`web/node_modules`, `.claude/.oriented/`. **Between landings the delta is not in the
tree — it is in `build/`.**

**As I write this, a landing is fully staged and the repository does not know.** The
Cursor-adapter cure, produced today:

```
COORD-CURSOR_VERIFIED_2026-09-08.md   Sep 8 13:58   the three-arm control + the defect
doors-cursor/code-door-cursor-adapter.md  Sep 8 14:41   37,285 bytes, an independent door
cursor-fix/session/harness/cursor.md      Sep 8 14:29   the cure
cursor-fix/exchange/THE_HANDOFF.md        Sep 8 14:29   the cure
banner-cursor.txt / free-tree-window-cursor.sh  Sep 8 14:47   filled, ready to run
```

Meanwhile, in the repository: `git status` clean, `[in_flight] status = "none"`, and
`session.py status` prints `NEXT stamp · 0 · THE STAMP`. Every one of those is
literally true and the composite conclusion a reader draws — *nothing is in flight,
the next act is the stamp* — is false.

And the cure's subject is a defect a cloud agent would walk straight into:

```
$ git show main:session/harness/cursor.md | grep -ic trust
0
$ grep -ic trust build/cursor-fix/session/harness/cursor.md
9
```

The landed Cursor adapter gives a boot command that stalls on `⚠ Workspace Trust
Required` in exactly the situation a resume creates — a directory the tool has never
seen. Nothing at `main` records this: `git grep -in 'workspace trust' main` is empty.

**Four COORD records are unlanded, and all four are dated after `3bf4f8a` closed:**
`COORD-COLD_EXAM_PASS_2026-09-07`, `COORD-MERGED_136_2026-09-07`,
`COORD-ROUNDTRIP_CLAUDE_TO_CODEX_2026-09-07`, `COORD-CURSOR_VERIFIED_2026-09-08`.
The other 13 landed byte-identical into `evidence/makers/`. This is not a systemic
gap — it is precisely the residue of the period since the last landing, which is what
the banner's own hedge predicts.

`session/HANDOFF_LOG.md` holds **one** entry, dated 2026-09-07, naming commit
`574902c` — the *previous* tip. The architecture landing `3bf4f8a` has no entry of
its own. The instrument's own note explains why (`pause` writes the declaration and
does not commit; it rides the next landing), and `resume` in a dirty clone prints the
guard verbatim: *"a file that gets dirty because you edited the claim cannot be the
thing that confirms the claim."*

---

## 4 · Measured versus stored, and where it misleads

Classifying every row `status`/`docket`/`verify` print:

**Measured live from the tree — exact in any clone.** Tip, branch, tree, upstream;
both pins; all 12 sealed and 2 phantom path rows; all 11 `MEASURED at HEAD` counts,
each printing its own command; next migration; the mirror; the fill-marker rows; the
six `KILL` rows; every `pointers.*` and `docket[*].pointers[*]` path-exists row.

**Read from `STATE.toml` — a hand's claim, survives but is not verified by anything.**
The docket's order, titles, statuses and rulings; the 11 founder-open items; the
authority rules; `[in_flight]`; `resources.*`. The file is candid about this
(`[in_flight]`: *"That is the hand's own claim, so it is stored"*), but the
instrument does not label the rows as stored when it prints them.

**Unavailable, and honestly so.** Open PRs; the in-flight reconciliation, printed as
`IN FLIGHT: INCOMPLETE` with *"an incomplete reconciliation is NOT an agreement"*;
`pause`, which refuses; the 7th kill candidate, warned rather than counted; the
campaign working directory when absent — `--work /no/such/dir` prints
`next worker id UNKNOWN / no briefs directory at … — the ledger cannot be
re-derived here`, and drops the check count from 64 to 58 rather than passing rows
vacuously. A door (`evidence/doors/banner-door-handoff-cure.md:303`) had found the
old checker passing this row vacuously; `tools/session.py` has cured it.

**Where it silently misleads — one row.**

```
$ python3 tools/session.py status | grep -A2 'next worker'
  next worker id 266
    one past the highest SPINE_TEST_WORKER in any brief under …/evidence/briefs
    (6 occurrences, highest 265)
$ git show main:evidence/NEXT_FREE.md | grep 'next free'
**The next free id is 266.**
```

266 is not free. `build/pii-pin-report.md` — the maker's report for a pin that
**landed** in #136's predecessor — says at line 603: *"All runs on
`SPINE_TEST_WORKER=268`"*, and lines 803–847 show 267 and 268 driven, plus a round on
an unset variable (worker 0). Filenames corroborate: `drive_pii_266.py`,
`matrix_pii_266.py`, `measure_pii_266.py`, `matrix2_pii_268.py`. `git grep -nE
'SPINE_TEST_WORKER[^0-9]{0,6}(267|268)' main` returns nothing — **`main` has never
recorded 266–268 as spent.**

The reason is structural, not careless: that report is one of the two documents
`founder_open.pii-report-gap` says **cannot enter the repository**, because it quotes
the mutation fixtures the person-data guard exists to catch. `evidence/makers/README.md`
names them, prices the loss honestly, and says they sit *"on disk at
`~/Work/libration-campaign/build/`, outside version control"*. What the repository
does **not** carry is the one operational consequence: the worker-id ledger it
publishes is now three short.

`STATE.toml` knows the shape of the hole — *"the derivation is only a LOWER BOUND: it
sees ids written into surviving briefs, never one spent without one … a stale stored
id printed as a fact is exactly how two agents collide on one container"* — but that
hedge is a TOML comment. `session.py` never prints it. The consequence is not
cosmetic: `packages/spine/tests/db_util.py:49` is `_RM = ("docker", "rm", "-f", "-v")`
and `WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))`; two agents on one id
destroy each other's Postgres mid-run.

`NEXT_FREE.md` compounds it. Its own "re-derive rather than trust this file" command
greps `/Users/deepankerseth/Work/libration-campaign/briefs/`:

```
$ <the command as published, on this laptop>   → 265
$ <the same, with the path a cloud box has>    → (empty)
```

On this laptop it returns 265, one *below* the instrument's 266. On a cloud box it
returns nothing at all, silently, and a reader falls back to trusting the file.

---

## 5 · `STATE.toml:25` — the fail/warn split is correct

`session.py` lines ~1707–1737: the row asks *"does this NAME the repository being
verified"*, never *"does this path exist"*. Three branches, all driven.

| case | result | exit |
|---|---|---|
| same repo (`realpath` equal) | `PASS STATE campaign.repo names the repository being verified` | 0 |
| **present but different** — any second clone on this laptop | `FAIL … which EXISTS on this machine and is NOT the repository being verified … every fact below was read from the second` | **1** |
| **absent** — a cloud box | `WARN … not on this machine. That is EXPECTED anywhere but the machine the state file was written on` — and the row **disappears from the check set** | **0** |

Driven: `clone1` (present-but-different) → `63 of 64 checks hold; 1 FAILED`, exit 1.
`clone2` with the path rewritten to `/home/agent/work/…` → `63 of 63 checks hold; 0
FAILED`, exit 0. Full cloud simulation (`cloud`: GitHub remote, `GH_CONFIG_DIR` empty,
`campaign.repo` absent) → **`63 of 63 checks hold; 0 FAILED. 3 warnings, 1 note`,
exit 0.**

**The split is right for a cloud box**, and the comment above the line explains the
design in the campaign's own terms: a path-exists assertion *"reds on a fresh clone
on any other laptop, which is the whole point of this architecture"*.

One residue: the **denominator moves**, 64 → 63. The founder's record of the
architecture landing says *"`verify` 63 of 64 with the only FAIL the by-design
two-clones row"*. A cloud agent sees `63 of 63` and could read a check as having gone
missing. Harmless, but it is a number whose split changes with the machine.

Separately, `STATE.toml` line 266 (`docket.land-heartbeat.what`) still says *"asserted
BY NAME by `exchange/tools/session.py`"* — a path that has never existed
(`git ls-tree -r main -- exchange/tools/` is empty). `evidence/doors/arch-door-cures.md:641`
found this and it is **uncured at `3bf4f8a`**; `verify` structurally cannot catch it,
because path rows come from `pointers.*`, never from `what = "…"` prose. It routes
obviously to `tools/session.py`, so the cost is a reader's minute.

---

## 6 · The vault — cited 263 times, followable zero times

`git grep -o -E '(1_Truth|2_Strategy)/…' main` → **263 occurrences across 66 tracked
files**. Heaviest: `3_Engineering.md` 57, `crucible/BOOK_II_THE_RATIFIED_DESIGN.md`
49, `GROUNDWORK.md` 15, `sheets/VAULT_CURES_SHEET_Q12.md` 14 (name only),
`fix_plan.md` 13, `DECISIONS.md` 12. `git grep -l "Libration Docs" main` → 32 files,
53 hits. **None is followable in a cloud container**, and the vault's content is
never reproduced — by design (the reproduction wall).

They are of three kinds:

1. **Prose citations** — most of the 263. A reader loses the authority behind a rule
   but keeps the rule. Example: `test_section22_seal.py` cites the founder's four
   rulings at `1_Truth/decisions/2026-08-19-…md` (vault `f17bd89`). The pin still
   runs; only its provenance is unreachable.
2. **Load-bearing, and honest about it.** `evals/check_record.py:189` classes a vault
   cite as `VAULT_CITE`, not `MISSING_FILE`, with the reason in the code: *"Classing
   it MISSING_FILE would be this instrument's own false zero — out of index is not out
   of existence."* `test_section22_seal.py` declares T6 absent-on-purpose because its
   subject lives in the vault, and refuses to ship a skip: *"a skip that always skips
   is the silent pass this whole repair exists to kill."*
3. **The boot hook, which degrades by design.**
   `.claude/hooks/libration-initiate.sh:11` sets `VAULT="$HOME/Work/Libration Docs"`
   and, when it is unreachable, prints TRAVELING mode: *"vault unreachable, the law
   travels with this repo … read `./1_Vision.md` … then `./3_Engineering.md` … **This
   is a complete lawful basis for the work; what is held close does not travel and is
   not needed.**"* Both travelling files are tracked (23,385 and 258,217 bytes) and
   `1_Vision.md` is pinned by sha256 in `verify`.

**Concretely lost in a cloud container:** the ability to verify any founder ruling
against its primary record; T6's teeth (a vault pre-commit hook, `1_Truth/hooks/
test-refresh-proposal.sh`); and the 23 vault-audit and decision files cited by name.
**Not lost:** any rule, pin, guard or law — every one travels, and the two instruments
that touch the vault name the gap rather than reporting a zero.

---

## 7 · One correction to my own measurement

My first COORD sweep used `git ls-tree … | grep -F "/$b$"`. `grep -F` treats `$`
literally, so the pattern never matched and the check reported all 17 COORD files
absent from `main`. The awk-based sweep was right: **13 landed byte-identical into
`evidence/makers/`, 4 did not.** The figure in §3 is the corrected one. Recording it
because a count I wrote the script for needs a door like any other finding.

---

## 8 · The answer

### How far "the repository alone carries the state" reaches

**It reaches exactly to the last merge commit, and no further.** Everything that was
true at `3bf4f8a` is in the clone and is re-measurable there — the tip, the docket,
the 11 founder waits, the sealed paths, the pins, every headline count with its
driver, the doctrine, the ceremony, nine adapters, and 142 + 6 passing tests. That is
a genuinely portable resume and it is better than the claim made for it, because it
degrades loudly nearly everywhere it degrades at all.

**The boundary is the merge, not the machine.** Nothing in the clone is
laptop-shaped: the one absolute path in the state file is correctly treated as a note
and warns rather than fails; the vault's absence turns the boot hook to TRAVELING mode
with a written statement that the travelling pair is sufficient; the two instruments
that cite the vault refuse to report a false zero. A cloud container is not a lesser
machine for this repository. **The gap is time**: work done after a landing closes
lives in `~/Work/libration-campaign/build/` until the next landing sweeps it in, and
a clone cannot see one hour of it.

### What a cloud agent would know

Its tip and tree; the next action and whose call it is; all 19 docket items with
statuses and the ruling behind each; the 11 open founder questions in full; the 12
sealed paths and 2 phantoms; both pins; 11 measured counts each with the command that
made it; the last hand's note; the campaign's doctrine, laws, ceremony and worked
adjudications; its own harness's adapter. `verify` returns **63 of 63, exit 0**.

### What it would know it does not know — honest degradation

Whether a pull request is open (`UNKNOWN`, and the in-flight reconciliation is stamped
`INCOMPLETE` with *"an incomplete reconciliation is NOT an agreement"*); therefore
whether it may `pause` at all — the tool **refuses and writes nothing**; whether a
seventh gate kill exists; the vault's content, wherever it is load-bearing; and — if
the working directory is ever pointed elsewhere — the worker-id ledger, which goes
`UNKNOWN` with its reason rather than passing vacuously. It would also be told, in
`evidence/makers/README.md`, precisely which two documents are missing and why.

### What it would get wrong without noticing — the category that matters

1. **The worker id. The worst case.** `status` prints `next worker id 266` with its
   driver beside it; `evidence/NEXT_FREE.md` prints *"The next free id is 266."* **266,
   267 and 268 are spent**, on a pin that landed, and the only record of it is a maker's
   report the repository's own person-data guard makes unlandable. A cloud agent
   dispatching its first maker on 266 hands it a container another run already used;
   `db_util.py`'s `docker rm -f -v` does the rest. This is the campaign's own named
   failure mode, produced by its own honest guard, and the ledger it publishes is three
   short with nothing anywhere in the tree to contradict it. The hedge that would save
   it (*"the derivation is only a LOWER BOUND"*) is a TOML comment the instrument never
   prints, and `NEXT_FREE.md`'s "re-derive rather than trust this file" command greps a
   directory a clone does not have — returning empty, silently.

2. **"Nothing is in flight."** Right now `[in_flight] = "none"`, the tree is clean, and
   `status` says the next act is the stamp — while a doored, banner-filled, window-ready
   Cursor-adapter landing sits in `build/`. Each printed fact is true; the conclusion is
   false. The instrument cannot see it, because `[in_flight]` is a hand's declaration and
   the hand that would update it is working outside the tree.

3. **A known adapter defect, invisible.** `session/harness/cursor.md` at `main` contains
   zero occurrences of "trust"; its boot command stalls on Cursor's workspace-trust prompt
   in exactly the fresh-checkout situation a cloud resume creates. The cure exists, is
   doored, and is not in the repository. A Cursor-based cloud agent hits a wall the
   campaign already documented somewhere it cannot read.

4. **An unwitnessed provenance claim, read as sound.** `evidence/doors/README.md` states
   *"each dispatched with its output path"* about five door files. `build/COORD-MERGED_136_2026-09-07.md`
   records that exact sentence as **F2 — unwitnessed by any landed artifact**, together with
   F1 (the provenance refusal's glob is `.md`-only, so a non-`.md` report lands undeclared).
   The claim travels; the flag against it does not.

The pattern in all four: **the repository is excellent at carrying what it measures and
honest about what it cannot measure — and blind to what a hand knows but has not yet
landed.** Every wrong-without-noticing case is a hand's knowledge stranded outside the
tree, not a defect in the instrument. The cure is the same in each: the thing a hand
learns between landings must reach `main` before the hand's session ends, or it does not
exist for the next mind.

### The one-sentence boundary

*The repository alone carries the state exactly as of the last merge commit — every
measured fact is exact in a cloud clone and every unmeasurable one degrades loudly —
but nothing a hand learned since that merge is in it, and the repository cannot tell
you that anything is missing.*
