# Records door — pull request #148, "the door's manifest fix" (landing C)

**Door:** records door (§4.7), independent of the coordinator, the maker and the three doors that judged this package.
**Model:** Claude Fable 5.1 (`claude-fable-5-1`). **Effort:** maximum.
**Pull request:** `librationhq/platform#148` · head `b47aa3b7cba886606cd6cc63a4b7181a725f678f` · base `main` at `68f5d7af034d66243ddca47cc7a22ca1deb3f6db`.
**Judged by:** §4.7 of `exchange/THE_HANDOFF.md`, read from `main`. **This landing does not touch that file** — proved below — so `main`'s text is the mandate without qualification.
**Read from:** the founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform`, read-only throughout — `git show`, `git diff`, `git log`, `git cat-file`, `git rev-list`, `git rev-parse`, `git status`, `git reflog`, `git stash list` only. No branch changed, no pull, no stash, nothing written. The campaign directory was read; the only file I wrote anywhere is this one, plus scratch under `~/.claude/jobs/b731f75e/tmp/rdoorC/`, now removed.
**GitHub:** `gh pr view`, `gh api` GETs, `gh run view`, `gh run download`, `gh variable list`. Nothing posted, no review, no comment, no merge.
**Convention:** every id of ten digits or more carries a middle dot after its fifth digit, so the repository's own fictional-register guard does not read it as a telephone number. sha256 and tree digests are written **whole** — `PHONE` is bounded on both sides by a hex guard, and a dot inside a digest would corrupt the one thing here whose byte-exactness matters most.

---

## §4.7 is `main`'s text, and this landing leaves it alone

```
$ git diff --stat main...b47aa3b -- exchange/THE_HANDOFF.md
(no output)
$ git diff --name-only main b47aa3b
fix_plan.md
packages/spine/tests/test_door_verdict.py
session/HANDOFF_LOG.md
tools/door.py
```

The file is not in the diff. The mandate I applied is `git show main:exchange/THE_HANDOFF.md`, §4.7, literally.

---

## Fact 1 — Shape — **HOLD**

### 1a · The diff touches exactly the expected paths, and nothing else

```
$ git show --stat b47aa3b
 fix_plan.md                               |  72 ++++++
 packages/spine/tests/test_door_verdict.py | 382 +++++++++++++++++++++++++++++-
 session/HANDOFF_LOG.md                    |  36 +++
 tools/door.py                             | 180 ++++++++++++--
 4 files changed, 643 insertions(+), 27 deletions(-)
```

**Four paths, the four the brief names.** `git rev-list --parents -n 1 b47aa3b` gives `b47aa3b… 68f5d7af…` — a single commit whose only parent is the declared base, so the branch diff and the commit diff are the same object and there is no second commit hiding a fifth path.

### 1b · `fix_plan.md` is append-only, in the strict sense

```
$ git diff --numstat main b47aa3b -- fix_plan.md
72	0	fix_plan.md
$ git diff main b47aa3b -- fix_plan.md | grep -c "^-[^-]"
0
```

Zero deletions is necessary, not sufficient — §4.7 also asks that **every base line is present in order**. I walked the base as a subsequence of the head:

```
base lines: 20625   head lines: 20697
subsequence holds: True
```

**Every one of the 20,625 base lines appears in the head, in order.** The 72 added lines are the whole of the change.

### 1c · The inserted block is one blockquote directly under the `## Now` anchor

```
@@ -16,6 +16,78 @@ sorted; checked items are pruned once their proof is in the record.*
 
 ## Now (top unchecked item = next pass's work)
 
+> **⟢ 2026-09-11 · THE DOOR NO LONGER INLINES WHAT ITS MANIFEST SAYS IT
+> EXCLUDED, AND A CAPTURE WHOSE NAME GIT QUOTES REACHES THE JUDGE.** 2 tracked
```

The insertion begins on the line after the single blank under the anchor. Of the 72 added lines, **70 begin `>`** and are contiguous — one blockquote, no second one. The remaining two are blank:

```
$ git diff main b47aa3b -- fix_plan.md | grep "^+" | grep -v "^+++" | grep -v "^+>" | od -c
0000000    +  \n   +  \n
```

Two trailing blank lines where the base had one between the anchor and the first banner. Cosmetic; **see finding 3.** It does not disturb "one blockquote directly under the anchor", which is what the mandate asks.

### 1d · One appended `session/HANDOFF_LOG.md` entry, of type `landing`

```
$ git diff --numstat main b47aa3b -- session/HANDOFF_LOG.md
36	0	session/HANDOFF_LOG.md
$ git diff main b47aa3b -- session/HANDOFF_LOG.md | grep -c "^+## "
1
$ git diff main b47aa3b -- session/HANDOFF_LOG.md | grep "^+## "
+## 2026-09-11T03:35:17+0530 · claude-code · landing
```

Hunk `-347,3 +347,39` with no trailing context — appended at end of file. **Exactly one entry, and its type is `landing`.**

---

## Fact 2 — The doored files are the doored bytes — **HOLD**

### 2a · The two package files, sha256 at the landed commit, against the pins

```
$ git show b47aa3b:packages/spine/tests/test_door_verdict.py | shasum -a 256
4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee
$ git show b47aa3b:tools/door.py | shasum -a 256
c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f

$ cat build/manifest2-package-pins.txt
main  68f5d7af034d66243ddca47cc7a22ca1deb3f6db
4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee  packages/spine/tests/test_door_verdict.py
c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f  tools/door.py
```

**Full 64-character match on both, and the pins' first line names the base this landing declares.**

### 2b · The code door's **last** reported sha is the landed sha — and the trap this time was a delta the door never saw

`code-door-manifest2.md` runs to four verdicts (`CODE REFUSED`, then `CODE SAFE` at DELTA ROUND, ROUND 2 and ROUND 3). Its last word, DELTA ROUND 3 — 2026-09-11 00:55 IST, opens:

> *"Digests measured first: `tools/door.py` `c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f` (**635** lines), `packages/spine/tests/test_door_verdict.py` `4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee` (**1260** lines, **58** tests). Both MATCH."*

Those are the landed digests. **But the maker filed a DELTA 4 at 01:02 IST — seven minutes after the code door's last round — which no code door judged.** That is the one place this fact could have failed. It did not, and the maker made it checkable rather than asking to be believed:

