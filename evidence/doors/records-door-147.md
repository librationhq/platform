# Records door — pull request #147, "the cure"

**Door:** records door (§4.7), independent of the coordinator, the maker and the three doors that judged this package.
**Model:** Opus (`claude-opus-5[1m]`). **Effort:** maximum.
**Pull request:** `librationhq/platform#147` · head `90f4b2a3bdece599c50953f9a4553dd8621b81f4` · base `main` at `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`.
**Judged by:** §4.7 of `exchange/THE_HANDOFF.md`, **read from `main` and from the landing branch and proved identical** (below), with §4.6's merge conditions re-read at the end, recorded and not decided.
**Read from:** the founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform`, read-only throughout — `git show`, `git diff`, `git log`, `git cat-file`, `git ls-tree`, `git rev-parse`, `git status`, `git reflog`, `git stash list` only. No branch changed, no pull, no stash, nothing written. The campaign directory was read; the only file I wrote anywhere is this one.
**GitHub:** `gh pr view`, `gh api` GETs, `gh run list`, `gh run view`, `gh variable list`. Nothing posted, no review, no comment, no merge.
**Convention:** every id of ten digits or more carries a middle dot after its fifth digit, per the brief, so the repository's own fictional-register guard does not read it as a telephone number.

---

## §4.7 is the same text on both sides

This landing rewrites `exchange/THE_HANDOFF.md`, so the mandate had to be proved unmoved before it could be applied.

```
$ git show main:exchange/THE_HANDOFF.md | awk '/^### 4\.7 /{f=1} f&&/^### 4\.8 /{exit} f' | shasum -a 256
e21faed93e50be647de5a0d8063ed61c4d136af8ad0647a41e2857ecde1bea89
$ git show HEAD:exchange/THE_HANDOFF.md | awk '/^### 4\.7 /{f=1} f&&/^### 4\.8 /{exit} f' | shasum -a 256
e21faed93e50be647de5a0d8063ed61c4d136af8ad0647a41e2857ecde1bea89
```

§4.6 likewise: `59d6f70ae18e21bdbef523304a0be01b70b73cca4890e5e982af6c075fcd4d39` on both. The whole-file diff `main..HEAD` on `exchange/THE_HANDOFF.md` is **one hunk, `+4 −0`, at line 526**, inside §2.2. **The mandate I judge by is `main`'s, unchanged.**

---

## Fact 1 — Shape — **HOLD**

### 1a · The diff touches exactly the expected paths, and nothing else

```
$ git diff --name-status 2961a1f 90f4b2a
M	START_HERE.md
M	exchange/THE_HANDOFF.md
M	fix_plan.md
M	packages/spine/tests/test_session_tool.py
M	session/HANDOFF_LOG.md
M	tools/session.py
```

**Six paths, all `M`, no additions and no deletions** — exactly the six the banner, the commit and the pins declare. `git rev-parse 90f4b2a^` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, so the commit sits directly on the declared base with nothing between.

The numstat, which every derived figure below rests on:

| path | + | − | hunks |
|---|---|---|---|
| `START_HERE.md` | 11 | 5 | 1 |
| `exchange/THE_HANDOFF.md` | 4 | 0 | 1 |
| `packages/spine/tests/test_session_tool.py` | 808 | 0 | 1 |
| `tools/session.py` | 257 | 10 | 10 |
| **the four rewritten files** | **1080** | **15** | **13** |
| `fix_plan.md` | 94 | 0 | 1 |
| `session/HANDOFF_LOG.md` | 37 | 0 | 1 |
| **whole commit** | **1211** | **15** | **15** |

`git show --stat 90f4b2a` closes on `6 files changed, 1211 insertions(+), 15 deletions(-)`, and the gate capture's own commit line prints the same three numbers. The banner's *"13 hunks, 1080 lines added, 15 removed"* is the four-file row, re-derived by me and equal to the digit.

### 1b · `fix_plan.md` is append-only

```
$ git diff 2961a1f 90f4b2a -- fix_plan.md | grep -c '^-[^-]'
0
$ diff <(git show 2961a1f:fix_plan.md) <(git show 90f4b2a:fix_plan.md) | grep -c '^<'
0
$ diff <(git show 2961a1f:fix_plan.md) <(git show 90f4b2a:fix_plan.md) | grep '^[0-9]'
18a19,112
```

**Zero deletions, and zero base-only lines** — every base line is present, in order, unaltered. 20,530 lines at the base, 20,624 at the head, `+94`. The single `diff` instruction is an `a` (append) at one point, which is the strongest statement of append-only this file admits.

### 1c · The inserted block is one blockquote directly under the `## Now` anchor

Head line 17 is `## Now (top unchecked item = next pass's work)`, line 18 is the anchor's own blank line, and lines 19–110 are **92 contiguous blockquote lines** — 86 opening `> ` and 6 that are a bare `>`, none blank, none anything else. Lines 111–112 are the two added blank lines that separate this banner from the previous one.

```
94 added lines = 92 blockquote lines + 2 blank separators
```

The two blanks are the file's own house style, not content: at the base, every pair of consecutive banners is separated by exactly two blank lines (measured at base lines 135/136, 251/252, 312/313), while the anchor and the first banner are separated by one. The insertion reproduces both spacings exactly, and the previous banner (`⟢ 2026-09-10 · RULING 5 AMENDED BY SUBSTITUTION`) is untouched.

### 1d · One appended `session/HANDOFF_LOG.md` entry, of type `landing`

```
$ git diff 2961a1f 90f4b2a -- session/HANDOFF_LOG.md | grep '^+## '
+## 2026-09-11T01:57:49+0530 · claude-code · landing
```

One header added, and only one. Entry headers: **9 at the base, 10 at the head.** By type — base `8 landing, 1 pause`; head `9 landing, 1 pause`. The gain is exactly one entry and its type is exactly `landing`.

---

## Fact 2 — The doored files are the doored bytes — **HOLD**

### 2a · The four package files, sha256 at the landed commit against the pins

`build/cure-package-pins.txt` names `main 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` and four digests. Computed by me from the commit's own trees:

| path | `git show 90f4b2a:<path> \| shasum -a 256` | pin | code door |
|---|---|---|---|
| `START_HERE.md` | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | ✅ | ✅ |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | ✅ | ✅ |
| `packages/spine/tests/test_session_tool.py` | `ade0af585421f6be2a7674e1242122f13cb1cbf3285cefa6dadd1315d8ef8c5c` | ✅ | ✅ |
| `tools/session.py` | `2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b` | ✅ | ✅ |

**All four are full 64-character equalities, not prefix matches.**

### 2b · The code door's reported sha is the LANDED sha — the one place this fact could have failed

