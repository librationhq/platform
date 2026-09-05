# BANNER DOOR — the handoff cure (second attempt)

Read-only door. Maker ≠ checker. Opened 2026-09-05.
Repo: /Users/deepankerseth/Work/Libration AI Platform · main `c1e30c2` · tree clean.
Under the door: `W/banner-handoff-cure.txt`, `W/land-msg-handoff-cure.txt`,
`W/free-tree-window-handoff-cure.sh`, `W/THE_HANDOFF.md`, `W/check_handoff.py`.
Prior door that refused attempt one: `W/doors/records-door-117.md`.

Findings written as found, in check order.

## 1 · THE SIX HUNKS — PASS on the count, **REFUTED on completeness (two unnamed changes)**

```
$ git diff --no-index -U0 <(git show c1e30c2:exchange/THE_HANDOFF.md) W/THE_HANDOFF.md | grep '^@@'
@@ -153    +153     @@
@@ -156,2  +156,2   @@
@@ -160,2  +160,2   @@
@@ -164    +164,8   @@
@@ -202,2  +209,2   @@
@@ -1506,5 +1513,11 @@
```

Six hunks. Exactly six. The banner's headline count is right.

Map, hunk by hunk, against the banner's enumeration:

| hunk | what the diff shows | banner clause |
|---|---|---|
| 1 `-153 +153` | `main` `e5291be`→`c1e30c2` + "— the commit that carries this file" | "§1.1's main row now names `c1e30c2` as the commit the numbers are measured at" |
| 2 `-156,2 +156,2` | tracked files 689→692; merged PRs 100→101 | "its tracked-files and merged-pull-request rows move to 692 and 101" |
| 3 `-160,2 +160,2` | `fix_plan.md` 18,834→**18,956**, 29→**30**, **41→42**; adjudication 121 files→121 entries | "its `fix_plan.md` row moves to 18,956 lines and 30 banners under `## Now`" + "its adjudication-records row now says 121 top-level entries, 120 files and one directory, 125 recursively" |
| 4 `-164 +164,8` | NEW 6-line paragraph **+ `**On that banner count,` → `**On the banner count,`** | "a new paragraph says the counts are read at that commit and why" |
| 5 `-202,2 +209,2` | §1.2b sentence rewrite, now naming `c1e30c2` and **71 of 71** | "§1.2b names the commit and the expected 71 of 71" |
| 6 `-1506,5 +1513,11` | §9.2b note rewritten 5 lines → 11 | "§9.2b describes the new self-test and says plainly that a machine without the campaign working directory skips the outside rows and reads a smaller green" |

Every hunk is named. **Nothing the banner names is absent from the diff.** Two
changes the diff shows are not named:

### 1-R1 — the `that` → `the` one-word edit in hunk 4 is undisclosed.

Diff, verbatim:

```
< **On that banner count, because it is the kind of number this campaign loses
> **On the banner count, because it is the kind of number this campaign loses
```

The #117 door named this exact omission ("Also undisclosed by either text: hunk
D's `that`→`the` one-word edit to a pre-existing §1.1 paragraph"). It is still
undisclosed. Content-harmless — the edit is forced by inserting a paragraph
between the table and a sentence that pointed back at it with "that" — but the
banner's clause "and they are all of them" is a completeness claim over the
hunks' contents, and this is a content the clause does not reach.

### 1-R2 — hunk 3's whole-file banner count 41 → 42 is not in the enumeration.

The banner's clause for that row reads only "its `fix_plan.md` row moves to
18,956 lines and 30 banners under `## Now`". The diff also moves `**41** in the
file as a whole` → `**42** in the file as a whole`. `42` appears elsewhere in
the banner ("the checker prints 30 and 42 banners") but as a claim about the
checker's output, not as a disclosure that the row moved. §1.1's own text is
emphatic that this campaign loses landings on exactly this number under exactly
this two-boundary ambiguity; the enumeration names one boundary and not the
other.

### On the unit mismatch

The headline counts **hunks** (six) and the enumeration lists **changes**
(seven semicolon-separated clauses; hunk 3 carries two of them). A reader who
counts the list gets seven after being told six. Not false — the two units are
different — but the sentence invites the miscount.

---

## 2 · EVERY §1.1 VALUE, RE-DERIVED AT `c1e30c2` — **REFUTED ×2**

Every row measured by me with direct plumbing, not through the checker's code:

| §1.1 row | claimed | I measured at `c1e30c2` | |
|---|---|---|---|
| path | `/Users/…/Libration AI Platform` | same | ✔ |
| main | `c1e30c2` / `c1e30c23705155a9d3942912bb70498ea010efbc` | `git rev-parse c1e30c2` → identical | ✔ |
| working tree | clean | `git status --porcelain` → empty | ✔ |
| open pull requests | 0 | `gh pr list --state open` → 0 | ✔ |
| tracked files | 692 | `git ls-tree -r --name-only c1e30c2 \| wc -l` → **692** | ✔ |
| merged pull requests to date | 101 | `gh pr list --state merged` → **101** (max #116) | ✔ |
| pull requests closed unmerged | 15 | **16** as of now — see 2-R1 | ✘ |
| migrations | 123, `0001`–`0123`, next **0124** | 123 `.sql`, 123 distinct numbers, first `0001_tenants_and_rls.sql`, last `0123_the_second_ratification_names_the_first.sql` | ✔ |
| `fix_plan.md` lines | **18,956** | `git show c1e30c2:fix_plan.md \| wc -l` → **18956** | ✔ **cured** |
| `fix_plan.md` banners | **30** between `## Now` and the next `##`; **42** whole file | 30 / 42, boundary re-implemented independently | ✔ |
| adjudication records | **121 entries** top level — 120 files + 1 directory; 125 recursive | `git ls-tree c1e30c2:evals/records` → 120 blob + 1 tree (`tsa`) = **121**; `git ls-tree -r … \| grep -c '^evals/records/'` → **125** | ✔ **all three cured** |
| corpus | `CASES_ON_DISK = 179` | `test_corpus.py:90: CASES_ON_DISK = 179` | ✔ |

**No row carries a value from the previous pin.** `git show e5291be:fix_plan.md | wc -l`
→ 18834; the document now says 18,956. **The item that killed the first attempt is
cured**, and the new `fix_plan.md lines` checker row would have caught it — driven, not
read: with the claim set back to 18834 the checker prints
`FAIL §1.1 COUNT fix_plan.md lines: 18956 (claimed 18834)`, `70 of 71`, exit 1.
`git show c1e30c2:exchange/check_handoff.py | grep -c 'fix_plan.md lines'` → **0**: the
row did not exist before this landing.

### 2-R1 — REFUTED: `pull requests closed unmerged | 15` is **16** in the world today.

```
$ gh pr list --state closed --limit 400 --json number,mergedAt -q '[.[]|select(.mergedAt==null)]|length'
16
$ gh pr view 117 --json closedAt,mergedAt
closedAt 2026-09-05T08:52:23Z   mergedAt null
```

