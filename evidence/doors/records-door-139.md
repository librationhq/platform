# RECORDS DOOR — pull request #139

Independent records door. I made none of this. Every number below I derived
myself from the repository, the GitHub API, the capture and the carried report;
where I quote a stated figure I say so and give my own re-derivation beside it.

- Repository: `/Users/deepankerseth/Work/Libration AI Platform`
- PR: 139 — `door-the-records-door-runs-in-ci-and-posts-as-libration-door` → `main`
- Base: `00864bf6b05cea62e7f317af1b4c13fdebf45959`
- Head (`gh pr view --json headRefOid`): `78798a30ff696234465615496b6978dd32a0153f`
- Local `git rev-parse HEAD`: `78798a30ff696234465615496b6978dd32a0153f` — **equal**, so
  the local checkout and the PR are the same commit and `git show`/`git diff`
  evidence below is evidence about the PR.
- Working tree at the time of this door: `git status --porcelain` **empty**.
- Mandate: §4.7 of `exchange/THE_HANDOFF.md`, read from the file (lines 1113-1131).

---

## §4.7.1 — SHAPE

`git diff --name-status 00864bf..HEAD` (identical to `gh pr diff 139 --name-only`):

```
A	.github/workflows/door.yml
M	evidence/doors/README.md
A	evidence/doors/code-door-door-identity.md
M	fix_plan.md
A	packages/spine/tests/test_door_verdict.py
M	session/HANDOFF_LOG.md
A	tools/door.py
```

Count = **7**. Four added / three modified. This matches the expected shape:
three new code files (`tools/door.py`, `.github/workflows/door.yml`,
`packages/spine/tests/test_door_verdict.py`), one new door report
(`evidence/doors/code-door-door-identity.md`), three edited (`fix_plan.md`,
`session/HANDOFF_LOG.md`, `evidence/doors/README.md`). Nothing else is touched.

`git diff --numstat 00864bf..HEAD`:

```
171	0	.github/workflows/door.yml
5	5	evidence/doors/README.md
2026	0	evidence/doors/code-door-door-identity.md
108	0	fix_plan.md
367	0	packages/spine/tests/test_door_verdict.py
28	0	session/HANDOFF_LOG.md
320	0	tools/door.py
```

`fix_plan.md`: 108 insertions, **0 deletions** — consistent with append-only;
the line-survival check follows.

### fix_plan.md is append-only

`diff base head` produces exactly one hunk, `17a18,125`, and **zero `<` lines**
(control: `diff base /dev/null | grep -c '^<'` = 19844, so my instrument does
count deletions when there are any). Base = 19,844 lines, head = 19,952 lines;
19952 − 19844 = 108, matching the numstat. Every base line therefore survives,
in order.

### One blockquote directly under `## Now`

- head line 17: `## Now (top unchecked item = next pass's work)` (unchanged from base)
- head line 18: blank
- head lines 19-124: the new banner — I checked every line in 19..124 with
  `awk '$0 !~ /^>/'` and **no line in that range fails to start with `>`**, so it
  is one contiguous blockquote, not two.
- head line 125: blank; head line 126: blank; head line 127: the previous
  (2026-09-08) banner. Two blank lines between banners matches the file's
  existing convention at base line 161.

**§4.7.1 shape: PASS.**

### evidence/doors/README.md regeneration

I re-derived the census from the tree, not from the file:

- `git ls-tree -r --name-only HEAD -- evidence/doors/ | grep -v README.md | wc -l`
  = **34**; the same at `00864bf` = **33**. The README's `33` → `34` is correct,
  and its date moves `2026-09-08` → `2026-09-09` (today).
- Kind table, parsed programmatically and cross-checked against the actual
  filenames: records 10 / banner 13 / code 4 / cold exams 4 / architecture 3.
  Stated count equals listed names for **every** row (5 of 5). Sum = 34.
  Union of listed names = 34 distinct, **zero duplicates**, **zero listed-but-absent**,
  **zero present-but-unlisted** — the table is exhaustive over the directory.
  Only the code-doors row changes (3 → 4, gaining `code-door-door-identity`),
  and the arithmetic line changes `10 + 13 + 3 + 4 + 3 = 33` → `10 + 13 + 4 + 4 + 3 = 34`.
  I evaluated the new sum: 10+13+4+4+3 = **34**. Correct.
- Provenance split, re-derived from the paragraph and counted: **7** door-written
  + **10** coordinator (I counted the ten backticked names in that clause: exactly
  10) + **17** unestablished = **34**. Base was 6 + 10 + 17 = 33. The +1 is the
  new `code-door-door-identity`, moved into the door-written group.