> *"**REPORT ONLY. The package is untouched.** Measured at the start of this delta and again at its end: `c2182b2e…  tools/door.py` / `4675266a…  packages/spine/tests/test_door_verdict.py`. Both unchanged — the doored CODE SAFE digests. No file was edited in this delta except this report."*

I do not have to take that on trust: the digests in the tree at `b47aa3b` **are** the code door's DELTA ROUND 3 digests, so whatever DELTA 4 did, it did not move the bytes. DELTA 4 is a correction to the maker's own rubric population table (a `git rev-parse <commit>:<path>` that prints its argument back on stdout with exit 128, which its DELTA 3 script had read as a blob id). It touches no landed file.

### 2c · The banner in the tree is the doored banner

The banner lands wrapped at ~78 columns behind `> ` prefixes; the doored snapshot is unwrapped. I unwrapped the tree's copy — strip `> `, join runs of non-blank lines with a single space, keep paragraph breaks — and compared to the snapshot:

```
blockquote lines: 70   unwrapped paragraphs: 4
$ diff <unwrapped-from-tree> build/banner-manifest2-as-doored.txt
IDENTICAL
```

**Character for character.** Read back wrap-safe, so no span that wrapped could be missed.

### 2d · The three artifact digests the brief pins

```
build/banner-manifest2.txt               34e8069554c75a7f
build/land-msg-manifest2.txt             7377748fe4bfd135
build/manifest2-package-pins.txt         f0de4b6c073dcfd9
```

All three equal the values the brief carries.

### 2e · The three doors' last verdicts, read from their own last lines

| door | report | last section | last line |
|---|---|---|---|
| code | `doors/code-door-manifest2.md` (1,527 lines) | DELTA ROUND 3 | `CODE SAFE` |
| scripts | `doors/scripts-door-manifest2.md` (2,125+ lines) | DELTA ROUND 10 | `SCRIPTS SAFE` |
| banner | `doors/banner-door-manifest2.md` | final round | `BANNER SAFE` |

The scripts door's path to `SCRIPTS SAFE` runs through a `SCRIPTS REFUSED` at DELTA ROUND 7 (M-27, BLOCKING — a window guard that failed to a trailing slash) and its close at ROUND 8. The code door's runs through `CODE REFUSED` at round 1 (a pathspec directory-prefix defect that hid a file from the brief) and its close at the DELTA ROUND. Both refusals are cured and re-witnessed by the door that made them.

---

## Fact 3 — Banner facts, sentence by sentence — **HOLD**, with two advisories

Every figure below is re-derived here from the tree, the diff or a door's own text. The CI door marked several of these NOT VERIFIABLE because the brief gave it only the diff; I have the repository, so I can close them.

### 3a · The shape and package sentence

| claim | measurement | verdict |
|---|---|---|
| "2 tracked files are rewritten" | two `M` entries outside the two prose files | ✅ |
| staged bytes `4675266aea6da70d` / `c2182b2e9e0adf45` | full digests at `b47aa3b`, fact 2a | ✅ |
| "on `main` at `68f5d7a`" | `git rev-parse main` = `68f5d7af034d…` | ✅ |
| land message `7377748fe4bfd135` | `shasum -a 256 build/land-msg-manifest2.txt` | ✅ |
| "4 paths in all" | `git diff --name-only` → 4 | ✅ |
| "8 hunks" | `grep -c "^@@"` over the two code files → **8** | ✅ |
| "535 lines added, 27 removed" | `+` minus `+++` → **535**; `-` minus `---` → **27** | ✅ |
| "goes from 46 to 58 witnesses, 12 of them new" | `def test_` at `main` → **46**; at `b47aa3b` → **58**; added → **12**; removed → **0** | ✅ |
| "all 12 entries of `tools/session.py`'s own `SEALED`" | `SEALED` at `b47aa3b` enumerated → **12** entries | ✅ |
| "The cap stays 800,000 bytes and the manifested prefixes stay (`"evidence/captures/",`)" | fact 5c | ✅ |

The endpoints 46 and 58, and the `SEALED` population of 12, are the two the CI door could not reach from a diff. **Both hold.**

### 3b · The defect paragraph

The measurement the banner reports — *"one synthetic rename of a 189,531-byte tracked file into the prefix … the previous program's brief carried the moved file's marker line 1 time(s) and exited 0; this landing's brief carries it 0 times, exits 0, and its manifest names the rename on 1 line, status `R`, both paths, the new path's bytes and sha256"* — is the code door's own section D, copied from that door's text:

> *"Blob at head measured by me: **189,531 bytes**, sha256 `19d15c263539f2025ef36aecfc1c808482f0ca35fe3d14a7d57aa446898376eb`."*
>
> | door | exit | user turn | `class SmsAdapter:` occurrences | manifest |
> |---|---|---|---|---|
> | `main` | **0** | 196,526 | **1** (the whole body inlined under the old path) | `R⇥…rename.txt⇥189531 bytes⇥sha256 19d15c26…` |
> | **staged** | **0** | **3,568** | **0** | `R⇥…rename.txt⇥189531 bytes⇥sha256 19d15c26…⇥from packages/spine/tests/test_confession.py` |
>
> *"Exactly one manifest line, of the required five-field shape."*

**CONFIRMED.** The `1 time(s)` spelling is a plural-template artifact — see finding 4.

### 3c · The "what holds" paragraph, against the code

*"the size the cap is measured against is the larger of the diff BEFORE the exclusion and the diff after it"* — `tools/door.py` at `b47aa3b`:346–355:

```python
    diff = git(root, "diff", diff_range, "--", ".", *exclude)
    size = len(diff.encode())
    if moved_from:
        diff = git(root, "diff", diff_range, "--", ".", *exclude, *moved_from)
        size = max(size, len(diff.encode()))
    if size > MAX_DIFF_BYTES:
        raise CouldNotJudge(...)
```

**`max`, exactly as claimed.** ✅

*"When the old side … is also the parent of another path the same landing changes, the exclusion is not applied … and the moved body stays inlined under its old name; the manifest header then says so, naming that old name."* — `door.py`:332–336 and the `caveats` block at :369ff:

```python
            if status == "R":
                if any(p.startswith(field[-2] + "/") for p in at_head):
                    inlined_old.append(field[-2])
                else:
                    moved_from.append(":(exclude,literal)%s" % field[-2])
```