The sixteenth is **PR #117 — the landing this banner is the second attempt at.** The
banner narrates the event ("PR #117, closed unmerged") that falsifies the row it is
landing. It is true at the pin: at `c1e30c2` the count was 15, and #117 was closed after
it. §1.1's own heading, though, reads "STATE — driven from the repository on
**2026-09-05**", and on 2026-09-05 it is 16.

**Ruling: does not block on its own.** The new paragraph declares the pin, and §9.2
licenses the case ("If the repository disagrees with §1, the repository is right").
It is 2-R2 that makes it dangerous.

### 2-R2 — REFUTED, **BLOCKING**: the new paragraph certifies instrument coverage the instrument does not have.

New text in this commit, hunk 4, verbatim:

> **Every count above is measured at that commit, not in your working tree**, and
> `exchange/check_handoff.py` re-derives each one there through `git show`.

Ten counts sit in §1.1. Seven have a checker row (tracked files, migrations,
`fix_plan.md` lines, the two banner counts, adjudication entries, `CASES_ON_DISK`).
**Three do not: `open pull requests`, `merged pull requests to date`, `pull requests
closed unmerged`** — no `git show` yields any of them, and no row in `counts()`
mentions them. (`path`, `main` and `working tree` are not counts, but they are equally
uninstrumented.)

The #117 door named exactly this and it was not cured:

> "The checker's second sentence — '`exchange/check_handoff.py` re-derives each one
> there through `git show`' — is likewise false for this row and for `open pull
> requests`, `merged pull requests to date`, `pull requests closed unmerged` and
> `working tree`: **five of the table's rows have no row in the instrument at all.**
> Both sentences are new text in this commit."
> — `records-door-117.md`, §5-R1

The cure added the one instrument row the door blocked on and left the sentence that
overclaims for the rest. The consequence is concrete and is 2-R1: an incoming hand runs
the checker, reads `71 of 71 claims hold; 0 FAILED`, and concludes every §1.1 count is
verified — while `pull requests closed unmerged | 15` is already wrong and no row will
ever say so. That is the #117 door's own closing sentence turned on this landing: *"An
error the instrument catches is self-healing; an error the instrument certifies is not."*

**Correction, one clause:** "…and `exchange/check_handoff.py` re-derives each one there
through `git show`, **except the three pull-request rows and the working-tree row,
which are a snapshot of that moment and have no instrument**"; and `15` → `16`.

---

## 3 · THE #116 DOOR'S RULING — **VERIFIED, and the inversion is cured**

| banner claim | `W/doors/records-door-116.md`, verbatim | |
|---|---|---|
| "**62 of 66, four rows red**" | line 145: `- plain run: `62 of 66 claims hold; 4 FAILED.` (exit 1)`; §5's table lists exactly four COUNT rows | ✔ |
| "it ruled — **twice, in bold** — that **the document was wrong and the repository right**" | line 176: "**Which is wrong — the document or the repository? The document.**" · line 413: "**The document is wrong; the repository is right**" | ✔ **two bold statements, correct direction** |
| "the claimed values being correct measurements of the commit before" | line 177: "Every claimed value is the correct *pre-landing* measurement." | ✔ |
| "the incoming hand's first prescribed act would have returned exit 1" | line ~188: "the checker **exits 1** on the very first run the incoming Codex hand makes, against a repository in which nothing is wrong" | ✔ |
| "`--selftest` vacuous … falsified the tracked-file row, which was already red … would have printed SELFTEST OK with the falsification deleted" | LESSER-2: "falsifies one claim by `want = want + 1` on the `tracked files` row — but that row is **already** failing (692 vs 689)" … "would therefore print even if the falsification logic were deleted" | ✔ |
| land message: "returned SAFE with one refuted item" | line 386 `# VERDICT: **SAFE**`; line 389 "Eight of the nine items VERIFIED. One REFUTED" | ✔ |

**The `PINNED` comment in `check_handoff.py` is cured.** Candidate, lines 86–89:

> `# A records door caught the earlier version failing four rows in the`
> `# very commit that created it, and its ruling was that THE DOCUMENT was wrong and`
> `# the repository right — the claims were correct measurements of the commit before,`
> `# which is precisely why they are now read at a named commit instead.`

Against what shipped in the refused attempt (`git show d176d10:exchange/check_handoff.py`):

> `# very commit that created it — the document was right and the tree had moved.`

Inverted there, correct here. Both the banner and the source comment now state the
ruling in the direction the #116 door actually gave it.

### 3-L1 — LESSER: "the four **repository** counts" mis-describes one of the four.

Banner: "an instrument that read the working tree, so **the four repository counts it
asserts** were true of the commit before it". The #116 door's four failing rows were
`tracked files`, `⟢ banners under ## Now`, `⟢ banners in the whole file` — and
`landing captures held: 40 (claimed 39)`, which is a count of files in
`libration-campaign/captures/`, not in the repository, and which went stale because the
gate wrote a capture, not because a commit existed. Three of four. **Does not block** —
the banner's own cure paragraph treats the captures row separately, so the intent is
plain. Cure: "the four counts it asserts — three of the repository, one of the
campaign's captures".

---

## 4 · THE CURE, DRIVEN — headline **VERIFIED**, one proof claim **REFUTED**

Both runs from the repository, tree clean at `c1e30c2`:

```
$ python3 W/check_handoff.py
… 71 of 71 claims hold; 0 FAILED.                                   EXIT=0

$ python3 W/check_handoff.py --selftest
  FAIL  §2.3   COUNT   migrations: 123 (claimed 124) — db/migrations/*.sql at c1e30c2
… 70 of 71 claims hold; 1 FAILED.
SELFTEST OK — falsifying a row that was green turned it red.        EXIT=0
```

**71 of 71**, and the selftest reds **exactly one** row — the one it falsified
(`grep -c '^  FAIL' → 1`). Row total decomposes exactly, counted from the source by AST:
`38 MUST_EXIST + 2 MUST_NOT_EXIST + 10 WORK_MUST_EXIST + 2 (sha, stamped) + 13 counts +
6 kills = 71`. The thirteenth count row is the new `fix_plan.md lines`.

### (a) Counts from the pin, not the tree — **the mechanism is proven; the banner's proof sentence is REFUTED.**

**Mechanism, three ways.** (i) Code path: `counts()` reads only
`git show {PINNED}:path` and `git ls-tree … {PINNED}`; no `open()` of a repo path.
(ii) Bad-pin probe (driven, `/tmp/p_badpin.py`, `PINNED="deadbee"`): the checker
refuses rather than falling back to the tree —
`FAIL the checker cannot run: git show deadbee:fix_plan.md`. (iii) WORK-absent probe:
every repository row still reads the pin.

**But the banner's own stated proof does not hold in the state it is doored in.**
Banner, verbatim:

> "proved by discrimination, not by reading: the checker prints 30 and 42 banners
> while the tree it runs in holds different values"

Measured, both sides, right now:

```
checker output      ⟢ banners under ## Now: 30      ⟢ banners in the whole file: 42
WORKING TREE        under ## Now : 30               whole file   : 42
AT c1e30c2          under ## Now : 30               whole file   : 42
```

The tree is clean at the pin, so **tree ≡ pin and there is no discrimination to see.**
The values diverge only once this landing's own banner is inserted: I simulated the
window's insertion into a copy of `c1e30c2:fix_plan.md` and got **31 / 43** against the
checker's 30 / 42. The discrimination is real at `d176d10` (the refused attempt's head,
where the #117 door recorded it) and will be real again post-landing — it is simply not
performable today.

**Ruling: flagged under check 9, does not block.** The sentence is true for its actual
reader, who meets it in `fix_plan.md` after the landing. It is false for a door reading
it before. Cure: "the checker prints 30 and 42 banners while the tree this banner lands
in holds 31 and 43".

### (b) The six kill rows — **VERIFIED, driven on absence and on verdict.**

`KNOWN_KILLS` is a literal 6-name set; each row is `(f in noverdict, …)` where
`noverdict ⊆ held` and `held` is built from `os.listdir`, so absence fails the row too.
Driven against a synthetic `WORK` at `/tmp/fw`:

```
baseline (six present, none with RESULT:)   6 × PASS
after `rm land-capture-arc5b.txt`           FAIL  KILL  land-capture-arc5b.txt …
after appending "== RESULT: GREEN ==" to arc2   FAIL  KILL  land-capture-arc2-ledger.txt …
after adding a seventh no-verdict capture   WARN  NO VERDICT  land-capture-brand-new.txt …
```

Both failure modes fire. Independently enumerating the real `W/captures`: **41** held
captures (excluding the one `TRUNCATED` snapshot) and **exactly six** with no `RESULT:`
line, and they are exactly the six named. No WARN was suppressed.

### (c) The held total is printed and asserted nowhere — **VERIFIED.**

Line 161 is a bare `print(… INFO … HELD {len(held)} …)`; `captures()` returns only the
six kill rows. Real run prints `HELD 41 gate captures held, 6 without a verdict` and the
total is 71; the synthetic run printed `HELD 6` and the total was **still 71**. The held
number cannot move a row.

### (d) `SELFTEST INVALID` fires — **VERIFIED, driven.**

Ordering is right (`baseline[label] = (got == want)` at line 188, before the bump at
190). Driven with the migrations row already red (`/tmp/p_invalid.py`, claim 123 → 999):

```
  SELFTEST INVALID — the falsified row was already failing; nothing was proved.
EXIT=2
```

Exit 2, and no PASS/FAIL rows printed at all. The #116 defect is cured.

### (e) A failed git call exits with the pin sentence — **VERIFIED, driven.**

```
  FAIL  the checker cannot run: git show deadbee:fix_plan.md
        fatal: invalid object name 'deadbee'.
        If the pinned commit is not in this clone, the pin needs moving and that is a
        finding, not a crash.
EXIT=1
```

No traceback, no `AttributeError` three rows later. (#117 LESSER-5 cured; #117 LESSER-3's
dead `import glob` is also gone — AST scan reports no unused import. #117 LESSER-4 is
cured too: seven count rows now carry a non-`§1.1` label matching the section that
claims them.)

### (f) Rows that could pass while their claim is false

- **`next free worker id: 266` still passes vacuously.** It is the one row reading live
  filesystem state, and `if os.path.isdir(bdir)` falls back to the claimed value itself.
  With `WORK` absent it prints `PASS … next free worker id: 266 (claimed 266)` having
  read no brief. Uncured from #117 LESSER-2; §9.2b's new machine-dependence sentence
  reduces the harm but does not remove it. **LESSER.**
- **`evals/records entries: 121` is now true as written** — the #117/#116 defect
  ("121 files") is cured in the row label, the `how` string and §1.1 alike.
- **`CASES_ON_DISK`** would still raise `AttributeError` if the literal vanished from a
  file that `git show` returns successfully — narrow, and `sh()` now covers the common
  case. **LESSER.**
- No other row was found that can pass on a false claim.

---

## 5 · THE HONESTY ABOUT TWO MACHINES — **VERIFIED**, one overclaim

`/tmp/p_nowork.py` (`W/check_handoff.py` copied, `WORK` repointed at
`/tmp/no-such-campaign-dir`; the original was never touched):

```
  WARN  §7.1  ABSENT  the campaign working directory /tmp/no-such-campaign-dir does not
        exist on this machine, so the rows that live outside the repository cannot be
        checked. Everything that matters was landed into the repository; this directory
        is convenience, not canon.
… 55 of 55 claims hold; 0 FAILED.                                    EXIT=0
```

**55 of 55**, green, exit 0. 71 − 10 `WORK_MUST_EXIST` − 6 kills = 55. §1.2b's
"**71 of 71** on this machine" and §9.2b's "A green run reads **71 of 71** on this
machine, where the campaign working directory exists. On a machine without it the rows
that live outside the repository are skipped with a WARN and a green run is smaller"
are both **true and correctly hedged** — the #117 LESSER-2 disclosure gap is cured, and
neither text asserts a number it cannot back.

### 5-L1 — LESSER: "the checker says which" is true for ten of the sixteen dropped rows.

§9.2b: "the rows that live outside the repository are skipped with a WARN — **the
checker says which**". The §7.1 WARN accounts for the ten `WORK_MUST_EXIST` rows. The
six KILL rows vanish in silence: `captures()` returns `[]` at lines 151–152 *before* any
`print`, so with `WORK` absent there is no WARN, no INFO, no mention of them at all
(confirmed: the run above prints exactly one WARN and no INFO line). Ten of sixteen are
explained. **Does not block** — the direction is honest and the total shrinks as
promised. Cure: move the `isdir` guard below a one-line notice.

---

## 6 · THE SELF-ACCUSATION — **VERIFIED, all three, against the door's own words**

**PR #117 is closed and was never merged.** `gh pr view 117` →
`closedAt 2026-09-05T08:52:23Z`, `mergedAt null`, state CLOSED, title *"the boot
package's checker is pinned to a commit and its self-test made real: the cure the
records door of PR 116 named"*. `git log --oneline -3` on main shows `c1e30c2`,
`e5291be`, `ec5fb3d` — no #117 commit on main.

