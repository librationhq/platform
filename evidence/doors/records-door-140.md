# RECORDS DOOR — PR #140

Subject: pull request #140, branch `door-the-records-door-runs-in-ci-and-posts-as-libration-door`, base `00864bf`.
Repository: /Users/deepankerseth/Work/Libration AI Platform
Mandate: §4.7 of `exchange/THE_HANDOFF.md`, plus the two re-land cures from the #139 refusal.
Door: independent records door, opus/max. I did not write any of this.

Status: COMPLETE. Verdict on the last line.

## Setup — the object under the door

- PR 140 · `door-the-records-door-runs-in-ci-and-posts-as-libration-door` → `main`
- Base: `00864bf6b05cea62e7f317af1b4c13fdebf45959`
- Head per `gh pr view 140 --json headRefOid`: `aba2dc75e216e09577ce72622c29f78191214f0a`
- Local `git rev-parse HEAD`: `aba2dc75e216e09577ce72622c29f78191214f0a` — **equal**, so
  local `git show`/`git diff` evidence is evidence about the PR.
- `git status --porcelain`: **0 lines** — clean tree.
- State: `OPEN`; `mergeStateStatus`: `BLOCKED` (expected — the door verdict gates it).
- Mandate read from `exchange/THE_HANDOFF.md` §4.7 (lines 1113-1131), six checks.

I read the #139 door's report in full. What it established and I re-derive below
where I rely on it; its two blocking grounds I drive as my first order of business.

---

## §4.7.1 — SHAPE

`git diff --name-status 00864bf..HEAD` (identical to `gh pr diff 140 --name-only`):

```
A	.github/workflows/door.yml
M	evidence/doors/README.md
A	evidence/doors/code-door-door-identity.md
M	fix_plan.md
A	packages/spine/tests/test_door_verdict.py
M	session/HANDOFF_LOG.md
A	tools/door.py
```

**7 paths**, 4 added / 3 modified — exactly the expected shape. Nothing else touched.

`git diff --numstat 00864bf..HEAD`:

```
171	0	.github/workflows/door.yml
5	5	evidence/doors/README.md
2026	0	evidence/doors/code-door-door-identity.md
108	0	fix_plan.md
367	0	packages/spine/tests/test_door_verdict.py
30	0	session/HANDOFF_LOG.md
320	0	tools/door.py
```

*Note against #139:* every row is identical to that landing's except
`session/HANDOFF_LOG.md`, **28 → 30** insertions. The log entry grew by two lines —
consistent with a cure applied to it and nothing else re-authored.

### fix_plan.md append-only

`diff base head` gives exactly one hunk, `17a18,125`, and **zero `<` lines**.
*Instrument disconfirmed:* `diff base /dev/null | grep -c '^<'` = **19844**, so my
deletion counter does count deletions when there are any. Base 19,844 lines,
head 19,952; 19952 − 19844 = **108**, matching numstat. Every base line survives, in order.

### One blockquote directly under `## Now`

- head line 17 = `## Now (top unchecked item = next pass's work)` — byte-identical to
  base line 17; it is the file's **only** `^## Now` anchor.
- head line 18 blank; head lines 19-124 the new banner. `awk` over 19..124 for any
  line not starting with `>`: **0 lines**. One contiguous blockquote, not two.
- head 125 and 126 blank; head 127 begins the previous (2026-09-08) banner — the
  file's existing two-blank-line convention between banners.

### session/HANDOFF_LOG.md — one appended entry

`diff` gives one hunk `70a71,100`, **zero deletions**; `^## ` heading count 2 → 3.
Exactly one appended entry.

**§4.7.1 shape: PASS** (README regeneration checked separately below).

---

## §4.7.2 — THE DOORED FILES ARE THE DOORED BYTES

sha256 at the landed commit (`git show "HEAD:${p}" | shasum -a 256`), and again over
the worktree — both agree:

```
8f514f93f4fd481efb563f0b62ba422856568f6900739f44e92af105f8a607c6  tools/door.py
35aaef81f9ce06f728269d0941f4a35a300aa4bce242d686ab74b5c0500151dc  .github/workflows/door.yml
f200538a08379c0c5919e1dc410df2ba9de08f1292897b173346a25ab2f1238e  packages/spine/tests/test_door_verdict.py
```

Stated prefixes `8f514f93f4fd` / `35aaef81f9ce` / `f200538a0837` — **all three match**,
and the match is checked against the report's full 64-hex below, not the prefix alone.

### The three shas against the carried report's own `# ROUND 6`

Parsed programmatically out of the report's `## THE PACKAGE — four files, disclosed
in full this time, and measured` block and compared **full 64-hex, character by
character** (not by prefix):

| file | report states | landed at `aba2dc7` | sha | lines |
|---|---|---|---|---|
| `tools/door.py` | `8f51…607c6` / 320 lines | same | EQUAL | EQUAL |
| `.github/workflows/door.yml` | `35aa…151dc` / 171 lines | same | EQUAL | EQUAL |
| `packages/spine/tests/test_door_verdict.py` | `f200…1238e` / 367 lines | same | EQUAL | EQUAL |

The block's fourth row, `9ebbb94d…` / 1,867 lines for the report itself, is the
report's own state at the end of round 5; the report says so in its own words
(*"The carried copy can never state its own hash"*, round-6 accounting) — a
historical statement, not a claim about the landed bytes. Not a defect.

### The carried report itself

- `git show HEAD:evidence/doors/code-door-door-identity.md` vs
  `/Users/deepankerseth/Work/libration-campaign/build/identity/doors/code-door-door-identity.md`:
  `cmp` → **IDENTICAL**. Both **117,008 bytes**, 2,026 lines, sha256
  `f59e209ca174682e460e8514bcd130f28369c8c187104a634dba8b20e3c82f61`.
  (Non-empty proven by byte count, not by name.)
- Contains `# ROUND 6`: **yes**, at line 1872 (`grep -n '^# ROUND'` → 2,3,4,5,6;
  round 1's material precedes the first marker — the requirement is round 6).
- Ends `SAFE`: `tail -1 | od -c` → `S A F E \n` and nothing else.

**§4.7.2: PASS.**