✅ — and the plural is written out, which a code door drove at two collisions in one range.

*"The briefs the door builds for ordinary landings are unchanged: rebuilt for the two most recent real landings, each is byte-identical to the previous program's, manifest lines included."* — the code door measured both:

> | `27454de…2961a1f` (0 manifested) | `cmp` exit 0 — **byte-identical**, sha256 `afb1a91cfd2ce398…` both |
> | `a1b6a4f…27454de` (**38** real capture manifest lines) | `cmp` exit 0 — **byte-identical**, sha256 `5a6b79294eeb074b…` both |

**Two landings, both byte-identical, one of them with 38 real manifest lines.** ✅ I add a third reading of the same universal below, on this landing's own range — see the self-source section.

### 3d · The "not claimed" paragraph

| claim | measurement | verdict |
|---|---|---|
| a COPY's source stays inlined | `if status == "R"` — only a rename reaches `moved_from` | ✅ |
| `PATHS CHANGED` shows git's quoted spelling, the manifest the real name | `paths` goes in raw at :407; the manifest renders `show(unquote(...))` | ✅ |
| the two landed records are not edited | both exist at `b47aa3b`, neither is in the diff | ✅ |
| the self-source hole is unchanged in class | `git diff main b47aa3b -- .github/workflows/door.yml` → **0 lines** | ✅ |

### 3e · The dates, and which clock

The banner is stamped `2026-09-11`; the log entry `2026-09-11T03:35:17+0530`; the commit author date `Fri Sep 11 03:55:21 2026 +0530`. All three are the same local clock (IST, `+0530`). In UTC the commit is `2026-09-10T22:25:21Z`, which is why GitHub shows the PR opened `2026-09-10T22:25:25Z`. **Consistent; a local-time convention, not a contradiction.** The CI door reached the same reading from the diff alone.

### 3f · An account of another door's refusal

§4.7's clause is *"an account of another door's refusal must be copied from that door's own text."* **The banner carries no account of a refusal**, so the clause has no subject in the banner. The landed **code comments** do narrate one, and the CI door marked them NOT VERIFIABLE for want of the door text. I have the door text; **see finding 5**, where both narrations check out against the code door's own words.

---

## Fact 4 — Commit = PR — **HOLD**, in the strongest form available

### 4a · The commit message IS the doored land message

```
$ git log -1 --format=%B b47aa3b | <strip the single trailing newline %B appends>
$ diff - build/land-msg-manifest2.txt
IDENTICAL
```

3,307 bytes on both sides. `git log --format=%B` terminates its output with a newline of its own; that one byte is the whole of the difference and it is git's, not the landing's. `build/land-msg-manifest2-as-doored.txt` is 3,307 bytes likewise.

### 4b · The PR body is that body, trailers included

```
$ diff <commit %b, trailing newline stripped> <PR body>
47c47,48
< Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
\ No newline at end of file
---
> Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
> 
```

**Identical through all 47 lines**, differing only in a trailing newline GitHub stores. §4.7 asks for equality *modulo trailers*; here the trailers are present on both sides and equal, which is stronger.

### 4c · The subject is the title

```
commit subject : door: the door no longer inlines what its manifest says it excluded, and a capture whose name git quotes reaches the judge
PR title       : door: the door no longer inlines what its manifest says it excluded, and a capture whose name git quotes reaches the judge
equal          : YES
```

The CI door could not check this — the PR title was not in its brief, and it said so rather than assuming. It holds.

### 4d · The trailers

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Both present, both as the brief specifies, on the commit and on the PR body.

---

## Fact 5 — Nothing of his — **HOLD**

### 5a · No mark moved

27 removed lines in the whole diff. Screened for both marks by codepoint, not by eye:

```
U+2301 ⌁ on removed lines : 0
U+2691 ⚑ on removed lines : 0
U+27E2 ⟢ on removed lines : 0     (the banner mark, checked for completeness)
```

And on the 643 added lines: **0** carrying ⌁, **0** carrying ⚑. Nothing of his was removed and nothing of his was forged.

### 5b · No never-open path, no sealed path

```
$ git diff --name-only main b47aa3b | grep -E "^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|DOSSIER|crucible/ANSWERS)"
(no output)
```

The four paths are `fix_plan.md`, `packages/spine/tests/test_door_verdict.py`, `session/HANDOFF_LOG.md`, `tools/door.py`. I enumerated `SEALED` at `b47aa3b` — 12 entries — and **none of the four is among them.** I opened nothing under the never-open set; the only thing I read of `tools/session.py` is its `SEALED`, `PHANTOMS` and `NEVER_OPEN` declarations, which are the wall's own list, not what it guards.

The window's own capture agrees, independently:

```
-- no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package
```

### 5c · The two wall constants are byte-identical to `main`'s

```
--- main ---
132:MAX_DIFF_BYTES = 800_000
139:MANIFEST_PREFIXES = ("evidence/captures/",)
--- b47aa3b ---
147:MAX_DIFF_BYTES = 800_000
154:MANIFEST_PREFIXES = ("evidence/captures/",)
```

The line numbers moved because 158 lines landed above them. **The values did not.** This landing changes what the door does at the edge of those constants, not the constants — which is what the banner claims.

### 5d · No blank is filled

The landed log entry's *"what is next"* leaves the founder's item where it was: *"Then the founder's word on the stamp, docket item 0, which is the next act and is his."* Nothing in the diff answers a question reserved to him.

---

## Fact 6 — The capture — **HOLD**

One complete run of the landing control, `captures/land-capture-manifest2.txt`, 52,448 bytes. Counted by me, not read off a summary:

| marker | count |
|---|---|
| `RESULT: GREEN` | **1** |
| `BINDING HOLDS` | **2** |
| `pull/148` | **1** |
| `DO NOT LAND` | **0** |
| `RESULT: RED` | **0** |

The two bindings are the two the ceremony requires, on either side of verification:

```
 10: -- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
437: -- 4b · after verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
```

**The index tree it verified is the tree that landed:**

```
 14: -- 4 · verifying · index tree 6c126b3d513fb264338d7668526f25bfa063c8ae
$ git rev-parse b47aa3b^{tree}
6c126b3d513fb264338d7668526f25bfa063c8ae
```

