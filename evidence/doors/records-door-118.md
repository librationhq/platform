# RECORDS DOOR — PR #118

Read-only records door (maker ≠ checker). Base main `c1e30c2`, head `eb44965ce05213eff4f3e0aba6fc23a6af4baa7b`,
branch `the-boot-package-s-checker-is-pinned-to-a-commit-its-self-te`. Working tree clean at head.

This is the second attempt at the narrow cure. PR #117 was closed unmerged on `W/doors/records-door-117.md`
(`DO NOT LAND`, three defects). This attempt carries a banner door (`W/doors/banner-door-handoff-cure.md`,
three rounds, ending `BANNER SAFE`), plus two post-verdict edits nothing has checked.

VERDICT: **SAFE** — three lesser items, none blocking. See the foot of this file.

---

## 1. SHAPE — PASS

```
$ git diff --stat c1e30c2 eb44965
 exchange/THE_HANDOFF.md   |  53 +++++++++++-----
 exchange/check_handoff.py | 152 +++++++++++++++++++++++++++++-----------------
 fix_plan.md               |  76 +++++++++++++++++++++++
 3 files changed, 209 insertions(+), 72 deletions(-)

$ git diff --name-status c1e30c2 eb44965
M	exchange/THE_HANDOFF.md
M	exchange/check_handoff.py
M	fix_plan.md
```

Exactly three paths, all modifications. No `.DS_Store`, no `.pyc`, no additions, no deletions, no renames.

Byte-identity of the two landed `exchange/` files against their `W/` originals:

```
6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2  exchange/THE_HANDOFF.md
6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2  W/THE_HANDOFF.md

1055b36ea223b316afea2e1b79d0f1fcf575005debd2b2b412a6f22641cd9bf7  exchange/check_handoff.py
1055b36ea223b316afea2e1b79d0f1fcf575005debd2b2b412a6f22641cd9bf7  W/check_handoff.py
```

Both pairs identical.

## 2. APPEND-ONLY — PASS

```
$ git diff --numstat c1e30c2 eb44965 -- fix_plan.md
76	0	fix_plan.md

$ git diff -U0 c1e30c2 eb44965 -- fix_plan.md | grep '^@@'
@@ -18,0 +19,76 @@ sorted; checked items are pruned once their proof is in the record.*
```

Zero deletions, one hunk, a pure insertion of new lines 19–94.

Deleting that range reproduces the base byte for byte:

```
$ git show eb44965:fix_plan.md | sed '19,94d' > /tmp/head_minus
$ cmp /tmp/base /tmp/head_minus  →  (silent; identical)
2cf21db16bc899b8fb7e88d6f0a5036150082667ab6e1910a7c6dd2fdbf43e28  base (1,280,057 bytes)
2cf21db16bc899b8fb7e88d6f0a5036150082667ab6e1910a7c6dd2fdbf43e28  head-minus-range (1,280,057 bytes)
```

Placement. Head line 17 is `## Now (top unchecked item = next pass's work)`, line 18 blank, lines 19–93 the
block, line 94 blank, line 95 the next banner `> **⟢ 2026-09-05 · THE CAMPAIGN'S BOOT PACKAGE ENTERS THE
REPOSITORY — THE`. Of the 76 inserted lines exactly one is not `>`-prefixed — the trailing blank at 94 —
so lines 19–93 are one contiguous blockquote, directly under the heading and directly above that banner.

## 3. BANNER AS LANDED = SOURCE — PASS

Stripping `> ` from head lines 19–93 gives 75 lines / 5,528 bytes; `W/banner-handoff-cure.txt` is
1 line / 5,528 bytes. Unwrapping (newline → space, except the terminator):

```
442f78c583121aa74dd4509ccc790f858a2160112318858c84900f33b70a629b  /tmp/landed_unwrapped
442f78c583121aa74dd4509ccc790f858a2160112318858c84900f33b70a629b  W/banner-handoff-cure.txt
```

Identical. Nothing was edited on the way into the file.

## 4. THE TWO POST-VERDICT EDITS — both TRUE; one carries a LESSER

Provenance first. `W/THE_HANDOFF.md` and `W/banner-handoff-cure.txt` are both stamped 14:53;
`W/doors/banner-door-handoff-cure.md` is stamped 14:52. So both edits post-date the `BANNER SAFE`
verdict, as charged, and `W/check_handoff.py` (14:42) was **not** touched after it — the checker the
banner door drove is the checker that landed (sha `1055b36e…`, §1 above).