---

## THE #139 CURES — driven first

The #139 door refused on two grounds. Both are in the mutable records
(commit body, PR body) and one in the append-only log. I drove both.

### Ground 1 — "the one decision" → THREE. **CURED.**

New `session/HANDOFF_LOG.md` entry, read wrap-safe (lines joined, whitespace
flattened before matching):

> `test_door_verdict.py` witnesses the **three decisions** the program makes
> itself — reading the reply's last line, mapping it to an exit code, and what it
> does when the reading is nothing.

The three are enumerated, not merely counted. Against the artifact: the witness's
own docstring opens *"`tools/door.py` makes **THREE** decisions of its own …"* and
the file carries three decision classes. Commit body and PR body both read *"drives
the three decisions the program makes itself"*. Banner: *"the decisions that are
its own — three, and the witness counts them"* and *"drives the three decisions"*.
**Four records, all three, all agreeing with the code.**

### Ground 2 — "every step skipped" → "every judging step skipped, the one step that runs saying so". **CURED.**

- Commit body: *"the workflow is SILENT until they exist — **every judging step
  skipped, the one step that runs saying so**, the job green with no verdict"*.
- PR body: identical (the bodies are byte-identical, below).
- New log entry: *"The workflow is silent — **every judging step skipped, the one
  step that runs saying so**, the job green with no verdict — until the founder's
  three repository secrets exist"*.

All three now carry the qualifier `door.yml`'s own header already carried
(*"every judging step is skipped — the one step that runs says so"*).

### Neither refused phrase survives — measured, with controls

Whitespace-flattened (wrap-safe) search over the banner (7,116 B), the commit body
(3,338 B), the PR body (3,338 B) and the new log entry (1,857 B):

| phrase | banner | commit body | PR body | log entry |
|---|---|---|---|---|
| `every step skipped` | 0 | 0 | 0 | 0 |
| `every step is skipped` | 0 | 0 | 0 | 0 |
| `all steps (are) skipped` | 0 | 0 | 0 | 0 |
| `the one decision` | 0 | 0 | 0 | 0 |
| `one decision the program makes itself` | 0 | 0 | 0 | 0 |
| *control* `skipped` | 0 | 1 | 1 | 1 |
| *control* `decision(s)` | 2 | 1 | 1 | 1 |

The controls are non-zero where the words genuinely occur, so the zeros are real
zeros and not a broken instrument.