The run opens on `main` at `68f5d7a` with 4 dirty paths and 0 declared held, and closes having committed `b47aa3b` (`4 files changed, 643 insertions(+), 27 deletions(-)`), pushed, and opened `pull/148`. The control does not merge, by decision, and it says so in its own closing text — including the standing warning that the gate ran Python 3.14.3 while `ai-code-gates.yml` pins 3.12, so **a green gate is a necessary witness and not a sufficient one.**

The window's capture (`captures/window-manifest2.txt`) corroborates the shape independently: pins matched, sealed and never-open clear, both constants unchanged, `fix_plan: +72 -0`, `dirty paths: 4`, `banner present whole and wrap-safe: 1`, `HANDOFF_LOG: one entry appended`, log entry `type landing`.

---

## Fact 7 — The model that judged — **HOLD**, recorded in full

### 7a · The meta line, which is the harness's own answer

The door's posted review opens:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 24058/50238; notional API cost as the harness reports it: $3.012002_`

**Model served: `claude-haiku-4-5-20251001`, `claude-fable-5-1`. Effort requested: `xhigh`.**

This is a read-back and not a self-report: `door.py` builds the line from the harness's `modelUsage` after the call returns, keyed by what actually served, and the effort half is expressly the value *asked for* — which is what §4.7's wording ("read back from the harness's own answer, not from the request") requires each half to be. The two-model shape is the established one for this configuration, not an anomaly: PR #145, #146 and #147 all posted the same pair under the same variables.

### 7b · The repository variables — read, not inferred

```
$ gh variable list --repo librationhq/platform
DOOR_EFFORT        xhigh   2026-09-10T06:02:33Z
DOOR_HARD_TIMEOUT  2800    2026-09-10T06:02:32Z
DOOR_MODEL         fable   2026-09-10T10:13:43Z
```

None is empty, so **none is the program's own fallback** (`door.yml`:18 names those as `best` and `max`). The run log confirms all three reached the Judge step:

```
2026-09-10T22:25:50.5496661Z   DOOR_MODEL: fable
2026-09-10T22:25:50.5496989Z   DOOR_EFFORT: xhigh
2026-09-10T22:25:50.5497325Z   DOOR_HARD_TIMEOUT: 2800
2026-09-10T22:35:22.3023086Z -- verdict: SAFE
```

**The pin was honoured** — `fable` was asked for and `claude-fable-5-1` served. The Judge step ran 22:25:50Z → 22:35:22Z, **9 min 32 s**, comfortably inside the 2,800 s hard timeout.

### 7c · Was it the most capable the harness could reach that day?