### 4(a) §1.1's closing sentence — the count is exactly right

Landed text (head lines 165–176, hunk 4):

> Treat those four as the only rows in this table carrying a value you must re-measure by hand; the
> rows that name a path or a commit carry no instrument either, but they do not go stale.

I walked all twelve rows of the landed table against `counts()` in the landed checker:

| row | carries a value? | instrument |
|---|---|---|
| `path` | names a path | none (row class 2) |
| `the commit these numbers are measured at` | names a commit | none (row class 2) |
| `main when this was written` | names a commit | none (row class 2) |
| `working tree` = clean | **yes** | **none** ① |
| `open pull requests` = 0 | **yes** | **none** ② |
| `tracked files` = 692 | yes | `git ls-tree -r --name-only c1e30c2` |
| `merged pull requests to date` = 101 | **yes** | **none** ③ |
| `pull requests closed unmerged` = 16 | **yes** | **none** ④ |
| `migrations` = 123 | yes | `db/migrations/*.sql at c1e30c2` |
| `fix_plan.md` = 18,956 / 30 / 42 | yes | three checker rows |
| `adjudication records` = 121 | yes | `git ls-tree c1e30c2:evals/records` |
| `corpus` = 179 | yes | `CASES_ON_DISK` literal at the pin |

**Exactly four** value-carrying rows with no instrument, and they are exactly the three pull-request
rows plus `working tree`. The edit also cures the banner door's R3-L1 precisely: the previous wording
said "the only **counts**", and `working tree | clean` carries no number. "rows … carrying a value"
is the accurate noun. **The edit is true and is an improvement.**

Independently re-derived, the adjudication-records sub-claims the checker asserts only in prose:

```
$ git ls-tree --name-only c1e30c2:evals/records | wc -l      → 121
$ git ls-tree c1e30c2:evals/records | awk '{print $2}' | uniq -c → 120 blob, 1 tree
$ git ls-tree -r --name-only c1e30c2:evals/records | wc -l   → 125
```

121 top-level, 120 files and one directory, 125 recursively. All three hold.

### 4(a-ii) "they do not go stale" and `main when this was written` — TRUE, but strained → LESSER-1

The row reads:

```
| main when this was written | `c1e30c2`; this landing moves it, so re-measure with `git log --oneline -1` |
```

The clause survives, on a scoped reading: the row's assertion is *"main **when this was written** was
`c1e30c2`"*, and that proposition is permanently true — the landing moves `main`, not the historical
fact. The row title is what does the scoping, and it was chosen deliberately in hunk 1.

But the same paragraph says the four are "the **only** rows in this table carrying a value you must
re-measure by hand", and this row's own cell says "**re-measure** with `git log --oneline -1`". Two
sentences, ten lines apart, one saying only-these-four and one instructing a fifth re-measurement.
They reconcile only if the reader takes "carrying a value" to exclude commit-naming rows (which the
next clause does say) and notices that the instruction is for a *different quantity* — current `main`,
which the row does not claim. Nothing here is false. It asks the reader to hold a distinction the text
never states outright. **LESSER-1, does not block.**

### 4(b) The banner's §9.2b clause — the split is accurate, measured against source

Landed clause: "…says plainly that a machine without the campaign working directory skips sixteen
rows — the ten working-directory paths and the six kills, the worker-id row not among them — and
reads 55 of 55."

Counted in `exchange/check_handoff.py` as landed:

- `WORK_MUST_EXIST` (lines 64–73) — **10** entries, emitted only inside `if os.path.isdir(WORK)` (line 175).
- `KNOWN_KILLS` (lines 92–94) — **6** names; `captures()` returns `[]` at line 153 when `capdir` is absent.
- 10 + 6 = **16**. `MUST_EXIST` = 38, `MUST_NOT_EXIST` = 2, SHA + STATE = 2, `counts()` = 13 rows.
  38+2+10+2+13+6 = **71**; without the two work-dependent groups, 38+2+2+13 = **55**. 71 − 55 = 16.
- The worker-id row lives in `counts()` (line 142), which always runs; with `briefs/` absent the
  `os.path.isdir(bdir)` guard at line 124 leaves `worker = 266` and the claim is 266, so it prints and
  passes. **Not among the sixteen.**