- The third group's wording also changes: base read "16 landed by earlier
  landings, and 1 added by this landing but produced in an earlier session
  (`code-door-cursor-adapter`)"; head reads "17 were landed by earlier landings".
  That is now true — `code-door-cursor-adapter` was landed by the *previous*
  landing, which is an earlier landing relative to this one. Correct update,
  not a loss of a caveat.
- Trailing "**34** lines, one per door file — the same 34 the table above names
  across its 5 kinds": 5 kinds is the table's row count (5). Correct.

**README regeneration: PASS.**

---

## §4.7.2 — THE DOORED FILES ARE THE DOORED BYTES

I computed sha256 over the blobs at the landed commit (`git show HEAD:<path> | shasum -a 256`),
and separately over the worktree files. Both agree:

```
8f514f93f4fd481efb563f0b62ba422856568f6900739f44e92af105f8a607c6  tools/door.py
35aaef81f9ce06f728269d0941f4a35a300aa4bce242d686ab74b5c0500151dc  .github/workflows/door.yml
f200538a08379c0c5919e1dc410df2ba9de08f1292897b173346a25ab2f1238e  packages/spine/tests/test_door_verdict.py
```

The carried report's `# ROUND 6` section, "THE PACKAGE — four files, disclosed in
full this time, and measured", states the **full 64-hex** sha256 of each of those
three files. I compared character by character: **all three are exact, full-length
matches**, not merely matching prefixes. (Prefixes `8f514f93f4fd`, `35aaef81f9ce`,
`f200538a0837` are the same three.)

The report also states line counts beside them — `320`, `171`, `367`. `git diff
--numstat` for the three added files gives 320, 171, 367 added lines respectively,
and since all three are new files with no deletions those are the file line counts.
**Agree.**

### The carried report itself

- `git show HEAD:evidence/doors/code-door-door-identity.md` vs
  `/Users/deepankerseth/Work/libration-campaign/build/identity/doors/code-door-door-identity.md`:
  `cmp` returns **IDENTICAL, byte for byte**; both sha256
  `f59e209ca174682e460e8514bcd130f28369c8c187104a634dba8b20e3c82f61`,
  both 117,008 bytes, 2,026 lines. (Non-empty proven by byte count, not by name.)
- Contains `# ROUND 6`: yes — `grep -n '^# ROUND'` returns rounds 2, 3, 4, 5, 6 at
  lines 666, 1122, 1435, 1713, 1872. There is no `# ROUND 1` heading; the file
  opens with round 1's material before the first `# ROUND` marker. Not a defect —
  the requirement is `# ROUND 6`, and it is present.
- Ends `SAFE`: the last line is exactly `SAFE\n` (`tail -1 | od -c` shows
  `S A F E \n` and nothing else).

The report itself sets out, in its own words, the four conditions the carried copy
must satisfy at landing time: byte-identical by `cmp`, contains `# ROUND 6`, ends
with the single line `SAFE`, and names the three code shas. **I checked all four
independently and all four hold.**

The report's line 10 of that block states a sha for itself (`9ebbb94d…`, 1,867
lines) — that is its state at the *end of round 5*, and the report says so
explicitly and explains why a report can never state its own final hash. It is a
historical statement, not a false claim about the landed bytes. Not a defect.

**§4.7.2: PASS.**

---

## §4.7.3 — ATTRIBUTIONS AND BANNER FACTS

I extracted the banner wrap-safe: `sed -n '19,124p' fix_plan.md | sed -E 's/^[[:space:]]*> ?//'`
→ 106 lines, 7,116 bytes (non-empty proven by byte count). All matching below is
done on the joined text with markdown emphasis normalised on both sides.

### The one attribution to a door: the two advisories

Banner: "The code door's report carried beside this landing names two places where
that witness is still thin — the full-diff call's range and the range the brief
cites in prose — both of which would refuse a clean landing rather than clear a
dirty one; neither is cured here, and the report says why it did not hold on them."

Against `evidence/doors/code-door-door-identity.md`, the carried report's own text:

- Report line 1512 heading: "**R4-1. ADVISORY — the full `git diff` call's range is
  the one of the three that has no witness**". Banner's "the full-diff call's
  range" — **matches**.