§4.7 asks for a judgment and forbids asserting one the artifacts do not carry. Fable was demonstrably reachable on this path — it served. On the harness's published ordering as read into the campaign's design record (`build/harness/DESIGN.md`, the amendment at :112–116, quoting the live model-config page's definition of the `best` alias: *"Uses the model the `fable` alias resolves to where Fable is available to you, otherwise the same model as `opus`"*), Fable is the top of the ladder wherever it is reachable and `opus` is the otherwise-branch.

**So: on the harness's own published ordering, the served model was the most capable it could reach on that path that day.** I carry the hedge that makes this honest rather than dropping it: this rests on the harness's published definition of `best` as read into the campaign's design record, **not on a measurement I made of the harness's roster on 2026-09-10.** I did not, and could not from here, enumerate that roster.

`xhigh` is the **second-highest** of `low|medium|high|xhigh|max`. Ruling 7 asks for the most capable model at its highest **or second-highest** effort, so `xhigh` is inside the ruling, not a substitution needing forgiveness; the drop from `max` and the raise of the timeout to 2,800 s were made after PR #143's first attempt hit the 2,400 s ceiling, and are recorded. `DOOR_MODEL=fable` remains a **family pin** rather than the `best` alias — a standing configuration note carried from records-door-147, not a defect of this landing: a family pin has no otherwise-branch and would not degrade gracefully if Fable were ever unreachable. Here it did not have to.

### 7d · The door's own section 7, and why the fact still keys on the meta line

The review's section 7 reads:

> *"Meta line: I cannot read the harness's own answer from inside it; the `model served: …` line is the harness's to append from its response, not mine to assert from the request. Model served: NOT ESTABLISHED. Effort requested: NOT ESTABLISHED. `DOOR_MODEL`/`DOOR_EFFORT` (`gh variable list`): no reading in this evidence — NOT ESTABLISHED … Whether the served model was the most capable available under ruling 7: the artifacts cannot establish it, and I do not assert it. The `Co-Authored-By` trailer names the *maker's* model, not the door's, and is not evidence of what judged."*

This is the judging model saying, correctly, that *it* was not told — and, unlike #147's flat contradiction, **saying why**, and refusing to infer the answer from the request or from a maker's trailer. The meta line above it is written by `door.py` from the harness's JSON *after* the model returns, so the model cannot see it. §4.7 keys the fact on the meta line and expressly says to read it from the harness's answer. **The fact holds on the meta line, and the door's paragraph is a correct disclaimer rather than evidence against it.** See finding 2.

---

## The check runs — ten, every one `completed | success`

`gh pr view 148 --json statusCheckRollup` reports **10**, across two workflow runs:

| # | name | status | conclusion | started → completed (UTC) | job id |
|---|---|---|---|---|---|
| 1 | shard 1 of 6 | COMPLETED | **SUCCESS** | 22:25:33 → 22:34:22 | 10307·2017173 |
| 2 | shard 2 of 6 | COMPLETED | **SUCCESS** | 22:25:33 → 22:35:31 | 10307·2017118 |
| 3 | shard 3 of 6 | COMPLETED | **SUCCESS** | 22:25:34 → 22:36:34 | 10307·2017151 |
| 4 | shard 4 of 6 | COMPLETED | **SUCCESS** | 22:25:35 → 22:37:47 | 10307·2017093 |
| 5 | shard 5 of 6 | COMPLETED | **SUCCESS** | 22:25:33 → 22:34:22 | 10307·2016964 |
| 6 | shard 6 of 6 | COMPLETED | **SUCCESS** | 22:25:34 → 22:32:00 | 10307·2017021 |
| 7 | console witnesses (vitest) | COMPLETED | **SUCCESS** | 22:25:33 → 22:27:04 | 10307·2016696 |
| 8 | success-condition (the oracle) | COMPLETED | **SUCCESS** | 22:37:49 → 22:37:52 | 10307·5165214 |
| 9 | AI code review (advisory) | COMPLETED | **SUCCESS** | 22:37:55 → 22:38:01 | 10307·5188049 |
| 10 | the door (libration-door) | COMPLETED | **SUCCESS** | 22:25:34 → 22:35:29 | 10307·2017052 |

Rows 1–9 are run **34537·376490** (`ai-code-gates.yml`); row 10 is run **34537·376447** (`door.yml`). Both on run attempt 1 — no retry, nothing re-run to green. The only annotation on either is GitHub's own Node 20 deprecation notice against `actions/checkout@v4`, `actions/create-github-app-token@v1`, `actions/setup-python@v5` and `actions/upload-artifact@v4` — an infrastructure notice, not a finding against this landing.

The door job's last step printed:

```
2026-09-10T22:35:25.4960807Z RECORDS SAFE
```

`gh pr view 148` reports `mergeable: MERGEABLE`, `mergeStateStatus: CLEAN`, `reviewDecision: APPROVED`.

---

## The reviews — one, by the App, and it is therefore the latest

| author | type | user id | state | submitted (UTC) | review id |
|---|---|---|---|---|---|
| `libration-door[bot]` | Bot | 32719·6124 | **APPROVED** | 2026-09-10T22:35:25Z | 51729·20220 |

**Total reviews on the pull request: 1.** It is the App's, it is an APPROVE, and being the only one it is trivially the latest. The run log shows it posted by the workflow's own hand:

```
2026-09-10T22:35:25.4714065Z posted review 51729·20220 as libration-door[bot]: APPROVED
```

The event was chosen by exit code, in the workflow's own `case` (`0) EVENT=APPROVE`, `1) EVENT=REQUEST_CHANGES`, `*) EVENT=COMMENT`), with `CODE: 0`. The review body is `door-report.md` alone, never the brief — a shape a code door forced after an earlier version posted the tail of the transcript, 96% of it the maker's own diff pasted back at the pull request.

The PR author is `DeepankerSeth`, a human account, distinct from the App — so GitHub's own rule that an author cannot approve their own pull request is not in play, and maker ≠ checker holds by mechanism here.

---

## The commit, as an object

| | |
|---|---|
| sha | `b47aa3b7cba886606cd6cc63a4b7181a725f678f` |
| parent | `68f5d7af034d66243ddca47cc7a22ca1deb3f6db` — the declared base, single parent |
| tree | `6c126b3d513fb264338d7668526f25bfa063c8ae` — equal to the gate's verified index tree |
| author | Deepanker Seth, `Fri Sep 11 03:55:21 2026 +0530` |
| subject | equal to the PR title, byte for byte |
| body | equal to the doored land message, byte for byte |
| trailers | `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` · `Claude-Session: …session_01YFfPWDSsYgctqBHAZnwTs1` |
| paths | 4 |
| numstat | `fix_plan.md 72/0`, `test_door_verdict.py 377/5`, `HANDOFF_LOG.md 36/0`, `door.py 158/22` |

---

## The self-source hole — stated plainly, and then measured

### What the workflow says about itself

`.github/workflows/door.yml`, unchanged by this landing (`git diff main b47aa3b -- .github/workflows/door.yml` → **0 lines**), names the hole in its own header:

> ```
> #   * THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS. On a `pull_request` event
> #     GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request
> #     that edits this file is judged by its edited copy, not by the landed one —
> #     a code door corrected an earlier version of this comment that claimed the
> #     landed door would judge such a proposal. It would not. What stands between
> #     that and a self-approval is that the edit is in the diff for any human to
> #     see, and that neither credential leaves Actions secrets. THE DEGREE
> #     CHANGED with `contents: write`, which the founder granted the App on
> #     2026-09-10 …: a pull request that edits this file can then, with the token it
> #     mints on its own terms, approve AND merge itself. The cure is to run the
> #     judgement from main's copy of this file (`pull_request_target`, or a
> #     `workflow_run` from the default branch); it is STILL NOT TAKEN, because
> #     those triggers attach the check run to the base commit rather than the
> #     pull request's head, which the ceremony's §4.5 count reads — an experiment
> #     on a throwaway must settle that first. Named, not defended, until then.
> ```

### That this landing was judged by its own program is a fact of the record, not an inference

The run log shows the checkout, and it is exact:

```
[command]/usr/bin/git … fetch … +2480c46351e6e427fcc35017812e5b649a52925a:refs/remotes/pull/148/merge
[command]/usr/bin/git checkout --progress --force refs/remotes/pull/148/merge
HEAD is now at 2480c46 Merge b47aa3b7cba886606cd6cc63a4b7181a725f678f into 68f5d7af034d66243ddca47cc7a22ca1deb3f6db
```

and the Judge step then ran `python3 tools/door.py` from that working tree. **The merge ref's tree is the pull request's own tree:**

```
$ gh api repos/librationhq/platform/commits/2480c46…  →  tree 6c126b3d513fb264338d7668526f25bfa063c8ae
$ git rev-parse b47aa3b^{tree}                          →       6c126b3d513fb264338d7668526f25bfa063c8ae
```

The base is `main` and `b47aa3b`'s only parent is `main`, so the merge is a fast-forward and its tree is identical to the head commit's. **The door judged this pull request with the `tools/door.py` this pull request carries — not in class, but exactly.**

### What that had to do with the verdict, measured rather than assumed

The changed code path was **not exercised.** The brief's own header line says so:

```
_model: fable; effort: xhigh; brief written before the call, per §4.10; manifested: 0_
```

Zero paths manifested — none of the four is under `evidence/captures/` — and `door.py`:417–420 emits the `MANIFESTED EVIDENCE (…)` block only `if manifest`. The scope sentence naming the prefixes is byte-identical between `main` and `b47aa3b` (`git diff … | grep -c "outside the manifested prefixes"` → **0**; the line is not in the diff at all).

I did not stop at that absence. In a `--no-local` clone under my own scratch, `SPINE_TEST_WORKER=911`, I built the brief for this exact range twice — once with the pull request's `door.py` (`c2182b2e…`), once with `main`'s (`881059326aedb4ed…`) — both `--dry-run`, which writes the brief and makes **no** model call:

```
-- brief written to brief-staged.md (60,916 bytes of user turn)   [PR's door.py]
-- dry run: no call made
-- brief written to brief-main.md   (60,916 bytes of user turn)   [main's door.py]
-- dry run: no call made

$ cmp brief-staged.md brief-main.md   →  BYTE-IDENTICAL
$ shasum -a 256 …
36be856007a1d3cade14ec4ecc2f544cb176e8eba6a4f69a092de8f9b11618c7  brief-staged.md
36be856007a1d3cade14ec4ecc2f544cb176e8eba6a4f69a092de8f9b11618c7  brief-main.md
$ grep -c "^MANIFESTED EVIDENCE" both  →  0, 0
```

And my reproduction is the brief CI actually used: `60,916 bytes of user turn` is the figure the CI run log printed, and diffing my brief's `### user` section against the CI artifact's (`door-148-1/door-transcript.md`) shows **no difference at all** — the artifact's only extra content is the report appended after the turn.

**So: the self-source hole is real, it applied to this landing exactly, and on this landing it made no difference to what the judge read.** The brief the pull request's own program put in front of the model is byte-for-byte the brief `main`'s program would have put there. That is also a third independent reading of the banner's universal that ordinary briefs are unchanged — the code door measured two real landings, and this is the third.

### The degree, for a `door.py` edit specifically

The header's "approve AND merge itself" describes an edit to **`door.yml`**. This landing edits **`door.py`**, and the two are not the same reach. From the workflow as landed:

- The workflow-level block is `permissions: contents: read`.
- The **Judge** step's env is `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_MODEL`, `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT`, `BASE_SHA`, `HEAD_SHA`. **The App token is not in it.**
- **Mint the door's token** runs two steps *after* Judge, and its output reaches only **Post the verdict**, as `GH_TOKEN`.

So a pull request that edits `door.py` controls **the verdict** — and therefore the App's APPROVE, which branch protection requires — and can read `CLAUDE_CODE_OAUTH_TOKEN`, which Anthropic bounds to model requests and which cannot touch GitHub. It does not receive the App credential, which is minted after it has exited. **I do not assert this as an upper bound**: I did not test whether a hostile `door.py` could reach the later steps' token by another route (writing `$GITHUB_ENV`, poisoning `door-report.md`, and so on), and that experiment is not in this record. What I record is the step order and the env, measured; and that the standing defence the header names — *the edit is in the diff for any human to see* — is the defence that applied here, together with the byte-identity measurement above.

This is a **disclosed, standing condition of the mechanism**, named by the founder's own workflow, by the banner, by the commit body and by the landed log entry. It is not a finding against this landing, and I do not raise it as one.

---

## The ceremony — what happened to the checkout, recorded

The founder's checkout was written to **twice** by mistake during the door rounds on 2026-09-11, both times put back the same minute, both disclosed in writing by the hand that did it. Both predate this landing's own window.

**(1) The scripts door, ~01:00 IST** — `doors/scripts-door-manifest2.md`, `## DELTA ROUND 7`, verdict `SCRIPTS REFUSED`. Probing a window guard with the checkout's path spelled with a trailing slash, the guard failed to fire (**M-27, BLOCKING**) and PHASE 2 ran there, leaving four tracked files modified and nothing untracked — this landing's own four paths. Its own account:

> *"I restored them the same minute with `git checkout -- fix_plan.md session/HANDOFF_LOG.md tools/door.py packages/spine/tests/test_door_verdict.py` — no `git stash` (`git stash list` is **0**), no `reset`, no `clean`, nothing else touched — and then verified each of the four is **byte-identical to `HEAD`** by comparing `git show HEAD:<path>` to the file on disk. Final state: `git status --porcelain --untracked-files=all` → 0 lines, `HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, branch `main`, 0 stashes."*

Its DELTA ROUND 8 re-read that disclosure against the four paths and their line counts (`fix_plan.md +70 −0`, `session/HANDOFF_LOG.md +35 −0`, `tools/door.py +158 −22`, `test_door_verdict.py +377 −5`) and found nothing needed adding. M-27 is closed there, at the right level — by asking the filesystem whether two paths are the same directory rather than by adding spellings to a string test — and twelve spellings were driven at a stand-in without one getting through.

**(2) The coordinator, ~01:55 IST** — recorded in its own memory note and in `records-door-147.md`: a scratch stand-in window whose `FOUNDER` literal had been repointed at a clone was reused for a "default repo path" test, so its guard could not fire and PHASE 2 wrote *landing A's* six tracked paths into the checkout. *"Restored the same minute with `git checkout -- <six paths>` (no stash/reset), verified byte-identical to HEAD, 0 dirty, main at 2961a1f."*

### What the repository itself says

```
$ git stash list
(empty)
```

**No stash has ever been taken in this checkout.** `git checkout -- <paths>` restores working-tree files and moves no ref, so it writes no reflog entry; had either restoration used `reset` or `stash`, the reflog would carry it. Neither does.

And this landing's own window is silent in the reflog — nothing at all between `main`'s fast-forward and the branch checkout 53 minutes later:

```
b47aa3b HEAD@{2026-09-11 03:55:21 +0530}: commit: door: the door no longer inlines what its manifest says…
68f5d7a HEAD@{2026-09-11 03:55:21 +0530}: checkout: moving from main to door-the-door-no-longer-inlines-…
68f5d7a HEAD@{2026-09-11 03:02:05 +0530}: pull -q --ff-only: Fast-forward
2961a1f HEAD@{2026-09-11 03:02:03 +0530}: checkout: moving from cure-the-instrument-… to main
```

The window ran at 03:29, the doors doored at 03:35, the gate committed at 03:55. **No ref moved in that whole span.**

### `main` moved once, and by fast-forward

```
$ git reflog show main --date=iso
68f5d7a main@{2026-09-11 03:02:05 +0530}: pull -q --ff-only: Fast-forward
2961a1f main@{2026-09-10 19:16:42 +0530}: pull -q --ff-only: Fast-forward
27454de main@{2026-09-10 17:13:41 +0530}: pull -q --ff-only: Fast-forward
…
```

**Every movement of `main` in its entire recorded history is a `--ff-only` fast-forward** — no reset, no force, no rewrite. Since records-door-147 was written it has moved exactly once: `2961a1f → 68f5d7a` at 03:02:05, the fast-forward to landing A's merge, which is the base this landing declares and stands on. `git rev-parse main` = `68f5d7af034d66243ddca47cc7a22ca1deb3f6db`.

One correction carried forward, since the brief asked me to confirm a negative: there **is** one `reset` in the checkout's `HEAD` reflog — `2ab12f4 HEAD@{2026-09-10 03:49:27}: reset: moving to HEAD` — a pointer no-op that moved nothing and predates both this landing and landing A. It is records-door-147's finding 6, unchanged.

---

## Findings

**Five. None blocking. None serious.** Three are advisories the CI door raised and I confirm independently; one is a cosmetic nit; one is an accuracy note that closes a hedge the CI door could not close.

### 1 · ADVISORY — the landed log entry's *"nothing is excluded"* overstates the code

`session/HANDOFF_LOG.md`, as landed:

> *"…unless the old name has become a directory holding new files, **in which case nothing is excluded** and everything is judged."*

The prefix exclusion is applied **unconditionally**, in both `git diff` calls (`door.py`:344–354):

```python
    exclude = [":(exclude)%s" % pre for pre in MANIFEST_PREFIXES]
    diff = git(root, "diff", diff_range, "--", ".", *exclude)
    …
        diff = git(root, "diff", diff_range, "--", ".", *exclude, *moved_from)
```

Only the rename's **old-side** exclusion (`moved_from`) is skipped in the collision case. So "nothing is excluded" is false as written: manifested paths under the prefix are still excluded, and are still judged by their manifest lines rather than by their bytes.

**The banner's wording is the precise one** — *"the exclusion is not applied … and the moved body stays inlined under its old name"* — and so is the commit body's. The imprecision is confined to the log entry, which is a record of intent rather than a specification, and the door's own manifest header names the exception at run time in any case. The CI door raised this; I re-derived it from the code and confirm it. **Not blocking.**

### 2 · ADVISORY — the door's review contradicts its own meta line, with its reason stated

Section 7 of the posted review says `Model served: NOT ESTABLISHED` under a meta line naming two served models. This is the same class as records-door-147's finding 5, and here it is **better**: the door explains why it cannot see the line (*"I cannot read the harness's own answer from inside it; the `model served: …` line is the harness's to append from its response, not mine to assert from the request"*), and refuses to infer the answer from the request or from the maker's `Co-Authored-By` trailer, which it correctly identifies as naming the maker's model and not the door's. §4.7 keys the fact on the meta line, so the fact holds. **A review that reads as self-contradictory on its face remains a wart on the record**, and the fix is a program change (have `door.py` state the constraint in the rendered section), not a landing change. **Carried, not new. Not blocking.**

### 3 · ADVISORY — the insertion ends with two blank lines where the base had one

Confirmed by `od -c`: the two non-blockquote added lines are `+\n +\n`. Purely cosmetic; §4.7 asks for one blockquote directly under the anchor, and there is exactly one, 70 lines, beginning immediately under it. The CI door raised it; I confirm it. **Not blocking.**

### 4 · NIT — `"marker line 1 time(s)"` — a plural template leaking into finished prose

The banner and the commit body both carry *"the previous program's brief carried the moved file's marker line **1 time(s)** and exited 0"*. The `(s)` is a formatting artifact of the fill, not a statement. The figure itself is right and is the code door's own measurement (`class SmsAdapter:` occurrences: `main` 1, staged 0). A reader could also take "1 marker line" for "one line was carried" rather than "the whole 189,531-byte body arrived"; the preceding sentence does say *"the whole body was inlined below under the old name"*, so the mechanism is stated, and the code door added the same clarification in its own words. **Cosmetic only.**

### 5 · ACCURACY — the landed code comments narrate another door's refusal in the maker's paraphrase; I checked both, and both hold

The CI door marked these NOT VERIFIABLE for want of the door text, and flagged the class. I have the door text. Two new comments make claims about a code door:

`packages/spine/tests/test_door_verdict.py`:1112–1114 —

> *"A code door built exactly this on 2026-09-10, with `os.system` on the line that vanished, and refused the landing."*

against `code-door-manifest2.md`'s own verdict:

> *"But this landing also **opens** one. A door's single unforgivable failure is a brief that hides a change from the judge, and I built one: a new file with a `os.system(untrusted)` line, outside every manifested prefix, absent from the staged door's brief and present in `main`'s, exit 0 on both. … That ground is blocking."* → `CODE REFUSED`

`…`:1136–1137 —

> *"A code door found that mutant surviving all 56 witnesses on 2026-09-10 and named the cure as one character in this fixture."*

against that door's FINDING 1:

> *"`Ran 56 tests — OK` ← on 3.14.3 too. The mutant survives every witness."*

**Both are accurate in substance, and the dates match the round they name.** They are paraphrase rather than quotation. §4.7's clause — *"an account of another door's refusal must be copied from that door's own text"* — attaches to the **banner**, and **the banner carries no account of a refusal at all**, so the clause has no subject in this landing. The door reports themselves are deferred to the evidence landing by the maker's own disclosure in the landed log entry (*"this landing's and the cure landing's door reports land under `evidence/`"*), at which point these comments will have their sources in the tree beside them. **Recorded so the next door need not re-derive it. Not a finding against the maker.**

### Carried from the CI door, driven

The CI door raised four further advisories inside the diff itself, all of which I read and none of which changes a verdict: the `door.py` docstring's *"the cap is still measured on the diff WITHOUT that second exclusion"* understates the code (it is the `max` of both) and its escape list omits `\r` which `show()` also escapes; *"the manifest shows the real name"* is imprecise for names carrying `\`/tab/newline/CR, which paragraph 2 of the same banner already says are shown escaped; and it could not confirm `re`/`os` imports because no hunk touches the import blocks — the imports are present at `b47aa3b` and every quoted-name witness passes, so that hedge closes. None of the four makes a banner sentence false.

---

## The accounting

### The checkout, start and end

| | at start | at end |
|---|---|---|
| branch | `door-the-door-no-longer-inlines-what-its-manifest-says-it-ex` | same |
| `HEAD` | `b47aa3b7cba886606cd6cc63a4b7181a725f678f` | same |
| `git status --porcelain` | **0 lines** | **0 lines** |
| `git stash list` | **0** | **0** |
| `main` | `68f5d7af034d66243ddca47cc7a22ca1deb3f6db` | same |

**Nothing changed.** No branch switched, no pull, no fetch, no stash, no write of any kind into the founder's checkout. Every git command I ran against it was a read: `show`, `diff`, `log`, `cat-file`, `rev-list`, `rev-parse`, `status`, `reflog`, `stash list`, `ls-tree`.

### GitHub

Reads only: `gh pr view` (json), `gh api` GETs on `/pulls/148/reviews` and `/commits/2480c46…`, `gh run view` and `gh run view --log`, `gh run download` (into my own scratch), `gh variable list`. **Nothing posted. No review, no comment, no merge, no `--admin`, no `--auto`.** No model call was made — the two brief builds were `--dry-run`, which the program's own help describes as *"write the brief; do not call"*, and both printed `-- dry run: no call made`.

### Scratch

`~/.claude/jobs/b731f75e/tmp/rdoorC/` held one `--no-local` clone, the CI artifact, two reproduced briefs and a handful of extracted text files. Removed at the end. `SPINE_TEST_WORKER=911`, `PYTHONDONTWRITEBYTECODE=1` throughout, so no `__pycache__` was created anywhere.

### What I could not verify

- **The harness's model roster on 2026-09-10.** Fact 7c rests on the harness's published definition of the `best` alias as read into the campaign's design record, not on an enumeration I made. The hedge is attached to the conclusion, not dropped.
- **An upper bound on what a hostile `door.py` could reach.** I measured the step order and the Judge step's env, and I say what those show. I did not test the indirect routes, and I assert no bound.
- **The two accidental writes at the instant they happened.** I have each hand's written account, one independent sighting of the residue by a door with no part in it, and the repository's corroborating silence — no stash ever, no ref moved in either window, `main` unmoved, 0 dirty now. I did not observe them, and I say so.
- **The interiors of the never-open set.** I read no path under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS*`, `DOSSIER` or `.env`, at any depth, for any reason.

### What I got wrong in flight, and corrected

My first attempt to build `main`'s brief in the clone failed with `fatal: invalid object name 'main'` — a `--no-local` clone checked out in detached state has no local `main`. I re-ran against the base sha itself, which is the same object and a better spelling because it cannot drift. The measurement in the self-source section is the corrected run; the `60,916` figure was identical on both attempts of the staged side, and matches the CI log independently.

### This report, screened with the repository's own oracle

This file lands in the tree later, so I screened it with `packages/spine/pii.py` itself rather than with a regex of my own — a hand-rolled screen has passed something the gate then refused. Imported read-only under `PYTHONDONTWRITEBYTECODE=1`, every compiled pattern in the module run over this file's own bytes:

```
ALLOWED_PHONE            0
DIALLING_URI             0
EMAIL                    2   (one address, twice)
FICTIONAL_LOCAL_PHONE    0
PHONE                    0
```

**`PHONE`, `FICTIONAL_LOCAL_PHONE`, `DIALLING_URI` and `ALLOWED_PHONE`: zero.** The two `EMAIL` hits are the same no-reply address, the commit trailer quoted in fact 4d and again in the commit-object table — the address already present across the tree at this commit and accepted by the guard that walks it. I do not restate it here, so this paragraph does not move its own count.

The first screen returned **one** `PHONE`: the review id, quoted whole inside the run-log excerpt in the reviews section, where dotting it would have altered a quotation. I dotted it there and said so — **the middle dot is this report's convention applied inside the quoted line; the log itself carries the id undotted.** Every other id of ten digits or more carries the dot: the review `51729·20220`, the runs `34537·376490` and `34537·376447`, the ten job ids, the App user id `32719·6124`. The sha256 and tree digests are written whole — `PHONE` is bounded on both sides by a hex guard, so a digit run inside a hex string is not a telephone number to it, and a dot inside a digest would corrupt the one thing here whose byte-exactness matters most.

**No key, no token, no `.env` value and no person-data appears; secrets are named, never valued.** The import created no `__pycache__` in the checkout (`find -newermt '-10 minutes'` → 0) and left it at 0 dirty.

### The verdict

**Seven facts, seven HOLD.** The shape is exactly four paths with `fix_plan.md` append-only in the strict sense — zero deletions and all 20,625 base lines present in order — one 70-line blockquote directly under the anchor, and one appended log entry of type `landing`. Every doored byte is the byte that landed: both package files match the pins as full 64-character digests and match the code door's **last** reported digests, which survived a maker delta the code door never saw because that delta was report-only and re-measured the package at both ends; the banner unwraps to its doored snapshot character for character. Every banner number re-derives from the tree — 8 hunks, 535/27, 46→58 witnesses with 12 new and 0 removed, 12 `SEALED` entries, the 800,000-byte cap and the single manifested prefix byte-identical to `main`'s — including the three the CI door had to leave open for want of the repository. The commit message is the doored land message to the byte, the PR body is that body with its trailers, and the subject is the title. Nothing of the founder's moved: no mark on any of the 27 removed lines, no never-open path, no sealed path, no blank filled. The capture is one complete GREEN run with `BINDING HOLDS` twice, one `pull/148`, zero `DO NOT LAND`, and an index tree equal to the commit's. And the door judged on **Fable 5.1 at `xhigh`**, the pin its variables asked for, at the second-highest effort ruling 7 allows, with the served model read back from the harness's own JSON.

Ten check runs, ten green, both workflows on their first attempt. One review, by the App, an APPROVE, and therefore the latest — under a protection that requires it.

**The self-source hole applied to this landing exactly** — the merge ref's tree is the commit's tree, and the door ran the `door.py` this pull request carries. That is disclosed by the maker in three places and by the workflow in its own header, and it is not defended, only named. What I add to the record is that **it made no difference here, by measurement**: the brief the pull request's own program built for this range is byte-identical to the brief `main`'s program builds for it, `36be856007a1d3cade14ec4ecc2f544cb176e8eba6a4f69a092de8f9b11618c7` both, with zero paths manifested and no `MANIFESTED EVIDENCE` block on either side — and my reproduction is the very brief CI used, to the byte of its user turn. The changed code path was never reached by the judgement that approved it.

**Five findings, none blocking and none serious:** three advisories, one nit, one accuracy note that closes a hedge rather than opening a wound. Finding 1 is the one I would put in front of the founder first — a landed log entry whose "nothing is excluded" says something the program does not do, in the one document of the three that a future reader is most likely to take as the specification.

RECORDS SAFE