Driven, not just read — see §6. **The clause is accurate in every part.** The other half of the edit
(the context-line correction) is the banner door's R3-L2 cure and is likewise true: base §9.2b said
"every count in §1.1", head says "seven of §1.1's ten counts — the three pull-request rows have no
instrument", and seven is right (tracked, migrations, fix_plan lines, banners-under-Now, banners-whole,
records, corpus).

## 5. THE HUNKS — count PASS; completeness **REFUTED (two unnamed contents)** → LESSER-2

The count first, since this is where #117 died.

```
$ git diff -U0 c1e30c2 eb44965 -- exchange/THE_HANDOFF.md | grep '^@@'
@@ -153 +153,2 @@        §1.1
@@ -156,3 +157,3 @@       §1.1
@@ -160,2 +161,2 @@       §1.1
@@ -164 +165,13 @@        §1.1
@@ -202,2 +215,2 @@       §1.2b  (head 211 = '### 1.2b This document's own landing')
@@ -1505,6 +1518,16 @@     §9.2b  (head 1504 = '### 9.2b Door this document against the repository')
                          → 6
```

**Six.** The banner's headline count is right, at the -U0 convention this campaign has used
throughout (`-U1` and `-U2` both collapse to 3; the #117 door and the banner door both counted 6).
Three sections only: §1.1, §1.2b, §9.2b — matching "the twelve sections are byte-identical outside
the six hunks named above".

Mapping the banner's enumeration onto each hunk:

| hunk | contents in the diff | named? |
|---|---|---|
| 1 | `main` row → `the commit these numbers are measured at` (`c1e30c2`) + `main when this was written` (cell says the landing moves it; `git log --oneline -1`) | ✔ all, incl. 11→12 rows — verified: base table 11 data rows, head 12 |
| 2 | tracked 689→692; merged 100→101; closed-unmerged 15→**16** with the #117 sentence | ✔ all three |
| 3 | `fix_plan.md` 18,834/29/41 → **18,956/30/42**; adjudication records → 121 entries, 120+1, 125 recursive | ✔ both, every number |
| 4 | the new 11-line paragraph; and `On **that** banner count` → `On **the** banner count` | ✔ both |
| 5 | "and the checker in §9.2b will show every path green" → "— it is `c1e30c2` — and the checker in §9.2b should read **71 of 71** on this machine" | ✔ "§1.2b names the commit and the expected 71 of 71" |
| 6 | six discrete contents — see below | **4 of 6** |

Hunk 6's six contents, laid down line by line:

1. `every count in §1.1` → `seven of §1.1's ten counts — the three pull-request rows have no instrument` — **named** (the post-verdict edit; R3-L2's cure).
2. the `--selftest` rewrite (falsifies a row it has just seen pass; the already-failing-row history) — **named** ("describes the new self-test").
3. `A green run reads **71 of 71** on this machine…` — **named**, in THE CURE paragraph ("The checker reads **71 of 71** on this machine").
4. the sixteen-row skip, worker-id carve-out, `55 of 55` — **named** (the post-verdict edit).
5. `The repository counts are read at the pinned commit c1e30c2 rather than in your tree, so a later landing will not red them; if one does, the pin needs moving and that is a finding.` — **named**, in THE CURE ("read at the pinned commit `c1e30c2` … so a later landing cannot red the instrument" + "a failed git call now exits with a sentence saying the pin needs moving").
6. **NOT NAMED (a):** the instruction is cut and rewritten —
   ```
   - fail is not a check. **Run it before you trust §1, §2 or §7, and again after any
   - landing, because a landing moves the numbers.** A FAIL is a fact about the
   + …which proved nothing. **Run both before you trust
   + §1, §2 or §7.**
   ```
   ```
   $ grep -o -i 'run both\|after any landing\|again after' W/banner-handoff-cure.txt  →  NOT PRESENT
   ```
7. **NOT NAMED (b):** `The checker prints one WARN naming the missing directory; the skipped rows are simply absent, not listed. That is not a failure.`
   ```
   $ grep -o -i 'not listed\|simply absent\|are skipped' W/banner-handoff-cure.txt  →  NOT PRESENT
   ```
   The banner's only WARN sentence is a different WARN — §4.4's no-verdict warning ("raised as a WARN
   telling the reader to check the PR before counting a seventh").

So the banner's headline — "**THE PACKAGE CHANGES IN SIX HUNKS, and this is every content of every one
of them:**" — is one clause stronger than the enumeration delivers, and the land message repeats the
overclaim ("the banner enumerates every content of all six"). This also **refutes** the banner door's
R3-L2 assertion that "Every other content of hunk 6 is stated elsewhere in the banner"; that door
named one omission and cured it, but did not lay hunk 6 down line by line. I did, and there are two more.

**LESSER-2, does not block.** Reasons, stated so a stricter reader can weigh them:

- #117 died on the diff's **shape** — "byte-identical apart from two paragraphs" against six hunks — a
  reader would have believed almost nothing changed. Here the shape is exactly right, five hunks are
  enumerated exhaustively, and hunk 6's three substantive changes are all named.
- Neither omission asserts anything false, moves a number, or touches code, a test, a law, a sealed
  path, or anything of his.
- (a) is the removal of an instruction the cure itself makes false — a landing no longer moves the
  numbers — and the banner's own CURE paragraph states exactly that reason, so a reader who trusts the
  banner would *expect* that clause to go. (b) is one descriptive sentence about a WARN the reader sees
  on the first run.
- The banner door refused at round two on a *missing new table row* (R2-③) — a substantive repository
  fact absent from an enumeration the land message certified complete. Neither of these two is of that
  kind, and both are smaller than R3-L2, which that door ruled non-blocking.

*Cure, one clause, if the hand wants the word "every" to be literally true:* append to the §9.2b clause
"…drops the instruction to re-run after every landing, which the pin makes unnecessary, and adds that
the skipped rows are simply absent, not listed."

## 6. THE CHECKER, DRIVEN FROM ITS LANDED PATH — PASS, all three totals as claimed

**Plain run**, `cd /Users/deepankerseth/Work/Libration\ AI\ Platform && python3 exchange/check_handoff.py`:

```
71 of 71 claims hold; 0 FAILED.
EXIT=0
```

WARN lines: **none**. One INFO line:

```
  INFO  §4.4    HELD    42 gate captures held, 6 without a verdict (the six kills plus any run still in flight)
```

The document's §1.2b and §9.2b both claim 71 of 71. Both hold.

**`--selftest`**:

```
  FAIL  §2.3    COUNT   migrations: 123 (claimed 124) — db/migrations/*.sql at c1e30c2
70 of 71 claims hold; 1 FAILED.
SELFTEST OK — falsifying a row that was green turned it red.
EXIT=0
```

Exactly one row red, and it is the row the selftest falsified. No WARN. The guard is real: it
falsifies `migrations`, which the plain run had just shown green, so the `SELFTEST INVALID` branch
(line 197) is not reachable here — which is the #116 door's finding, cured.

**`WORK` repointed at a non-existent directory.** The landed file was not touched; a copy was made and
only the copy edited:

```
$ cp exchange/check_handoff.py /tmp/rd118_check_nowork.py
$ sed -i '' 's|^WORK = .*|WORK = "/tmp/rd118-no-such-campaign-dir"|' /tmp/rd118_check_nowork.py
$ grep -n '^REPO\|^WORK' /tmp/rd118_check_nowork.py
25:REPO = "/Users/deepankerseth/Work/Libration AI Platform"
26:WORK = "/tmp/rd118-no-such-campaign-dir"

$ python3 /tmp/rd118_check_nowork.py
  WARN  §7.1    ABSENT  the campaign working directory /tmp/rd118-no-such-campaign-dir does not exist on this
55 of 55 claims hold; 0 FAILED.
EXIT=0
```

`<work>` rows printed: **0**. `KILL` rows printed: **0**. 71 − 55 = **16**, exactly the ten + six.
COUNT rows still 13, and the worker-id row is among them, green on its fallback:

```
  PASS  §2.4 · §4.10   COUNT   next free worker id: 266 (claimed 266) — one past the highest SPINE_TEST_WORKER in any brief under briefs/
```

Every claim in item 4(b) is therefore driven as well as read. The document claims 71 of 71 here and
55 of 55 there; both are what the instrument prints.

*(Not charged, recorded as context: `W/captures/ci-raw-118.txt` shows the second oracle green —
AI code review, console witnesses, six shards and the success-condition, nine checks, all `success`.)*

## 7. COMMIT = PR — PASS

```
$ git log -1 --format=%B eb44965            → 47 lines / 2899 bytes
$ wc -c W/land-msg-handoff-cure.txt         → 46 lines / 2898 bytes
```

Trimmed of trailing newlines, byte-identical:

```
c5941ddb8350b14a0b77d14dbce19d219c47de3e478ffe325c7671c8751907b5  commit %B (trimmed)
c5941ddb8350b14a0b77d14dbce19d219c47de3e478ffe325c7671c8751907b5  W/land-msg-handoff-cure.txt (trimmed)
```

The difference is exactly one trailing blank, as expected.

PR body against `%B` minus the subject and its blank line:

```
4d82e0a4fb5589d768ac7e467d6618940eec63e84635fa8e55d0c781640395ba  PR #118 body
4d82e0a4fb5589d768ac7e467d6618940eec63e84635fa8e55d0c781640395ba  tail -n +3 of the commit
```

No CR characters in the body. Title against subject: both **102** bytes, `cmp` silent —

> the boot package's checker is pinned to a commit, its self-test made real, and section 1.1 re-measured

Subject 102 < 120. Longest line in `%B`: **102**. Lines ≥ 120 in `%B`: **0**. Lines ≥ 120 in the PR
body: **0** (longest 76). Both trailers present, on lines 45–46, naming Claude Opus 5:

```
Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

PR #118 is OPEN, not a draft, base `main`, head `the-boot-package-s-checker-is-pinned-to-a-commit-its-self-te`,
and carries **one** commit — `eb44965`.

## 8. NOTHING OF HIS — PASS

```
$ git diff c1e30c2 eb44965 | grep '^-' | grep -E '⌁|⚑'   → no output
```

No deleted line carries either glyph. Counted whole-file rather than line-by-line, so a wrapped span
cannot hide:

| file | ⌁/⚑ at base | at head |
|---|---|---|
| `exchange/THE_HANDOFF.md` | 5 | 5 |
| `exchange/check_handoff.py` | 0 | 0 |
| `fix_plan.md` | 61 | 61 |

Unchanged in all three.

Sealed paths. §2.1 as landed names twelve, plus `sheets/*` in the stronger sense of §2.2:
`.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`,
`loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`,
`AGENTS.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`. The diff's three paths
are none of them.

```
$ git diff --name-only c1e30c2 eb44965 | grep -E '^sheets/|founder-lane|DOSSIER|ANSWERS|\.env'  → NONE
```

No blank filled: the placeholder count is unchanged base→head in both edited `exchange/` files
(1 → 1 each), and `crucible/boot.sh` still carries `CRUCIBLE_TIP="<40-char sha, written at freeze>"` —
which the checker asserts as a row and which passed (`§1.3 STATE … NOT STAMPED`). The stamp has not
been taken early.

No credential: added lines grepped for `sk-`, `ghp_`, `github_pat`, `AKIA`, `BEGIN … PRIVATE KEY`,
`password=`, `token=`, `secret=`, `api_key` — **no matches**.

## 9. THE CAPTURE, AND THE COUNTING TRAP — PASS; the six kills are still six

`W/captures/land-capture-handoff-cure-2.txt`, 460 lines / 52,391 bytes.

```
435: == RESULT: GREEN ✅ ==
  9: -- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
436: -- 4b · after verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
448: https://github.com/librationhq/platform/pull/118
```

`BINDING HOLDS` twice, both sides of verification, both with **0 declared held paths** — nothing was
kept out of the commit.

Index tree:

```
13: -- 4 · verifying · index tree 61d9e3e5051f4905c36619324b88fbf7cd3d8d01
$ git rev-parse eb44965^{tree}          → 61d9e3e5051f4905c36619324b88fbf7cd3d8d01
```

Equal. And `-- 5 · GREEN · index tree unchanged` — the tree verified is the tree committed.

One complete run: phases `1 · 2 · 3 · 3b · 4 · 4b · 5 · 6`, each appearing exactly once, in order,
with `-- 1 · derived from the tree: 3 dirty path(s), 0 declared held` matching the three-path diff and
`3 files changed, 209 insertions(+), 72 deletions(-)` at the commit line matching `--stat` from §1.
No second start, no restart marker.

**The counting trap.** The hand measured this file mid-run at 411 lines with no verdict and nearly
recorded a seventh kill — the second such near-miss in one day. It is finished: 460 lines, verdict at
435. Enumerated independently of `KNOWN_KILLS`, over every `land-capture-*` in `W/captures` except the
`TRUNCATED-SNAPSHOT`:

```
held: 42
without a RESULT: line:
  land-capture-arc2-ledger.txt
  land-capture-arc3-ledger.txt
  land-capture-arc5-ledger.txt
  land-capture-arc5b.txt
  land-capture-freeze-hardening-2.txt
  land-capture-manifest-rows-3.txt
```

**Six, and they are exactly the six of `KNOWN_KILLS` (lines 92–94).** `land-capture-handoff-cure-2.txt`
carries a `RESULT:` line and is **not** among them. The checker agrees from the other direction: its
INFO row reads "42 gate captures held, 6 without a verdict", and it emitted **no** `NO VERDICT` WARN —
which it would have, for any seventh. The near-miss did not reach the record.

---

# VERDICT: **SAFE**

All nine charged items drove clean on the blocking questions. Nothing is refuted that bears on the
landing's integrity: the shape is exactly three modifications; `fix_plan.md` is provably append-only
and reproduces its base to the byte when the inserted range is removed; the banner in the repository is
byte-identical to its source once unwrapped; the two post-verdict edits are both **true**, and 4(b)'s
sixteen-row split I drove against the landed checker rather than reading it; the checker prints
71 of 71, a real one-row selftest, and 55 of 55 with `WORK` gone; commit, PR body and title agree to
the byte with the sole expected trailing blank; no glyph line was deleted, no sealed path touched, no
blank filled, no credential added; and the capture is one complete run whose index tree is the head's
tree, with the six recorded kills still exactly six and this run not among them.

The one item **refuted** is the completeness of the banner's hunk enumeration (§5), and it does not
block. It is filed as LESSER-2 with the reasoning shown, including the reasons a stricter door could
rule it the other way.

## LESSER — three, none blocking

**LESSER-1 · "they do not go stale" sits awkwardly beside a cell that says "re-measure".**
§1.1's new closing sentence calls the four uninstrumented rows "the only rows in this table carrying a
value you must re-measure by hand", while `main when this was written` says in its own cell "this
landing moves it, so re-measure with `git log --oneline -1`". Both are true — the row's assertion is
scoped by its title and never goes stale, and the re-measurement it names is for a *different*
quantity, current `main`. But the reconciliation is left to the reader. *Cure, if wanted: "…but they do
not go stale; the `main when this was written` cell points at today's `main`, which is a different
number from the one the row claims."*

**LESSER-2 · The banner's "every content of every one of them" is one clause stronger than its
enumeration, and the land message repeats it.** Two contents of hunk 6 are named nowhere in either
text: the removal of "**Run it** before you trust §1, §2 or §7, **and again after any landing, because
a landing moves the numbers**" (now "**Run both** before you trust §1, §2 or §7"), and the added
sentence "The checker prints one WARN naming the missing directory; the skipped rows are simply absent,
not listed. That is not a failure." Grep for `run both` / `after any landing` / `not listed` /
`simply absent` in `W/banner-handoff-cure.txt` returns nothing. This also refutes the banner door's
R3-L2 line "Every other content of hunk 6 is stated elsewhere in the banner". Non-blocking for the four
reasons in §5; the one-clause cure is there too. **This is the item a stricter records door would take
differently, and it is the same species — though not the same magnitude — as the defect that closed
#117.**

**LESSER-3 · (observation, disclosed) `open pull requests | 0` is false while #118 is open.**
The row is one of the four the new paragraph explicitly excepts as "a snapshot of a moment … no
instrument", and §1.2b tells the reader they are reading post-landing, so the document discloses this
itself and no instrument can red on it. Recorded only so the next hand knows it was seen and ruled, not
missed.

## Not findings, recorded so they are not re-derived

- `-U0` is the hunk convention this campaign counts in; `-U1`/`-U2` collapse these six to three. The
  #117 door, the banner door and this door all counted at `-U0`.
- `W/check_handoff.py` was **not** touched after the `BANNER SAFE` verdict (14:42 vs 14:52); only
  `THE_HANDOFF.md` and the banner text were (both 14:53). The checker the banner door drove is the one
  that landed.
- CI on #118 is green on all nine checks (`W/captures/ci-raw-118.txt`) — the second oracle, which is
  not the same oracle as the gate.