- Report line 1566 heading: "**R4-2. ADVISORY — the alias `rng` feeds the brief's
  prose and is unwitnessed**". Banner's "the range the brief cites in prose" —
  **matches** (`rng` is set at `door.py` `build_brief` and used only in the user
  turn's prose `` `git diff {rng}` in full ``; I confirmed both by reading the file).
- "both of which would refuse a clean landing rather than clear a dirty one" —
  report on R4-1: "that regression would be over-inclusive — **a false REFUSED,
  never a false APPROVE**"; on R4-2: "a false REFUSED, **again never a false
  APPROVE**". Report's round-6 accounting: "both in the false-REFUSED direction".
  **Matches, and is the report's own words.**
- "neither is cured here" — report round 6: "Open advisories, **unchanged and still
  advisory**". **Matches.** I also confirmed independently that no cure landed:
  the test still carries `assertNotIn("D\tother.txt", brief, ...)` and no
  `deleted file mode` assertion, and `door.py` still keeps the `rng` alias.
- "the report says why it did not hold on them" — the report carries a subheading
  in R4-1 literally titled "**Why advisory and not blocking**", and gives the
  reason for R4-2 in the same terms. **Matches.**
- "two places where that witness is still thin" — the count is **2**, and I
  re-derived it: the report's round-4 battery names exactly two surviving mutants,
  "**23 killed, 2 survive** (R4-1, R4-2)", and its round-6 accounting names exactly
  two open advisories, R4-1 and R4-2. **2 is correct.**

**The attribution is accurate and is copied from the door's own text.**

### Attribution to the banner door

Per the campaign's structural fact — a landing cannot carry the report of the door
that clears it — the banner door's report is not in this diff, and I confirmed the
banner does **not** cite it: grepping the flattened banner (7,116 bytes; positive
control `door` = 23 hits) for `banner door` / `banner-door`, any case, returns
**0** matches. The only door the banner names is "the code door", and it occurs
exactly **2** times — I first wrote "three" from memory and my own count refuted
me: (1) the two-advisories sentence, (2) "The code door's report on this package
lands beside it under `evidence/doors/`, written by that door to the path it was
dispatched with." Nothing in the banner attributes anything to a door whose report
is not carried.

### THE NEW WORKFLOW ON THIS VERY PR — measured, not assumed

`gh api repos/librationhq/platform/commits/78798a30…/check-runs` returns **ten**
check runs, every one `completed|success`:

```
AI code review (advisory)      console witnesses (vitest)   shard 1..6 of 6
success-condition (the oracle) the door (libration-door)
```

The tenth is `the door (libration-door)`, check-run id 102411559081, workflow run
34334793796, event `pull_request`, headSha `78798a30ff696234465615496b6978dd32a0153f`
(the PR's own head), `success`, 5 seconds.

Its twelve job steps, read from the API:

```
 1. Set up job                                      success
 2. Say so when the door is not yet configured      success   <- the only judging-time step that ran
 3. Run actions/checkout@v4                         SKIPPED
 4. Run actions/setup-python@v5                     SKIPPED
 5. Install toolchain                               SKIPPED
 6. Write the pull request body for the brief       SKIPPED
 7. Judge                                           SKIPPED
 8. Keep the transcript and the report …            SKIPPED
 9. Mint the door's token                           SKIPPED
10. Post the verdict as the door's review           SKIPPED
11. The job is green only on SAFE                   SKIPPED
12. Complete job                                    success
```

**Nine judging steps skipped, the job green, no verdict** — exactly what the
banner and the workflow header claim ("every judging step is skipped — the one
step that runs says so — and the job is green with no verdict").

`gh api repos/librationhq/platform/pulls/139/reviews` returns `[]` — **2 bytes,
the empty JSON array**. The door posted **no review**. Confirmed.

Branch protection, read live: `enforce_admins.enabled` = **true**;
`required_pull_request_reviews` = **null** (absent); required contexts =
`["success-condition (the oracle)"]` only. So the banner's "Branch protection is
not changed here" is true of the server as well as of the diff, and its
"`enforce_admins` is true and the repository has one collaborator" is true —
`gh api repos/librationhq/platform/collaborators` returns exactly one row,
`DeepankerSeth|admin`.

---

## §4.7.4 — COMMIT = PR

- **Subject ≡ title, byte-for-byte.** `git log -1 --format=%s` and
  `gh pr view 139 --json title -q .title` written to files and `cmp`'d: identical,
  **146 bytes each**.
  `door: the records door runs in CI and posts as libration-door — the judging half of the door identity, silent until the founder's secrets exist`
- **Bodies.** `git log -1 --format=%b` = 3,296 bytes / 49 lines;
  `gh pr view --json body` = 3,297 bytes / 50 lines. `diff` reports exactly one
  difference, `49a50 > ` — the PR body carries **one extra trailing blank line**
  and nothing else. Both bodies carry the same two trailers
  (`Co-Authored-By: Claude Fable 5.1 …` and `Claude-Session: …`). Equal modulo
  trailers and a trailing newline. **PASS.**

---

## §4.7.5 (part) — THE APPENDED LOG ENTRY

`session/HANDOFF_LOG.md`: `diff` gives one hunk `70a71,98`, **zero deletions**,
`## ` heading count 2 → 3 — exactly **one appended entry**, as required.
The file's own header says: *"Append-only … Never edit an entry; a correction is a
new entry pointing back at the one it corrects"* and *"Every line of an entry is
measured at the moment it is written."*

---

# GROUNDS

## GROUND 1 — BLOCKING. `session/HANDOFF_LOG.md`, the new entry: "the one decision" contradicts the file it describes and the rest of this landing.

**The exact claim** (read wrap-safe: the entry's lines joined before matching):

> `test_door_verdict.py` witnesses **the one decision the program makes itself**.

**The measurements contradicting it**, all four from this same commit:

1. `packages/spine/tests/test_door_verdict.py`, its own opening docstring:
   *"`tools/door.py` makes **THREE** decisions of its own, counted by a code door
   after an earlier version of this docstring said two: reading the model's last
   line (`parse_verdict`), mapping what it read to an exit code (`exit_code`),
   and — the one that was unwitnessed — what `main()` does when the reading is
   `None`."*
2. The banner in `fix_plan.md`: *"Then it makes the decisions that are its own —
   **three**, and the witness counts them"*.
3. The banner again: *"`test_door_verdict.py` drives **the three decisions** the
   program makes itself"*.
4. The commit body / PR body: *"The witness test drives **the three decisions**
   the program makes itself"*.

The test's three decision-witnessing classes are on the file: `VerdictIsTheLastLineExactly`
(`parse_verdict`), `TheExitMapIsTheProgramsOwn` (`exit_code`), and
`TheRealReplyPathThroughAFakeSeam` (what `main()` does with the reading). I count
**three**, from the artifact.

**Why this blocks.** `session/HANDOFF_LOG.md` is append-only by its own law —
*"Never edit an entry"* — so this is a permanent line, and the file additionally
requires that *"Every line of an entry is measured at the moment it is written."*
The count is not measured; it is wrong. It is also the **same number the code
door already had to correct once** in this very docstring (two → three), now
re-introduced as one in the record that outlives the code. §4.7.3's standard is
that every count stands against its evidence; this one is refuted by its own
subject.

I considered the charitable reading — that "the one decision" compresses "the one
decision that was previously unwitnessed" (the docstring's phrase "the one that
was unwitnessed"). The sentence as written does not say that: the relative clause
is "the program makes itself", so it asserts the program makes one decision
itself. Three other sentences in the same commit say three. Whichever was meant,
the landed line is false and unfixable in place.

## GROUND 2 — BLOCKING. "every step skipped" is false; one step runs, by design — in the commit body, the PR body and the append-only log entry.

**The exact claims:**

- Commit body / PR body: *"the workflow is SILENT until they exist — **every step
  skipped**, the job green with no verdict"*.
- `session/HANDOFF_LOG.md` entry: *"The workflow is silent — **every step
  skipped**, the job green with no verdict — until the founder's three repository
  secrets exist"*.

**The measurement.** The workflow ran on this very pull request (run 34334793796,
check-run 102411559081). Enumerating the whole population of steps from
`gh api …/actions/runs/34334793796/jobs`:

```
 1. Set up job                                   success   (GitHub's own)
 2. Say so when the door is not yet configured   success   <- AUTHORED, and it RAN
 3-11. checkout, setup-python, install, pr-body,
       Judge, artifact, token, post review, gate SKIPPED   (9 authored steps)
12. Complete job                                 success   (GitHub's own)
```

**10 authored steps; 9 skipped, 1 ran.** "Every step skipped" is a universal that
fails on a population of ten with one counterexample — and the counterexample is
not an accident, it is the step whose entire purpose is to run and say the door is
unconfigured.

**The landing's own better sentences prove the qualifier was known and dropped.**
`.github/workflows/door.yml`'s header states it correctly: *"every **judging**
step is skipped — the one step that runs says so — and the job is green with no
verdict."* The banner states it correctly too: *"every step is **conditioned on
it**, and the job is green with no verdict"* (which I verified: all 10 authored
steps carry an `if:` on `DOOR_CONFIGURED`). The commit body and the log entry
dropped the word that made it true.

One of the two places is `session/HANDOFF_LOG.md`, which cannot be edited.

---

## §4.7.5 — NOTHING OF THE FOUNDER'S

- **The marks.** The whole diff has **5** `-` lines (1,814 bytes; the five
  regenerated `evidence/doors/README.md` lines and nothing else). `⌁` on a `-`
  line: **0**. `⚑` on a `-` line: **0**. Marks anywhere in the diff at all: **0**.
  *Control that my instrument sees these characters:* `git grep -c '⌁' 00864bf --
  sheets/` returns 4 hits per file across the sheets — so a zero here is a real
  zero, not a broken grep.
- **The sealed set and the lanes.** I `test -e`'d each of the twelve §22-sealed
  paths named in my mandate: **all twelve exist**, and **all twelve are absent
  from `git diff --name-only`**. `sheets/` and `exchange/founder-lane/` both exist
  and **neither appears in the diff** (0 paths). No blank is filled — nothing in
  the diff touches a founder-authored document at all.
- **Credentials and person-data — the FACT, never the value.** Over the 3,025
  added lines (175,175 bytes):
  - Email-shaped strings: **7 occurrences, one distinct address, `door@example.edu`**
    — the fictional address the mandate expects, used as `git config user.email`
    in the witness's throwaway repositories. Nothing else email-shaped.
  - `ghp_`, `github_pat_`, `AKIA…`, `xox[baprs]-`, JWT-shaped, and
    `-----BEGIN … PRIVATE KEY-----`: **0 matches each**.
  - `sk-ant-` shaped: **2 matches, both in `evidence/doors/code-door-door-identity.md`**.
    Both tokens are **15 characters** total with an all-alphabetic suffix; a live
    Anthropic key runs to ~100 characters, and the count of matches at length ≥ 40
    is **0**. These are the code door's own documented negative-control sentinel,
    which its round-6 methodological note names and warns will contaminate future
    scans of `evidence/doors/`. **Not a credential.** I do not reproduce the value.
  - One assignment matching an `api_key = "…"` shape: `packages/spine/tests/test_door_verdict.py`,
    a self-describing placeholder handed to the **fake** seam that never reaches a
    socket. **Not a credential.** I do not reproduce the value.

**§4.7.5: PASS.**

---

## §4.7.6 — THE CAPTURE

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-door.txt` —
468 lines, 52,794 bytes.

- **One run.** The step markers appear once each and in ascending order:
  `-- 1`, `-- 2`, `-- 3`, `-- 3b`, `-- 4`, `-- 4b`, `-- 5`, `-- 6`. One
  `== land: THE LANDING CONTROL (MX-06) ==` header at line 1; one
  `== land: PULL REQUEST OPENED …` at the end. No second run concatenated.
- **`RESULT: GREEN`** — line 439, **exactly one occurrence**.
- **`BINDING HOLDS`** — lines 13 and 440, **exactly twice** (before and after
  verification), each reading "working tree ≡ index, except the 0 declared held
  path(s)".
- **`pull/139`** — line 456,
  `https://github.com/librationhq/platform/pull/139`.
- **Index tree = commit tree.** Capture line 17: `-- 4 · verifying · index tree
  8a525f5119ab171daee3e32ccded0e004ba0c62f`. `git rev-parse 'HEAD^{tree}'` =
  `8a525f5119ab171daee3e32ccded0e004ba0c62f`. **EQUAL.** Line 441 also records
  "index tree unchanged" across verification.
- **Cross-checks against the diff.** The capture stages **7** paths, and they are
  the same 7 the diff shows. Its commit line reads `7 files changed, 3025
  insertions(+), 5 deletions(-)`; I summed my own numstat — 171+5+2026+108+367+28+320
  = **3,025** insertions and **5** deletions. **Agree.** Tip at open: `00864bf`.
  Commit: `78798a3`.

**§4.7.6: PASS.**

---

## THE UNIVERSALS, ENUMERATED

I extracted every `every / all / none / nothing / only / never / no / any /
always / each / exactly` from the flattened banner (**37**), the flattened commit
body (**12**) and the flattened log entry (**8**) — 57 in all — and drove the ones
that assert something countable. The ones that matter, with my own count of the
population:

| # | claim | population | measurement | verdict |
|---|---|---|---|---|
| B1 | "**7 paths in all**" | the diff | 7 paths | TRUE |
| B7 | "runs on **every** pull request that is not a draft" | `on:` types + `if:` | `[opened, synchronize, reopened, ready_for_review]` + `draft == false`; it ran on this PR | TRUE |
| B9 | "**Every** untrusted value enters through `env:` and a file" | untrusted inputs used | PR body → `env` → `pr-body.txt` ✓; `base.sha`/`head.sha` → `env` only, no file | see A1 |
| B10 | "**no** `run:` line interpolates `github.event` directly" | 15 `${{ }}` sites | all 15 are in `concurrency`, job `env`, step `env` or `with`; **0 inside any `run:` body** | TRUE |
| B12 | "**every** step is conditioned on it" | 10 authored steps | 10 of 10 carry `if: … DOOR_CONFIGURED …` | TRUE |
| B15 | "this job posts **nothing** without the secrets" | the live run | `pulls/139/reviews` = `[]` | TRUE |
| B18-22 | "22 tests, **no** database, **no** container, **no** network, **no** key" | the suite | ran it: 22 tests, OK, 4.5 s, with `ANTHROPIC_API_KEY` unset; fake seam in `sys.modules`, no socket, no `SPINE_TEST_WORKER` | TRUE |
| B23 | "the exit map is imported from `door.py`, **never** retyped in the test" | the test file | imported via `self.door.EXIT` / `exit_code` / `COULD_NOT_JUDGE`; a dict literal also appears once as the pin assertion | see A2 |
| B24 | "**Each** strictness fails when removed" | the listed strictnesses | I mutated 7 of them myself; **all 7 killed** (see the battery below) | TRUE as scoped; see A3 |
| B31 | "is exit 2, **never** exit 1" | the 8 driven failure tests | every one asserts `returncode == 2`; none asserts 1 | TRUE |
| B32 | "ten such failure sites, the test drives eight and names the two it does not" | `door.py` | I counted the `CouldNotJudge` funnels myself: **exactly 10** (git non-zero; rubric unreadable; rubric heading absent; absent commit; over cap; no key; seam import; call raises; `main` catch-all; last line no verdict). The docstring names the same ten, drives eight, and names the two it does not (unreadable rubric file, import failure) — which I confirmed are undriven | TRUE |
| B34 | "**No** path in §22's sealed set" | 12 named sealed paths | 12 exist, 12 untouched | TRUE |
| B35 | "`ai-review` … calls **nothing**" | that job's steps | one `run:` of three `echo` lines and a "wire your reviewer agent here" comment | TRUE |
| B36 | "the same **five** pinned packages `ai-code-gates.yml` does" | both install blocks | `cmp` of `door.yml:86-88` against `ai-code-gates.yml:60-62`: **byte-identical**; 5 pinned specs | TRUE |
| B37 | "**Nothing** under `sheets/` or the founder's lanes" | the diff | 0 paths | TRUE |
| C7 | commit body: "**every** step skipped" | 10 authored steps | **9 skipped, 1 ran** | **FALSE — GROUND 2** |
| C11 | "Not touched: **any** path in §22's sealed set" | 12 paths | 12 untouched | TRUE |
| L2 | log entry: "**every** step skipped" | 10 authored steps | **9 skipped, 1 ran** | **FALSE — GROUND 2** |
| L6 | "**No** landed door report is edited" | the diff | one door report added, zero edited (`README.md` is not a door report) | TRUE |

### My own mutation battery — because "each strictness fails when removed" is a claim, not a fact

I copied `tools/door.py` and `test_door_verdict.py` into `/tmp/mut` (I did **not**
edit the repository) and mutated one line at a time, each with an anchor-count
assertion so an unapplied mutation cannot pass as a survivor.

*Instrument disconfirmed first:* my initial `parse_verdict` anchor matched **two**
sites, the mutation was refused, and the suite came back **GREEN** — which would
have read as a survivor had I not asserted the anchor count. Re-run with a unique
anchor it was killed. Control: unmutated → GREEN (22 tests, OK).

```
M-a'  parse_verdict defaults to SAFE            KILLED (8 failures)
M-b   exit_code approves on anything            KILLED (20 failures)
M-c   main returns 0 on an unreadable verdict   KILLED (4 failures)
M-f   verdict need not be the last line         KILLED (2 failures)
M-g   substring instead of equality             KILLED (6 failures)
M-h   the cap truncates instead of refusing     KILLED (1 failure)
M-i   the no-key check removed                  KILLED (1 failure)
M-d   the full diff gets the log range          GREEN — SURVIVES   <- R4-1, disclosed
M-e   `rng = log_range` (the brief's prose)     GREEN — SURVIVES   <- R4-2, disclosed
```

Seven of seven listed strictnesses killed, **and I independently reproduced both
of the two survivors the banner discloses**. The disclosure is honest and the
count of open holes is two, not more — measured by me, not taken from the report.
The sandbox `door.py` was restored and `cmp`'d back to the repository's file.

### The rest of the banner's checkable specifics

- Date `2026-09-09` in the banner and `measured 2026-09-09` in the README: the
  commit is dated `2026-09-09 14:57:12 +0530`. **Correct.**
- "`tools/door.py` (320 lines)", "`door.yml` (171 lines)", "(22 tests)" — 320,
  171 from numstat on new files; 22 from running the suite. **Correct.**
- "§4.6 says a verdict of 'SAFE with a defect' is not a landing" — §4.6 reads
  *"A door verdict of 'SAFE with a defect' is not a landing"*, and §4.10 repeats
  it. **Correct.**
- "per ruling C5-3" (system and user turns kept apart) — `PROMPTS_RATIFICATION.md`
  rows M-1 and F-1 record C5-3 as having built `Prompt` + a top-level `system`;
  `fix_plan.md:4960` reads "**C5-3 · A REAL SYSTEM TURN**". `door.py` hands the
  seam `Prompt(system=…, user=…)`. **Correct.**
- "§5.1's budgets on the socket" — `packages/spine/understand/provider.py`'s own
  docstring: *"`first_progress_seconds` / `hard_timeout_seconds` **are §5.1's
  budgets**"*. The banner uses the seam's own words. **Correct.**
- "`build/identity/RUNBOOK.md`, steps 1 to 4" — the RUNBOOK's section is headed
  "The founder's four steps" and they are: create the App from the manifest;
  generate the private key; install it on `platform`; set the three repository
  secrets. That is exactly the banner's list, in order. **Correct.** (See A4 on
  the path's root.)
- "the amendment to ruling 5 — drafted, not yet law" — I first failed to find any
  such draft and was ready to record "could not verify"; following the code door's
  own citation I found
  `/Users/deepankerseth/Work/libration-campaign/build/ruling/RULING-5-AMENDMENT-DRAFT.md`,
  dated 2026-09-08, whose first lines read *"# Ruling 5 — proposed amendment
  (DRAFT for the founder's ratification)"* and *"**Status: draft. Not law. Lands
  only after phase 2 is live and proven**"*. **Correct**, and my first search was
  the thing at fault.
- "`enforce_admins` is true and the repository has one collaborator" — read live
  from the API: `enforce_admins.enabled` = true; collaborators = exactly one row.
  **Correct.**
- The founder's choice of 2026-09-08 — recorded in
  `/Users/deepankerseth/Work/libration-campaign/build/identity/DESIGN.md` under
  "THE FOUNDER'S CHOICE, 2026-09-08": *"GitHub App, judgement in CI … The App's
  private key lives in Actions secrets … the App posts the verdict as the
  approving review"*, and "Seat cost: none." The banner's sentence is a faithful
  compression of it. **Consistent.** *Hedge, carried verbatim as a limit of my
  own reach:* there is **no `RULINGS_2026-09-08.md`** in either tree — the ruling
  exists in this record as the coordinator's dated write-up in `DESIGN.md`, not as
  a founder-signed document. I verified the substance against `DESIGN.md`; I could
  not verify it against a ruling in the founder's own hand, because none exists to
  check.

---

# ADVISORIES — none of these blocks

**A1 — "Every untrusted value enters through `env:` and a file."** The genuinely
untrusted value, `github.event.pull_request.body`, does exactly that (step "Write
the pull request body for the brief": `env: PR_BODY` → `printf '%s' "$PR_BODY" >
pr-body.txt`). `base.sha` and `head.sha` enter through `env` **only**, with no
file, and are then used quoted (`"$BASE_SHA"`). They are GitHub-generated 40-hex
values, not attacker-authored text, so the security property holds; the universal
is one clause wider than the population it names. `door.yml`'s own comment carries
the same wording. One line closes it, e.g. "the untrusted body enters through
`env:` and a file".

**A2 — "The exit map is imported from `door.py`, never retyped in the test."**
The test does import the real map (`self.door.EXIT`, `self.door.exit_code`,
`self.door.COULD_NOT_JUDGE`), and I proved the operative property by mutation:
M-b (`EXIT.get(verdict, 0)`) is killed with 20 failures. But the literal
`{"SAFE": 0, "REFUSED": 1}` **does** appear once in the test, as the pin
assertion, and the mapping is re-expressed inline once more to compute expected
values. "Never retyped" is one word stronger than the file. The phrase is copied
from the test's own docstring, so curing it means curing both.

**A3 — "Each strictness fails when removed."** True of the strictnesses the
sentence then lists — I killed seven of seven myself. It is not true of every
line in the program, and the paragraph does not claim that: it discloses the two
uncovered surfaces four sentences later, and I reproduced both survivors
independently. Recorded so a later reader sees the scope was checked, not assumed.

**A4 — `build/identity/RUNBOOK.md` is a campaign-directory path cited inside a
repository file.** It does not exist in the repository (`build/` is not a tracked
directory and is not ignored either). I checked whether this breaks convention
and it does not: parsing every backticked path-like token out of the base
`fix_plan.md`'s banners gives 322 distinct tokens, of which **30+ name paths
absent from the tracked tree**, including the campaign's own `captures/README.md`,
`doors/README.md`, `landings/README.md` and the `1_Truth/…` documents. The
RUNBOOK exists at
`/Users/deepankerseth/Work/libration-campaign/build/identity/RUNBOOK.md` and says
what the banner says it says. **Observation, not a finding.**

**A5 — the log entry's tense.** `session/HANDOFF_LOG.md` requires that "an entry
may not describe a landing that has not landed". This entry is timestamped
`2026-09-09T14:35:08+0530` and says "The judging half of the door identity
landed"; the commit is `14:57:12`, 22 minutes later. I checked the previous
landing entry before calling this anything: it is timestamped `2026-09-08T22:38:09`
and its landing committed at `23:38:56`, 61 minutes later, in the same shape, and
the file's own header blesses the practice ("An uncommitted entry here is a
declared, benign dirty state and rides the next landing"). Both entries name the
pre-landing tip in their `commit` field and say so. **Established convention, not
this landing's defect.**

---

# WHAT I COULD NOT VERIFY

State plainly, because "false" and "could not verify" are different things:

1. **Whether the founder's 2026-09-08 ruling exists in his own hand.** There is no
   `RULINGS_2026-09-08.md` in the repository or the campaign directory. I verified
   the ruling's substance against `build/identity/DESIGN.md`'s dated record of it.
   I cannot distinguish "he ruled this" from "the coordinator recorded that he
   ruled this".
2. **Anything about the App `libration-door` once it exists.** It does not exist;
   every claim about what it will do when the secrets are set is unfalsifiable
   today. What I *could* check — that the workflow posts nothing without them — I
   checked live and it holds.
3. **The other 24 per-file provenance declarations in `evidence/doors/README.md`.**
   I re-derived the counts (34 = 7 + 10 + 17) and the kind table exhaustively, and
   I proved the *new* file's bytes are the door's own by `cmp`. The remaining
   declarations are, as the README itself says, "the coordinator's claim about its
   own hand"; I did not open 24 files to test them.
4. **The spine's DB suites.** Forbidden by my brief (shared containers); I ran
   only `test_door_verdict.py` (no DB) and `door.py --dry-run`.
5. **The full 25-mutation battery the report describes.** I ran my own nine, not
   its twenty-five. My nine agree with it on every mutation they share, including
   both survivors.

---

# ACCOUNTING — what I got wrong and corrected

- I wrote that the banner cites "the code door" **three** times. My own count on
  the flattened banner returned **2** (positive control: `door` = 23 hits). I
  corrected the report before finishing. *A count I write is a claim like any
  other.*
- My first mutation anchor matched **two** sites in `door.py`; the mutation was
  never applied and the suite came back GREEN. Without the anchor-count assertion
  I would have reported a false survivor. Re-run with a unique anchor: killed.
- I searched for the ruling-5 amendment draft with the wrong strings, found
  nothing, and was drafting "could not verify". Following the code door's own
  citation found the file immediately. My instrument, not the record, was at fault.
- Every number in this report is my own measurement. Where I quote a figure from
  the carried report or from the banner, I say so and give my re-derivation beside
  it. Definitions: "paths" = rows of `git diff --name-status 00864bf..HEAD`;
  "steps" = entries under `jobs.door.steps` in `door.yml`, i.e. the 10 authored
  ones, excluding GitHub's own "Set up job" and "Complete job"; "door files" =
  every `.md` in `evidence/doors/` except `README.md`.

---

# VERDICT

Six checks: **§4.7.1 shape PASS**, **§4.7.2 doored bytes PASS**, **§4.7.4
commit = PR PASS**, **§4.7.5 nothing of the founder's PASS**, **§4.7.6 the capture
PASS**. The new workflow ran on this pull request as the tenth check-run, green,
nine judging steps skipped, and posted **no review** — verified against the raw
API, exactly as claimed.

**§4.7.3 — banner facts, sentence by sentence — FAILS on two grounds**, both in
the permanent record, both refuted by this landing's own artifacts:

1. `session/HANDOFF_LOG.md`'s new entry says the witness witnesses **"the one
   decision the program makes itself"**. The witness's own docstring, the banner
   twice, and the commit body all say **three** — a number a code door had already
   corrected once in that same docstring. The log is append-only by its own law.
2. The commit body, the PR body and that same append-only log entry all say
   **"every step skipped"**. The run shows **9 of 10 authored steps skipped and
   one run** — the step whose whole purpose is to run. `door.yml`'s own header and
   the banner both carry the qualifier that makes the sentence true ("every
   *judging* step"); two records dropped it.

Neither is a defect in what the program does. Both are defects in what the record
says the program does, and this door checks the record. §4.6 and §4.10: **a
verdict of "SAFE with a defect" is not a landing.**

RECORDS REFUSED
