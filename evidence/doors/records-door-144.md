# RECORDS DOOR — pull request #144, "the door manifests captures" (L4n)

*Door: Opus 5 (`claude-opus-5[1m]`), effort `xhigh` (`CLAUDE_EFFORT`). Dispatched
2026-09-10 with `build/manifest/briefs/records-door-manifest-prompt.md`. I made
none of this landing. Judged against pull request `#144` of
`librationhq/platform`, head `eb1c79d066f9098dda8fb1cee1df78f621f21168`, base
`d859d82` (`d859d8260de750e3c043bfd77538ff5fb1424451`, the head's sole parent).*

*Working clone: `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-manifest-clone`,
cloned from the founder's read-only checkout, `gh` added as
`https://github.com/librationhq/platform.git`, `git fetch gh pull/144/head` →
`eb1c79d`. `SPINE_TEST_WORKER=736`. Every ten-digit id below carries a middle dot
after its fifth digit, because the tree's fictional-register guard reads a
ten-digit run as a telephone number.*

*Verdict grammar: exactly one last line, `RECORDS SAFE` or `RECORDS REFUSED`.
This report is written as I go and checkpointed after each check.*

---

## CHECK 1 — SHAPE. **PASS**

**The eight paths, derived rather than believed.**
`git diff --name-status d859d82..eb1c79d` in the clone returns exactly eight:

```
M	evidence/doors/README.md
A	evidence/doors/banner-door-model.md
A	evidence/doors/code-door-harness.md
A	evidence/doors/records-door-143.md
M	fix_plan.md
M	packages/spine/tests/test_door_verdict.py
M	session/HANDOFF_LOG.md
M	tools/door.py
```

Two edits (`tools/door.py`, `packages/spine/tests/test_door_verdict.py`), three
door reports added under `evidence/doors/`, plus `fix_plan.md`,
`session/HANDOFF_LOG.md` and `evidence/doors/README.md`. That is the shape the
brief claims and the shape the banner claims — **"8 paths in all."** No ninth
path, no deletion, no rename.

**`fix_plan.md` is append-only in this file's own direction — a pure insertion,
nothing else touched.** The hunk header is `@@ -18,0 +19,61 @@`: sixty-one lines
inserted after old line 18, no line removed. I verified the insertion is pure
rather than trusting the header: `head -18` of base and head are byte-identical
under `diff`, and `tail -n +19` of the base file is byte-identical to
`tail -n +80` of the head file. The file goes 20,219 → 20,280 lines; the count of
banner blocks (`^> \*\*⟢`) goes 50 → 51. **This file's banners are prepended, not
appended** — old line 19 is the previous landing's banner (**"THE DOOR JUDGES
THROUGH CLAUDE CODE ON THE FOUNDER'S SUBSCRIPTION"**, the L4m harness landing) —
so "append-only" here means *no existing byte is edited or deleted*, which holds
exactly. **No prior banner was rewritten, reflowed or pruned.**

**One appended `session/HANDOFF_LOG.md` entry, at EOF.** Hunk header
`@@ -194,0 +195,27 @@`; the base file is 194 lines and the head file's first 194
lines are `cmp`-identical to it, so this is a true append at end of file. `^## `
entry headers go 6 → 7, and the single added header is
`## 2026-09-10T14:42:20+0530 · claude-code · landing`. **One entry, not two.** It
carries the four fields the file's own preamble requires — commit, tree, what was
done, what this entry corrects, what is next — and its **"what this entry
corrects"** field is honest rather than empty: *"Nothing in an earlier entry is
false; the harness landing's entry said the door's brief carries the diff, which
it still does for every path outside the manifested prefixes. No landed door
report is edited."*

**`evidence/doors/README.md` is re-derived, and the derivation is exhaustive.**
I extracted the directory at head (`git archive`) and counted it: **44 `.md`
files excluding the README**, against **41** at the base — the three added
reports, exactly. The README's four count sentences all move 41 → 44:
**"of the 44 files, 17 were written by the door itself"**, **"44 files, measured
2026-09-10."**, **"15 + 17 + 5 + 4 + 3 = 44."** and **"44 lines, one per door
file"**. I did not take the sum on faith — I parsed the kind table and set-compared
it against the directory:

| kind | claimed | files listed | on disk |
|---|---|---|---|
| records doors | 15 | 15 | ✓ |
| banner doors | 17 | 17 | ✓ |
| code doors | 5 | 5 | ✓ |
| cold exams | 4 | 4 | ✓ |
| architecture doors | 3 | 3 | ✓ |

Sum 44; the listed set **equals** the on-disk set (nothing in the table missing
from disk, nothing on disk missing from the table, no duplicate). The three new
files land in the three right rows: `records-door-143` under records (14 → 15),
`banner-door-model` under banner (16 → 17), `code-door-harness` under code
(4 → 5). The "written by the door itself" group moves 14 → 17, which is the
correct claim for three reports each written by its own dispatched door; the
coordinator's-record group stays at 10 and its ten names are unchanged; the
"landed by earlier landings" group stays at 17.

**Every report has a provenance line.** I printed `head -1` of all 44 files (the
README's own recipe: `for f in *.md; do [ "$f" = README.md ] || printf ... "$(head -1 "$f")"; done`).
All 44 return a non-empty first line — 41 a `#` title naming the door kind and
its landing, and 3 the marker `<!-- the coordinator's record, not the door's own file -->`.
The three new ones read `# BANNER DOOR — "the door judges through the harness" (L4h)`,
`# CODE DOOR — "the door judges through the harness" (L4h)` and
`# RECORDS DOOR — pull request #143, "the door judges through the harness" (L4m)`.
**No inference was drawn from the marker**: the README says the split is
**"declared per file, not inferred"** and records that three earlier drafts which
inferred it — *"from a universal, then a line-one marker, then a list of phrases"* —
were each refused by a records door. Only 3 of the 10 coordinator's-record files
carry the line-one marker, which is exactly why the marker is not the oracle. I
checked the declaration, and separately checked that the population is
partitioned; I did not re-derive authorship from bytes.

**CHECK 1: PASS.**

---

## CHECK 2 — THE DOORED FILES ARE THE DOORED BYTES. **PASS** (one advisory)

**The banner in `fix_plan.md`, unwrapped, IS the doored snapshot — byte for
byte.** I did not eyeball this. The unwrap rule is the fill script's own, at
`build/fill-banner-manifest.py` lines 117–124, and I re-implemented it exactly:
for each line `st = re.sub(r"^> ?", "", line).strip()`; a blank line closes a
paragraph; a paragraph is its lines `" ".join`-ed; paragraphs are joined with
`"\n\n"`; a single `"\n"` is appended. The script refuses unless the result opens
with its own head — *"REFUSE: the banner does not open with its own head"* — and
mine does. Applied to the 61 inserted lines (`fix_plan.md` lines 19–79 at head):

```
unwrapped: 3,821 bytes  sha256 cd5b6f88a3106417263ba620654cfa887e5ee550655d8374b23d55437ea1d856
snapshot : 3,821 bytes  sha256 cd5b6f88a3106417263ba620654cfa887e5ee550655d8374b23d55437ea1d856
IDENTICAL: True
```

That is the digest **the banner door itself reported**, in
`build/manifest/doors/banner-door-manifest.md` under *"The regenerated objects,
measured by me:"* —
`cd5b6f88a3106417263ba620654cfa887e5ee550655d8374b23d55437ea1d856  build/banner-manifest.txt      3,821 bytes`.
`build/banner-manifest.txt` and `build/banner-manifest-as-doored.txt` are
themselves the same 3,821 bytes and the same digest, so the snapshot is a true
snapshot. **What the banner door approved is what landed in `fix_plan.md`.**

**`banner-door-model.md` and `code-door-harness.md` are `cmp`-identical to their
originals.** `cmp -s build/model/doors/<f>` against `build/manifest/pkg/evidence/doors/<f>`
and against the blob at head (`git archive eb1c79d`): identical on both legs, for
both files. 135,312 and 65,077 bytes. **Not one byte of either carried report was
touched by this landing.**

**`records-door-143.md` differs from its original by EXACTLY the marked redaction,
and I proved it mechanically rather than by reading the diff.** `diff -u` returns
five hunks: one inserts the note under the title, four dot the review ids. I then
did the decisive thing — took the landed file, deleted the note (line 3 and its
blank line 4), replaced `51632·79647` → the whole id and `51636·04680` → the whole
id, and compared to the original:

```
REBUILT == ORIGINAL: True
```

The byte accounting closes with no remainder: original 58,472, landed 58,862,
delta **390** = the note's 376 bytes (`> *Landed copy, marked redaction: …*` plus
its blank line) + **7 × 2** bytes for seven U+00B7 middle dots. The span census is
exactly what the banner claims: the original carries the two ids **3 + 4 = 7**
times; the landed copy carries the dotted forms **4 + 5 = 9** times — **seven in
the body, plus two more in the note**, which is the banner's *"seven spans in its
body, and the note under its title names both ids"*, measured true on both
populations. **Zero undotted ten-digit ids survive** in the landed copy, and a
`[0-9]{10}` scan of it returns **no hit at all**. Nothing else in the file moved.

The note is honest about itself: *"The original under `build/model/doors/` in the
campaign directory carries them whole; nothing else differs."* — which is the
sentence I just proved.

**The two edited files are `cmp`-identical to `build/manifest/pkg/`'s copies.**
`tools/door.py` (28,388 bytes) and `packages/spine/tests/test_door_verdict.py`
(43,100 bytes): the package copy and the blob at head are identical for both. The
package carries exactly five files and no sixth — the fill script refuses
otherwise (*"REFUSE: the package carries files it may not: %s"*) — and all five
landed unchanged.

### ADVISORY 1 (non-blocking) — the commit-message bytes that landed were never re-measured by the banner door

The banner door's round-2 measurement block records
`f8496c0204bf357c41c4d7504710844031db58ed9a9af3e629c3c10f4104f06f  build/land-msg-manifest.txt    2,767 bytes`.
The file that landed is `e3d9c9be98cf3db82326ae68dfced8fae656a307cce9f4a4b150f4e6f0304d5e`,
**2,790 bytes**. The gap is the door's own two closing asks, applied after its
verdict and not re-doored: **Advisory 6** (*"put the backticks back in the message
draft, around `__PREFIXES__`, as the banner draft now does"*) and **Advisory 7**
(*"Cure, in the message draft: '32 → 42 tests; the 10 new ones on temporary git
repositories:'"*). Both are present in the landed message.

I tried to close this by reconstruction: reversing exactly those two edits on the
landed bytes yields **exactly 2,767 bytes** — the door's number, to the byte
(−2 for the backtick pair, −21 for the witnesses clause) — but sha
`dc3af770…`, not `f8496c02…`. So the residual difference is **byte-count-neutral**,
which is what a re-wrap of the cured paragraph looks like (a newline and a space
are both one byte). I therefore **cannot** bound the undoored delta to the two
named cures alone by digest; I can bound it to those two cures plus a byte-neutral
change, and I do not hold the round-2 bytes to do better.

**Why this is an advisory and not a refusal.** The banner — the object §4.7 check 2
names, and the object the banner door was dispatched against — is byte-exact.
The land message is check 4's object, and check 4 binds it to the pull request;
every fact in it I re-derive from the tree in check 3, independently of what any
door measured. The door itself ruled both findings *"cosmetic or wording, neither
makes any statement false, and neither touches the banner"*. Recorded so a later
reader is not surprised that the doored digest and the landed digest differ.

**CHECK 2: PASS** (Advisory 1).

---

## CHECK 3 — BANNER FACTS AND ATTRIBUTIONS. **PASS** (two advisories)

I re-derived every number from the tree at `eb1c79d`, and separately re-ran
`build/fill-banner-manifest.py` **without `--write`** (it measures and prints, and
writes nothing without the flag). Its measurements and mine agree on all of it.

### The numbers ledger

| banner's claim | my derivation | ✓ |
|---|---|---|
| 8 paths in all | `git diff --name-status` → 8 | ✓ |
| 2 tracked files rewritten, named | both `M`, both on `main` at base | ✓ |
| 3 door reports under `evidence/doors/`, named | 3 × `A` | ✓ |
| 12 hunks (in the rewritten files) | 4 (`test_door_verdict.py`) + 8 (`door.py`) = 12 | ✓ |
| 299 lines added, 9 removed | `--numstat`: 230+69 = 299, 0+9 = 9 | ✓ |
| refuses a diff over 800,000 bytes | `MAX_DIFF_BYTES = 800_000` **on the base**, line 124 | ✓ |
| exit 2, a COMMENT, a red job | `door.yml`: `*) EVENT=COMMENT ;;` and, under *"The job is green only on SAFE"*, `*) … exit 1 ;;` | ✓ |
| measured need 2,348,777 bytes | re-summed → 2,348,777 | ✓ |
| 1,888,315 bytes / 35 gate captures | re-summed → 1,888,315 / 35 files | ✓ |
| `MANIFEST_PREFIXES = ("evidence/captures/",)` | verbatim in the staged `door.py` | ✓ |
| 32 → 42 tests | `def test_` at base 32, at head 42; **and the runner itself says `Ran 42 tests`** | ✓ |
| 10 new ones | name-set delta: 10 added, **0 removed** | ✓ |

**The need, re-summed by me, group by group** (the fill's own bill of materials,
`build/proof/pkg/evidence/{captures,identity}/` plus the three carried reports,
`build/harness/DESIGN.md` + `research/*.md`, and `captures/land-capture-model.txt`):

```
gate captures      35 files   1,888,315   80.4%
evidence/identity   7 files       9,922    0.4%
3 carried reports   3 files     259,251   11.0%
harness design+res  8 files     138,543    5.9%
this landing's cap  1 file       52,746    2.2%
                              ---------
                              2,348,777
```

**Exactly the banner's figure, to the byte.** The coordinator's dispatch note
required me to confirm `build/proof/pkg/` is unchanged since the fill ran, the
proof landing's new additions having been staged in a separate
`build/proof/pkg-next/`: confirmed — `build/proof/pkg/` contains only
`evidence/captures/` (35) and `evidence/identity/` (7), and the re-sum still
returns **2,348,777**. The carried reports enter at **259,251**, the
*post*-redaction figure; the pre-redaction 258,861 (and the sum it would give,
2,348,387) appears nowhere in the banner or the message.

### Every mechanism sentence, driven against the staged `tools/door.py`

- **"carries `MANIFEST_PREFIXES = ("evidence/captures/",)`"** — verbatim, one
  new module constant.
- **The manifest line's fields.** The code emits
  `"%s\t%s\t%s bytes\tsha256 %s" % (status, path, git(root, "cat-file", "-s", …), hashlib.sha256(blob_bytes(root, head, path)).hexdigest())`
  — status, path, byte size of the blob **at head**, sha256 of the blob. Four
  fields, exactly as the banner says. And the digest is over bytes, not text: the
  new helper's own docstring says *"`rev:path` as BYTES. `git()` decodes its
  output; a manifested digest must be over what git stores, not over a decoding of
  it."*
- **"deleted"** — `if status.startswith("D"): manifest.append("%s\t%s\tdeleted" % (status, path))`, and it `continue`s before any size or digest is computed. *"carries `deleted` and no size or digest"* ✓.
- **The rename rule.** `status, path = (field[0][0], field[-1]) if len(field) > 2 else (field[0], field[1])` — a rename's row is `R<score>\t<old>\t<new>`, so `field[-1]` **is** the new path and `field[0][0]` is the letter, never the score. The code's own comment: *"the path that exists at head is the LAST field and the status is the letter, never the similarity score."* ✓
- **The exclude pathspec.** `diff = git(root, "diff", diff_range, "--", ".", *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))` ✓.
- **"the cap applies to the inlined diff alone."** `size = len(diff.encode())` is taken on that excluded diff, and the code says so: *"THE CAP IS ON THE INLINED DIFF ALONE. Every manifested path's bytes are excluded here, so they cannot spend the budget they would never be judged on."* ✓
- **The section, present only when N > 0.** The whole f-string is appended
  `… if manifest else ""` — an empty list contributes nothing. And it sits between
  `PATHS CHANGED` and `COMMIT(S) IN THE RANGE`, which is the banner's *"a section
  after the changed paths"* ✓.
- **The quoted header is verbatim.** I byte-compared the banner's quoted span
  against the code's string literal: **equal, modulo the `N` and the trailing
  colon.** The land message's copy is equal too, modulo colon and line-wrapping.
- **The "in full" sentence.** `f"`git diff {rng}` in full for every path outside the manifested prefixes ({prefixes}); if it is not, refuse."` ✓ — and I saw the rendered form in the live transcript (below).
- **The transcript header.** `f"… per §4.10; manifested: {n.group(1) if n else 0}_"`, and the count is **read back out of the user turn that was written** (`re.search(r"^MANIFESTED EVIDENCE \((\d+) ", user, re.M)`), not counted a second time — the code's comment: *"the header cannot then claim a manifest the user turn does not carry."* ✓

**"Nothing else in the program moves: the harness call, the verdict grammar, the
exit codes."** I did not test this by grep. I extracted each top-level function
from `door.py` at base and at head and compared the bodies byte for byte:

| function | base vs head |
|---|---|
| `call_harness` | **IDENTICAL** (5,677 bytes both) |
| `exit_code` | **IDENTICAL** (171 bytes both) |
| `rubric` | **IDENTICAL** (849 bytes both) |
| `write` | **IDENTICAL** (134 bytes both) |
| `git` | **IDENTICAL** (318 bytes both) |
| `commit_exists` | **IDENTICAL** (465 bytes both) |
| `build_brief` | changed (3,967 → 5,928) |
| `main` | changed (4,081 → 4,369) |

The eight hunks land in exactly five places: the module docstring, `import
hashlib`, the new constant, the new `blob_bytes` helper, `build_brief`, and
`main`'s transcript-header write. **`call_harness` and `exit_code` are byte-identical**,
and the occurrence counts of `RECORDS SAFE` (4), `RECORDS REFUSED` (6) and
`COULD_NOT_JUDGE` (5) are unchanged. The universal holds.

**"the door's job is one of the ten check runs §4.6 requires, so a landing whose
diff exceeds the cap cannot merge whether or not the reviews rule is on."** Driven
in both protection states, and this is the sentence I drove hardest.

§4.6 condition 2 reads: *"The raw API shows **ten check runs, every one
`completed|success`** (§4.5)."* The raw API on this very head returns **10**
check runs, and one of them is named **`the door (libration-door)`**. So the
antecedent is measured, not assumed. `door.yml`'s final step *"The job is green
only on SAFE"* maps exit 2 to `exit 1` — a red job — and exit 2 to `EVENT=COMMENT`.
Therefore:

- **Reviews rule ON** (today): the door posts a COMMENT, so §4.6 condition 3 fails
  (*"a `REQUEST_CHANGES` or `COMMENT` as the door's most recent review is a refusal
  until a later run approves"*), condition 2 fails (the job is red), and GitHub
  itself blocks — `required_approving_review_count` is 1 and the App is the only
  reviewer. Cannot merge.
- **Reviews rule OFF**: condition 3's first clause would pass, but the sentence
  *"a … `COMMENT` as the door's most recent review is a refusal until a later run
  approves"* is unconditional, and **condition 2 fails regardless** — the door's
  job is one of the ten and it is red. Cannot merge.

The banner's ground is **condition 2**, which is the one that does not depend on
the flip, and that is why the sentence is true in both states. Worth recording that
the banner is *stronger and more correct than its own design note*:
`build/manifest/DESIGN.md` grounds the same claim only in the flip — *"Under the
flipped protection the App's APPROVE is required on every pull request, so a
landing whose diff exceeds the cap can never merge"* — which would not hold with
the rule off. The banner does not repeat that narrowing. I also note the platform
half is narrower than the ceremony half: `required_status_checks.contexts` carries
**only** `success-condition (the oracle)`, so GitHub alone would not block a red
door job; the banner does not claim it would — it claims §4.6 does, and §4.6 does.

### The witnesses

`test_door_verdict.py` 32 → 42, the 10 new ones by name-set delta with **zero
removed**. The universal *"the 10 new ones **each** build a temporary git
repository"* — I enumerated the population rather than trusting the count: all ten
bodies open `tempfile.TemporaryDirectory()` and call the module helper
`_manifest_repo`, which runs `_git(tmp, "init", "-q", repo)`. **10 of 10.** Each of
the banner's seven clauses maps to a named test:

| banner clause | test |
|---|---|
| a changed file outside the prefixes is inlined and an added capture's bytes are absent | `test_a_capture_is_manifested_while_an_ordinary_file_is_inlined` |
| appears once in the manifest with its exact size and digest, both computed by the test itself | `test_the_manifest_carries_the_exact_size_and_digest_once` |
| a capture larger than the cap does not trip it | `test_a_capture_over_the_cap_on_its_own_does_not_trip_it` |
| a change larger than the cap outside the prefixes still refuses with the cap's reason | `test_a_non_manifested_change_over_the_cap_still_could_not_judge` |
| a deleted capture is manifested as deleted | `test_a_deleted_capture_is_manifested_as_deleted` |
| a file outside the prefixes is never manifested | `test_a_path_outside_the_prefixes_is_never_manifested` |
| with nothing manifested the section is absent | `test_with_nothing_manifested_the_section_is_absent` |

**The banner under-claims, in the safe direction.** Three of the ten are not in
that list — `test_a_non_ascii_capture_is_still_manifested`,
`test_a_rename_into_the_prefix_is_manifested_at_its_new_path` and
`test_the_transcript_header_says_how_many_were_manifested`. The banner states the
count correctly ("the 10 new ones") immediately before the colon, so no reader can
arrive at seven; the list describes rather than enumerates. Recorded as an
observation, not a finding: the witness is stronger than advertised, which is the
direction that costs nothing.

### "What this does not change"

`.github/workflows/door.yml`, `exchange/THE_HANDOFF.md` §4.5–§4.7, the ceremony,
the flip. `git diff --name-only d859d82..eb1c79d -- exchange/ .github/` returns
**zero paths**. `door.yml` is byte-identical (`--stat` is empty). And *"whose
rubric the door reads at run time"* is true of the program: `rubric()` is one of
the byte-identical functions, and it opens `exchange/THE_HANDOFF.md` at head.

### The carried-report attributions — read from the reports, never from the banner

| report | what its own text says |
|---|---|
| `banner-door-model.md` | **four rounds** (`# ROUND 2`, `# ROUND 3`, `# ROUND 4` headers over an unnumbered round 1); last line **`BANNER SAFE`**; header names its own brief, `build/model/briefs/banner-door-model-prompt.md`, and its model `claude-opus-5[1m]` and effort `xhigh` read from `CLAUDE_EFFORT` |
| `code-door-harness.md` | **two rounds** (`# ROUND 2 — the `best` delta (2026-09-10)`); last line **`CODE SAFE`**; its header declines to guess its effort — *"effort level is not exposed to me and I do not guess it"* |
| `records-door-143.md` | **six checks, all PASS** (`## CHECK 1 — Shape · **PASS**` … `## CHECK 6 — The capture · **PASS**`); **five advisories** (`## ADVISORIES — five, none blocking`); last line **`RECORDS SAFE`** |

**The banner asserts none of these**, which is why none of them can be wrong in it.
Its only attribution claim is *"each written by its door to the path it was
dispatched with"* — each report's own header names its brief and its door, and the
three are the three doors of L4h/L4m. The other claim, *"which that landing could
not carry itself"*, is true by construction: `records-door-143.md` is the records
door **of** #143 and could not exist inside #143's own diff. And I proved the
redaction sentence byte-exactly in check 2.

### ADVISORY 2 (non-blocking) — the measured need is a bill this very landing reduces

The banner says *"The next landing, the proof's evidence, was measured on
2026-09-10 at 2,348,777 bytes"*. **11.0% of that sum (259,251 bytes) is the three
carried door reports — which land HERE, in #144.** After this landing merges, the
proof landing no longer carries them, and a reader who re-derives "the next
landing's" bill gets ≈2,089,526, not 2,348,777.

I record it as an advisory and not a finding, for three reasons. The sentence is
**dated** (*"was measured on 2026-09-10"*), which is honest tensing for a
measurement of a moving object. The composition is **declared in full** in
`build/manifest/DESIGN.md` — *"the previous landing's three door reports (259,251
as landed, one of them with a marked redaction of seven review-id spans)"* — so
nothing is hidden. And the **argument does not depend on it**: gate captures alone
are 1,888,315 bytes, **2.36× the cap**, and the residual bill without the carried
reports is still **2.61×**. The bill also has an irreducibly self-referential term
— the proof landing will carry *this* landing's three door reports in their place —
so no measurement can pin it. Neither the code door nor the banner door raised
this; the banner door re-summed the same five groups and called it *"the sum of the
landed groups"*, which it is.

### The one sentence with a known open exception, carried forward verbatim

*"so no manifested byte enters the brief"* is the code door's still-open
**Advisory 3**, which I neither re-litigate nor let pass silently. The code door's
own words: *"The code is exactly what the design specifies (`':(exclude)<prefix>'`,
cap on the inlined diff, rename manifested at the new path); this is a property of
git's pathspec-versus-rename-detection, not a deviation."* Its measured reach:
*"L4b **adds** its 35 captures — none of the 35 basenames exists anywhere under
`evidence/captures/` at `d859d82` (`comm -12` of the two sorted lists → **0**), so
there is no rename-in in the landing this change exists for."* Its direction of
failure: *"toward exit 2 / COMMENT, never toward a false approve."* The banner
door re-derived the reach as zero independently and left it open. I have nothing to
add and I do not restate it as mine.

**CHECK 3: PASS** (Advisory 2).

---

## CHECK 4 — COMMIT = PR. **PASS**

**Subject ≡ title.** `git log -1 --format=%s eb1c79d` and
`gh pr view 144 --json title` are **byte-identical** under `cmp`:

> `door: gate captures are listed, not read — the door manifests evidence/captures/ by status, path, bytes and sha256, and the diff cap applies to the rest`

**The commit message IS `build/land-msg-manifest.txt`.** `git log -1 --format=%B`
returns 2,791 bytes against the file's 2,790 — the difference is git's one
normalising trailing newline. Stripped of trailing newlines, both hash to the same
sha256 (`bd0c0c78e8dbfb5f…`). No word was retyped between the generated message and
the commit.

**Body ≡ PR body modulo trailers.** Stripping trailers from each, both come to
**2,503 bytes** and compare **IDENTICAL**. In fact the PR body carries the trailers
too, so the two are identical outright; the "modulo trailers" allowance is not
needed here.

**Trailers.** §4.9 requires *"the two trailers naming the hand and its session"*.
Both the commit and the PR body end with exactly:

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Two trailers, the hand and the session, in that order, with nothing after them.

**CHECK 4: PASS.**

---

## CHECK 5 — NOTHING OF THE FOUNDER'S. **PASS**

**No mark moved.** §4.7 check 5's test is *"no `-` line carries ⌁ or ⚑"*. Over the
whole 300,397-byte diff: `grep '^-' | grep -c '⌁\|⚑'` → **0**. The diff carries
three mark occurrences in total, and all three are on `+` lines inside the carried
`records-door-143.md`, where that door quotes §4.7's own test and reports its own
count. A carried report quoting the mark characters is not a mark being moved.

**No sealed path.** `tools/session.py` is **not changed by this landing**
(`git diff --name-only -- tools/session.py` → empty), and its `SEALED` list at head
holds twelve entries: `.github/workflows/ai-code-gates.yml`, `.gitignore`,
`evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`,
`packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`,
`Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`. I intersected
that list against the eight changed paths: **empty**. (The gate's own oracle agrees
— the capture's `run_evals` block prints `drift: ✓` for the five it watches.)

**Nothing under the never-open set.** `NEVER_OPEN = ("/sheets/",
"/exchange/founder-lane/", "/crucible/ANSWERS")` in the same file. Intersected
against the eight paths: **empty**. Extending it by hand to the whole set my brief
names — `sheets/*`, `exchange/founder-lane/*`, `exchange/sealed-lane/*`, anything
named `DOSSIER`, `crucible/ANSWERS*`, any `.env` — still **empty**: no changed path
begins `sheets/` or `exchange/`, none contains `DOSSIER`, none ends `.env`. I
opened none of them; the only `exchange/` file I read is `exchange/THE_HANDOFF.md`,
which my brief directs me to and which is in no protected list.

**No value in the diff.** I did not screen this with a regex of my own. I ran the
repository's own oracles on the clone at `eb1c79d` under `SPINE_TEST_WORKER=736`:

```
packages.spine.tests.test_pii                     Ran 14 tests    OK
packages.spine.tests.test_fictional_register      Ran 12 tests    OK
packages.spine.tests.test_door_verdict            Ran 42 tests    OK
-k STALE_REFUSAL packages.spine.tests.test_corpus Ran  1 test     OK
```

All four green. `test_door_verdict`'s **`Ran 42 tests`** is an independent
confirmation of the banner's "42" from the runner rather than from a `def test_`
count. `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE` passes, so **the two
retired strings appear nowhere in the tree** outside the two places the guard
exempts. `test_every_telephone_number_is_in_the_fictional_register` and
`test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT` pass over the
whole repository including the three newly added reports — which is the real reason
the `records-door-143.md` redaction exists. No secret, key, token or person-data
value appears anywhere in this report.

**CHECK 5: PASS.**

---

## CHECK 6 — THE CAPTURE. **PASS**

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-manifest.txt`,
52,821 bytes.

**One run.** `^== land: THE LANDING CONTROL` → **1**. There is no `-2` or `-3` of
this capture, so there is no RED record and nothing to reconcile. The seven
`land-capture-manifest-rows*.txt` files beside it are a **different landing**, not
earlier attempts at this one: their header reads `tip cb2add6` and their PR lines
read `pull/108` and `pull/113`, against this file's `tip d859d82` and `pull/144`.
(They are the manifest-rows landing, whose door report `door-manifest-rows-report.md`
names PR #113 on base `cb2add6`.)

**`RESULT: GREEN` once.** The file carries exactly one `RESULT:` line —
`== RESULT: GREEN ✅ ==` — and **zero** `RESULT: RED`.

**`BINDING HOLDS` twice**, and both are the real bracket around the verification,
not a repeated banner:

- `-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)`
- `-- 4b · after verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)`

Zero declared held paths on both sides.

**The `pull/144` line.** `pr      https://github.com/librationhq/platform/pull/144`,
under `== land: PULL REQUEST OPENED — THE MERGE IS A NAMED HUMAN'S ACT ==`, beside
`commit  eb1c79d`.

**Index tree ≡ `HEAD^{tree}`.** The capture's step 4 records
`index tree 0aade6266377978920334fa55ab9eb42afb5a179`, and in my clone
`git rev-parse eb1c79d^{tree}` returns
**`0aade6266377978920334fa55ab9eb42afb5a179`** — the same object. What was verified
is what was committed.

**Staged paths and numstat match.** The capture stages 8 paths at step 1 and says
`-- 2 · staged 8 path(s)`; I sorted them and `diff`ed against
`git diff --name-only d859d82..eb1c79d`: **identical, all eight**. The commit line
in the capture reads `8 files changed, 4529 insertions(+), 16 deletions(-)`, and
`git show --shortstat` on the landed commit returns **`8 files changed, 4529
insertions(+), 16 deletions(-)`** — the same three numbers, and my own `--numstat`
sum agrees. (These are the *whole* diff; the banner's 299/9 are scoped to the two
rewritten files, and it says so — *"In the rewritten files"*. No contradiction.)

The capture also carries its own honest caveat, which I record rather than paper
over: *"The gate above was the first witness; CI on the pull request is the second,
and IT IS NOT THE SAME ORACLE. This gate ran Python 3.14.3; `ai-code-gates.yml`
pins python-version 3.12."* Both witnesses are in: the gate is GREEN here, and all
ten check runs are `success` on the head (§4.6, below).

**CHECK 6: PASS.**

---

## §4.6 RE-READ — RECORDED, NOT DECIDED

*The merge is a named human's act. Nothing below is a decision of mine; it is what
the raw API said when I read it, on 2026-09-10.*

**Condition 1 — the records door has returned SAFE.** That is this report, and its
last line is below.

**Condition 2 — ten check runs, every one `completed|success`.**
`gh api repos/librationhq/platform/commits/eb1c79d.../check-runs` returns
`total_count` **10**, and all ten are `completed/success`:

| check run | status/conclusion |
|---|---|
| `success-condition (the oracle)` | completed/success |
| `the door (libration-door)` | completed/success |
| `console witnesses (vitest)` | completed/success |
| `shard 1 of 6` … `shard 6 of 6` (six) | completed/success |
| `AI code review (advisory)` | completed/success |

Ten, no more and no fewer, all green.

**Condition 3 — the reviews.** `gh pr view 144` reads
`state OPEN` · `mergeStateStatus CLEAN` · `mergeable MERGEABLE` · `isDraft false` ·
`reviewDecision APPROVED`, base `main`, head `eb1c79d06…`.

The pull request carries **exactly one review**:

| id | state | author | type | submitted | commit |
|---|---|---|---|---|---|
| **51654·61026** | **APPROVED** | `libration-door[bot]` | Bot | 2026-09-10T09:44:12Z | `eb1c79d0` |

A query for reviews whose `user.type != "Bot"` returns **0**, so there is no human
review — which §4.6 calls *"a refusal in every state"*. There is no older
`COMMENT` or `REQUEST_CHANGES` left behind by a re-run, because there was one
attempt. **The door's most recent review — its only review — is an `APPROVE`.**

**The protection, read from the PARENT object** (`gh api
repos/librationhq/platform/branches/main/protection`, never the reviews
sub-resource, which returns a phantom):

```
required_pull_request_reviews:
    required_approving_review_count : 1
    dismiss_stale_reviews           : true
    require_code_owner_reviews      : false
    require_last_push_approval      : false
required_status_checks.contexts     : ["success-condition (the oracle)"]  (strict: true)
enforce_admins                      : true
required_linear_history             : true
allow_force_pushes / allow_deletions: false
```

**The flip is live.** `required_pull_request_reviews` is present with a count of 1,
so §4.6's clause *"once it does, the door's `APPROVE` is required"* is the one in
force, and condition 3 requires the door's most recent review to be an APPROVE.
**It is** — id 51654·61026, state `APPROVED`, author `libration-door[bot]`, read
from the API by id. Recorded, not decided.

I also record what the parent object does *not* say, because it bears on check 3's
argument: `required_status_checks.contexts` names **only** `success-condition (the
oracle)`. The door's job is not a required context at the platform level; it is
required by **§4.6 condition 2**, the ceremony. `dismiss_stale_reviews: true` means
any new push to this branch dismisses the door's approval and it must run again.

### The door's own run on THIS pull request

Run **34461·279708**, one attempt. Artifact `door-144-1` downloaded:
`door-report.md` (19,077 bytes) and `door-transcript.md` (328,574 bytes). The whole
of `door-report.md` is contained in review 51654·61026's body (19,135 bytes) under
the one-line header the workflow prepends — I checked containment, it is `True`,
and the header is `**libration-door — records door, exit 0 → APPROVE**`.

The meta line, verbatim:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; tokens in/out: 127721/53283; notional API cost as the harness reports it: $2.7089190000000003_`

**The report's last line was a verdict**, not a verdict-shaped non-verdict:

> `RECORDS SAFE`

preceded by *"**Five advisories (F1–F5), none blocking.** No claim in the banner,
the commit message, the README or the log entry is contradicted by a measurement I
took. No blocking ground stands."*

**Its diff was NOT over the cap.** `git diff d859d82...eb1c79d` is **300,397
bytes** against the 800,000-byte cap — 37.5% of it. The three carried reports were
inlined and judged: their added first lines (`+# BANNER DOOR — "the door judges
through the harness"`, `+# RECORDS DOOR — pull request #143`) appear in the
transcript as diff additions. Nothing was posted "instead"; the workflow posted the
report, as an APPROVE.

### ADVISORY 3 (non-blocking, and a correction to the record) — the door judged with THIS pull request's `door.py`, not with `main`'s

My dispatch note states the door *"judged THIS pull request with the PREVIOUS
`tools/door.py` on `main` (d859d82)"*. **Measured, it did not.** It judged with the
copy this pull request proposes. Four independent grounds:

1. **The transcript header reads
   `_model: best; effort: xhigh; brief written before the call, per §4.10; manifested: 0_`.**
   The `manifested:` field **does not exist** in `main`'s `door.py` — at `d859d82`
   line 400 the header is
   `f"_model: {a.model}; effort: {a.effort}; brief written before the call, per §4.10_"`,
   with no such field. The field is added by *this landing*, in the eighth hunk. A
   program cannot print a field it does not contain.
2. **The brief actually sent carries the new sentence.** The transcript's user turn
   reads *"in full for every path outside the manifested prefixes
   (`evidence/captures/`); if it is not, refuse"*. `main`'s copy emits *"in full;
   if it is not, refuse"* — which also appears in the transcript, but only as a
   removed line inside the inlined diff.
3. **`door.yml`'s checkout takes no `ref:`.** `- uses: actions/checkout@v4` with
   only `fetch-depth: 0`, on a `pull_request` event.
4. **The workflow says so itself**, in its own header comment: *"THE SELF-SOURCE
   HOLE IS UNCHANGED IN CLASS. On a `pull_request` event GitHub runs the workflow
   FROM THE PULL REQUEST'S OWN REF, so a pull request that edits this file is
   judged by its edited copy, not by the landed one — a code door corrected an
   earlier version of this comment that claimed the landed door would judge such a
   proposal. It would not."*

**Nothing material turns on it, which is why this is an advisory.** `manifested: 0`
is the proof: **no changed path in this diff lies under `evidence/captures/`**, so
the excluded diff equals the full diff, the manifest section is absent, and the
brief the new code produced is the same brief the old code would have produced
except for the header field and that one sentence. The coordinator's substantive
point stands unchanged — the three carried reports were inlined, ~260 KB of them,
and the diff came in under the cap.

I record it because the self-source property is named in the tree as a known,
undefended hole, and a §4.6 record that says "the previous program judged it" would
be the one sentence that hides it. This landing is precisely a landing that edits
the judge, so it is the case the comment was written about. The banner claims
nothing about which `door.py` ran, so no banner sentence is falsified.

---

## LEDGER

| § | check | verdict |
|---|---|---|
| 4.7.1 | Shape | **PASS** |
| 4.7.2 | The doored files are the doored bytes | **PASS** (Advisory 1) |
| 4.7.3 | Banner facts and attributions | **PASS** (Advisory 2) |
| 4.7.4 | Commit = PR | **PASS** |
| 4.7.5 | Nothing of the founder's | **PASS** |
| 4.7.6 | The capture | **PASS** |

**Six checks driven, six PASS. Three advisories, none blocking:**

1. The landed commit-message bytes (`e3d9c9be…`, 2,790) were never re-measured by
   the banner door, whose last figure is `f8496c02…`, 2,767. Reversing its two
   closing asks reproduces 2,767 exactly, so the undoored delta is those two cures
   plus a byte-neutral re-wrap; I cannot narrow it further by digest. The banner
   itself — the object of §4.7 check 2 — is byte-exact.
2. The measured need, 2,348,777 bytes, includes 259,251 bytes of door reports that
   land in **this** pull request, so the figure is one this landing reduces. It is
   dated in the banner, declared in full in `DESIGN.md`, and the argument survives
   without it (captures alone are 2.36× the cap).
3. The door judged this pull request with **its own proposed `door.py`**, not with
   `main`'s. `manifested: 0` proves the brief was materially the same either way.

**Carried forward, not re-litigated:** the code door's open **Advisory 3** — a
rename *into* a manifested prefix inlines the old body, so *"no manifested byte
enters the brief"* is false under the content-scoped reading. Measured reach in the
landing it exists for: **zero**. Direction of failure: *"toward exit 2 / COMMENT,
never toward a false approve."*

**No blocking ground stands.** No count, ordinal, sha, byte figure, date or
universal in the banner, the commit message, the log entry or the README is
contradicted by a measurement I took, and I re-derived every one of them from the
tree at `eb1c79d` rather than from any stated figure.

**Hygiene.** I edited exactly one file, this report. I opened no path in the
never-open set. The founder's checkout was read-only throughout — every touch was a
`git -C` read, and I measured its state rather than assuming it: **clean** (`git
status --porcelain` returns zero lines), sitting on the **PR branch**
`door-gate-captures-are-listed-not-read-the-door-manifests-ev`, with its local
`main` ref at `d859d8260de750e3c043bfd77538ff5fb1424451` — which is the base, and is
what makes `build/fill-banner-manifest.py`'s `main:`-scoped reads legitimate even
with the working tree on the branch. (I first wrote "clean and on `main`" here,
copying a phrase from another door's report; the checkout is on the branch. Measured
and corrected.) No `git stash`, no `pkill`. I created
no `__pycache__` or `.pyc` under `build/` — `build/manifest/` holds zero, and the
pre-existing ones under `build/harness/` and `build/arch/` are untouched. I ran
`build/fill-banner-manifest.py` **without `--write`**; it wrote nothing.
`SPINE_TEST_WORKER=736` on every run. I quote neither of the two retired strings
anywhere. Every long numeric id here carries a middle dot after its fifth digit —
and I checked the guard's actual pattern rather than guessing it: `PHONE` in
`packages/spine/pii.py` matches a bare `[2-9]\d{9}` run between non-hex boundaries,
so a ten-digit id starting 2–9 is exactly what it reads as a telephone number, and
a middle dot breaks the run.

**One note for the hand that lands this report.** It quotes the commit trailer
address once, in check 4. The tree's guard exempts that address **only under
`evidence/`** — `_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com")}` in
`packages/spine/tests/test_fictional_register.py`, whose comment says plainly
*"this exact address at any path outside `evidence/` still fires, and that is not a
hypothetical: it is the one refusal this pin was written knowing it would leave
standing."* The precedent is measured, not assumed: `records-door-143.md` carries
the same address once, sits at `evidence/doors/`, and `test_fictional_register`
passes at `eb1c79d` with it there. **So this report is safe at
`evidence/doors/records-door-144.md` and will red the gate anywhere else in the
tree.** I ran `PHONE`, `ALLOWED_PHONE` and `EMAIL` from `packages/spine/pii.py`
over these bytes myself: zero unallowed telephone hits, zero bare ten-digit runs
matching the guard's pattern, one e-mail hit and it is that trailer.

RECORDS SAFE