| the banner's account of defect | `W/doors/records-door-117.md`, its own words | |
|---|---|---|
| "it added the bold sentence certifying every count at the new pin while leaving §1.1's `fix_plan.md` row at 18,834, the value at the previous pin — four rows re-derived, the fifth skipped, and a sentence certifying all five" | 5-R1: "The landing re-derived four table values against the new pin and left this one at `e5291be`, then added a paragraph in the same commit asserting **'Every count above is measured at that commit…'**" · verdict: "The cure was applied to four rows and skipped on the fifth, and then a new sentence certified all of them." | ✔ |
| "its banner said the sections were byte-identical apart from two paragraphs when the diff showed six hunks" | 3-R1, quoting the refused banner: "byte-identical apart from **the two paragraphs named here**"; and "`… \| grep -c '^@@'` → **6 hunks**" | ✔ |
| "both that banner and the checker's own comment inverted the #116 door's ruling into 'the document right and the tree moved', which is its opposite" | 6-R1: "the banner attributes to the #116 door the opposite of that door's own bolded answer"; "The same words are now compiled into the repository, in the checker's `PINNED` comment" | ✔ |
| "the hand gated that banner without a banner door, judging the cure too narrow to need one … The door's ruling on that was that it was not right" | "ON THE UN-DOORED BANNER — **No — gating it directly was not right, and this door is the evidence.**" · "The narrowness of a cure is not a property of its banner" | ✔ |
| "Every one of the three was readable from the banner and the diff in minutes" | "All three are readable from the banner and the diff alone, in minutes, before the window opens" | ✔ |
| land message: "three defects of its own" | the #117 door's own closing words: "shipped carrying three uncured claims of its own" | ✔ |

The self-accusation is complete, correctly attributed, and understated rather than
overstated.

---

## 7 · THE LAND MESSAGE — **VERIFIED**, one loose attribution

```
subject length                      102   (< 120)
longest line in the whole message   102   (< 120)
lines >= 120 chars                  none
line 2                              blank
placeholders (__X__, <TBD, <FILL, TODO, XXX)   none — in the message or the banner
```

Trailers, both present and both naming Claude Opus 5:

```
42: Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>
43: Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

**Counts against the banner.** The message carries a subset and contradicts none:
`PR 116` ✔, `62 of 66` ✔, `30 and 42` ✔, `71 of 71` ✔, `six hunks` ✔, `PR 117` ✔,
sections `1.1 / 1.2b / 9.2b` ✔. It omits 692 / 101 / 18,956 / 121 / 120 / 125; omission
is not contradiction.

### Every quoted span in both texts

The **land message contains no quoted span at all** — no backticks, no quotation marks,
no bolded lift. Every factual restatement in it is paraphrase, so nothing there can fail
a verbatim test. (`SELFTEST INVALID`, `RESULT`, `git show`, `git ls-tree`, `c1e30c2`,
`fix_plan.md` appear as bare tokens; all are literals I drove or read.)

The **banner** carries these:

| span | verbatim? | from where |
|---|---|---|
| `` `## Now` `` `` `--selftest` `` `` `RESULT:` `` `` `c1e30c2` `` `` `fix_plan.md` `` `` `git show` `` `` `git ls-tree` `` | ✔ | literals; each appears in `check_handoff.py` / `fix_plan.md` / the run output as written |
| **62 of 66, four rows red** | ✔ | `records-door-116.md:145` — `62 of 66 claims hold; 4 FAILED.` ("four rows red" is the banner's gloss on `4 FAILED`, not presented as a quotation) |
| **the document was wrong and the repository right** | ✔ (indirect speech) | `records-door-116.md:176` and `:413` — "The document is wrong; the repository is right"; introduced by "it ruled … that", so the tense shift is correct |
| **71 of 71** | ✔ | driven: `71 of 71 claims hold; 0 FAILED.` |
| "30 and 42 banners" | ✔ | driven: `⟢ banners under ## Now: 30` / `⟢ banners in the whole file: 42` |
| SELFTEST INVALID | ✔ | driven: `SELFTEST INVALID — the falsified row was already failing; nothing was proved.` |
| SELFTEST OK | ✔ | `records-door-116.md` LESSER-2 / driven |
| **the six recorded kills by name** | ✔ | `KNOWN_KILLS`, six names, each verified present with no `RESULT:` line |
| 18,834 | ✔ | `git show e5291be:fix_plan.md \| wc -l` → 18834 |
| 121 / 120 / 125, 692, 101, 18,956, 30 | ✔ | re-derived above |
| "the document right and the tree moved" | **partly** — see 7-L1 | `git show d176d10:fix_plan.md` |

### 7-L1 — LESSER: one quoted string is attributed to two sources; it is verbatim from one.

Banner: "both that banner and the checker's own comment inverted the #116 door's ruling
into **\"the document right and the tree moved\"**".

Retrieved from the refused attempt (the object is still in the clone —
`git cat-file -t d176d10` → `commit`):

- `git show d176d10:fix_plan.md`, the banner, unwrapped: "…**62 of 66, four rows red,
  **the document right and the tree moved**, in the very commit…**" — **verbatim ✔**
- `git show d176d10:exchange/check_handoff.py:83`: "`# very commit that created it — the
  document was right and the tree had moved.`" — **not that string**; same claim, other
  words.

The proposition the sentence asserts — that both texts carried the inversion — is
**true and independently verified**. Only the joint attribution of one exact string to
two sources is loose. **Does not block:** unlike the quotation that once cost this
campaign a landing, this one is carried, verbatim, by a retrievable record. Cure:
"…inverted the #116 door's ruling — the banner into 'the document right and the tree
moved', the comment into 'the document was right and the tree had moved'".

---

## 8 · THE WINDOW — **six of six guards present**, one **BLOCKING** hazard in its last line

`W/free-tree-window-handoff-cure.sh`, read not run. Every required guard is there:

| requirement | line | |
|---|---|---|
| refuses unless the tree is clean | `[ -z "$(git status --porcelain)" ] \|\| { echo "REFUSE: tree dirty"; exit 1; }` | ✔ |
| refuses unless on main | `[ "$(git branch --show-current)" = main ] \|\| …` | ✔ |
| refuses unless at the sha | `[ "$(git rev-parse --short HEAD)" = "$SHA" ] \|\| …` + `: "${SHA:?SHA required}"` | ✔ |
| refuses if a PR is open | `[ "$(gh pr list --state open --json number -q length)" = 0 ] \|\| …` | ✔ |
| refuses if the targets do **not** already exist | `for f in exchange/THE_HANDOFF.md exchange/check_handoff.py; do [ -e "$D/$f" ] \|\| { echo "REFUSE: $f should already exist — this is a cure, not a first landing"; exit 1; }` | ✔ **the cure-not-a-first-landing guard is present and correct** |
| does **not** copy `CODEX_BOOT.md` | only two `cp` lines: `THE_HANDOFF.md`, `check_handoff.py` | ✔ (it is `-s`-tested in a source-exists loop but never copied) |

**Placement.** `assert s.count(anchor) == 1` (verified: `## Now (top unchecked item =
next pass's work)\n\n` occurs exactly once in `fix_plan.md`), then
`assert "THE CAMPAIGN'S BOOT PACKAGE ENTERS THE REPOSITORY" in s.split(anchor,1)[1][:400]`
— verified true: the first 200 characters after the anchor begin
`> **⟢ 2026-09-05 · THE CAMPAIGN'S BOOT PACKAGE ENTERS THE REPOSITORY — THE`. The
insertion is `s.replace(anchor, anchor + b, 1)`, so the new banner lands **directly under
the anchor and directly above the named banner**, exactly as claimed.

**Additions-only.** The edit is a pure insertion; nothing is removed. Simulated against a
copy of `c1e30c2:fix_plan.md`: 18,956 → **19,013** lines (a 56-line blockquote plus one
blank), banners 30 → **31** under `## Now` and 42 → **43** whole file, zero deletions.
The banner head assert (`t.startswith("**⟢ 2026-09-05 · THE BOOT PACKAGE'S CHECKER
PINNED TO A COMMIT")`) matches the banner file, which is a single unwrapped paragraph, so
`textwrap.fill(width=78)` reflows it cleanly.

**The placeholder guard is `set -e`-safe**: `grep -q … && { … exit 1; }` — a failing
`grep` on the left of `&&` does not trip `errexit`. Confirmed by simulation.

### 8-R1 — **BLOCKING**: the printed gate command overwrites PR #116's landed capture.

Line 35, verbatim:

```
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-handoff-cure.txt > $S/captures/land-capture-handoff.txt 2>&1"
```

`land-capture-handoff.txt` already exists and is **the gate capture of PR #116**, the
landing this document came in on:

```
-rw-r--r--  52547  Sep 5 13:33  W/captures/land-capture-handoff.txt      (carries RESULT:)
-rw-r--r--  52401  Sep 5 13:59  W/captures/land-capture-handoff-cure.txt (carries RESULT:, pull/117)
```

The `>` redirect destroys it. §4.4 treats captures as the campaign's door record, and
`check_handoff.py` reads this very directory. The name is also wrong on its face: this is
the second cure attempt, and the first already took `land-capture-handoff-cure.txt`.
**Cure: `land-capture-handoff-cure-2.txt`.**

### 8-L1 — LESSER: the header comment describes a different landing.

Line 2: "# THE WINDOW for the handoff landing: **three new files** into exchange/ + one
banner…" — this landing replaces **two existing** files and adds none. Line 3:
"# Usage: SHA=<7hex main> bash **free-tree-window-handoff.sh**" — the previous script's
name. Cosmetic; the script itself is correct.

---

## 9 · CLAIMS ABOUT A RUN THAT HAS NOT HAPPENED

One, already recorded as §4(a): **"the checker prints 30 and 42 banners while the tree it
runs in holds different values."** Present tense, offered as accomplished proof; the tree
it runs in *today* holds 30 and 42. True at `d176d10` (recorded by the #117 door), true
again after this landing (31 / 43, simulated), false in the pre-landing window in which
the banner is doored. Flagged; does not block.

Everything else the banner asserts as a result, I drove and confirmed: **71 of 71** (exit
0), the selftest reddening **exactly one** row, `SELFTEST INVALID` with **exit 2**, the
pin sentence on a failed git call, the six kills failing on absence and on verdict, the
held total appearing in no assertion, and the smaller green on a machine without the
campaign directory (**55 of 55**). No sentence in either text claims a gate result, a CI
result, a merge or a door verdict that has not happened.

---

# VERDICT: **BANNER REFUSED**

The three defects that killed the first attempt are **all cured, and I verified each
against its own evidence**: `fix_plan.md` reads 18,956 (18,834 at the old pin, and the
new checker row would have caught it — driven); the enumeration names all six hunks and
the hunk count is exactly six; and the #116 door's ruling is stated in the direction that
door actually gave it, in the banner **and** in `check_handoff.py`'s `PINNED` comment.
The cure itself is real and was driven, not read.

**The refusal rests on two items, both cheap to fix.**

**① 2-R2 — the paragraph certifies coverage the instrument does not have.**

> "**Every count above is measured at that commit, not in your working tree**, and
> `exchange/check_handoff.py` re-derives each one there through `git show`."

Three of §1.1's ten counts have no checker row and no `git show` that could produce
them: `open pull requests`, `merged pull requests to date`, `pull requests closed
unmerged`. The #117 door named this sentence and this list; the cure added the one
instrument row it blocked on and left the sentence. Its live instance is ②.
*Correction: "…except the three pull-request rows and the working-tree row, which are a
snapshot of that moment and have no instrument."*

**② 2-R1 — `| pull requests closed unmerged | 15 |` is 16 in the world today**, and the
sixteenth is **PR #117** — the closure this banner narrates in its own text. True at the
pin, false on the date §1.1 stamps itself with, and invisible to a green 71-of-71 run.
*Correction: `15` → `16`.*

**③ 8-R1 — the window's printed gate command writes to `land-capture-handoff.txt`**,
which is PR #116's landed gate capture; the redirect destroys it.
*Correction: `land-capture-handoff-cure-2.txt`.*

| # | check | result |
|---|---|---|
| 1 | THE SIX HUNKS — six, every hunk named | **VERIFIED**, two unnamed sub-changes (1-R1, 1-R2, lesser) |
| 2 | EVERY §1.1 VALUE AT `c1e30c2` — no previous-pin value survives | **REFUTED ×2** (2-R1 live, **2-R2 blocking**) |
| 3 | THE #116 DOOR'S RULING — 62 of 66, twice in bold, direction | **VERIFIED**, banner and `PINNED` comment both correct |
| 4 | THE CURE, DRIVEN — 71 of 71, selftest, pin, kills, INFO, guards | **VERIFIED**; the banner's proof *sentence* refuted (4a) |
| 5 | TWO MACHINES — 71 here, 55 without the campaign directory | **VERIFIED**, hedged honestly (5-L1 lesser) |
| 6 | THE SELF-ACCUSATION — three defects, un-doored gating, #117 closed | **VERIFIED** in full |
| 7 | THE LAND MESSAGE — lengths, trailers, counts, every quoted span | **VERIFIED** (7-L1 lesser) |
| 8 | THE WINDOW — six guards | **VERIFIED**; **8-R1 blocking** on the printed capture name |
| 9 | A CLAIM ABOUT A RUN NOT YET DONE | **one**, flagged, non-blocking |

# LESSER FINDINGS

**LESSER-1 · The `that`→`the` edit in hunk 4 is undisclosed.** `**On that banner count,`
→ `**On the banner count,`. Named by the #117 door and still unnamed by either text.
**Does not block** — the headline count ("six hunks") is right and every hunk is named;
this is content inside a named hunk, forced by the paragraph inserted above it.

**LESSER-2 · The whole-file banner count 41 → 42 is outside the enumeration.** The
clause names "18,956 lines and 30 banners under `## Now`" and stops. `42` appears
elsewhere in the banner only as a claim about the checker's output. §1.1's own prose says
this campaign loses landings on exactly this two-boundary number. **Does not block.**

**LESSER-3 · The enumeration counts in a different unit from its headline.** "SIX HUNKS"
followed by seven semicolon-separated clauses (hunk 3 carries two of them); the land
message repeats the shape ("six hunks and the banner enumerates all six:" + seven
clauses). Not false — hunks and changes are different units — but it invites a miscount
of a headline number, which is the thing this campaign polices hardest. **Does not
block.**

**LESSER-4 · "the four *repository* counts" (3-L1).** One of the #116 door's four red
rows was `landing captures held`, a count of files in `libration-campaign/captures/`
that went stale because the gate wrote a capture, not because a commit existed. Three of
four. **Does not block.**

**LESSER-5 · One quoted string, two sources (7-L1).** "the document right and the tree
moved" is verbatim from the refused banner (`git show d176d10:fix_plan.md`); the
checker's comment there read "the document was right and the tree had moved". The claim
the sentence makes is true; the joint attribution of one string is loose. **Does not
block** — a retrievable record carries the quotation verbatim.

**LESSER-6 · `next free worker id: 266` still passes vacuously without the campaign
directory.** Its fallback is the claimed value. Uncured from #117 LESSER-2; §9.2b's new
machine-dependence sentence mitigates it. **Does not block.**

**LESSER-7 · "the checker says which" covers ten of sixteen dropped rows (5-L1).**
`captures()` returns `[]` before printing anything, so with `WORK` absent the six KILL
rows disappear with no WARN and no INFO. **Does not block.**

**LESSER-8 · §9.2b's unchanged context still overclaims.** "It tests … **every count in
§1.1**" — it tests seven of ten. Inherited from #116, and the very next sentence was
rewritten in this landing while this one was left. Same defect as ①, one sentence up.
**Does not block on its own; cure it in the same edit as ①.**

**LESSER-9 · The checker's docstring contradicts the cure it now implements.** Lines 5–6
(unchanged): "Run this before you trust §1, §2 or §7 — and run it again after any
landing, **because a landing moves the numbers.**" Pinning is precisely what stops a
landing moving them, and §9.2b dropped that clause in this same landing. **Does not
block.**

**LESSER-10 · `| main | c1e30c2 … — the commit that carries this file |`.** The appended
clause is new in this landing and will be false the moment the landing exists: main will
be the new commit, and that commit will carry the file. No checker row asserts it. §9.2
("the repository is right") absorbs it and the pin is declared, so **it does not block**
— but it is the same row #116 refused, now carrying an assertive clause. Consider "the
commit its numbers are measured at", which is what the banner says the row says.

**LESSER-11 · The window's header comment describes a different landing (8-L1).** "three
new files into exchange/" and the previous script's name in the usage line. Cosmetic.

**LESSER-12 · `CASES_ON_DISK` can still crash on a successful `git show`.** If the
literal vanished from a file `git show` returns, `re.search(...).group(1)` raises
`AttributeError`. Narrow remainder of #117 LESSER-5, whose main case is cured.

# ON THE DOOR ITSELF

The hand's judgment that the un-doored gating was wrong is borne out twice over. Every
one of the three items above is readable from the banner, the diff and two commands, in
minutes, before any window opens — ① from the paragraph and `counts()`, ② from
`gh pr list`, ③ from `ls W/captures`. None needed the gate, the branch, or a merge. And
① is the #117 door's own uncured remainder: the landing cured the row that door blocked
on and left standing the sentence that door said was false about five rows, of which
three are still false and one is now false in the world as well.

---
---

# ROUND TWO — re-doored 2026-09-05 after the hand's cure

All five files re-read at their new mtimes (14:42). Repo still `c1e30c2`, tree clean.

## CURED — verified, each re-driven

| item | evidence |
|---|---|
| **Blocking ② — closed-unmerged** | §1.1 now reads `**16** … the sixteenth is #117`. Re-measured: `gh pr list --state closed` unmerged → **16**, `max_by(.number)` → **117**. ✔ |
| **Blocking ③ — the window** | Gate line now writes `captures/land-capture-handoff-cure-2.txt`; `ls W/captures \| grep -c 'cure-2'` → **0**, no collision. `land-capture-handoff.txt` untouched at **52,547** bytes (`pull/116`), `land-capture-handoff-cure.txt` untouched at 52,401. Header now "two replaced files into exchange/"; Usage now names `free-tree-window-handoff-cure.sh`. ✔ |
| **The discrimination sentence — true as written** | "on the refused attempt's own tree the checker printed 30 and 42 banners while that tree held 31 and 43": `git show d176d10:fix_plan.md` → **31 under `## Now`, 43 whole**, against the checker's 30 / 42. "On a clean tree at the pin the two agree": measured 30 / 42 on both sides. ✔ |
| **The two inversions, in their own words** | Both retrieved verbatim: `git show d176d10:fix_plan.md` → `the document right and the tree moved`; `git show d176d10:exchange/check_handoff.py` → `the document was right and the tree had moved`. ✔ Round-one LESSER-5 cured. |
| **Three repository counts + one capture count** | Banner now: "three of them counts of the repository and the fourth a count of the campaign's own capture directory, which the gate had just added to". ✔ Round-one LESSER-4 cured. |
| **41 → 42 and `that` → `the`** | Both now named inside the hunk-3 and hunk-4 clauses. ✔ Round-one LESSER-1 and LESSER-2 cured. |
| **Docstring** | Now "Run this before you trust §1, §2 or §7. The repository counts are read at a pinned commit, so a later landing does **NOT** move them". ✔ Round-one LESSER-9 cured. |
| **§9.2b names what is silent** | "The checker prints one WARN naming the missing directory; the skipped rows are simply absent, not listed." ✔ Round-one LESSER-7 cured. |
| **`main` row split** | `\| the commit these numbers are measured at \| c1e30c2 \|` + `\| main when this was written \| c1e30c2; this landing moves it, so re-measure with git log --oneline -1 \|`. The row no longer goes false on landing. ✔ Round-one LESSER-10 cured. |
| **Runs** | `71 of 71`, exit 0. `--selftest`: exactly one FAIL (`migrations: 123 (claimed 124)`), `SELFTEST OK`, exit 0. Still six hunks in `THE_HANDOFF.md`. Every §1.1 value re-measured: 692 / 101 / 0 open / 123 / 18,956 / 30 / 42 / 121 / 179 / clean. ✔ |
| **Land message** | subject **102**, longest line **102**, no line ≥ 120, no placeholder, both trailers naming Claude Opus 5 (lines 44–45). Numbers carried: 116, 62/66, 30, 42, 41→42, 71/71, 16, 117 — none contradicting the banner. ✔ |

## STILL BLOCKING — three

### R2-① §9.2b's split of the sixteen is wrong, and does not sum to its own headline.

Landed text, verbatim:

> "On a machine without it the rows that live outside the repository are skipped —
> **the seven working-directory paths, the six kill rows and the worker-id row,
> sixteen in all** — and a green run reads **55 of 55**."

Measured, `WORK` repointed at a non-existent directory (`/tmp/q_nowork.py`; the original
never touched):

```
55 of 55 claims hold; 0 FAILED.      EXIT=0
WARN lines                     1
rows printed containing '<work>/'   0     ← all TEN working-directory path rows absent
rows printed containing 'KILL'      0     ← all SIX kill rows absent
next free worker id                 PASS  ← NOT skipped; printed and green on its fallback
```

From the source by AST: `WORK_MUST_EXIST` has **10** entries (CODEX_FACTS.md,
CODEX_HELP_VERBATIM.txt, captures, doors, captures/README-captures.md, three under
briefs/, NEXT_FREE.md, free-tree-window-letter-records.sh); `KNOWN_KILLS` has 6.
**10 + 6 = 16.**

Three errors in one clause: **seven → ten**; **the worker-id row is not skipped** — it
prints and passes vacuously, which is the exact row the hand says was left uncured
"because that row is skipped entirely in that case"; and **7 + 6 + 1 = 14, not sixteen**.
The headline (16) and the total (55) are both right; the split beneath them is wrong and
contradicts its own headline by two. The hand's own working note carries the tell —
"71 − 7 paths − 6 kills − 1 worker id − **2 more**" — an unexplained remainder inserted
to force the arithmetic to close.

*Cure: "the ten working-directory path rows and the six kill rows, sixteen in all". The
worker-id row is not among them.*

### R2-② "the only rows in this table you must re-measure by hand" is false for three more rows — one of them added in the same hunk.

Landed text, verbatim:

> "…re-derives each one there through `git show` — **except the three pull-request rows
> and the working-tree row**, which are a snapshot of a moment, live on a server rather
> than in the repository, and have no instrument. **Treat those four as the only rows in
> this table you must re-measure by hand.**"

**The exception list is exactly right for the counts.** §1.1 holds ten counts; seven have
a checker row (tracked files, migrations, `fix_plan.md` lines, the two banner counts,
adjudication entries, `CASES_ON_DISK`) and exactly three do not — `open pull requests`,
`merged pull requests to date`, `pull requests closed unmerged`. Plus the non-count
`working tree`. Four. ✔ Blocking-① of round one is cured at that level.

**But the closing sentence widens from "counts" to "rows in this table", and three more
rows have no instrument:** `path`, `the commit these numbers are measured at`, and
`main when this was written` — and that last row, **added by this same hunk**, says in
its own cell: "this landing moves it, **so re-measure with `git log --oneline -1`**." The
document instructs a hand re-measurement in one row and, eleven lines later, says four
other rows are the only ones needing it.

*Cure, one word: "the only **counts** in this table you must re-measure by hand" — or
name the `main when this was written` row alongside them.*

### R2-③ The banner does not name hunk 1's new row, and the land message says it does.

Hunk 1 is now `153c153,154` — one row out, **two rows in**:

```
< | main | `e5291be` (…) |
> | the commit these numbers are measured at | `c1e30c2` (…) |
> | main when this was written | `c1e30c2`; this landing moves it, so re-measure with `git log --oneline -1` |
```

The banner's clause for it, entire: "§1.1's main row now names `c1e30c2` as the commit
the numbers are measured at". That covers the rename and the value. It does not say the
row was **split**, does not name the **new row**, and does not tell the reader the table
grew from eleven rows to twelve — the very disclosure that answers round one's
LESSER-10.

The land message then asserts what the banner does not do:

> "The package changes in six hunks and **the banner enumerates every content of all
> six**, down to the one word that changes from that to the beneath the table and the
> whole-file banner count moving from 41 to 42."

It names the two smallest contents and misses the largest. (The land message itself
names the split, in its next sentence — so the fix is to carry that sentence into the
banner.)

*Cure: "…now splits in two — one row naming `c1e30c2` as the commit these numbers are
measured at, one naming main as this landing will move it".*

# VERDICT: **BANNER REFUSED**

Two of the three round-one blockers are cured and verified (② the closed-unmerged row,
③ the window's capture name). The third is cured for the counts and **overreaches on the
rows** (R2-②). Two new items arrive with the cure: **R2-① a headline count whose split
names 14 and claims 16, and asserts a row is skipped that is not**, and **R2-③ an
enumeration that misses a whole new table row while the land message certifies it does
not.** All three are one-line fixes and none touches code, walls, or anything of his.

# ROUND-TWO LESSER FINDINGS

**R2-L1 · The discrimination sentence was cured in the banner and not in the land
message.** The land message still reads "proved by discrimination: the checker prints 30
and 42 banners while the tree it runs in holds different values" — the unqualified
present tense the banner was just rewritten out of. Both are true of the states they
describe (the commit's own tree holds 31/43), so **it does not block**, but the two texts
of one landing now tell different stories about the same measurement, and the banner is
the one that says "On a clean tree at the pin the two agree." *Carry the banner's
sentence into the message.*

**R2-L2 · I disagree with one stated reason for leaving `next free worker id` uncured.**
Leaving the row is fine. The reason given — "that row is skipped entirely in that case" —
is false, and I measured it: with `WORK` absent the row is printed and reads
`PASS … next free worker id: 266 (claimed 266)`, having read no brief. That false premise
is what produced R2-①'s wrong split. The row itself: **does not block**, unchanged from
round one.

**R2-L3 · I agree with the "SIX HUNKS" judgment, with one refinement.** Enumerating
contents rather than padding the punctuation to match the count is the more honest of the
two, and §1.1's own prose is the precedent. But the phrase that makes it safe — "every
content of every hunk" — is in the **land message**, not the banner; the banner still
says only "and they are all of them". *One clause: "THE PACKAGE CHANGES IN SIX HUNKS, and
this is every content of every one of them."* **Does not block.**

**R2-L4 · Inherited and unchanged:** §9.2b's context sentence still says the checker
"tests … every count in §1.1" (it tests seven of ten — same defect as R2-②, one paragraph
up); and `CASES_ON_DISK` can still raise `AttributeError` on a `git show` that succeeds
but returns a file without the literal. Neither blocks.

---
---

# ROUND THREE — re-doored 2026-09-05 (files at 14:48; checker unchanged at 14:42)

Repo `c1e30c2`, tree clean. `check_handoff.py` is **byte-identical** to the version
doored in round two (`diff` silent), so nothing moved in the instrument.

## ① §9.2b's split — **CURED, verified against source and driven**

Landed text: "the ten working-directory path rows and the six kill rows, sixteen in all
— the worker-id row is not among them; it prints and passes on its 266 fallback, having
read no brief — and a green run reads **55 of 55**."

```
AST of check_handoff.py:  WORK_MUST_EXIST = 10   KNOWN_KILLS = 6   ->  10 + 6 = 16
71 = 38 MUST_EXIST + 2 MUST_NOT_EXIST + 10 WORK + 2 sha/state + 13 counts + 6 kills
WORK repointed at /tmp/no-such-campaign-dir:
    55 of 55 claims hold; 0 FAILED.   EXIT=0
    rows containing '<work>/'  0      rows containing 'KILL'  0      WARN lines  1
    PASS  §2.4 · §4.10  COUNT  next free worker id: 266 (claimed 266)
```

10 + 6 = 16 ✔. 55 still the total ✔. **The worker-id sentence is true as written** — it
is not among the sixteen, it prints, it passes on the 266 fallback, and it reads no
brief. The clause now describes what I measure.

## ② §1.1's closing sentence — **CURED**, one loose noun

"Treat those four as the only **counts** in this table you must re-measure by hand; the
rows that name a path or a commit carry no number and no instrument either."

**The widened claim is gone** ✔ — it no longer says "the only rows in this table", so the
contradiction with `main when this was written` (which tells you to re-measure it) is
dissolved, and the trailing clause accounts for the three path/commit rows.

**§1.1 holds ten counts, exactly three uninstrumented** — verified row by row:

| # | count | checker row |
|---|---|---|
| 1 | open pull requests 0 | **none** |
| 2 | tracked files 692 | `tracked files` |
| 3 | merged pull requests to date 101 | **none** |
| 4 | pull requests closed unmerged 16 | **none** |
| 5 | migrations 123 | `migrations` (labelled §2.3) |
| 6 | `fix_plan.md` lines 18,956 | `fix_plan.md lines` |
| 7 | ⟢ banners under `## Now` 30 | `⟢ banners under ## Now` |
| 8 | ⟢ banners whole file 42 | `⟢ banners in the whole file` |
| 9 | adjudication records 121 | `evals/records entries` |
| 10 | corpus 179 | `CASES_ON_DISK` |

Ten counts, seven instrumented, three not — and the three are exactly the pull-request
rows. §9.2b's new context sentence, "seven of §1.1's ten counts — the three pull-request
rows have no instrument", is **true as written**. (Round-two LESSER-4 cured.)

### R3-L1 — LESSER: `working tree | clean` is filed as a count.

"those four" = the three pull-request rows **and the working-tree row**; the sentence
then calls all four "counts". `working tree | clean` carries no number. The instruction
is right and complete — those four are exactly the rows with live state and no
instrument — only the noun is one row loose. **Does not block.** *Cure: "as the only
rows in this table carrying a value you must re-measure by hand".*

## ③ The banner's hunk-1 clause and the table's rows — **CURED; I counted the rows myself**

Rows parsed out of both texts by script, and printed in full:

```
BEFORE (git show c1e30c2:exchange/THE_HANDOFF.md)  11 rows
  path · main · working tree · open pull requests · tracked files ·
  merged pull requests to date · pull requests closed unmerged · migrations ·
  `fix_plan.md` · adjudication records · corpus

AFTER  (W/THE_HANDOFF.md)                          12 rows
  path · the commit these numbers are measured at · main when this was written ·
  working tree · open pull requests · tracked files · merged pull requests to date ·
  pull requests closed unmerged · migrations · `fix_plan.md` ·
  adjudication records · corpus
```

**Eleven to twelve. The banner's number is right**, and the clause now names the split,
both new row labels, the cell's own re-measure instruction, and the row-count move.

## RE-VERIFIED — the rest

| | |
|---|---|
| six hunks | `-153 +153,2` · `-156,3 +157,3` · `-160,2 +161,2` · `-164 +165,13` · `-202,2 +215,2` · `-1505,6 +1518,16` — **six**, all inside §1.1, §1.2b, §9.2b |
| both totals | `71 of 71`, exit 0 · selftest: one FAIL (`migrations: 123 (claimed 124)`), `SELFTEST OK`, exit 0 · WORK absent: `55 of 55`, exit 0 |
| land message | subject **102**, longest line **102**, lines ≥ 120: **0**, both trailers present naming Claude Opus 5, no placeholder in either text |
| Lesser 1 | the land message now carries the banner's own sentence — "on the refused attempt's own tree the checker printed 30 and 42 banners while that tree held 31 and 43. On a clean tree at the pin the two agree." Both halves measured: `git show d176d10:fix_plan.md` → **31 / 43**; clean tree at the pin → **30 / 42** on both sides. **True as written** ✔ |
| nothing else moved | `check_handoff.py` byte-identical to round two; the diff touches only §1.1, §1.2b and §9.2b; no law, ceremony, adjudication, wall or location section moved |

## R3-L2 — LESSER: one content of hunk 6 is not named in the banner.

The headline now reads "**THE PACKAGE CHANGES IN SIX HUNKS, and this is every content of
every one of them**". Hunk 6 also rewrites its opening context line:

```
< paths that must stay absent, and every count in §1.1 — each row naming the
> paths that must stay absent, and seven of §1.1's ten counts — the three
> pull-request rows have no instrument — each row naming the
```

The banner's hunk-6 clause — "§9.2b describes the new self-test and says plainly that a
machine without the campaign working directory skips the outside rows and reads a smaller
green" — does not reach it, and the banner names the four-uninstrumented-rows disclosure
only for §1.1's paragraph (hunk 4). Every other content of hunk 6 is stated elsewhere in
the banner: the selftest rewrite and the machine-dependence in this clause, `71 of 71`
and the pinning in the THE CURE paragraph.

**Does not block.** One content, and it is a *correction* — a false coverage claim
replaced by a true one. Its omission cannot mislead a reader about what landed; at worst
it under-credits the landing. The banner's own sentence is true; only the word "every" is
one clause stronger than the enumeration. *Cure, appended to the hunk-6 clause: "…and
corrects its own 'every count in §1.1' to seven of ten, naming the three pull-request
rows as uninstrumented."* A records door may take a stricter view of "every content";
this is the one place it could.

## R3-L3 — `CASES_ON_DISK` `AttributeError`: I agree it does not block, and it is unreachable at this pin.

`int(re.search(r"CASES_ON_DISK\s*=\s*(\d+)", corpus).group(1))` raises only if `git show`
succeeds and returns a `test_corpus.py` without the literal. At `c1e30c2` the literal is
there (`test_corpus.py:90: CASES_ON_DISK = 179`, re-measured), and `PINNED` is a fixed
commit, so the path cannot be reached without moving the pin — at which point it fails
loudly and immediately. **Leave it.**

---

# VERDICT: **BANNER SAFE**

Every blocking item from rounds one and two is cured and re-driven, and the two numbers
the hand flagged as its own — the sixteen and the eleven-to-twelve — I re-derived
independently and both hold. `10 + 6 = 16` against `WORK_MUST_EXIST` and `KNOWN_KILLS` in
source; **55 of 55** with `WORK` repointed, zero `<work>` rows and zero KILL rows printed,
one WARN; the worker-id sentence true as written, measured. The §1.1 table goes **11 → 12**
rows, listed in full above. Ten counts, seven instrumented, three not, and the three are
exactly the pull-request rows §9.2b names. Six hunks; `71 of 71` here; the selftest reds
exactly the row it falsifies; the land message's subject is 102, its longest line 102,
both trailers name Claude Opus 5, and neither text carries a placeholder.

Three lesser items remain, none blocking: `working tree | clean` filed under the word
"counts" (R3-L1), one content of hunk 6 outside the banner's enumeration (R3-L2), and the
`CASES_ON_DISK` guard, which I agree should be left (R3-L3). R3-L2 is the one a records
door could take differently, and it is a one-clause cure.