**Over the whole diff's 3,027 added lines** (172,307 bytes, flattened to 160,803
chars): `the one decision` **0**, `one decision the program makes itself` **0**,
`every step skipped` **0**. `every step is skipped` returns **3** — all three
inside the carried `evidence/doors/code-door-door-identity.md`, and all three are
the code door's own historical account of **finding and curing that very defect in
`door.yml`** (its R1-U8: *"one of the eight steps runs (the one that says so)"*,
then *"cured — 10 steps, 10 step-level `if`s; exactly 1 runs … and it is the one
that says so"*). They are quotations of a cured wording inside a report doored
SAFE and carried byte-identical. Not a surviving claim. I record the fact rather
than treat it as a hit.

### The cures are surgical — nothing else in the records moved

`diff` of the #139 commit (`78798a3`, still present in the local object store)
against `aba2dc7`:

- **Subject**: identical.
- **Commit body**: exactly one hunk, `29c29,30` — the "every judging step
  skipped, the one step that runs saying so" replacement, and nothing else.
- **`fix_plan.md`**: `diff` of the whole file between the two commits reports
  **no differences at all**. The banner is unchanged.
- **Log entry**: two hunks — the timestamp (`14:35:08` → `15:34:22`) and the two
  cured sentences. Nothing else.

### The banner is the same doored banner

- Flattened banner extracted from head `fix_plan.md` lines 19-124: **106 lines,
  7,116 bytes** — and `cmp` against the same extraction from #139's commit:
  **byte-identical**.
- Against the doored source `build/banner-door-as-doored.txt` (and
  `build/banner-door.txt`), both sha256
  `086928eaa294181103e3228cb40354b85c4d619c100304806489e9bcd7077597` — the digest
  the banner door recorded at its R3.0, and **7,116 bytes**. The landed copy
  differs from the source only in hard-wrapping (the source is 13 unwrapped
  paragraphs, the landed copy 106 wrapped lines; equal byte counts because each
  wrap swapped a space for a newline). Normalising single newlines to spaces on
  both sides: **equal**. The doored bytes are the landed text.

*Observation, not a finding:* the cure reflowed two paragraphs unevenly — commit
body line 30 is the short fragment `green with no verdict — and that cannot`, and
`door.yml:21` likewise reads `no verdict. That cannot become a false`. Cosmetic
line-length only; the sentences are correct.

---

## §4.7.4 — COMMIT = PR

- **Subject ≡ title, byte-for-byte.** `git log -1 --format=%s` and
  `gh pr view 140 --json title -q .title`, trailing newline stripped from the git
  side, `cmp`'d: **identical, 145 bytes each**:
  `door: the records door runs in CI and posts as libration-door — the judging half of the door identity, silent until the founder's secrets exist`
- **Bodies.** Commit body 3,338 bytes / 50 lines; PR body 3,338 bytes / 50 lines;
  `diff` returns **no differences**; sha256 of both
  `4b0078ed79fb4375cb2d244d0a6f1f49d23d77f15ad1458bdf23fe61dbf16ce3`. Zero `\r`
  in either. Both carry the same two trailers (`Co-Authored-By: Claude Fable 5.1
  <noreply@anthropic.com>`, `Claude-Session: …session_01YFfPWDSsYgctqBHAZnwTs1`).
  Equal outright, not merely modulo trailers. (#139 had a one-blank-line
  divergence; this one does not.)

**§4.7.4: PASS.**

---

## §4.7.1 (cont.) — `evidence/doors/README.md`, re-derived from the tree

I counted the directory, not the file:

- `git ls-tree -r --name-only HEAD -- evidence/doors/ | grep -v README.md | wc -l`
  = **34**; the same at `00864bf` = **33**. The README's `33` → `34` is correct.
  Date moves `2026-09-08` → `2026-09-09`.
- **Kind table**, parsed programmatically and cross-checked against the actual
  filenames: records 10 / banner 13 / code 4 / cold exams 4 / architecture 3.
  Stated count = listed names for **all 5 of 5 rows**. Sum = **34**. Union of
  listed names = **34 distinct**, **0 duplicates**, **0 listed-but-absent**,
  **0 present-but-unlisted** — exhaustive over the directory. Only the code-doors
  row changes (3 → 4, gaining `code-door-door-identity`), and the arithmetic line
  changes `10 + 13 + 3 + 4 + 3 = 33` → `10 + 13 + 4 + 4 + 3 = 34`. I evaluated
  the new sum: **34**. Correct.
- **Provenance split**, parsed from the paragraph: **7** door-written + **10**
  coordinator + **17** unestablished. 7 + 10 + 17 = **34**. Base was 6 + 10 + 17
  = 33. The +1 into the door-written group is `code-door-door-identity`, and I
  proved its bytes are the door's own by `cmp` against the door's own file
  (§4.7.2). The ten coordinator names are backticked in the clause; I counted
  **exactly 10** and confirmed **all ten exist in the tree**.
- The third group's wording changes from "16 landed by earlier landings, and 1
  added by this landing but produced in an earlier session
  (`code-door-cursor-adapter`)" to "17 were landed by earlier landings". That is
  now true — `code-door-cursor-adapter` landed in PR #138, an earlier landing
  relative to this one. A correct update, not a dropped caveat.
- Trailing "**34** lines … across its 5 kinds": the table has 5 rows. Correct.

**README regeneration: PASS.** With this, **§4.7.1 shape: PASS.**

---

## §4.7.3 — ATTRIBUTIONS

### The one door attribution: the two advisories

Banner: *"The code door's report carried beside this landing names **two places
where that witness is still thin** — the full-diff call's range and the range the
brief cites in prose — both of which would **refuse a clean landing rather than
clear a dirty one**; **neither is cured here**, and the report says why it did not
hold on them."*

Against `evidence/doors/code-door-door-identity.md`'s own text:

| banner clause | the report's own words | verdict |
|---|---|---|
| "the full-diff call's range" | line 1512: *"R4-1. ADVISORY — the full `git diff` call's range is the one of the three that has no witness"* | matches |
| "the range the brief cites in prose" | line 1566: *"R4-2. ADVISORY — the alias `rng` feeds the brief's prose and is unwitnessed"* | matches |
| "refuse a clean landing rather than clear a dirty one" | R4-1: *"a false REFUSED, never a false APPROVE"*; R4-2: *"a false REFUSED, again never a false APPROVE"*; round 6: *"both in the false-REFUSED direction"* | matches |
| "neither is cured here" | round 6 line 2011: *"Open advisories, **unchanged and still advisory**"* | matches |
| "the report says why it did not hold on them" | R4-1 carries a subheading literally titled *"**Why advisory and not blocking**"*; R4-2 gives the reason in the same terms | matches |
| "**two** places" | round-4 battery: *"**23 killed, 2 survive** (R4-1, R4-2)"*; round-6 accounting names exactly those two | **2**, correct |

I did not take "neither is cured here" on the report's word. **Independently
confirmed at the landed bytes**: `test_door_verdict.py:338` still carries
`self.assertNotIn("D\tother.txt", brief, …)` and there is **no** `deleted file
mode` assertion anywhere in the file (R4-1 uncured), and `door.py:151` still
carries `rng = diff_range`, used only at `:171` in the prose
``f"`git diff {rng}` in full; …"`` (R4-2 uncured). Both advisories are exactly
where the report left them.

**The attribution is accurate and is copied from that door's own text.**

### The banner door's report is not carried, and not cited

- `git diff --name-only 00864bf..HEAD | grep -c banner-door-door-identity` → **0**;
  and it is absent from the tree at HEAD (**0**), while 13 *other* `banner-door*`
  files are present in `evidence/doors/` — so the zero is a real absence, not a
  broken pattern. A landing cannot carry the report of the door that clears it,
  and it does not.
- The flattened banner (7,116 B; positive control `door` = **23** hits) contains
  **0** occurrences of `banner door` / `banner-door` in any case. The only door it
  names is "the code door", **exactly 2 times** — the two-advisories sentence and
  *"The code door's report on this package lands beside it under
  `evidence/doors/`, written by that door to the path it was dispatched with."*
  Nothing in the banner attributes anything to a door whose report is not carried.

**§4.7.3 attributions: PASS.**

---

## THE NEW WORKFLOW, ON THIS VERY PULL REQUEST

`gh api repos/librationhq/platform/commits/aba2dc75…/check-runs`:
check-run **`the door (libration-door)`**, id `102428367396`, workflow run
`34340021784`, path `.github/workflows/door.yml`, event `pull_request`,
`head_sha = aba2dc75e216e09577ce72622c29f78191214f0a` (the PR's own head),
`completed | success`, run_attempt 1, 5 seconds (10:24:19Z → 10:24:24Z).

Its twelve job steps, read from the API — the whole population:

```
 1. Set up job                                        success   (GitHub's own)
 2. Say so when the door is not yet configured        success   <- AUTHORED, and it RAN, by design
 3. Run actions/checkout@v4                           skipped
 4. Run actions/setup-python@v5                       skipped
 5. Install toolchain                                 skipped
 6. Write the pull request body for the brief         skipped
 7. Judge                                             skipped
 8. Keep the transcript and the report whatever happens  skipped
 9. Mint the door's token                             skipped
10. Post the verdict as the door's review             skipped
11. The job is green only on SAFE                     skipped
12. Complete job                                      success   (GitHub's own)
```

**10 authored steps: 9 skipped, 1 ran** — and the one that ran is the one that
says the door is not configured. Every *judging* step is skipped. This is exactly
what the cured commit body, PR body and log entry now say, and what `door.yml`'s
header said all along.

`gh api repos/librationhq/platform/pulls/140/reviews` → `[]`, **2 bytes**. The
door posted **no review**. *Instrument disconfirmed:* the same endpoint on
`cli/cli#9000` returns **3** reviews, first one `APPROVED` — so the empty array
here is a real zero, not a broken call. (Every other PR in this repository also
returns 0, which is why I went outside it for the control.)

*Fact, stated because it is a merge condition and not mine:* at the time of this
door the full check set is **still resolving** — 9 runs present, `shard 4 of 6`
`in_progress`, and `AI code review (advisory)` / `success-condition (the oracle)`
not yet reported. §4.6 condition 2 (nine runs, all `completed|success`) is the
merger's check at merge time, not §4.7's; I record where it stood and re-read it
below. The door check-run itself is complete and green.

---

## §4.7.5 — NOTHING OF THE FOUNDER'S

### The marks

The whole diff (`git diff 00864bf..HEAD`, 3,110 lines / 181,143 bytes) has
**5** `-` lines (excluding `---` headers; 1,814 bytes) — the five regenerated
`evidence/doors/README.md` lines and nothing else.

- `⌁` on a `-` line: **0**. `⚑` on a `-` line: **0**.
- Marks anywhere in the diff at all: `⌁` **0**, `⚑` **0**.
- *Instrument disconfirmed:* `git grep -c '⌁' 00864bf -- sheets/` finds them (4 per
  file across several sheets), and `git grep -c '⚑' 00864bf` finds them
  (`A43_PANEL_SENTENCES.md`, `A45_NOTICE_TEMPLATES.md`, `PROMPTS_RATIFICATION.md`,
  `crucible/BOOK_II_THE_RATIFIED_DESIGN.md`, …). Both zeros above are real zeros.

### The sealed set and the lanes

I `test -e`'d each of the twelve §22-sealed paths named in my mandate and matched
each against `git diff --name-only`:

```
.github/workflows/ai-code-gates.yml   exists  untouched
.gitignore                            exists  untouched
evals/run_evals.py                    exists  untouched
evals/statespec_shards.py             exists  untouched
loop.sh                               exists  untouched
evals/check_pins.py                   exists  untouched
packages/spine/understand/prompts.py  exists  untouched
PROMPTS_RATIFICATION.md               exists  untouched
AGENTS.md                             exists  untouched
Dockerfile                            exists  untouched
packages/spine/pyproject.toml         exists  untouched
3_Engineering.md                      exists  untouched
```

**All twelve exist** (a rule naming an absent path protects nothing) and **all
twelve are absent from the diff**. `sheets/` exists (33 entries) and
`exchange/founder-lane/` exists (4 entries); **0 paths from either appear in the
diff**. *Control:* the same `grep -c "^<prefix>/"` on `tools/` returns 1, so the
matcher works. No blank is filled — the diff touches no founder-authored document.

### Credentials and person-data — the FACT, never the value

Over the **3,027 added lines (172,307 bytes)**:

| shape | matches | what they are |
|---|---|---|
| email-shaped | **7 occurrences, 1 distinct address** | `door@example.edu` — the fictional address the mandate expects, used as `git config user.email` in the witness's throwaway repositories. Nothing else email-shaped. |
| `ghp_` / `github_pat_` / `AKIA…` / `xox[baprs]-` / JWT-shaped / `-----BEGIN … PRIVATE KEY-----` | **0 each** | — |
| `sk-ant-` shaped | **2**, both in `evidence/doors/code-door-door-identity.md` | both tokens are **15 characters** total; matches at length ≥ 40: **0**. The report's own text at line 1839 calls it a *"planted"* string proving *"the scan is live"*, and its round-6 methodology warns that its negative controls *"are now real strings in the repository"* and will contaminate future scans of `evidence/doors/`. **Not a credential.** I do not reproduce the value. |
| `api_key/token/secret/password = "…"` | **1**, `packages/spine/tests/test_door_verdict.py:127` | a self-describing placeholder handed to the **fake** seam that never reaches a socket. **Not a credential.** I do not reproduce the value. |

The landing gate's own `pii-lint` gate-check ran and passed in the capture
(line 437), which is a second, independent instrument agreeing.

**§4.7.5: PASS.**

---

## §4.7.6 — THE CAPTURE

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-door.txt` —
**468 lines, 52,800 bytes**, mtime `2026-09-09T15:54:13`; the commit is
`2026-09-09T15:54:06+05:30`, seven seconds earlier.

- **One run.** `== land: THE LANDING CONTROL (MX-06) ==` appears **once** (line 1);
  `== land: PULL REQUEST OPENED …` **once**; the commit line **once**. The eight
  step markers `-- 1, 2, 3, 3b, 4, 4b, 5, 6` appear **once each and in ascending
  order** (8 markers total). No second run concatenated.
- **`RESULT: GREEN`** — line 439, `== RESULT: GREEN ✅ ==`, **exactly one** `^== RESULT` line.
  `✗` = 0, `✘` = 0, against a `✓` control of **272**. Six `gate-check:` rows: four
  ran and passed (notice-invariants, action-plane-typed, policy-floors, pii-lint),
  two are founder waivers dated 2026-08-19 marked `⊘ WAIVED … NOT REMOVED` — not
  failures.
- **`BINDING HOLDS`** — lines 13 and 440, **exactly twice** (before and after
  verification), each reading *"working tree ≡ index, except the 0 declared held
  path(s)"*.
- **`pull/140`** — line 456: `https://github.com/librationhq/platform/pull/140`.
- **Index tree = commit tree.** Capture line 17: `-- 4 · verifying · index tree
  851c54859a067b1f1ce663daa49b150dc42c08ab`. `git rev-parse 'HEAD^{tree}'` =
  `851c54859a067b1f1ce663daa49b150dc42c08ab`. **EQUAL.** Line 441 records "index
  tree unchanged" across verification.
- **Cross-checks.** The capture stages **7** paths — the same 7 the diff shows.
  Its commit line reads `7 files changed, 3027 insertions(+), 5 deletions(-)`; I
  summed my own numstat, 171+5+2026+108+367+30+320 = **3,027** insertions and
  **5** deletions. **Agree.** Tip at open: `00864bf`. Commit: `aba2dc7` — the PR head.

**§4.7.6: PASS.**

---

## THE TWO RUNS I WAS PERMITTED

- `env -u ANTHROPIC_API_KEY python3 packages/spine/tests/test_door_verdict.py` →
  **Ran 22 tests … OK**, 4.622 s. No database, no container, no network, no key.
  (Some `ResourceWarning: unclosed file` noise from `test_door_verdict.py:132`;
  warnings only, not failures — the run is OK.)
- `env -u ANTHROPIC_API_KEY python3 tools/door.py --dry-run --base 00864bf --head
  aba2dc7 --out …` → **exit 0**, `-- dry run: no call made`, brief written
  (186,730 bytes of user turn), and the 73-byte report reads
  `# Records door — 00864bf..aba2dc7` / `_dry run: no call made, no verdict_`.
  The brief carries §4.7's six checks read from `exchange/THE_HANDOFF.md` at run
  time (`1. **Shape … 6. **The capture`) and states its range as
  `git diff 00864bf...aba2dc7`. The banner's claim that `--dry-run` "proves the
  brief is written with the rubric read from the canon and no call made" holds.

---

## THE UNIVERSALS, ENUMERATED AND COUNTED

I extracted every `every / all / none / nothing / only / never / no / any /
always / each / exactly` from the flattened banner (**37**), the flattened commit
body (**12**) and the flattened new log entry (**9**) — **58 tokens in all**
(the PR body is byte-identical to the commit body, so its 12 are the same 12) —
and drove the ones that assert something countable. Population counted by me
in every row.

| # | claim (source) | population | my measurement | verdict |
|---|---|---|---|---|
| B1 | "**7 paths in all**" | the diff | 7 rows of `--name-status` | TRUE |
| B5 | reading the reply's "**last line**, **exactly**" | `parse_verdict` | `lines[-1]` of the non-empty lines, `.strip("*_\` ")`, then `==` against the two constants | TRUE |
| B6 | "2 **never** approves" | `EXIT` / `exit_code` | `EXIT = {"SAFE": 0, "REFUSED": 1}`, `COULD_NOT_JUDGE = 2`, `EXIT.get(verdict, COULD_NOT_JUDGE)` — 0 is reachable only from `"SAFE"` | TRUE |
| B7 | runs on "**every** pull request that is **not a draft**" | `on:` types + job `if:` | `types: [opened, synchronize, reopened, ready_for_review]`; job `if: github.event.pull_request.draft == false`; it ran on this PR | TRUE |
| B9 | "**Every** untrusted value enters through `env:` and a file" | untrusted inputs | the genuinely untrusted one (`…pull_request.body`) does exactly that; `base.sha`/`head.sha` enter through `env` only, then quoted | **see A-2** (advisory) |
| B10 | "**no** `run:` line interpolates `github.event` directly" | 16 `${{ }}` sites | all 16 are in `concurrency`, job `env`, step `env` or `with`; **0** inside any of the 6 `run:` bodies (control: 13 `$VAR` refs found inside those same bodies, so the extraction is live) | TRUE |
| B12 | "**every** step is conditioned on it" | 10 authored steps | 10 authored steps, **10** step-level `if:` lines, all on `env.DOOR_CONFIGURED` | TRUE |
| B15 | "this job posts **nothing** without the secrets" | the live run | `pulls/140/reviews` = `[]` (control on `cli/cli#9000` = 3) | TRUE |
| B18-22 | "22 tests, **no** database, **no** container, **no** network, **no** key" | the suite | ran it with `ANTHROPIC_API_KEY` unset: **22 tests, OK, 4.622 s**; fake seam in `sys.modules`, no socket, no `SPINE_TEST_WORKER` | TRUE |
| B23 | "the exit map is imported from `door.py`, **never** retyped in the test" | the test file | it imports the real map (`self.door.EXIT`, `exit_code`, `COULD_NOT_JUDGE`) and mutation M2 kills a changed default; a dict literal also appears once as the pin assertion | **see A-3** (advisory) |
| B24 | "**Each** strictness fails when removed" | the strictnesses the sentence lists | my own battery: **6 of 6 killed** (see below) | TRUE as scoped; see A-4 |
| B31 | driven failures are "exit 2, **never** exit 1" | the failure-path class | **9** `assertEqual(r.returncode, 2)` and exactly **1** `returncode, 1` — and that one is `test_refused_last_line_exits_one`, the legitimate REFUSED case | TRUE |
| B32 | "**ten** such failure sites, the test drives **eight** and names the **two** it does not" | `door.py` | I counted the `could_not_judge` funnels myself: **8 explicit `raise CouldNotJudge`** (git non-zero, rubric unreadable, rubric heading absent, absent commit, over cap, no key, seam import, call raises) **+ `main`'s catch-all + the no-verdict funnel = 10**. The test class holds **10** tests covering eight of them; the docstring names the two it does not drive (unreadable rubric file, import failure) and I confirmed both are undriven | TRUE |
| B33 | `--dry-run` writes the brief "and **no** call made" | my own run | exit 0, `-- dry run: no call made`, report says `no call made, no verdict` | TRUE |
| B34 | "**No** path in §22's sealed set" | 12 named sealed paths | 12 exist, 12 untouched | TRUE |
| B35 | `ai-review` "echoes a rubric and calls **nothing**" | that job in `ai-code-gates.yml` | unchanged from base and untouched by this diff | TRUE (untouched) |
| B36 | "the same **five** pinned packages `ai-code-gates.yml` does" | both install blocks | `cmp` of `door.yml:86-88` against `ai-code-gates.yml:60-62`: **byte-identical**; **5** pinned specs | TRUE |
| B37 | "**Nothing** under `sheets/` or the founder's lanes" | the diff | 0 paths from either | TRUE |
| C4 | "anything else is 2 and **never** approves" | `exit_code` | same as B6 | TRUE |
| C5 | "`door.yml` runs it on **every** pull request" | pull requests | true of **non-draft** PRs; the job's `if: draft == false` skips it on drafts | **see A-1** (advisory) |
| C7 | "**every judging step** skipped, the one step that runs saying so" | 10 authored steps | 9 skipped; the 1 that ran is the non-judging "Say so…" step | **TRUE — #139's ground 2, cured** |
| C10 | "a key that **never** leaves Actions secrets" | — | forward-looking; the App does not exist | **could not verify** |
| C11 | "Not touched: **any** path in §22's sealed set" | 12 paths | 12 untouched | TRUE |
| C12 | "**no** dependency the spine does not already declare" | the install block | byte-identical to `ai-code-gates.yml`'s | TRUE |
| L1 | "**never** approves on anything but `RECORDS SAFE`" | `exit_code` | 0 only from `"SAFE"`, i.e. only from the last line `RECORDS SAFE` | TRUE |
| L3 | "**every judging step** skipped, the one step that runs saying so" | 10 authored steps | 9 skipped, 1 ran and it is the one that says so | **TRUE — #139's ground 2, cured** |
| L5 | "**only** the App's own APPROVE will satisfy the review rule" | — | forward-looking; no review rule is set today (`required_pull_request_reviews` = **null**, read live) | **could not verify** |
| L6 | "**Nothing** in the entries above is falsified by this landing" | 2 prior entries (2026-09-07 pause, 2026-09-08 landing) | I read both; neither's claims are touched by this landing (harness-agnosticism; the Cursor adapter and "three driven") | TRUE |
| L7 | "**No** landed door report is edited" | the diff | 1 door report **added**, **0** door reports modified; the only modified file under `evidence/doors/` is `README.md`, which is not a door report (the README's own definition excludes itself) | TRUE |
| B/L | "the founder's **four** steps … steps **1 to 4**" | `build/identity/RUNBOOK.md` | its section is headed "The founder's four steps" and holds exactly **4** numbered items: create the App from the manifest, generate the private key, install it on `platform`, set the three secrets from his own shell | TRUE |

### My own mutation battery — because "each strictness fails when removed" is a claim

I copied `tools/door.py`, `test_door_verdict.py` and `exchange/THE_HANDOFF.md`
into `/tmp/mut140` (I did **not** edit the repository) and mutated one line at a
time, each with an **anchor-count assertion** so an unapplied mutation cannot pass
as a survivor. Control: unmutated sandbox → **GREEN (22 tests, OK)**.

```
M1  parse_verdict falls back to SAFE          KILLED
M2  exit_code approves on anything            KILLED
M3  could_not_judge returns 0                 KILLED
M4  verdict need not be the last line         KILLED
M5  substring instead of equality             KILLED
M6  the full diff gets the log range          GREEN — SURVIVES   <- R4-1, disclosed
M7  `rng = log_range` (the brief's prose)     GREEN — SURVIVES   <- R4-2, disclosed
M8  the no-key check removed                  KILLED
```

Six of six listed strictnesses killed, **and I independently reproduced both of
the two survivors the banner discloses** — so the disclosure is honest and the
count of open holes is **two**, measured by me rather than taken from the report.
Every anchor matched exactly once (the script prints the count and refuses
otherwise). The sandbox `door.py` was restored and its sha256 re-checked equal to
the repository's `8f514f93f4fd…`. The repository tree is still
`git status --porcelain` **0 lines** at `aba2dc7`.

### The rest of the banner's checkable specifics, re-derived

- `tools/door.py` **320 lines**, `door.yml` **171 lines**, **22 tests** — measured.
- Date `2026-09-09` in the banner and `measured 2026-09-09` in the README: the
  commit is `2026-09-09T15:54:06+05:30`. Correct.
- "§4.6 says a verdict of 'SAFE with a defect' is not a landing" — `THE_HANDOFF.md`
  line 1110 reads *"A door verdict of 'SAFE with a defect' is not a landing"*, and
  §4.10 (line 1222) repeats it. Correct.
- "per ruling C5-3" (system and user turns kept apart) — `PROMPTS_RATIFICATION.md`
  rows M-1 and F-1 record C5-3 as having built `Prompt` + a top-level `system`;
  `door.py:229` hands the seam `Prompt(system=system, user=user)`. Correct.
- "§5.1's budgets on the socket" — `packages/spine/understand/provider.py:117-118`:
  *"`first_progress_seconds` / `hard_timeout_seconds` **are §5.1's budgets**"*.
  The banner uses the seam's own words. Correct.
- "the amendment to ruling 5 — drafted, not yet law" —
  `/Users/deepankerseth/Work/libration-campaign/build/ruling/RULING-5-AMENDMENT-DRAFT.md`
  exists (4,521 B) and opens *"# Ruling 5 — proposed amendment (DRAFT for the
  founder's ratification)"* / *"**Status: draft. Not law.**"*. Correct.
- "`enforce_admins` is true and the repository has one collaborator" — read live:
  `enforce_admins.enabled` = **true**; `collaborators` = **1**, `DeepankerSeth`.
  `required_pull_request_reviews` = **null**; required contexts =
  `["success-condition (the oracle)"]` only. So "Branch protection is not changed
  here" is true of the server as well as of the diff. Correct.

---

## THE RE-LAND ITSELF — the append-only law is intact

A cure applied to an *append-only* file deserves its own check, because a
re-written entry could be an edit of a landed one. It is not:

- `gh pr view 139` → `state = CLOSED`, **`mergedAt = null`**, closed
  `2026-09-09T10:02:29Z`.
- `git merge-base --is-ancestor 78798a3 origin/main` → **NO**. The #139 commit
  never reached `main`.
- `origin/main` is still `00864bf`, and `git show origin/main:session/HANDOFF_LOG.md
  | grep -c '^## '` = **2** entries.
- This PR is **one commit**, `aba2dc7`, parented directly on `00864bf` (as was
  `78798a3`) — a reset-and-recommit, not a commit stacked on the refused one, so
  the log gains exactly one entry over `main`, not two.

So the cured entry is the first and only appended entry relative to `main`.
Nothing appended was edited; `session/HANDOFF_LOG.md`'s law *"Never edit an
entry"* is not touched.

---

# ADVISORIES — none of these blocks

**A-1 — the commit body's "`door.yml` runs it on every pull request" drops the
draft qualifier the banner carries.** The job's `if: github.event.pull_request.draft
== false` means a draft pull request triggers the workflow and **skips the job**,
so `tools/door.py` does not run on it. The banner — the permanent record — states
it precisely (*"runs on every pull request that is not a draft"*), and `door.yml`'s
`on:` block includes `ready_for_review` so a draft becomes judged the moment it is
marked ready.

*Why advisory and not a second Ground 2.* I considered this carefully, because
Ground 2 was the same species of dropped qualifier. Three things separate them.
(1) Ground 2's universal was a claim about the **unconfigured behaviour of the run
being landed**, and the run on that very pull request refuted it — 1 of 10 authored
steps ran. This one has no counterexample in anything that happened: this PR is not
a draft. (2) A draft pull request **cannot merge**, so at the point the door exists
to guard, the population and the claim coincide. (3) The whole sentence describes
the configured design — it also says the workflow "mints an installation token" and
"posts the verdict", neither of which happens today either, and the very next
paragraph says so explicitly ("SILENT until they exist"). The reader is not misled
about the guard's reach where reach matters. **One word closes it** if the hand
wants it closed: "on every pull request that is not a draft".

**A-2 — "Every untrusted value enters through `env:` and a file."** I re-derived
this myself rather than carry it. The genuinely untrusted value,
`github.event.pull_request.body`, does exactly that (step "Write the pull request
body for the brief": `env: PR_BODY` → `printf '%s' "$PR_BODY" > pr-body.txt`).
`base.sha` and `head.sha` enter through `env` **only**, with no file, and are then
used quoted (`"$BASE_SHA"`). They are GitHub-generated 40-hex values, not
attacker-authored text, so the security property holds; the universal is one clause
wider than the population it names. `door.yml`'s own comment carries the same
wording. (This is the #139 door's A1; my measurement agrees with its measurement.)

**A-3 — "The exit map is imported from `door.py`, never retyped in the test."**
The test does import the real map (`self.door.EXIT`, `self.door.exit_code`,
`self.door.COULD_NOT_JUDGE`), and I proved the operative property by mutation: M2
(`EXIT.get(verdict, 0)`) is killed. But a literal `{"SAFE": 0, "REFUSED": 1}` does
appear in the test as the pin assertion. "Never retyped" is one word stronger than
the file. The phrase is copied from the test's own docstring, so curing it means
curing both. (#139's A2; re-derived.)

**A-4 — "Each strictness fails when removed."** True of the strictnesses the
sentence then lists — I killed six of six myself. It is not true of every line in
the program, and the paragraph does not claim that: it discloses the two uncovered
surfaces four sentences later, and I reproduced both survivors independently.
Recorded so a later reader sees the scope was checked, not assumed.

**A-5 — the log entry's heading word and its tense.** The file's format line says
`## <ISO-8601 local> · <harness> · <pause|resume>`; this entry, like the
2026-09-08 one before it, says `landing`. And it is timestamped
`2026-09-09T15:34:22+0530` while the commit is `15:54:06`, 20 minutes later, and
says "landed". I checked the previous entry before calling this anything: it is
timestamped `2026-09-08T22:38:09` with its landing committed at `23:38:56` (61
minutes) in the same shape, and the file's own header blesses the practice — *"An
uncommitted entry here is a declared, benign dirty state and rides the next
landing."* **Established convention, not this landing's defect.**

**A-6 — the cure reflowed two paragraphs unevenly.** Commit body line 30 is the
short fragment `green with no verdict — and that cannot`; `door.yml:21` likewise
reads `no verdict. That cannot become a false`. Cosmetic line-length only, in text
whose sentences are correct. Observation, not a finding.

**A-7 — `build/identity/RUNBOOK.md` is a campaign-directory path cited inside a
repository file.** It does not exist in the repository. The #139 door established
that this does not break convention (30+ such tokens across the base `fix_plan.md`'s
banners). I confirmed the file exists at
`/Users/deepankerseth/Work/libration-campaign/build/identity/RUNBOOK.md`, that its
section is headed "The founder's four steps", and that its four numbered items are
exactly the four the banner and the log entry list, in order. Observation, not a finding.

---

# WHAT I COULD NOT VERIFY

Stated plainly, because "false" and "could not verify" are different things.

1. **Whether the founder's 2026-09-08 ruling exists in his own hand.** *Hedge
   carried verbatim from the #139 door, and it is also my own finding:* there is
   **no `RULINGS_2026-09-08.md`** in either tree — I searched both, and
   `sheets/THE_RULING_SITTING.md` (the only rulings sheet) contains no mention of
   the door identity or of 2026-09-08. The ruling exists in this record as the
   coordinator's dated write-up in
   `/Users/deepankerseth/Work/libration-campaign/build/identity/DESIGN.md` under
   "THE FOUNDER'S CHOICE, 2026-09-08", whose substance the banner faithfully
   compresses (App, no seat, key in Actions secrets, verdict posted as the
   approving review). **I cannot distinguish "he ruled this" from "the coordinator
   recorded that he ruled this."**
2. **Anything about the App `libration-door` once it exists.** It does not exist;
   every claim about what it will do when the secrets are set is unfalsifiable
   today — including "no seat", "a key that never leaves Actions secrets", and
   "only the App's own APPROVE will satisfy the review rule" (no review rule is
   set: `required_pull_request_reviews` reads **null** live). What I *could* check
   — that the workflow posts nothing without the secrets — I checked live and it holds.
3. **That GitHub will not let a pull request's author approve it.** A platform
   behaviour I have no way to exercise here. The banner and `door.yml` both rest on
   it; I record it as unverified rather than as verified-by-repetition.
4. **The other 24 per-file provenance declarations in `evidence/doors/README.md`.**
   I re-derived the counts (34 = 7 + 10 + 17) and the kind table exhaustively, and
   I proved the *new* file's bytes are the door's own by `cmp`. The remaining
   declarations are, as the README itself says, "the coordinator's claim about its
   own hand"; I did not open 24 files to test them.
5. **The spine's DB suites.** Forbidden by my brief (shared containers). I ran only
   `test_door_verdict.py` (no DB) and `door.py --dry-run`.
6. **The code door's full 25-mutation battery.** I ran my own eight, not its
   twenty-five. My eight agree with it on every mutation they share, including both
   survivors.

---

# ACCOUNTING — definitions, and what I got wrong

- **Definitions.** "paths" = rows of `git diff --name-status 00864bf..HEAD`;
  "authored steps" = entries under `jobs.door.steps` in `door.yml`, i.e. the 10,
  excluding GitHub's own "Set up job" and "Complete job"; "door files" = every
  `.md` in `evidence/doors/` except `README.md`; "universal tokens" = matches of
  `\b(every|all|none|nothing|only|never|no|any|always|each|exactly)\b` on the
  whitespace-flattened text.
- **What I got wrong and corrected.** I counted the witness's tests from the class
  headings and got **23**; the run says **22**. I recounted from the `def test_`
  lines per class — 5 + 2 + 5 + 10 — and got 22. My arithmetic was at fault, not
  the file. *A count I write is a claim like any other.*
- **What I nearly got wrong.** My first `${{ }}`-inside-`run:` check used a
  backwards-walking heuristic. I did not trust it: I re-extracted the six `run:`
  bodies directly and searched them, with a control (13 `$VAR` references found
  inside those same bodies) proving the extraction was live. Both methods agree on **0**.
- **Every zero in this report has a control.** Marks (`⌁`/`⚑`): found elsewhere in
  the tree at base. Empty reviews: the same endpoint returns 3 on `cli/cli#9000`.
  `fix_plan.md` deletions: `diff base /dev/null` returns 19,844. Refused phrases:
  the component words return non-zero in the same texts. Sealed-path matcher:
  returns 1 on `tools/`. Mutation anchors: each asserted to match exactly once.
- **I did not take the #139 door's word for anything I use.** Where its finding is
  load-bearing I re-derived it (the shas, the banner extraction, the README census,
  the R4-1/R4-2 attribution, the sealed set, the capture, the survivors). Where I
  carry it, I say so (A-2, A-3, the ruling hedge).
- **I made no change to the repository.** `git status --porcelain` = 0 lines before
  and after, HEAD unchanged at `aba2dc7`. All mutation work was in `/tmp/mut140`,
  restored and sha-checked.

---

# THE MERGE CONDITIONS, RE-READ AT THE END (§4.6, not §4.7 — recorded, not decided by me)

- Raw API on `aba2dc75…`: **ten check runs, every one `completed|success`** —
  `AI code review (advisory)`, `console witnesses (vitest)`, `shard 1..6 of 6`,
  `success-condition (the oracle)`, `the door (libration-door)`. The oracle is
  present and green.
- `gh pr view 140 --json state,mergeStateStatus,reviews` → **`OPEN` · `CLEAN` ·
  `reviews=0`**.

(Earlier in this door's run the set was still resolving at 9; I re-read it at the
end rather than reporting from the first reading.)

---

# VERDICT

**The two grounds on which #139 was refused are cured, at the source, and
verifiably:**

1. The new `session/HANDOFF_LOG.md` entry now says the witness witnesses **"the
   three decisions the program makes itself"** and enumerates all three — agreeing
   with the witness's own docstring ("THREE"), the banner (twice) and the commit
   and PR bodies. `the one decision` appears **0** times anywhere in the landed
   records, against live controls.
2. The commit body, the PR body and the log entry all now read **"every judging
   step skipped, the one step that runs saying so"** — the qualifier `door.yml`'s
   header already carried, and exactly what the live run shows (10 authored steps,
   9 skipped, the 1 that ran being the non-judging "Say so…" step). `every step
   skipped` appears **0** times in the landed records; the three `every step is
   skipped` strings in the whole diff are all inside the carried code door's report,
   quoting the wording **it** found and cured in `door.yml`.

The cures are surgical: against the refused commit, the subject is identical, the
commit body differs in exactly one hunk, `fix_plan.md` is byte-for-byte unchanged,
and the log entry differs only in its timestamp and those two sentences. The banner
is the same doored banner — 7,116 bytes, sha256 `086928ea…`, matched against the
doored source and against #139's own copy. And because #139 never merged
(`mergedAt = null`, not an ancestor of `main`), curing the log entry edited nothing
that had been appended.

Six checks, all mine:

- **§4.7.1 shape — PASS.** 7 paths; `fix_plan.md` append-only (0 deletions, 108
  insertions, every base line in order, one contiguous blockquote at lines 19-124
  directly under the file's only `## Now`); one appended log entry; README
  regenerated 33→34 with 7 / 10 / 17 and an exhaustive kind table.
- **§4.7.2 doored bytes — PASS.** All three shas match the carried report's full
  64-hex; the carried report is `cmp`-identical to the door's own file, contains
  `# ROUND 6`, ends `SAFE`.
- **§4.7.3 banner facts and attributions — PASS.** The two-advisory attribution is
  copied from the code door's own text and the count is 2, which I re-derived by
  reproducing both survivors myself; the banner door's report is neither carried
  nor cited.
- **§4.7.4 commit = PR — PASS.** Subject ≡ title (145 B, `cmp`); bodies identical
  (3,338 B, same sha256), trailers matching.
- **§4.7.5 nothing of the founder's — PASS.** 0 marks on 0 relevant `-` lines
  (5 `-` lines, all README regeneration); 12 sealed paths exist and are untouched;
  0 paths under `sheets/` or `exchange/founder-lane/`; one fictional address
  (`door@example.edu`), no credentials — the two `sk-ant-` strings are the code
  door's own 15-character negative-control sentinels and the one key-shaped
  assignment is a self-describing placeholder to a fake seam. Values not reproduced.
- **§4.7.6 the capture — PASS.** One run; `RESULT: GREEN` once; `BINDING HOLDS`
  twice; `pull/140`; index tree `851c5485…` equal to `HEAD^{tree}`; 7 staged paths
  and 3,027/5 matching my own numstat sum.

Seven advisories are recorded above. **None of them blocks**, and each says why in
its own paragraph. The one that came closest — A-1, the commit body's "every pull
request" without the draft qualifier — I weighed against §4.6's "a verdict of 'SAFE
with a defect' is not a landing" and concluded it is not that kind of defect: it has
no counterexample in anything that happened, the population and the claim coincide
wherever a pull request can merge, and the permanent record states it precisely.

Nothing in this landing is refuted by its own artifacts.

RECORDS SAFE