`build/cure/doors/code-door-cure.md` is a five-round report (`CODE SAFE` at lines 933, 1633, 2199, 2772 and 2989 — one per round, the last being the file's final line). **Its round-1 digest table and its round-3 applied-tree block report a DIFFERENT sha for the test suite** — `d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a`, with the suite at `+729 −0`. That is not the sha that landed, and a door stopping at the first table it found would have refused here.

It is not a discrepancy. **`## DELTA ROUND 4 — 2026-09-11 01:26 IST`, section R0, doors the final bytes:**

```
2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b  tools/session.py            UNCHANGED
ade0af585421f6be2a7674e1242122f13cb1cbf3285cefa6dadd1315d8ef8c5c  packages/spine/tests/…      CHANGED
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md               unchanged
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md     unchanged
```

and closes `CODE SAFE`. The maker's `## DELTA 4` (01:22 IST) discloses the same move in its own D4.0 table (`d5919bac…255adc7a` → **`ade0af58…`**, marked **CHANGED**) and publishes the new cumulative figures — **`tools/session.py +257 −10, suite +808 −0`** — which are the numstat I measured in fact 1, to the digit. The suite grew by one contiguous insert, proved by opcode in both reports: `[('insert', 2364, 2364, 2364, 2443)]`.

**The last word of the code door is the sha that landed**, and two later doors signed the same bytes: the scripts door at `ROUND 12 — FINAL, ON FROZEN BYTES` (`ade0af585421f6be`, 156 `def test_`) and the banner door in its DELTA ROUND (`ade0af585421f6be…`, ✅ byte-equal). `tools/session.py` did not move between round 3 and round 4, so every round-3 verdict on the tool carries by identity of sha rather than by re-measurement — the code door says so and I confirm the sha.

### 2c · The banner in the tree is the doored banner, byte for byte

The snapshot and the working banner are one file:

```
$ shasum -a 256 build/banner-cure.txt build/banner-cure-as-doored.txt
ad2a719c69bc4e1704766f8008e34e337a1df59c2803a3520c37d8f260fb4741  banner-cure.txt
ad2a719c69bc4e1704766f8008e34e337a1df59c2803a3520c37d8f260fb4741  banner-cure-as-doored.txt
$ cmp banner-cure.txt banner-cure-as-doored.txt   →  identical
```

`ad2a719c69bc4e17` is the prefix the brief pins. The tree carries the same text **wrapped**: 92 lines of 6,192 bytes with the `> ` prefixes, 6,014 bytes with them stripped. Stripping the prefixes and joining each paragraph's wrapped lines with a single space — the wrap-safe read, because a line-by-line comparison would miss every span that wrapped:

```
$ … | awk '<join within paragraph>' | shasum -a 256
ad2a719c69bc4e1704766f8008e34e337a1df59c2803a3520c37d8f260fb4741
```

**13 lines, 6,014 bytes, byte-identical to `banner-cure-as-doored.txt`.** The wrap is exactly space-for-newline — 79 wrap points, 79 spaces spent, which is why the two forms have the same byte count.

### 2d · The land message is the doored land message

```
$ shasum -a 256 build/land-msg-cure.txt build/land-msg-cure-as-doored.txt
b6d896c6961d8b5245dff605c16306b09f5315e93cf7fd3c29ce0ba1bdcdbc02  land-msg-cure.txt
b6d896c6961d8b5245dff605c16306b09f5315e93cf7fd3c29ce0ba1bdcdbc02  land-msg-cure-as-doored.txt
```

`b6d896c6961d8b52`, the brief's pin, and the two are `cmp`-identical. Its equality with the commit is fact 4.

### 2e · The three doors' last verdicts

| report | rounds | verdict line at the end of the file |
|---|---|---|
| `build/cure/doors/code-door-cure.md` | 5 | **`CODE SAFE`** |
| `build/cure/doors/scripts-door-cure.md` | 13 (7 refusals, 4 more, then 3 SAFE in a row) | **`SCRIPTS SAFE`** |
| `build/cure/doors/banner-door-cure.md` | 2 (`BANNER REFUSED`, then) | **`BANNER SAFE`** |

`build/cure/MAKER-REPORT.md` carries no verdict line, correctly — a maker does not door itself.

---

## Fact 3 — Banner facts, sentence by sentence — **HOLD**, with five advisories

Every count, ordinal, sha, byte count and date in the banner, re-derived by me from the tree rather than read from any report. **The banner carries no PR number** — it is written before the pull request exists — so that member of the list is vacuous here, not skipped.

### 3a · The shape and package numbers

| banner clause | my measurement | ✓ |
|---|---|---|
| *"4 tracked files are rewritten"* + the four names | the four `M` paths, minus `fix_plan.md` and `session/HANDOFF_LOG.md` | ✅ |
| the four staged digests `a1db347c82c67872` / `a4b31ff3b9c17107` / `ade0af585421f6be` / `2019d45a46083935` | fact 2a, full 64-char equality | ✅ |
| *"on `main` at `2961a1f`"* | `90f4b2a^` = `2961a1fc765f772e…`; `origin/main` = the same | ✅ |
| *"land message `b6d896c6961d8b52`"* | fact 2d | ✅ |
| *"6 paths in all"* | 6 | ✅ |
| *"13 hunks, 1080 lines added, 15 removed"* | 1+1+1+10 = 13; 11+4+808+257 = 1080; 5+0+0+10 = 15 | ✅ |
| *"goes from 116 to 156 witnesses"* | `grep -c '    def test_'`: base **116**, head **156**; +40 = 32 `# WITNESS` + 8 `# GUARD` labels added | ✅ |
| *"all 12 entries of `tools/session.py`'s own `SEALED`"* | the `SEALED` list has exactly **12** entries and is **byte-identical to `main`'s** | ✅ |

### 3b · The checkpoint paragraph

| banner clause | my measurement | ✓ |
|---|---|---|
| `LOG_TYPES` *"read `pause`, `resume` and now reads `pause`, `resume`, `landing`"* | base `LOG_TYPES = ("pause", "resume")`; head `LOG_TYPES = ("pause", "resume", "landing")` | ✅ |
| *"The log on `main` carries 8 entries of … `landing`, and 1 of … `pause`"* | base tally, by header: **8 landing, 1 pause** | ✅ |
| *"the pause of 2026-09-07T01:54:44+0530"* | base line 21: `## 2026-09-07T01:54:44+0530 · claude-code · pause` | ✅ |
| *"with 8 entries recorded after it"* | headers at base lines 43, 74, 104, 132, 168, 198, 225, 266 — **8**, every one a `landing` | ✅ |

### 3c · The wall paragraph

| banner clause | my measurement | ✓ |
|---|---|---|
| *"11 call sites"* | `grep -c 'guard_path('` at the head = **12**, of which one is `def guard_path(rel):` at line 648 → **11 call sites** (852, 873, 957, 1070, 1352, 1887, 1910, 2430, 2527, 2558, 3086) | ✅ |
| *"a walled path exits 2 naming §2.2, with no content printed"* | `RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)` at 665 and 676; the path is echoed by name only | ✅ |
| *"the `.env` rule is a substring rule … by `main`'s own constant"* | `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")`, and `NEVER_OPEN`/`NEVER_OPEN_SUBSTR` are **byte-identical to `main`'s** | ✅ |
| *"eight legitimate spellings and twelve subcommands … the 32 runs that differ are exactly the four subcommands this landing changes"* | 8 + 4 = 12; 12 × 8 = 96; 64 + 32 = 96; 4 × 8 = 32. Enumerated by the code door (DELTA 3 §7) and re-derived by the banner door: the 64 identical are `status`/`verify`/`doctor`/`docket` × prose and `--json`; the 32 that differ are `resume` and `verify --selftest` × prose and `--json` | ✅ arithmetic, ⚠️ **see finding 2** |

### 3d · The two-documents paragraph

| banner clause | my measurement | ✓ |
|---|---|---|
| *"the log is 312 lines"* | base `session/HANDOFF_LOG.md`: **312** | ✅ |
| *"the newest entry's header sits at line 266"* | base line 266: `## 2026-09-10T18:15:43+0530 · claude-code · landing` | ✅ |
| *"that entry runs 47 lines"* | 312 − 266 + 1 = **47** | ✅ |
| *"the prescribed command began 7 lines BELOW its header"* | `tail -40` starts at line 312 − 40 + 1 = 273; 273 − 266 = **7** | ✅ |
| *"named the sealed lane 0 times … now names it, 1 time"* | `sealed-lane` inside §2.2: base **0**, head **1** | ✅ |
| *"with nothing else in it reworded or reordered"* | the §2.2 hunk is `+4 −0` — a pure insertion; nothing in the section is deleted or moved | ✅ |
| *"the founder's ruling 6 of 2026-09-08"* | `exchange/RULINGS_2026-09-08.md`, line 267, inside `## Round 5 — 2026-09-09` | ✅ **see finding 6 (resolved)** |
| the new §2.2 line's *"(6 files)"* | `git ls-tree -r --name-only 90f4b2a exchange/sealed-lane/ \| wc -l` → **6** (names only, none opened, none printed). For comparison, §2.2's existing `exchange/founder-lane/` **(4 files)** also reads 4 | ✅ **see finding 6 (resolved)** |
| the ruling quoted in the new §2.2 line | `RULINGS_2026-09-08.md:267` reads: ``6. **`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT.**`` — **verbatim** | ✅ |

### 3e · The self-test paragraph, and the law it quotes

The law is real and in the named file, but it is a clause, not a sentence. Read wrap-safe from `session/harness/bare-terminal.md` (a file this landing does not touch):

> 6. **A script that "passes" proves nothing on its own.** A check that cannot fail is not a check; falsify it once against a case you know is bad before you …

The banner quotes it as *"A check that cannot fail is not a check."* — the words are verbatim, the terminal semicolon is rendered as a full stop. **See finding 3.**

### 3f · The dates, and which clock

| where | value | ✓ |
|---|---|---|
| banner heading | `⟢ 2026-09-11` | ✅ |
| log entry stamp | `2026-09-11T01:57:49+0530` | ✅ |
| commit author **and** committer date | `2026-09-11 02:17:23 +0530` | ✅ |
| PR created | `2026-09-10T20:47:28Z` = `2026-09-11T02:17:28+0530` | ✅ |

All four are the same day on the clock the campaign writes in (IST), in the right order — window, commit, push, PR — twenty minutes end to end. The CI door read the PR timestamps in UTC and recorded the date as "not contradicted by today's date of 2026-09-10"; both readings are of the same instant.

### 3g · An account of another door's refusal, copied from that door's own text

**The banner, the commit body and the PR body contain no account of another door's refusal at all**, so §4.7's copying rule has no subject in them and is satisfied vacuously. The landed *code* does carry three such accounts — comments the maker wrote in `tools/session.py` — and the CI door marked them *"uncopied accounts of another door's refusal … ADVISORY / could not verify"* because it had no door reports to compare against. **I have them, so I checked all three:**

| the maker's comment | the code door's own text | verdict |
|---|---|---|
| *"On 2026-09-10 the door reached the same decoy twice through the CURED tool, exit 0, no refusal, the canary on stdout"* | `**BYPASS B — case.** \`guard_path\` matches \`"/sheets/"\` case-sensitively; …` (:337) and *"Same leak, same exit 0."* (:881) | **faithful** |
| *"on 2026-09-10 an independent door drove a decoy out through exactly that shape and wrote into the walled file with `pause`"* | `**BYPASS A — a symlink whose own name carries no wall word.**` (:323) | **faithful** |
| *"on 2026-09-10 an independent door opened, echoed and REWROTE — at exit 0 — the very file that the exact spelling `DOSSIER_…` was refused for"* | `#### 1. **SERIOUS** — \`ß\` defeats the case wall on \`DOSSIER\`: the same file, read and rewritten, at exit 0. Not disclosed.` (:2018) | **faithful** |

The dates hold too: BYPASS A and B are round-1 findings and the `ß` finding is `DELTA ROUND 2 — 2026-09-10 23:52 IST`. **The CI door's "could not verify" resolves in the landing's favour.**

---

## Fact 4 — Commit = PR — **HOLD**, in the strongest form available

### 4a · The commit message IS the land message, byte for byte

`git log --format=%B` appends a newline of its own, which cost me one false delta before I read the object itself:

```
$ git cat-file commit 90f4b2a | awk 'BEGIN{h=1} h&&/^$/{h=0;next} !h' | wc -c
4800
$ … | shasum -a 256
b6d896c6961d8b5245dff605c16306b09f5315e93cf7fd3c29ce0ba1bdcdbc02
$ cmp <that> build/land-msg-cure.txt   →  BYTE-IDENTICAL
```

**4,800 bytes, and the sha256 is the pin.** Not "equal modulo whitespace" — the same bytes.

### 4b · The PR body equals the commit body, trailers included

Normalising only the trailing newline (`gh` emits one; the commit object does not):

- PR body: **4,619 bytes**, no CR anywhere.
- Commit message minus its subject line and the blank after it: **4,619 bytes**.
- `cmp` → **identical**.

So *"the PR body equals it modulo trailers"* holds as **full equality**: both carry `Co-Authored-By:` and `Claude-Session:`.

### 4c · The subject is the title

Both read, character for character:

> `cure: the instrument learns the landing type, the never-open wall holds at every guarded opening, the self-test can fail again, and START_HERE and THE_HANDOFF say what they meant`

### 4d · The trailers

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Both present, in that order, as the last two lines of the message. Both are the values the brief names.

---

## Fact 5 — Nothing of his — **HOLD**

| test | measurement |
|---|---|
| no `-` line carries ⌁ or ⚑ | **15** `-` lines in the whole commit; **0** carry either mark. (0 `+` lines carry them either, so no mark is introduced) |
| no `sheets/` or `exchange/founder-lane/` path is touched | `git diff --name-only` matched against `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS`, `.env` → **0** |
| no sealed path is touched | the six diff paths matched against all **12** `SEALED` entries → **0** |
| no blank is filled | the diff's `+`/`-` lines searched for placeholder blanks (`__TOKEN__`, rules of underscores, `<TBD>`, `«`) → **0** |
| the wall lists themselves | `SEALED`, `NEVER_OPEN` and `NEVER_OPEN_SUBSTR` at the head are **byte-identical to `main`'s** — the landing strengthens the guard's *reach*, and moves not one entry of what it guards |

The one sealed-adjacent act in this landing is `exchange/THE_HANDOFF.md` §2.2 **naming** `exchange/sealed-lane/` — which is precisely what ruling 6 orders (*"NAME IT, NEVER OPEN IT"*), and §2.2 is not itself a sealed file. **I did not open one file under any never-open prefix.** The `(6 files)` count in fact 3d came from `git ls-tree --name-only | wc -l`, which reads the tree's index and opens nothing; I did not print the names.

---

## Fact 6 — The capture — **HOLD**

`captures/land-capture-cure.txt`, 463 lines, 52,557 bytes. Counted by me, not read from the brief:

| marker | count |
|---|---|
| `RESULT: GREEN` | **1** |
| `RESULT: RED` | **0** |
| `BINDING HOLDS` | **2** |
| `pull/147` | **1** |
| `DO NOT LAND` | **0** |

**One complete run.** It opens on `== land: THE LANDING CONTROL (MX-06) ==` with `branch main  tip 2961a1f`, and runs steps 1 → 6 in order with no restart: 1 derives **6 dirty paths, 0 declared held** and names all six; 2 stages six; 3 `BINDING HOLDS`; 3b derives the branch and reads `current with origin/main (2961a1f)`; 4 verifies; `== RESULT: GREEN ✅ ==`; 4b `BINDING HOLDS` a second time; 5 commits `[… 90f4b2a] cure: …` with `6 files changed, 1211 insertions(+), 15 deletions(-)`; 6 pushes; and it closes on `== land: PULL REQUEST OPENED ==` naming `commit 90f4b2a` and `pr https://github.com/librationhq/platform/pull/147`.

**The index tree is the commit's tree:**

```
$ grep -o 'index tree [0-9a-f]\{40\}' captures/land-capture-cure.txt
index tree b0314d6b786b829e5ce115e2fa7045ab9ab6ee76
$ git rev-parse '90f4b2a^{tree}'
b0314d6b786b829e5ce115e2fa7045ab9ab6ee76
```

Equal. The bytes verified are the bytes committed, and step 5's own line — *"GREEN · index tree unchanged; committing"* — says nothing moved between the verification and the commit.

The window's capture `captures/window-cure.txt` closes on a read-back of `fix_plan: +94 -0 (removed must be 0)`, `dirty paths: 6 (expected 6 = package + fix_plan + HANDOFF_LOG)` and `banner present whole and wrap-safe: 1`. Its one informational red — `63 of 64 checks hold; 1 FAILED` from a pre-gate `session.py verify` — is **already adjudicated by two doors** and is an artefact of the environment, not of the package: the code door drove it (`FAIL STATE campaign.repo names …Libration AI Platform, which EXISTS on this machine and is NOT the repository being verified`) and got `64 of 64 … 0 FAILED` once `campaign.repo` pointed at the tree under test; the scripts door reports the same and adds that a clone shows a second, also environmental. Not a defect of this landing, and not a finding.

---

## Fact 7 — The model that judged — **HOLD**, recorded in full

### 7a · The meta line, which is the harness's own answer

The door's posted review opens:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 37225/55918; notional API cost as the harness reports it: $3.5701310000000004_`

**Model served: `claude-haiku-4-5-20251001`, `claude-fable-5-1`. Effort requested: `xhigh`.**

This is a read-back, not a self-report, and `tools/session.py`'s sibling program says so at the point it is built (`tools/door.py:395`):

```python
# `modelUsage` is keyed by the model that actually served — the requested name
# is only what was asked for, and `best` is an alias that resolves server-side.
served = ", ".join(payload.get("modelUsage") or {}) or model
```

The effort half is explicitly the value **asked for** — the code says so four lines on (*"THE EFFORT IS WHAT WAS ASKED FOR, NOT WHAT SERVED … the harness's JSON … says nothing about reasoning effort"*), which is exactly what §4.7's wording requires it to be.

The two-model shape is the established one for this configuration, not an anomaly: PR #145 and PR #146 both posted `model served: claude-haiku-4-5-20251001, claude-fable-5-1` under the same variables, and #146's records door recorded it as a Fable run.

### 7b · The repository variables — read, not inferred

`gh variable list --repo librationhq/platform` was permitted and returned:

| variable | value | last set |
|---|---|---|
| `DOOR_MODEL` | `fable` | 2026-09-10T10:13:43Z |
| `DOOR_EFFORT` | `xhigh` | 2026-09-10T06:02:33Z |
| `DOOR_HARD_TIMEOUT` | `2800` | 2026-09-10T06:02:32Z |

Neither is empty, so **neither is the program's own fallback** (`.github/workflows/door.yml:18` names those as `best` and `max`). The run log confirms the values reached the Judge step:

```
2026-09-10T20:47:56.5135273Z   DOOR_MODEL: fable
2026-09-10T20:47:56.5135732Z   DOOR_EFFORT: xhigh
2026-09-10T20:58:47.4808558Z -- verdict: SAFE
```

**The pin was honoured** — `fable` was asked for and `claude-fable-5-1` served.

### 7c · Was it the most capable the harness could reach that day?

§4.7 asks for a judgment here and forbids asserting one the artifacts do not carry. What the artifacts do carry:

- The campaign's own design record (`build/harness/DESIGN.md`, the amendment at :112–116) quotes the live model-config page defining the `best` alias as *"Uses the model the `fable` alias resolves to where Fable is available to you, otherwise the same model as `opus`"*, and reads that as ruling 7's *"the most capable model available"*. **On the harness's own definition, Fable is the top of the ladder wherever it is reachable, and `opus` is the otherwise-branch.**
- Fable was reachable on this path: it served. PR #143, run under the alias, took the otherwise-branch and served `claude-opus-5`; PR #145 first proved a setup token **can** reach Fable, and #145, #146 and now #147 all served `claude-fable-5-1`.

**So: on the harness's own published ordering, the served model was the most capable it could reach on that path that day.** I record the hedge that makes this honest rather than dropping it: this rests on the harness's published definition of `best` as read into the campaign's design record, not on a measurement I made of the harness's roster on 2026-09-10. I did not, and could not from here, enumerate that roster.

`DOOR_MODEL=fable` is a **family pin**, not the alias. The design record's own amendment prefers `best` precisely because `fable` names a family and has no otherwise-branch — so a pin would not degrade gracefully if Fable were ever unreachable. Here it did not have to: the outcome is the one `best` would have produced. This is recorded as a standing configuration note, not a defect of this landing.

`xhigh` is the **second-highest** effort of `low|medium|high|xhigh|max`. Ruling 7 asks for *"the most capable model available to the harness at its highest or second-highest effort"* (`exchange/RULINGS_2026-09-08.md:406`, and the same file at :483 names `xhigh` as *"second-highest effort the harness exposes, which ruling 7 allows"*). **A substitution recorded is not a refusal**, and this one is both recorded and allowed: the hand dropped `max` to `xhigh` and raised the timeout to 2,800 s after PR #143's first attempt hit the 2,400 s hard timeout. The Judge step here ran 20:47:34Z → 20:58:52Z — **11 min 18 s**, comfortably inside it.

### 7d · The door's own §7 contradicts its own meta line

The review's section 7 reads:

> `model served: NOT READ BACK — this run received no harness answer naming the served model …`
> `effort asked: NOT READ BACK — the request parameters were not surfaced to me.`
> `DOOR_MODEL / DOOR_EFFORT: NOT READ — no shell and no gh in this run …`

This is the judging model saying, correctly, that *it* was not told. The meta line above it is written by `door.py` from the harness's JSON **after** the model returns, so the model cannot see it. §4.7 keys the fact on the meta line and expressly says to read it *"from the harness's own answer, not from the request"* — so **the fact holds on the meta line**, and the model's own paragraph is not evidence against it. It is still a review that contradicts itself on its face. **See finding 5.**

---

## The check runs — ten, every one `completed | success`

Read from the raw API, per §4.5, not from a watch exit:

```
$ gh api "repos/librationhq/platform/commits/90f4b2a…/check-runs?per_page=100"
total_count=10
```

| # | name | status | conclusion | check-run id | workflow run |
|---|---|---|---|---|---|
| 1 | shard 1 of 6 | completed | **success** | 10304·3061679 | 34528·464075 |
| 2 | shard 2 of 6 | completed | **success** | 10304·3061746 | 34528·464075 |
| 3 | shard 3 of 6 | completed | **success** | 10304·3061618 | 34528·464075 |
| 4 | shard 4 of 6 | completed | **success** | 10304·3061701 | 34528·464075 |
| 5 | shard 5 of 6 | completed | **success** | 10304·3061700 | 34528·464075 |
| 6 | shard 6 of 6 | completed | **success** | 10304·3061840 | 34528·464075 |
| 7 | console witnesses (vitest) | completed | **success** | 10304·3061321 | 34528·464075 |
| 8 | success-condition (the oracle) | completed | **success** | 10304·6852209 | 34528·464075 |
| 9 | AI code review (advisory) | completed | **success** | 10304·6883164 | 34528·464075 |
| 10 | **the door (`libration-door`)** | completed | **success** | 10304·3061236 | **34528·464019** |

**Ten, no more and no fewer**, and the ten are exactly the ten the brief expects. `gh pr view --json statusCheckRollup` returns the same ten with the same conclusions — two readings, one answer.

Both workflow runs are **`run_attempt: 1`**: `door` (run number 9) and `ai-code-gates` (run number 735). **Nothing was re-run**, which is why there is exactly one review to consider.

The door run's steps, all `success` except one deliberate skip: `Set up job` · *skipped:* `Say so when the door is not yet configured` · `checkout` · `setup-python` · `Install the harness` · `Write the pull request body for the brief` · **`Judge`** · `Keep the transcript and the report whatever happens` · `Mint the door's token` · **`Post the verdict as the door's review`** · `The job is green only on SAFE` · the three post-steps · `Complete job`. The posting step maps `CODE` to the review event — `0) EVENT=APPROVE` — and the log shows `CODE: 0`.

---

## The reviews — one, by the App, and it is the latest

```
$ gh pr view 147 --json reviews --jq '.reviews[] | [.author.login, .state, .submittedAt, .id]'
libration-door	APPROVED	2026-09-10T20:58:49Z	PRR_kwDOTmrXgM8AAAABNEm85A
$ gh pr view 147 --json reviewDecision
APPROVED
```

| author | identity | state | submitted | id |
|---|---|---|---|---|
| `libration-door` | **GitHub App (bot)** | **APPROVED** | 2026-09-10T20:58:49Z | 51722·15012 |

**One review, and therefore trivially the latest.** No human account has reviewed this pull request; there is no `COMMENT` and no `REQUEST_CHANGES` behind it, because the door ran once.

On identity: `gh pr view` reports `is_bot: null` for this author, which is the API returning **absent, not false** — the trap the brief names. I settled it on the REST reviews sub-resource, used only as a cross-check and never as the primary reading: `user.login = libration-door[bot]`, `user.type = **Bot**`, `user.id = 32719·6124`, same state and same timestamp. **The two sources agree on everything and disagree on nothing** — the `[bot]` suffix is GraphQL's known omission, not a second identity. The door workflow's own posting step reads the answer back live (`"posted review \(.id) as \(.user.login): \(.state)"`), so the App minted and posted it.

The review body is the door's report, not the brief — 11,025 bytes, opening `**libration-door — records door, exit 0 → APPROVE**` and closing on **`RECORDS SAFE`**. Its own summary: *"Blocking grounds standing: **none.**"* It records checks 2, 6, 7 and half of 4 as `NOT ESTABLISHED` / `NOT AVAILABLE` — it runs with no shell, no `gh`, no hashing tool and no capture, so it cannot compute a digest or read a gate log. **That is the division of labour §4.7 assumes**, and those four are precisely the facts this door exists to establish from outside CI. It raised six advisory grounds; I take each of them up below.

---

## The commit, as an object

```
commit  90f4b2a3bdece599c50953f9a4553dd8621b81f4
parent  2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
tree    b0314d6b786b829e5ce115e2fa7045ab9ab6ee76
author / committer  Deepanker Seth,  2026-09-11 02:17:23 +0530  (both)
```

Single-parent, no merge; the branch carries exactly one commit (`gh pr view --json commits` returns one); the tree is the capture's index tree; the message is the doored land message to the byte; the two trailers are present and correct; the six paths hash to the four pins plus the two bookkeeping files. `mergeable: MERGEABLE`, `mergeStateStatus: CLEAN`, `state: OPEN`, `isDraft: false`.

---

## The ceremony — what happened to the checkout, recorded

The founder's checkout was written to **twice** during the door rounds, by mistake, both times outside this landing's package and both times put back the same minute. Both are disclosed in writing by the hand that did it, which is the part that matters.

**(1) The scripts door, 2026-09-11 ~01:00 IST** — `build/manifest2/doors/scripts-door-manifest2.md`, `## DELTA ROUND 7 — 2026-09-11 01:00 IST`, verdict `SCRIPTS REFUSED`. Probing a window guard with the checkout's path spelled with a trailing slash, the guard failed to fire (finding **M-27, BLOCKING**, cured by `D="$(pwd -P)"`) and PHASE 2 ran there, leaving **four tracked files modified and nothing untracked** — `fix_plan.md`, `session/HANDOFF_LOG.md`, `tools/door.py`, `packages/spine/tests/test_door_verdict.py`. Its own ACCOUNTING:

> *"I restored them the same minute with `git checkout -- fix_plan.md session/HANDOFF_LOG.md tools/door.py packages/spine/tests/test_door_verdict.py` — no `git stash` (`git stash list` is **0**), no `reset`, no `clean`, nothing else touched — and then verified each of the four is **byte-identical to `HEAD`** … Final state: `git status --porcelain --untracked-files=all` → 0 lines, `HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, branch `main`, 0 stashes."*

**Independently corroborated from outside.** The *cure* code door, which had no part in that probe, saw the residue and recorded it without being told: *"The `tools/door.py` and `test_door_verdict.py` modifications finding 4 saw are gone from the tree and `HEAD` never moved, so that concurrent work was reverted or set aside rather than committed — someone else's business, and I did not touch it."*

**(2) The coordinator, 2026-09-11 ~01:55 IST** — recorded in its own memory note `libration-campaign-resume-point`: a scratch stand-in window whose `FOUNDER` literal had been repointed at a clone was reused for a "default repo path" test, so its guard could not fire and PHASE 2 wrote this landing's **six** tracked paths into the checkout. *"Restored the same minute with `git checkout -- <six paths>` (no stash/reset), verified byte-identical to HEAD, 0 dirty, main at 2961a1f."* The lesson recorded with it: `LIBRATION_DRYRUN` skips only the open-PR check — **PHASE 2 still writes**.

### What the repository itself says about both

```
$ git stash list
(empty)
```

**No stash has ever been taken in this checkout.**

`git reflog` shows **no `checkout`, `reset`, `branch` or `merge` of any kind between `2026-09-10 19:16:42` (main's fast-forward to `2961a1f`) and `2026-09-11 02:17:23`** — the whole door-round window. That is consistent with, and corroborative of, both accounts: `git checkout -- <paths>` restores working-tree files and moves no ref, so it writes no reflog entry. Had either restoration been done with a `reset` or a `stash`, the reflog would carry it. Neither does.

The landing itself appears as two entries in the same second:

```
2961a1f HEAD@{2026-09-11 02:17:23 +0530}: checkout: moving from main to cure-the-instrument-…
90f4b2a HEAD@{2026-09-11 02:17:23 +0530}: commit: cure: the instrument learns the landing type, …
```

### `main` never moved

```
$ git reflog show main --date=iso
2961a1f main@{2026-09-10 19:16:42 +0530}: pull -q --ff-only: Fast-forward
27454de main@{2026-09-10 17:13:41 +0530}: pull -q --ff-only: Fast-forward
a1b6a4f main@{2026-09-10 15:41:36 +0530}: pull --ff-only: Fast-forward
…
```

**Every movement of `main` in its entire recorded history is a `--ff-only` fast-forward.** There is no reset, no force, no rewrite. It arrived at `2961a1f` at 2026-09-10 19:16:42 and has not moved since — through both accidental writes, through every door round, through the gate, and through my own reading. `git rev-parse main` = `git rev-parse origin/main` = `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`. **The base this landing declares is the base `main` still stands on.**

One correction to the brief's premise, since it asked me to confirm a negative: there **is** one `reset` in the checkout's `HEAD` reflog — see finding 6.

---

## Findings

Numbered, with severity. **No finding is BLOCKING or SERIOUS.** Five advisories and one accuracy correction to my own brief.

### 1 · ADVISORY — the log entry's *"each red against the previous bytes"* is a universal that does not hold on a case-sensitive volume

`session/HANDOFF_LOG.md`'s new entry says the suite *"carries the witnesses for the three code cures, each red against the previous bytes."* The CI door drove the population and refused the universal, and **I carry its hedge verbatim rather than my paraphrase of it**:

> *"So on that volume 6 of 33 are green against the previous bytes and 1 is skipped. The universal holds only on a volume that folds case (and, for the ß cases, ß→ss). Overstated as written. **ADVISORY.**"*

**Adjudication record first, per §3.6.** The banner door judged this exact sentence and passed it — *"as the file's own vocabulary uses it … the code door measured 26 failures + 6 errors against `main`'s tool with the staged suite, and the GUARDs are named as GUARDs, not as witnesses"* — but that reasoning answers the WITNESS/GUARD split, **not** the volume dependence, which is a different objection. So the CI door's point is not disposed of by the banner door's pass, and I confirm it independently.

**Why it is nonetheless not a ground.** The behaviour is deliberate and is documented **in the landed file itself**, in the very cases concerned:

> *"On a case-sensitive volume, which is what CI runs on, they are two genuinely different directories: the wall does not cover the upper-case one and refusing it would be an over-refusal this program invented."*

Those witnesses are green on that volume because **green is the correct answer there** — a refusal would be a defect. The sentence's flaw is that it states as unconditional something the file it describes conditions two hundred lines away. No count is wrong, no cure is unproven, and the reader who follows the sentence to the file finds the truth stated plainly. **A page for the founder, not a ground for a door — and the first of these I would put in front of him.**

### 2 · ADVISORY — *"twelve subcommands"* names twelve invocations, and a reader counting subparsers finds six

`tools/session.py` registers **six** subcommands (`status`, `verify`, `doctor`, `docket`, `pause`, `resume`) through one `sub.add_parser(name, …)` loop. The banner's twelve are those six **in two output forms each** — prose and `--json` — which is how the parity matrix was built: 8 spellings × 12 invocations = 96 cells, 64 byte-identical, 32 different.

The arithmetic is exact and the population is fully enumerated by two doors (the code door's DELTA 3 §7, re-derived by the banner door: the 64 are `status`/`verify`/`doctor`/`docket` × prose and `--json`; the 32 are `resume` and `verify --selftest` × prose and `--json`). §3.3 asks that a headline count enumerate its members, and this one does — **in the door reports, not in the banner**, where the word "subcommands" invites a count that returns six. This is also **already the cured wording**: the banner door's round-8 F-30 refused a looser earlier form. Cosmetic; recorded because a reader will try the count.

### 3 · ADVISORY — a quoted law is closed with a full stop where the source has a semicolon, and the same commit hedges a different quotation

The banner quotes `session/harness/bare-terminal.md` as *"A check that cannot fail is not a check."* The source reads *"A check that cannot fail is not a check; falsify it once against a case you know is bad before you …"*. The words are verbatim; only the terminal punctuation is substituted, and the clause is a complete proposition standing alone.

It is worth a line only because of the contrast the CI door drew, which I confirm: **the same commit body hedges a different quotation explicitly** — of `WHERE THE PEN WENT DOWN … the one thing in this program nobody can re-derive from the tree`, it says *"the ellipsis is an elision, not the source's own punctuation"*. That hedge is both correct and needed: the source is two separate `print()` calls (`tools/session.py:2900–2901`), and the ellipsis elides a clause, a sentence boundary and the words "This is". **The banner carries the same elided quotation without the hedge**, and closes the bare-terminal clause with punctuation the source does not have. A landing this careful about one quotation is worth holding to it in both. Cosmetic.

### 4 · ADVISORY — *"driven … on 2026-09-08"* where §6 says *"as of 2026-09-08"*

The banner's disclosure reads *"Cursor (driven on this machine on 2026-09-08 by an earlier session, as `exchange/THE_HANDOFF.md` §6 records …)"*. §6 reads: *"Three of the harnesses have been driven on this machine — `codex-cli 0.145.0`, `2.1.261 (Claude Code)`, and Cursor CLI `2026.09.02-c22c1a3` **as of 2026-09-08**."* — a state date, which the banner renders as an event date.

**This clause is the banner door's own cure and it improved the sentence, not worsened it.** That door **REFUSED** round 1's *"Cursor, Windsurf and every cloud runner remain unverified"* as false for Cursor, on the strength of §6, and the landed text is the cure: it now discloses that Cursor **was** driven and confines the claim to what this campaign did. The remaining looseness is one preposition inside a parenthetical that exists only because a door insisted on it. Cosmetic.

### 5 · ADVISORY — the door's review contradicts itself between its meta line and its section 7

Recorded at fact 7d. The harness-written meta line names `claude-haiku-4-5-20251001, claude-fable-5-1` and `effort requested: xhigh`; the model's own section 7 says `NOT READ BACK` for both and `NOT READ` for the variables. Both are true statements about different observers — `door.py` composes the meta line from the harness's JSON **after** the model has returned, so the model never sees it — and §4.7 keys the fact on the meta line expressly. **The fact holds.** But a reader of the review alone meets a document that appears to refute its own header, and §4.7's seventh fact exists precisely to make the served model *visible*. A one-line note in the report template — that the meta line is written after the fact and is the authoritative answer — would close it. This is a **standing note on `tools/door.py`**, not a defect of this landing's package; the same shape is in #145's and #146's reviews.

### 6 · ACCURACY — one `reset` exists in the checkout's reflog; it is a pointer no-op and predates this landing

My brief asked me to confirm from `git reflog` and `git stash list` *"that no stash or reset occurred"*. **No stash: confirmed, absolutely — `git stash list` is empty and has never held an entry.** On `reset`, the record says something slightly different from the premise, and I record what it says:

```
2ab12f4 HEAD@{2026-09-10 03:49:27 +0530}: reset: moving to HEAD
```

One entry, `moving to HEAD` — the form `git reset` takes when it unstages without moving the commit pointer, which is why the before and after are the same object. It is dated **2026-09-10 03:49:27 +0530**: about **15.5 hours before `main` reached `2961a1f`** and about **22.5 hours before this landing's window opened**. It is not in this landing, it moved nothing, and it is not connected to either accidental write (both of which were repaired with `git checkout --`, which writes no reflog entry at all — the absence of any entry between 19:16:42 and 02:17:23 is itself the corroboration). **Nothing turns on it. I record it because a door that is asked to confirm a negative should report the record and not the premise.**

### Six CI-door advisories, driven — three resolved in the landing's favour, three carried

| the door's ground | my reading |
|---|---|
| *"each red against the previous bytes"* — overstated | **CARRIED — finding 1.** Confirmed; the sharpest of the six |
| `İ` — *"the same landing's `test_casefold_is_compositional…` asserts `İ` folds into NO wall"* | **SUPERSEDED.** True of the *behaviour*, but it objects to a classification **the banner door already corrected and the cure landed**. Round 1 read *"a spelling that folds to a wall (`Doßier`, `İ`)"*; the banner door measured `"İ".casefold()` → `'i̇'` (2 chars, in no wall), refused the pairing, and the landed text **splits them**: *"a spelling that folds to a wall (`Doßier`) and a spelling whose fold changes width (`İ`)"* — which is exactly right |
| the START_HERE account names one edit; the hunk carries three | **CARRIED, and I confirm the facts.** The `+11 −5` hunk holds (a) `tail -40` → the `awk` one-liner, (b) a new five-line explanatory paragraph, (c) *"one entry per pause or resume"* → *"pause, landing or resume"* with a four-line re-wrap. The banner names (a) and states (b)'s substance. It does not name (c) — **which is entailed by the `LOG_TYPES` change the banner announces in its own headline**, and would be *false* text if left. Crucially, the banner attaches its exhaustiveness claim (*"nothing else … reworded or reordered"*) to §2.2, where it is **true** (`+4 −0`), and makes **no** such claim about START_HERE. So nothing asserted is false; the account is merely not a full enumeration |
| *"ruling 6 of 2026-09-08"* vs *"(Round 5, 2026-09-09)"* — two dates, could not verify either | **RESOLVED, both true.** `exchange/RULINGS_2026-09-08.md` is the **file**, named for the day the record opened; ruling 6 sits inside `## Round 5 — 2026-09-09`, named for the day that round closed. The banner's *"ruling 6 of 2026-09-08"* cites the file; the new §2.2 line cites file **and** round, and is the more precise of the two. The quoted ruling text is **verbatim** (`:267`), and the *"(6 files)"* is **exactly 6** by `ls-tree` |
| the three code comments recount another door's findings uncopied | **RESOLVED.** All three checked against `code-door-cure.md` at fact 3g — faithful, and dated right |
| the §2.2 hunk *"seats a new wall sentence on the strength of a quoted ruling I could not verify"* | **RESOLVED.** The ruling exists, is the founder's, is quoted verbatim, and orders exactly this: *"NAME IT, NEVER OPEN IT."* Naming a wall in the wall list is the ruling's own instruction, not a sentence seated on his behalf |

---

## §4.6 re-read at the end — recorded, not decided

I am a checker. I record the three conditions as they stand at the moment of writing; the merge is a named human's act.

**Condition 1 — the records door has returned SAFE (§4.7).** This report's last line.

**Condition 2 — ten check runs, every one `completed|success`.** Read from the raw API: `total_count=10`, all `completed`/`success`. Both workflow runs are attempt 1.

**Condition 3 — `OPEN` · `CLEAN`, every review by the App, the door's most recent review an `APPROVE`.**

```
state: OPEN   mergeStateStatus: CLEAN   mergeable: MERGEABLE   reviewDecision: APPROVED
reviews: exactly one — libration-door[bot] (Bot), APPROVED, 2026-09-10T20:58:49Z, 51722·15012
```

And the protection, read live rather than from memory:

```
$ gh api repos/librationhq/platform/branches/main/protection
required_pull_request_reviews: { required_approving_review_count: 1,
                                 dismiss_stale_reviews: true,
                                 require_code_owner_reviews: false,
                                 require_last_push_approval: false }
required_status_checks: strict, checks [ "success-condition (the oracle)" (app_id 15368) ]
enforce_admins: true    required_linear_history: true
allow_force_pushes: false   allow_deletions: false   required_signatures: false
```

**`required_pull_request_reviews` is live at 1**, so under §4.6 the door's `APPROVE` is not merely permitted, it is **required** — and it is present, it is the only review, and it is the most recent. No human account has reviewed. `dismiss_stale_reviews: true` means the approval is bound to this head: any new push to `90f4b2a`'s branch dismisses it and the door must run again. `required_linear_history: true` is why the merge is `--squash`.

All three conditions read as met. **Never `--admin`, never `--auto`** — and the merge is not mine to perform.

---

## The accounting

### The checkout, start and end

| | at the start | at the end |
|---|---|---|
| branch | `cure-the-instrument-learns-the-landing-type-the-never-open-w` | **the same** |
| `HEAD` | `90f4b2a3bdece599c50953f9a4553dd8621b81f4` | **the same** |
| `git status --porcelain` | **0 lines** | **0 lines** |
| `main` / `origin/main` | `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` | **the same** |
| stashes | 0 | **0** |

**I changed no branch, ran no pull, took no stash, and wrote nothing into the founder's checkout.** Every command against it was a read: `show`, `diff`, `log`, `cat-file`, `ls-tree`, `rev-parse`, `status`, `reflog`, `stash list`. I started no container and set no worker id, because I ran no suite.

### GitHub

**Nothing was posted.** No review, no comment, no merge, no re-run, no variable written. Every call was `gh pr view`, a `gh api` GET, `gh run list`, `gh run view`, or `gh variable list`. I used the `/pulls/147/reviews` sub-resource **once**, as a cross-check on bot identity only, after taking `gh pr view` as the primary reading — the brief's named trap — and recorded that the two agree.

### Scratch

`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/rdoorA/` — created, used for the door's review body, the door run log, the commit and PR bodies and the banner joins, **removed at the close**. No other agent's directory was touched.

### What I got wrong in flight, and corrected

- **A one-byte phantom in fact 4.** `git log --format=%B` appends its own trailing newline, so my first comparison read the commit as 4,801 bytes against the land message's 4,800 and reported `DIFFER`. I re-read the commit **object** with `git cat-file` instead of a formatter and got byte equality and the pinned sha256. The formatter's newline was mine, not the landing's.
- **A miscount of the inserted block.** `grep '^+[^+]'` requires a character after the `+` and therefore **silently drops added empty lines**. It gave me 92 where the diff has 94, and I briefly had a two-line gap I could not place. Counted properly, the 94 are 92 blockquote lines and the 2 blank separators.
- **`zsh` ate a variable.** `$R:exchange/…` expands `$R:e` as zsh's extension modifier, so my first §4.7 comparison hashed an empty stream on both sides and would have "proved" identity by comparing nothing to nothing. `e3b0c442…` is the sha256 of the empty string, which is the tell. Re-run as `${R}:exchange/…` it gave the real digest, `e21faed9…`, on both sides.

All three were my errors, caught by my own next measurement, and none reached a verdict.

### What I could not verify

- **The harness's model roster on 2026-09-10.** Fact 7c rests on the harness's published definition of the `best` alias as read into the campaign's design record, not on an enumeration I made. I state the conclusion with that hedge attached and do not assert it bare.
- **The interiors of the never-open set.** I counted `exchange/sealed-lane/` at 6 files and `exchange/founder-lane/` at 4 with `git ls-tree --name-only`, which reads the tree object. I opened nothing under either prefix and printed no name from either.
- **The two accidental writes, at the instant they happened.** I have each hand's own written account, one door's independent sighting of the residue, and the repository's corroborating silence — no stash ever, no ref moved in the whole window, `main` unmoved, 0 dirty now. I did not observe them, and I say so.

### This report, screened with the repository's own oracle

Every id of ten digits or more carries a middle dot after its fifth digit: the review `51722·15012`, the runs `34528·464019` and `34528·464075`, the ten check-run ids, and the App user id `32719·6124`. The sha256 and tree digests are written **whole** — the `PHONE` pattern is bounded on both sides by `(?<![0-9A-Fa-f])` / `(?![0-9A-Fa-f])`, so a digit run inside a hex string is not a telephone number to this guard, and a dot inside a digest would corrupt the one thing here whose byte-exactness matters most.

This file lands in the tree later, so I screened it with `packages/spine/pii.py` itself rather than with a regex of my own — a hand-rolled screen has passed something the gate then refused. Imported read-only under `PYTHONDONTWRITEBYTECODE=1`, every compiled pattern in the module run over the file's own bytes:

```
ALLOWED_PHONE            0
DIALLING_URI             0
EMAIL                    3   ['noreply@anthropic.com']
FICTIONAL_LOCAL_PHONE    0
PHONE                    0
```

**`PHONE`, `FICTIONAL_LOCAL_PHONE` and `DIALLING_URI`: zero.** The three `EMAIL` hits are all one address, `noreply@anthropic.com` — the commit trailer quoted in fact 4d, and the two occurrences in this paragraph and the block above it. *(The first screen returned 2; writing the result into the report added the third. The figures above are the re-run **after** that edit, and they are stable: quoting the count changes no occurrence of the address. A byte count is not — a file cannot state its own length — so I dropped it from the block rather than publish a figure that goes stale the moment it is written. A screen whose own output moves a number it reports has to be re-run, or it publishes a stale one.)* It is the same address already present across the tree at this commit and accepted by the guard that walks it. **No key, no token, no `.env` value and no person-data appears; secrets are named, never valued.** The import created no `__pycache__` in the checkout (`find -newermt '-10 minutes'` → 0) and left it at 0 dirty.

### The verdict

**Seven facts, seven HOLD.** The shape is exactly six paths with `fix_plan.md` append-only in the strict sense — zero deletions and every base line present in order — one blockquote under the anchor and one appended log entry of type `landing`. Every doored byte is the byte that landed: all four package files match the pins as full 64-character digests, the banner unwraps to its doored snapshot character for character, and the code door's **last** word — DELTA ROUND 4, not its first table — is the sha that landed, which is the one place this fact could have failed and did not. Every banner number re-derives from the tree: the 116→156 witnesses, the 12 `SEALED` entries, the 11 call sites, the 8-after-the-pause, the 312/266/47/7 arithmetic, the 0→1 sealed-lane mention, the 6 files behind that wall. The commit message is the doored land message to the byte, the PR body is that body with its trailers, and the subject is the title. Nothing of the founder's moved: no mark on any of the 15 removed lines, no never-open path, no sealed path, no blank, and the three wall constants are byte-identical to `main`'s — this landing widens the guard's reach and not one entry of what it guards. The capture is one complete GREEN run with `BINDING HOLDS` twice and an index tree equal to the commit's. And the door judged it on **Fable 5.1 at `xhigh`**, the pin its variables asked for, at the second-highest effort ruling 7 allows, with the served model read back from the harness's own JSON.

Ten check runs, ten green, both workflows on their first attempt. One review, by the App, an `APPROVE`, and therefore the latest — under a protection that now requires it.

**Six findings, none blocking and none serious:** five advisories and one correction to my own brief's premise. Finding 1 is the one I would put in front of the founder first — a universal in the landed log entry that the file it describes conditions two hundred lines away.

RECORDS SAFE
