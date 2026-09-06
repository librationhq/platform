# Banner door — the architecture landing's `fix_plan.md` banner, fourth round

*Independent banner door, 2026-09-06. Subject: the 20,893-byte architecture banner,
sha256 `b286a25d1c1973b4d02c3c9f449f48909806382e0aa75ae8dc6fd3d6bd19db5d`. I made none
of this landing, I did not write the banner, and I did not write the cures the third
door asked for. **A banner door refuses sentences, not landings.**
Three banner doors have refused this banner before me — five sentences, then two, then
one — and **every refusal after the first was a sentence the previous round's cure had
written**. I was dispatched on the assumption that a cure had over-reached again. This
round, none had.*

**124 claims driven.** The split, which is the part a headline count owes:

| verdict | n | which |
|---|---|---|
| VERIFIED | 114 | V1–V107, plus C1–C7 |
| REFUTED | 0 | — |
| FLAGGED | 4 | F1, F2, F3, F4 |
| PARTIAL | 0 | — |
| COULD NOT VERIFY | 6 | CNV1–CNV6 |

114 + 0 + 4 + 0 + 6 = **124**, and the count is checked against this report's own text
rather than remembered: `grep -cE '^\| V[0-9]+ '` returns **107**, the ids contiguous
V1–V107 with no gaps and no duplicates; `grep -cE '^## (C|F|CNV)[0-9]+ '` returns **17**
— `C1…C7 F1…F4 CNV1…CNV6`. 107 + 17 = 124. **Nine** of the 107 VERIFIED rows carry a
named ceiling rather than a clean pass — V7, V13, V15, V31, V63, V72, V76, V85 and V86,
each saying so in its own cell; `grep -cE '^\| V[0-9]+ .*[Cc]eiling'` returns 9. Three of
the seven `C` entries name ceilings of their own: C4, C5 (two) and C6.

---

## Copy read: all four copies, proved the same bytes before anything was driven

```
$ shasum -a 256 build/banner-arch.txt build/briefs-arch/banner-arch-as-doored.txt \
                <tree>/evidence/briefs/banner-arch-as-doored.txt
b286a25d1c1973b4d02c3c9f449f48909806382e0aa75ae8dc6fd3d6bd19db5d  build/banner-arch.txt
b286a25d1c1973b4d02c3c9f449f48909806382e0aa75ae8dc6fd3d6bd19db5d  build/briefs-arch/banner-arch-as-doored.txt
b286a25d1c1973b4d02c3c9f449f48909806382e0aa75ae8dc6fd3d6bd19db5d  evidence/briefs/banner-arch-as-doored.txt
   all three 20893 bytes
```

The `fix_plan.md` copy was reconstructed **wrap-safe** — `re.sub(r'^[ \t]*> ?', '', line)`
over the contiguous `>`-prefixed run under the `## Now` heading, paragraphs rejoined on
blank lines — and hashes identically:

```
## Now at line 17;  block lines 19..310 = 292 lines
lines with leading whitespace before '>': 0;  paras: 8
recon bytes: 20893  sha: b286a25d1c1973b4d02c3c9f449f48909806382e0aa75ae8dc6fd3d6bd19db5d
EQUAL to plain: True
```

*(The wrap-safe discipline earned its keep once in this round: a line-by-line
`grep -n 'never been measured'` over `evidence/captures/README.md` returned **nothing**,
because the sentence wraps between `never` and `been`. Joined on whitespace it is there.
A door that had stopped at the grep would have reported a missing quotation.)*

**Tree driven against:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bannerdoor4/repo`
— a clone of `main` at `574902c` with this landing's window applied. "Before" comparisons
are `git show main:<path>` in the real repository, which was confirmed clean at `574902c`
before and after. I did not run the gate, open a pull request, or edit either tree. All
mutation work ran in a private copy at `/tmp/bd4/scratch`. Nothing under `sheets/`,
`exchange/founder-lane/`, `DOSSIER*`, `crucible/ANSWERS*` or any `.env` was opened.

---

# ① THE PROVENANCE OF THE BANNER — is it what the script measured, today?

## C1 — VERIFIED. The banner is the current filled draft, byte for byte, and both cured markers now measure.

I copied `fill-banner-arch.py` to a scratch path, changed **only** its `OUT` constant —
`diff` between the copy and the original is that one line and nothing else — and re-ran
the whole measurement pass against the tree as it stands now:

```
$ diff build/fill-banner-arch.py /tmp/bd4/fill-copy.py
21c21
< OUT = os.path.join(W, "build", "banner-arch.txt")
> OUT = "/tmp/bd4/banner-refilled.txt"

$ python3 /tmp/bd4/fill-copy.py --write
   (sealed-block grep returned 7, dropped ['(\\S+)', '.+'] as regex source, 5 real)
   ... 25 markers printed, each beside the command that produced it ...
wrote /tmp/bd4/banner-refilled.txt (20892 bytes); the two prose markers remain for the hand.

$ shasum -a 256 /tmp/bd4/banner-refilled.txt build/banner-arch.txt
b286a25d…  /tmp/bd4/banner-refilled.txt
b286a25d…  build/banner-arch.txt
$ cmp  ->  IDENTICAL
```

*(The script prints 20,892 because it measures `body` before appending the file's final
newline; the file it writes is 20,893 bytes, which is why the digests match.)*

The 25 markers, with their measured values this run: `ADAPT` 8 · `ADAPTNAMES` ·
`DOCKET` 19 · `EVIDENCEPR` #124 · `FOUNDEROPEN` 11 · `HANDOFFBYTES_OLD` 87,830 ·
`HANDOFFBYTES_NEW` 122,727 · `HANDOFFDIFF_DEF` 1227/621 · `HANDOFFDIFF_MIN` 1171/565 ·
`HANDOFFSHA_OLD` 6a7d5f49… · `HANDOFFSHA_NEW` 8eb76607… · `LAWBYTES` 1,938 ·
`LAWSHA_OLD` e11dd83b… · `LAWSHA_NEW` 77e3d082… · `MERGEDPRS` 103 · `MIRRORBYTES`
15,522 · `PINLINES` 248/28 · `SEALEDBLOCKS` 5 · `SEALEDNAMES` · `SESSLINES` 2,844 ·
`SESSTESTS` 116 · `STATELINES` 395 · `STATEPATHS` 33 · `SUBCMDS` 6 · `VERIFIEDHARNESS`.

**Verdict: VERIFIED.** A fresh measurement pass reproduces the doored banner exactly.
Every marker in it is current as of this door's run, and no marker value was hand-edited
after the fill. The landed copy is the same file:
`shasum -a 256 evidence/briefs/fill-banner-arch.py` = `616870683f9bdff3…` =
`build/fill-banner-arch.py`.

---

# ② THE SIX CHANGED ITEMS OF THIS ROUND, DRIVEN FIRST AND HARDEST

## C2 — VERIFIED (cured). "the seventh killed gate, the first this campaign can name a cause for."

**The clause now reads:**

> …and three files under `evidence/captures/` — two gate captures and a note explaining
> **the seventh killed gate, the first this campaign can name a cause for** — the
> qualifier matters, and an earlier draft of this clause dropped it, which the captures
> README names as three files and not three captures.

**The ordinal, against the note's own title:**

```
$ head -1 evidence/captures/README-the-seventh-kill.md
# The seventh killed gate — the first with a measured cause
```

**The ordinal, driven over the whole population rather than taken from the title.** The
README's definition is *"A KILLED GATE is defined as: a capture with no `RESULT:` line at
all"*, with an explicit exclusion. Applied to every capture in the directory:

```
$ for f in land-capture-*.txt; do grep -q 'RESULT:' "$f" || echo "$f"; done
land-capture-arc2-ledger.txt                              ┐
land-capture-arc3-ledger.txt                              │
land-capture-arc5-ledger.txt                              │ the six the README tables
land-capture-arc5b.txt                                    │
land-capture-freeze-hardening-2.txt                       │
land-capture-manifest-rows-3.txt                          ┘
land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt   <== the README's own
       "NOT A KILL — read this before counting": a copy taken 88 s into a run
       that finished GREEN in 640 s and opened #114
land-capture-evidence-5.KILLED-LOW-MEMORY.txt          <== added by THIS landing
```

8 files with no `RESULT:` line, of which one is excluded by the README's own paragraph.
6 + 1 = **the seventh**. VERIFIED over the whole population, not by the note's title.

**The qualifier, against the sentence this landing inserts into `evidence/captures/README.md`:**

```
$ git diff evidence/captures/README.md | grep '^+'
+*A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures from the evidence
+landing's own fifth and sixth attempts, and a note explaining the first killed
+gate this campaign can name a cause for. …
```

The banner now carries **"this campaign can name a cause for"** verbatim, and adds the
note's own ordinal beside it. That is a superset of the source, not a compression of it —
the shape a cure cannot lose a hedge in.

**The universal inside the qualifier, driven.** *"the first this campaign can name a cause
for"* is a count over the seven. The README says of the six earlier ones, in a sentence
that wraps and so must be matched wrap-safe: **"The cause has never been measured."**
The note says of this one: *"This one is."* Its six probes (`ps -ax | grep land.sh`,
`pgrep -f`, run_evals/statespec children, …) are in the file.

**A collision a reader may meet, recorded and not weighted against the banner.**
`evidence/doors/cold-exam-run1.md:695`, already tracked at `main`, uses the same words for
a different file: *"on 2026-09-05, **this exact 7-versus-6**, where the seventh killed gate
was a capture copied while its gate was still running and which went on to open PR #114."*
That is the campaign recording its own past **miscount** — the truncated snapshot is not a
kill, which is why the README carries the NOT-A-KILL paragraph. Both texts are right about
their own subject; a reader grepping `seventh killed gate` across `evidence/` meets two.

**Verdict: VERIFIED.** The third door's refusal is cured, and cured by carrying the source
verbatim rather than by narrowing. **See F1** for a grammatical break the cure introduced in
the same clause.

## C3 — VERIFIED (cured). "while the round-trip verifier ran on a clone and before any door read it."

**The sentence:** *"…the coordinator found six against its own work **while the round-trip
verifier ran on a clone and before any door read it** — six of the nine numbered in
`ARCH_FINDINGS_MINE.md`…"*

The third door flagged the old *"before either ran"* as contradicted by the cited file's
header. Both halves of the replacement are now **verbatim from that file**, one from its
title and one from its header:

```
$ head -5 evidence/makers/ARCH_FINDINGS_MINE.md
# What I found in the architecture before any door read it — 2026-09-05

*Written by the assembling hand, against its own work, while the round-trip
verifier ran on a clone. Recorded here so the record shows what I found myself
and what a door had to find for me. Nothing here is cured until it says so.*
```

**And the banner is more careful than its own source.** The file's title says *before any
door read it* of **all nine** findings, and its own §7 and §8 say they postdate the doors —
so the title over-claims about the file. The banner scopes the phrase to the **six** and
then discloses the rest in the same breath (*"the last three of which postdate the doors"*),
which is the disclosure the title lacks.

**The "two of them saying so in their own text" sub-claim, re-driven over the whole
population of three:**

| finding | says so in its own text? | its own words |
|---|---|---|
| §7 *The banner under door was not the banner that would land* | **yes** | *"A door on the cures measured `build/briefs-arch/banner-arch-as-doored.txt`…"* |
| §8 *The window would have written an understated count* | **yes** | *"Found by the door on the cures."* |
| §9 *I called a live gate dead, on one bad poll* | **no** | says *"Three doors made the same class of mistake"*, which is not a statement that it postdates them |

2 of 3, exactly as the sentence says. **Verdict: VERIFIED.**

## C4 — VERIFIED (cured). "files it could not see" now quotes the record verbatim.

The third door's P2(b) recorded that the banner's italicised *paths it could not see* was
not the record's word. The record is ruling 3, quoted in `evidence/README.md`:

```
$ sed -n '10,16p' evidence/README.md
> **THE CAMPAIGN'S EVIDENCE — RULED: MOVE ALL OF IT INTO THE REPOSITORY, UNDER `evidence/`.**
> The gate captures, the door reports and the drafted briefs lived in
> `~/Work/libration-campaign`, outside version control, so a harness on another
> machine or a fresh clone had none of them and the campaign's own checker
> asserted against files it could not see. …
```

The banner now reads *"…that the evidence landing named as **files it could not see**."*
Verbatim. Confirmed identical in `exchange/RULINGS_2026-09-05.md` ¶3, the primary record.

**Verdict: VERIFIED.** *Ceiling, uncured from the third door's P2(a): the appositive is
plural — "the ones outside the repository" — and a real `verify` run has exactly one such
row. See V76.*

## C5 — VERIFIED (cured), with two ceilings. "Nothing here was cleared by the hand that built it — that hand did find six defects against its own work, recorded below, but it ratified none of them."

The first clause is the doctrine of `evidence/doors/README.md:5`, verbatim in the landed
record: *"Nothing in this campaign checks itself. Every artifact is made by one agent and
verified by a **different** agent that made none of it."*

**Driven component by component over the landing**, not asserted:

| artifact | its door, made by a hand that did not build it |
|---|---|
| `tools/session.py` | `evidence/doors/arch-door-round-trip.md` — `ROUND TRIP HOLDS`, 24 findings |
| the mirrored pair + revised doctrine | `evidence/doors/arch-door-pair-and-handoff.md` — `DO NOT LAND` |
| the cures, the window, the package | `evidence/doors/arch-door-cures.md` — `DO NOT LAND`, four blockers |
| `START_HERE.md` | `evidence/doors/arch-cold-exam-codex-run{1,2}.md` |
| the banner | four banner doors, three of whose reports land |
| the adapters | `packages/spine/tests/test_adapter_sources.py` (17 tests, green) |
| the makers' cures | `evidence/makers/CURE_VERIFICATION_MINE.md`, whose title is *"…independently of the makers"* |

**And "it ratified none of them" has an artifact**, which is what makes this cure hold. The
cures door read the coordinator's own findings and returned its own verdicts on them:

```
$ sed -n '179,184p' evidence/doors/arch-door-cures.md
### `ARCH_FINDINGS_MINE.md` (1–6)

1 CURED · 2 CURED (see finding 5 above for the relocated red) · 3 CURED ·
**4 STILL OPEN, and I confirmed it is open** — see §2 · 5 REFUTED, correctly ·
6 CURED, and I drove it: the window uses plain `rm`, and the dry run's read-back
printed `deletions unstaged: 1 (expect 1)` / `deletions already staged: 0`.
```

The six the banner names are exactly the six the door read, and one of them the door
**re-opened**. The hand did not close its own findings.

**I searched for the contradiction this sentence used to have and it is gone.** The third
door's P1 was that *"Nothing here was checked by the hand that built it"* sat forty words
from *"the coordinator found six against its own work"*. The cure changed **checked** to
**cleared** and named the exception in the same sentence, so the disclosure is now inside
the claim rather than colliding with it. A sweep of `evidence/makers/`, `evidence/doors/`,
`evidence/README.md`, `evidence/MANIFEST.md`, `evidence/captures/README.md` and
`exchange/*.md` for `checked its own|cleared its own|verified my own work|I cleared`
returns nothing.

**Verdict: VERIFIED, with two ceilings named.**
* **(a)** *"that hand did find **six** defects against its own work"* — the file numbers
  **nine**, all of them against its own work by its own header. Six is the subset that
  predates the doors; the qualifier lives two sentences later rather than in this clause.
  Not false ("did find six" is entailed by finding nine) and it understates the hand's own
  diligence, which is the safe direction; one word (*"six of them before any door read it"*)
  makes it exact.
* **(b)** *"ratified"* is not a defined term in this landing's records — `grep -rni ratif`
  over the new `evidence/` and `exchange/` files returns only founder-level ratification of
  canon. The sentence is true under the reading the cures door's verdicts support; it rests
  on a word the campaign uses for something else.

## C6 — VERIFIED (cured). The headline's "one instrument **for the state**".

Three doors flagged *"one instrument"* against the two runnable files in `tools/`. The
qualifier closes it, and the population is unchanged:

```
$ find tools -type f
tools/mirror_check.py
tools/session.py
$ grep -c 'STATE' tools/mirror_check.py     ->  0
$ grep -rln 'STATE\.toml' --exclude-dir=.git --exclude-dir=__pycache__ .
   session/STATE.toml · tools/session.py · packages/spine/tests/test_session_tool.py
   session/HANDOFF_LOG.md · exchange/THE_HANDOFF.md · fix_plan.md
   evidence/briefs/{fill-banner-arch.py,free-tree-window-arch.sh,prove-pause-resume.sh}
   + door reports and maker reports (prose)
```

`mirror_check.py` names the state file zero times; it enforces ruling 4's mirror, which the
banner credits it with in its own paragraph. The only program that reads or writes the
state is `tools/session.py`. The two `evidence/briefs/` scripts *drive* that instrument;
neither is one.

**Verdict: VERIFIED.** The fourth door does not flag it. The narrowing is exact and the
headline no longer collides with the mirror paragraph. *Ceiling: "instrument" is doing two
jobs in this landing — the headline's "one instrument for the state" and ruling 4's
"enforced by an instrument" (`mirror_check.py`). Both readings are now explicit in the text.*

## C7 — VERIFIED (cured). The two hand-typed markers in `fill-banner-arch.py` now measure or refuse.

An `ast` walk over every `note()` call in the landed script — 24 calls, 25 markers, since
`HANDOFFDIFF_` loops twice — with each value expression unparsed:

```
ADAPT len(adapters) · ADAPTNAMES join(...) · SESSLINES '{:,}'.format(lines(sess))
SUBCMDS len(subs) · PINLINES pin · STATELINES lines(st) · DOCKET len(re.findall(...))
FOUNDEROPEN len(re.findall(...)) · STATEPATHS paths · MIRRORBYTES len(body(c).encode())
LAWBYTES len(laws_new.encode()) · LAWSHA_{OLD,NEW} sha256(...)[:8] · MERGEDPRS o1
EVIDENCEPR '#%s' % live[0] · SEALEDBLOCKS len(blocks) · SEALEDNAMES join(...)
VERIFIEDHARNESS '**%s** — %s' % (_WORD[len(names)], ' and '.join(names))
HANDOFFBYTES_{OLD,NEW} · HANDOFFSHA_{OLD,NEW} · HANDOFFDIFF_* · SESSTESTS m.group(1)
   TYPED LITERALS AMONG THE VALUES: none
```

`len(subs) or 6` is gone, replaced by a refusal; the hardcoded `**two**` is gone, replaced
by `_WORD[len(names)]` with a refusal outside the spelled range. **Driven by mutation** in
private copies, not read:

```
$ (subs forced empty)      rc=1
REFUSE: no subcommands parsed from tools/session.py — a marker with
        no measurement is an error, not a default. A banner door
        caught `len(subs) or 6` here, in the script whose own
        docstring says a marker is never typed.

$ (names truncated to one)  VERIFIEDHARNESS   **one** — Claude Code
$ (names forced empty)      rc=1  REFUSE: 0 observed harnesses is outside the spelled range.
```

**Verdict: VERIFIED.** Both cures do the thing the docstring promises: one refuses, one
measures. The docstring's *"a marker is never typed"* is now true of every one of the 25.
**See F2** for the third case the third door named, which is uncured.

---

# ③ THE REFUSALS

**None.** No sentence in this banner was refuted this round. The account of what I looked
for and did not find is in §⑧.

---

# ④ FLAGGED

## F1 — FLAGGED. The cure to the captures clause broke the clause's grammar.

**Before** (the sentence the third door refused):

> …and three files under `evidence/captures/` — two gate captures and a note explaining
> the first killed gate, **which** the captures README names as three files and not three
> captures.

**Now:**

> …and three files under `evidence/captures/` — two gate captures and a note explaining
> the seventh killed gate, the first this campaign can name a cause for — **the qualifier
> matters, and an earlier draft of this clause dropped it, which** the captures README
> names as three files and not three captures.

The relative pronoun **`which`** used to attach to *three files under `evidence/captures/`*,
which is the thing the README names as three files. The cure inserted an independent clause
— *"the qualifier matters, and an earlier draft of this clause dropped it"* — between the
antecedent and the pronoun, so `which` now reads as attaching to *it*, the dropped
qualifier. As written, the sentence says the captures README names **the qualifier** as
three files. The second em-dash also closes an appositive and is then followed by a new
independent clause with no conjunction, which is a dash splice.

**This is prose, not a false claim** — every fact in the clause drives (C2, V82) — and it is
flagged rather than refused for exactly that reason. But it is a defect the *cure* created,
which is the pattern this door was dispatched to look for. Two shapes close it:

> …a note explaining **the seventh killed gate, the first this campaign can name a cause
> for** — which the captures README names as three files and not three captures. **The
> qualifier matters: an earlier draft of this clause dropped it.**

> …**three files** under `evidence/captures/`, which the captures README names as three
> files and not three captures: two gate captures and a note explaining the seventh killed
> gate, the first this campaign can name a cause for — a qualifier an earlier draft dropped.

## F2 — FLAGGED (second time, uncured). `STATEPATHS` still carries a default inside a bare `except`.

The third door's F1 named three weaknesses in `fill-banner-arch.py`. Two are cured (**C7**).
The third is not:

```python
paths = 0
if rc in (0, 1) and out:
    try:
        paths = sum(...)
    except Exception:
        paths = 0
note("STATEPATHS", paths, "session.py verify --json, rows of kind STATE naming a path")
```

Driven, by making `verify`'s output unparseable in a private copy:

```
$ (out replaced with "not json")
STATEPATHS        0     session.py verify --json, rows of kind STATE naming a path
```

The script would print, and the banner would carry, *"0 path rows are checked on every
run"* — a marker with no measurement, carrying a default, in the script whose own docstring
closes with *"A marker with no measurement is an error, not a default."* It did not fire in
the run that produced this banner: `STATEPATHS` measured **33** and I drove 33 independently
(**V28**).

**This is not a banner refusal.** The banner's only claim about this script is *"the script
that measures this banner's markers"*, which is exactly what it does, and it lands where a
reader can open it (**V81**). One `sys.exit` in place of the two `paths = 0` closes it, in
the same shape as the two cures of **C7**.

*A smaller residual in the same file, recorded and not weighted: the docstring's summary
line still reads "Fill **every number** in the architecture banner from ONE measurement
pass", which the next two lines immediately correct.*

## F3 — FLAGGED. A record landing in the same diff says the pii question **is** on the docket; the banner says it is not, and the banner is right.

**The banner:**

> **Two questions go to him with this landing**, both carried as open questions in the state
> file, which `session.py status` prints under WAITS ON THE FOUNDER — **not** on the docket,
> whose items are work rather than questions, and which names neither…

**The record, in this landing's diff:**

```
$ grep -n 'on the docket' evidence/makers/README.md
70:and it is on the docket as `founder_open` id `pii-report-gap`.**
```

**Driven, over the whole docket rather than over its ids alone:**

```
$ 19 [[docket]] blocks, whole text joined and searched
  'section22'      -> False      'pii-report-gap' -> False
  '§22'            -> False      'pii report'     -> False
  'person-data'    -> False      'sealed block'   -> False
$ 11 [[founder_open]] blocks; last two ids: section22-count, pii-report-gap
$ session.py status  ->  "WAITS ON THE FOUNDER — 11 open" and, separately,
                         "19 items in the docket"
```

**The banner's sentence is exact and the record's is loose** — `evidence/makers/README.md`
is using "docket" for the state file's lists generally, while the banner is using it for the
`[[docket]]` table and is emphatic about the distinction. Flagged, not refused, because the
sentence under this door is the true one. It is recorded because a reader who opens both
files in the same diff meets a flat contradiction, and one phrase in the README
(*"in the state file as `founder_open` id `pii-report-gap`"*) closes it.

## F4 — FLAGGED. "re-measures the counts in `evidence/doors/README.md`" is true of the directory counts and not of every count in the file — and one count in that file was re-typed by hand in this diff.

**The sentence:**

> …and it **re-measures the counts in `evidence/doors/README.md` against the directory**
> rather than leave them to be re-typed by hand, because that file counts a directory this
> landing grows…

**What the window actually writes.** `free-tree-window-arch.sh` regenerates the
"Counted here" block and then four more places, and every count it writes is derived from
the table it just measured. All of them drive:

```
$ ls evidence/doors/*.md | grep -vc README        ->  27
  README line 117: "**27 files, measured 2026-09-06.**"
  the table: records 9 · banner 9 · code 2 · cold exams 4 · architecture 3
  README line 132: "**9 + 9 + 2 + 4 + 3 = 27.**"
  README line 15:  "Five kinds are here:"
  README line 149: "**27** lines, one per door file — the same 27 … across its 5 kinds"
```

**What it does not.** The window's own comment says it, and so does a record in this diff:

```
$ evidence/makers/COORD-REFUSAL_130_2026-09-06.md:30
   "It went stale unnoticed because **the window does not touch this paragraph.**
    free-tree-window-arch.sh regenerates only the 'Counted here' section and stops
    at b = s.index("**A split that sums is not a check.**")."
```

And the count outside it **was** re-typed by hand in this landing — as a hardcoded string
inside the window, which is more durable than a hand edit but is still a typed literal:

```
$ git diff evidence/doors/README.md
-  cited path. **The kind is the method, not the landing**: **five of these
-  six** door a landing whose diff contains source files …
+  cited path. **The kind is the method, not the landing**: **five of the six doors this
+  criterion covers** door a landing whose diff contains source files …
$ free-tree-window-arch.sh, cut (B): the replacement text is a literal in the script,
  with the comment "Its derivation is history and stays true; only its framing was wrong"
```

**Whether that count is stale, driven.** The criterion is `grep -cE '\.(py|sh|ts|tsx|sql)$'`
over six named shas, and over those six it is exactly right:

```
b1084c1: 0   ec5fb3d: 2   e5291be: 3   c1e30c2: 1   d176d10: 1   b677677: 1   ->  5 of 6
```

But the same file's table now lists **nine** records doors, and the criterion applied to the
landing the other three doored returns **20**:

```
$ git show --name-only --format= 574902c | grep -cE '\.(py|sh|ts|tsx|sql)$'   ->  20
```

So over today's population the answer is **eight of the nine**, and the file says *five of
the six doors this criterion covers*. It is defensible — the parenthetical names its own six
commits as the population — and it is a count of landings rather than of the directory. It is
also, in a file whose whole subject is that a count of a growing directory goes stale, a
sentence that reads as a count of doors.

**Verdict: FLAGGED, not refused.** The banner's clause *"against the directory"* narrows it
to the counts that are counts of the directory, and every one of those is machine-derived
and right. Under the wider reading — every count in that file — it is not true, and the
record that says so lands in the same diff. One clause (*"re-measures the directory counts
in `evidence/doors/README.md`"*) closes the banner's half; one word (*"the six **landings**
this criterion covers"*) closes the README's.

---

# ⑤ COULD NOT VERIFY

*None of these is a defect. Four are self-accusations that make the landing look worse, not
better. They are recorded because a banner whose doctrine is "a claim about a file needs a
door" asserts them where no door can follow.*

## CNV1 — the founder's quoted request.
```
$ grep -rn 'harness agnostic architecture where I can pause' <landing>
fix_plan.md (the banner) · evidence/briefs/banner-arch-as-doored.txt (its own snapshot)
```
His message to the session; no artifact in the repository to check it against.
`exchange/RULINGS_2026-09-05.md` remains its natural home. Unchanged from all three
predecessors.

## CNV2 — *"An earlier draft paraphrased them into a different five — splitting the third in two, inventing a section about state, and dropping the last two."*
```
$ grep -rniE 'paraphras|different five|section about state|split the third' \
      evidence/ exchange/ --include='*.md'   ->  no hit describing this draft
```

## CNV3 — *"An earlier draft typed those counts here and one of them was carried without its qualifier and so was wrong."*
```
$ grep -rn 'typed those counts|path counts' evidence/doors/*.md evidence/makers/*.md
   -> only the two prior door reports quoting the banner back at itself
```
The unsupported *"wrong by a factor of five"* is gone (cured last round); the
self-accusation itself still has no record of the draft it accuses.

## CNV4 — *"a door refused an earlier draft that said nine, counting files and calling them adapters."*
```
$ grep -rn 'nine adapters\|said nine' evidence/doors/*.md   ->  no door report says it
$ the only trace is the maker's own comment at fill-banner-arch.py:45
```
The refusal is asserted by the instrument that lands, not by any door report in the record.
*Recorded beside it: three maker reports landing in this diff do use the refused phrasing —
`ARCH_FINDINGS_MINE.md:29` "Eight of the nine adapters name the file; the ninth is a pointer",
`cure-instrument-report.md:734,877` — which is the campaign annotating rather than correcting
a record, and is not a contradiction of the banner's own count (V57).*

## CNV5 — *"where a cold Codex session got five right in its first ten minutes."*
The **five** is verified (V104). The **ten minutes** is not:
```
$ wc -c evidence/doors/arch-cold-exam-codex-run{1,2}.md   ->  13111  10746
$ grep -ciE 'minute|elapsed|duration|wall clock|took [0-9]' <both>   ->  0  0
```
Neither transcript carries a clock. Two landing records state the figure —
`exchange/ACCOUNTING_2026-09-05.md:75` and `evidence/makers/CURE_VERIFICATION_MINE.md:100` —
both the coordinator's own word for it, and nothing contradicts it.

## CNV6 — *"eleven ranked findings beside the headline, which this sentence then quotes as the worst and an earlier draft left out of its own count."*
The twelve and the eleven drive (V95). The earlier draft has no record:
`grep -rn 'left out of its own count' evidence/ exchange/ --include='*.md'` returns only the
banner's own snapshot.

---

# ⑥ VERIFIED — the drives, in order

*Every figure below was re-measured against the prepared tree in this round. Nothing is
carried from any predecessor's report; where I reach the same answer, I reached it with my
own command.*

**Headline and rulings**

| # | claim | command | result |
|---|---|---|---|
| V1 | `START_HERE.md` is the one door | `git status --porcelain -uall \| grep -E '^\?\? [A-Za-z0-9._-]+$'`; `wc -c` | exactly one new root-level file, `START_HERE.md`, 6,119 bytes — **VERIFIED** |
| V2 | one state file | `ls session/` | `STATE.toml`, `HANDOFF_LOG.md`, `harness/` — one state file — **VERIFIED** |
| V3 | 8 per-harness adapters and a pointer for a ninth name | `grep -c '^## '` over all 9 files in `session/harness/` | 8 files with exactly 5 sections, `devin.md` with 0 — **VERIFIED** over the whole population |
| V4 | one law mirrored across both entry points | V29–V41 below | THE LAWS span byte-identical in both halves — **VERIFIED** |
| V5 | ruling 3 — the evidence moves into the repository, lands first as **#124** | `gh pr list --repo librationhq/platform --state all` | #124 MERGED 2026-09-06T06:09:07Z — **VERIFIED** |
| V6 | its first five attempts closed unmerged, **#119 through #123** | same | #119 #120 #121 #122 #123 all CLOSED, all on `evidence-the-campaign-s-captures-…` — **VERIFIED** |
| V7 | **five records doors** refused them in turn | `evidence/doors/records-door-{119,120,121}.md`; `evidence/briefs/records-door-122-prompt.md:6`; `evidence/makers/COORD-CURE_ROUND_5_2026-09-06.md:1` | **VERIFIED with its ceiling named:** three doors' reports land; the fourth's brief lands *without* its report and says so in its own text (*"This brief lands without its report"*); the fifth is attested by *"# Cure round 5 — the fifth records door's DO NOT LAND on PR #123"*, landing in the same diff |
| V8 | ruling 4 — the pair becomes one mirrored body and stays that way | `exchange/RULINGS_2026-09-05.md` ¶4 | verbatim, incl. *"And I allow you to edit AGENTS.md (you have my permission)"* — **VERIFIED** |
| V9 | ruling 5 — role keys on his live command, not the tool's lineage; generalises D-074 | ibid ¶5, ¶1 | *"This generalises ruling 1 … D-074's closing sentence survives unchanged"* — **VERIFIED** |

**The instrument**

| # | claim | command | result |
|---|---|---|---|
| V10 | `tools/session.py`, **2,844 lines** | `wc -l` | `2844` — **VERIFIED** |
| V11 | standard library and nothing else | `ast.walk` over every `Import`/`ImportFrom`, checked against `sys.stdlib_module_names` | `__future__, argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, tomllib`; **non-stdlib: []** — **VERIFIED** over the whole file |
| V12 | **116 tests** in `packages/spine/tests/test_session_tool.py` | `grep -cE '^\s*def test_'`; `grep -c parametrize` | `116`; `0` — **VERIFIED** |
| V13 | they run in **under five seconds** | `/usr/bin/time -p python3 -m unittest discover …` | `Ran 116 tests in 4.765s / OK`, real 4.85 — **VERIFIED**, *ceiling: the margin is a quarter-second on this machine* |
| V14 | they need no `gh` | same run with `PATH=/usr/bin:/bin:/usr/sbin:/sbin` (`gh` is at `/opt/homebrew/bin/gh`) | `Ran 116 tests in 3.917s / OK (skipped=2)` — **VERIFIED**, driven with `gh` off the path entirely |
| V15 | they need no database, no network | `docker ps -q \| wc -l` → 0 during the run; V11's import set | **VERIFIED** for the database (no container was up, and none could start and finish in 3.9 s); consistent for the network — *ceiling: absence of a network call is argued from the import set, not from a sandbox* |
| V16 | **6 subcommands** — status, verify, doctor, docket, pause, resume — each with `--json` | `sed -n '2771,2783p' tools/session.py`; `--help` on each | one `for name, fn, helptext in (…)` loop with exactly those six and `sp.add_argument("--json", …)` inside it; `<sub> --help` mentions `--json` for all six — **VERIFIED** by two oracles |
| V17 | it carries no count of its own and no sha it is not checking | `grep -noE '[0-9a-f]{16,64}'`; `grep -noE '\b[0-9a-f]{7,15}\b'`; every 2+-digit literal read in context | exactly two digests, lines 122–123, both checked as PIN rows; the only other hex run is `ffffffff` inside a *mutation fixture*; every other multi-digit literal is a timeout, a wrap width or a truncation limit — **VERIFIED** over the whole file |
| V18 | it prints want beside got | `python3 tools/session.py verify --json` | `CARD_SHA256 = e6859954… (want e6859954…)`; `1_Vision.md sha256 = 19c6fc0a… (want prefix 19c6fc0a…)` — **VERIFIED** live |
| V19 | rows of exactly three fields — label, value, how — no fourth, and a test pins it | `test_session_tool.py:650–663` | *"each row is exactly (label, value, the command that produced it) — three fields, never a fourth"*, `self.assertEqual(len(row), 3, row)`, `assertNotIn("claimed", how)` — **VERIFIED** |
| V20 | `exchange/check_handoff.py` **deleted**, and it asserted counts a document carried | `git diff --numstat`; `git show main:exchange/check_handoff.py` | `0 215`; line 195 `COUNT {label}: {got} (claimed {want})` — **VERIFIED** |
| V21 | **248 removed against 28 added**, quoted from the maker's report | `evidence/makers/session-tool-report.md:677` | `| **total** | **248 deleted, 28 added → 2,168 → 1,948** |` — **VERIFIED**, and the banner marks it as quoted rather than measured |
| V22 | the pair ran once: demonstrated against **two commits**, **three of twelve** counts moved, then deleted | ibid 682–686 | *"demonstrated it (it correctly found that 3 of 12 counts had moved between `c1e30c2` and `b677677` …), and then **deleted it.**"* — **VERIFIED**, both commits named; the banner's *"before it ever wrote to a document"* is what the report supports and *before it ever ran* is what it refutes |
| V23 | the machinery cannot come back | `grep -c 'cmd_repin\|write_claims\|CLAIMS' tools/session.py`; `test_the_claim_machinery_is_gone` | `0`; the test asserts `hasattr` is False for all five names — **VERIFIED** |
| V24 | prints `BELIEVE THE WORLD` and says which measurement refuted the declaration | `grep -c`; live `status` | 2 occurrences in source; `status` prints it with *"the tree is dirty: 83 paths (session/HANDOFF_LOG.md and session/STATE.toml excluded — they are declared)"* as the measurement — **VERIFIED** live |

**The state file**

| # | claim | command | result |
|---|---|---|---|
| V25 | `session/STATE.toml`, **395 lines** | `wc -l` | `395` — **VERIFIED** |
| V26 | campaign, authority, in-flight, **19-item docket**, resources, **11 open questions**, pointers | `grep -oE '^\[+[a-z_0-9]+' \| LC_ALL=C sort \| uniq -c` | `19 [[docket`, `11 [[founder_open`, and one each of `[authority [campaign [in_flight [pointers [resources` — all seven present — **VERIFIED** |
| V27 | two independent TOML readers, and `verify` fails if they disagree | `tools/session.py:295–296, 512–545, 1704–1706` | `tomllib` when it exists, *always* the hand-rolled `parse_toml`; the verify row is `(not any("DISAGREEMENT" in n for n in st["notes"]), "STATE", …)`, so a disagreement is a red row, not a note — **VERIFIED**; live row reads *"both TOML readers agree on …/STATE.toml"* |
| V28 | every path it names must exist; **33 path rows** on every run | `verify --json`, counted from the JSON | 38 STATE rows, of which **33** carry *"the path must exist"* — **VERIFIED** |

**The mirror**

| # | claim | command | result |
|---|---|---|---|
| V29 | one shared body of **15,522 bytes, byte-identical** | strip both marked blocks, compare bytes and sha | both `15522`, sha `de9260b72ee7…`, `identical: True` — **VERIFIED** |
| V30 | **exactly one** `## HARNESS BLOCK: <NAME> ONLY` fence each, and it is a heading not an HTML comment | regex over both files | `CLAUDE.md` → 1 open / 1 close, label `CLAUDE CODE`; `AGENTS.md` → 1 / 1, label `CODEX`; **0** block-level HTML comments in either — **VERIFIED** |
| V31 | …because Claude Code strips block-level HTML comments from a `CLAUDE.md` before injecting it | `tools/mirror_check.py:24–28`; `evidence/makers/mirror-report.md:242`; `session/harness/claude-code.md:94` | the reason is written into the instrument verbatim and sourced twice more in the landing — **VERIFIED as sourced**. *Ceiling: this is a claim about a vendor's behaviour and every source for it is this campaign's own record; no first-party citation exists in the landing* |
| V32 | `mirror_check.py` strips and reds on any difference incl. marker structure | `python3 tools/mirror_check.py` | `mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)` — **VERIFIED** |
| V33 | `session.py verify` prints the same comparison as a row | `verify --json` | one `MIRROR` row: *"CLAUDE.md and AGENTS.md are identical outside the one marked harness-specific block (founder ruling 4 of 2026-09-05)"* — **VERIFIED** |
| V34 | **`session.py verify` is not what stops a landing** — `grep -c 'session.py'` over the three files returns 0, 0 and 0 | byte counts first, then the greps, then a wider sweep | `24244 / 19408 / 8348` bytes; `0 / 0 / 0`; and `grep -rn 'session\.py\|mirror_check'` over those three plus `evals/statespec_shards.py` returns **no hits in any of the four** — **VERIFIED**, and not on empty input |
| V35 | **`mirror_check.py` is in the gate**: `test_door_files.py` imports it *by path*, so removing it reds the suite | `grep -Fn`; the suite run with and without the file, in a private copy | `52:MIRROR_CHECK = REPO / "tools" / "mirror_check.py"`; with → `Ran 9 tests OK`; without → `AssertionError: the mirror instrument is missing … Restore tools/mirror_check.py, or the claim is false and the sentence in both files must come out.` `FAILED (failures=8)`; restored → `OK` — **VERIFIED** by driving the red |
| V36 | the shard gate discovers and runs the suite | the real runner, not a description of it | `statespec_shards.discover()` → **116** modules, `test_door_files` among them; `GLOB = "test*.py"` at line 140; `evals/run_evals.py:65` → `("spine-statespec", "python3 evals/statespec_shards.py")` — **VERIFIED** |
| V37 | Two banner doors refused earlier drafts of this sentence, for the two reasons named | `evidence/doors/banner-door-arch.md:240`; `banner-door-arch-cures.md:212` | `R5 — REFUTED. session.py verify is not what stops a one-sided mirror edit going green.` and `R1 — REFUTED. "Neither is what stops a landing" is false of tools/mirror_check.py` — **VERIFIED**, both reports land in this diff |
| V38 | **THE LAWS survive with exactly one line changed**; `this file)` → `AGENTS.md)`; same length | unified compare of the span against `main:AGENTS.md`, `len()` | exactly **1** changed line pair; `…this file) is not yours to edit…` → `…AGENTS.md) is not yours to edit…`; `len('this file)') == len('AGENTS.md)') == 10` — **VERIFIED** |
| V39 | the span is **1,938 bytes**, `e11dd83b…` before and `77e3d082…` after, the two halves agreeing exactly | hash the named span in `main:AGENTS.md`, in `AGENTS.md` and in `CLAUDE.md` | old 1938 / `e11dd83b`; new 1938 / `77e3d082`; `halves equal: True` — **VERIFIED** |
| V40 | stop one newline earlier → one byte less; stop at the last law → two less | trim the same span | `1937` and `1936` — **VERIFIED** |
| V41 | **Two hands measured it two ways tonight and each got a right answer** | `exchange/ACCOUNTING_2026-09-05.md:65–69`; `evidence/doors/arch-door-cures.md:190` | the accounting reports *"The measurement says **1,937**"*; the cures door reports *"It says **THE LAWS is 1,937 bytes**; the banner says **1,938** and names its span. Both are right under different boundaries and only the banner says which."* — **VERIFIED**, both halves |
| V42 | one sentence of the pre-mirror `CLAUDE.md` is not carried, and the file says so in its own text | `git show main:CLAUDE.md`; wrap-safe probe in the new pair | the quoted sentence is present in both halves only inside the merge-disclosure paragraph, never as an instruction — **VERIFIED**, and the banner's quotation of it is verbatim |
| V43 | refuted by D-076, *"locked — build it"*, 2026-07-31 | `DECISIONS.md:4125,4138` | `## D-076 · THE LOCK — the founder's §8b word; Build Phase 1 opens — 2026-07-31` and *"in session, 2026-07-31, verbatim: **\"locked — build it.\"**"* — **VERIFIED** |
| V44 | and by **103** merged pull requests, counted **2026-09-06**, two ways that agree **on the same set** | two oracles, then set equality | `gh pr list --state merged --limit 400` → 103; first-parent subjects ending `(#N)` → 103; `diff` of the two `LC_ALL=C sort -n` lists → **SETS IDENTICAL** — **VERIFIED**, driven as a set and not as a count |
| V45 | the pair still reads **102, counted 2026-09-05** | wrap-safe probe of both halves | *"102 pull requests merged into `main` since"* and *"counted 2026-09-05"* present in both — **VERIFIED** |
| V46 | **98** before 2026-09-05, **102** before 2026-09-06, and the hundred-and-third is the evidence landing | `gh pr list --json number,mergedAt` bucketed | before 2026-09-05: **98**; before 2026-09-06: **102**; total **103**; the only row at or after 2026-09-06 is `124 2026-09-06T06:09:07Z` — **VERIFIED** |
| V47 | `AGENTS.md` is on the covenant's read-only list | `verify --json` SEALED rows | `AGENTS.md exists (read-only, founder's hand only)`, one of **twelve** — **VERIFIED** |
| V48 | the file now says a later edit to either half still needs his word | wrap-safe probe of both halves | *"a later edit to either half still needs his word"* present in both — **VERIFIED** |
| V49 | `evals/check_pins.py` seals **5** executable blocks in §22 — the five named — and `AGENTS.md` is not among them | `check_pins.section22_manifest()`; `grep -c 'AGENTS.md' evals/check_pins.py` | exactly 5 rows: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`; `0` — **VERIFIED** by the extractor, not by a grep |
| V50 | the mechanical seal and the covenant list are **different sets** | 12 SEALED rows vs 5 §22 blocks; `exchange/THE_HANDOFF.md:427` | 12 vs 5, and the doctrine states the same split: *"**Five** of the twelve carry a CONTENT hash"* — **VERIFIED** |

**The door and the adapters**

| # | claim | command | result |
|---|---|---|---|
| V51 | `START_HERE.md` carries no state — no counts, no shas, no docket | `grep -nE '[0-9]{2,}\|[0-9a-f]{7,}\|docket'` over the whole 6,119-byte file | 4 hits: a `tail -40` recipe, two ruling dates, and one sentence *pointing at* the docket — **VERIFIED** over the whole file |
| V52 | it sends the reader to the instrument, to `exchange/THE_HANDOFF.md` for **doctrine, ceremony and judgment**, and to `session/harness/<yours>.md` | read `START_HERE.md` | all three destinations present, the three-word phrase verbatim — **VERIFIED** |
| V53 | the eight adapter names | `ls session/harness/` | `aider, bare-terminal, claude-code, codex, copilot, cursor, generic, windsurf` (+ `devin`) — **VERIFIED** |
| V54 | each in the same five-section shape, *in the words the files use* | `grep -h '^## '` over all 9, `LC_ALL=C sort \| uniq -c` | each of the five headings appears exactly **8** times: `1. What it loads at boot, and therefore already knows` / `2. How you get the campaign's door in front of it` / `3. What it cannot do, and what the campaign uses instead` / `4. The role it holds by default` / `5. Known traps` — **VERIFIED** over the whole population; and each of the five, stripped of its number and lowercased, appears in the banner's italicised list verbatim (driven, 5 of 5) |
| V55 | `devin.md` is a pointer with no sections, sending to the Windsurf adapter | `grep -c '^## '`; `head` | 0 sections; *"**This file is a pointer, not an adapter.** The adapter for your tool is `session/harness/windsurf.md`"* — **VERIFIED** |
| V56 | a test asserts it is not among the adapters it checks | `test_adapter_sources.py:480–491` | `assertIn("devin.md", EXEMPT)`, `assertNotIn("devin.md", EXPECTED_ADAPTERS)`, `assertNotIn("devin.md", asked)`; the module runs `Ran 17 tests OK` — **VERIFIED** |
| V57 | the banner's count is measured by that shape rather than by listing the directory | `fill-banner-arch.py:41–61` and its printed row | `ADAPT 8 — files under session/harness/ carrying exactly five '## ' sections; 1 file(s) in that directory carry none and are pointers (devin)`; the script asserts the partition is exhaustive — **VERIFIED** |
| V58 | **two** — Claude Code and Codex — observed running on this machine, at 2.1.261 and 0.145.0 | `command -v` over the seven binaries the adapters name; `--version` | only `codex` and `claude` resolve; `cursor cursor-agent aider copilot windsurf` ABSENT; `codex-cli 0.145.0`, `2.1.261 (Claude Code)` — **VERIFIED**, both exact |
| V59 | **four** — aider, copilot, cursor, windsurf — cite first-party vendor documentation with the fetch date recorded | each adapter's header | `aider.chat/docs`, `docs.github.com/en/copilot`, `cursor.com/docs`, `docs.devin.ai/desktop`, all *fetched 2026-09-05*, all *"nothing below was observed running"* — **VERIFIED** |
| V60 | the remaining **two** cite no vendor at all, each saying so in its own text | `bare-terminal.md:7–11`; `generic.md` §1 and §3 | *"This adapter has no vendor documentation to cite, because it has no vendor … every capability claim in §3 is an observation on **this machine**"*; *"**Unknown — and you are the only one who can find out.**"* — **VERIFIED** |
| V61 | `generic` marks every row UNVERIFIED | `grep -c UNVERIFIED session/harness/generic.md`; the §3 preamble | `6`; the preamble states it for every row: *"**Every row below is UNVERIFIED for your harness** — necessarily, because yours is the one this package did not survey."* — **VERIFIED** |
| V62 | **one rebrand** — Windsurf to Devin Desktop — found from a **307 redirect**, recorded as the evidence it is | `windsurf.md:6–11`; `devin.md:7–11` | *"`docs.windsurf.com/windsurf/cascade/memories` **307-redirects** to `docs.devin.ai/desktop/cascade/memories`"*, with the rebrand **date** marked UNVERIFIED in both — **VERIFIED** |
| V63 | where a fact could not be established first-party it is marked UNVERIFIED rather than smoothed over | `grep -c UNVERIFIED` per harness file | 9 markers: `claude-code` 1, `devin` 1, `generic` 6, `windsurf` 1 — **VERIFIED as consistent**. *Ceiling: a door can confirm the marks that are there, not enumerate every fact that could have been marked* |
| V64 | the rule is written to both `.devin/rules/` and `.windsurf/rules/` | `shasum -a 256` both | both `libration-campaign.md`, 887 bytes, `b5ee66ab667f…` — identical — **VERIFIED** |

**What else this landing changes**

| # | claim | command | result |
|---|---|---|---|
| V65 | `exchange/THE_HANDOFF.md` goes from **87,830 bytes** to **122,727** | `git show main:… \| wc -c`; `wc -c` | `87830` → `122727` — **VERIFIED** |
| V66 | its sha256 moves from `6a7d5f49…` to `8eb76607…` | `shasum -a 256` on both sides | `6a7d5f49220b76d6…` → `8eb76607472b1a1c…` — **VERIFIED** |
| V67 | `--minimal` reports **1171/565**, the default **1227/621** | plain `git diff --numstat` in the prepared tree — a different oracle from the script's `--no-index` | `1227 621`; `--minimal` `1171 565` — **VERIFIED** by an independent oracle |
| V68 | no single line count is given, because that answer depends on the diff algorithm | read the whole banner | no total line count for the handoff appears anywhere in it, and the two readings differ, which is the point — **VERIFIED** |
| V69 | the thirteen `handoff-sections/` files **still reproduce that file; they do not reproduce this one** | `cat handoff-sections/*.md \| shasum -a 256` at the path the manifest names | 13 files; `87830` bytes; `6a7d5f49220b76d6…` — equal to `main`'s handoff, not to the staged one (`8eb76607…`, 122,727) — **VERIFIED**, both halves of the sentence, against the files themselves |
| V70 | **no figure in the manifest is restated** | `git diff --numstat -- evidence/MANIFEST.md` | `9  0` — purely additive — **VERIFIED** |
| V71 | a note is inserted into MANIFEST, README and captures/README saying the populations are sets fixed on 2026-09-05 | `git diff` all three, read in full | `9/0`, `6/0`, `7/0`; MANIFEST: *"Every population named in this section — the 156, the 161, the 163, the 172 — is a set fixed on 2026-09-05 … not a description of the directory's contents"*; README: *"They are not the directories' live contents"*; captures: *"Every count in this file is a set measured on 2026-09-05, not a description of the directory today"* — **VERIFIED** |
| V72 | it **re-measures the counts in `evidence/doors/README.md` against the directory** | `ls`, the README, the window's two `python3` blocks | `ls evidence/doors/*.md \| grep -vc README` → **27**; README reads *"**27 files, measured 2026-09-06**"*, `9 + 9 + 2 + 4 + 3 = 27`, *"Five kinds are here"*, *"**27** lines … across its 5 kinds"* — every directory count machine-derived and right — **VERIFIED**. *Ceiling at **F4** for a count in the same file that is not* |
| V73 | a records door refused **#129b and #130** for stale figures in it, each cure re-applied from a hand's memory after the previous restore | `evidence/makers/COORD-REFUSAL_130_2026-09-06.md:1,7,22,30–33` | *"# COORD — PR #130 refused: the doors README's 'How to read one' paragraph"*; *"why this file broke #129b and #130 in the same place"*; *"Every cure to 'How to read one' has therefore been a hand edit re-applied from memory after each restore-to-clean-main"* — **VERIFIED** verbatim |
| V74 | those four files are in this landing's diff | `git diff --numstat` | MANIFEST 9/0, README 6/0, captures/README 7/0, doors/README 70/22 — **VERIFIED** |
| V75 | **three new tracked files under `exchange/`** — ACCOUNTING, RULINGS, FORK_SECTION22 — and `check_handoff.py` deleted | `git status --porcelain -uall -- exchange/` | ` M THE_HANDOFF.md`, ` D check_handoff.py`, `?? ACCOUNTING_2026-09-05.md`, `?? FORK_SECTION22_2026-09-05.md`, `?? RULINGS_2026-09-05.md` — exactly three new — **VERIFIED** |
| V76 | `verify` names every path it checks, with the kind of check and the verdict | `verify --json` | **64** rows — 38 STATE, 12 SEALED, 6 KILL, 3 FILL, 2 ABSENT, 2 PIN, 1 MIRROR — every one carrying `kind`, `detail`, `ok` — **VERIFIED**. *Ceiling, uncured from the third door: exactly **one** row names a path outside the repository under verification (`campaign.repo names /Users/…/Libration AI Platform, which EXISTS on this machine and is NOT the repository being verified`), where the banner's appositive is plural* |
| V77 | the evidence landing's **163 / 156 / 7** describe that landing | `evidence/MANIFEST.md:1,3,17` | *"163 files land; this manifest lists the 156 that were moved in"*; *"The staged tree therefore holds 163 files in total"*; 163 − 156 = 7 — **VERIFIED** |
| V78 | the makers' own reports and a README naming the gap land | `ls evidence/makers/` | 23 files: `README.md`, `ARCH_FINDINGS_MINE.md`, `CURE_VERIFICATION_MINE.md`, `ROUNDTRIP_FINDINGS.md`, `PAIRDOOR_FINDINGS.md`, nine `COORD-*.md`, nine `*-report.md` — **VERIFIED** |
| V79 | the door reports and dispatch briefs of this round land, among them the brief a cold agent was handed | `git status --porcelain -uall -- evidence/briefs/ evidence/doors/` | **14** new briefs, incl. `cold-agent-brief.md`; **13** new door reports plus the re-measured `README.md` (13 `??` + 1 ` M`) — **VERIFIED** |
| V80 | `prove-pause-resume.sh` proves a fresh clone verifies | read it in full | it clones **`--branch main` explicitly** to a `mktemp` path the state file does not name, checks tip against `origin/main`, drives `--help/status/docket/verify` there with `env -u LIBRATION_REPO -u LIBRATION_SESSION_REPO`, and the comment records why plain `git clone <path>` was wrong — **VERIFIED** |
| V81 | both instruments land where a reader can open them | `shasum -a 256` landed vs staged | `evidence/briefs/fill-banner-arch.py` = `616870683f9b…` = the file I ran at **C1**; `evidence/briefs/free-tree-window-arch.sh` = `c8be55c7eb5c…` = the staged window — **VERIFIED** |
| V82 | **three files** under `evidence/captures/`, which the captures README names as three files and not three captures | `git status`; the inserted note | `land-capture-evidence-5.KILLED-LOW-MEMORY.txt`, `land-capture-evidence-6.txt`, `README-the-seventh-kill.md`; the note says *"HAS ADDED 3 FILE(S) HERE"* and calls them *"two gate captures … and a note"* — **VERIFIED**. *The two captures are the fifth and sixth attempts, corroborated by `COORD-MINE-gate-count-tense.md`'s table* |
| V83 | **two records withheld — a maker's report and its door's** — and placed under `evidence/` they red `pii-lint` | the window's `WITHHELD` list; and driven by me, in a private copy | `pii-pin-report.md` and `code-door-pii-pin.md`; baseline `Ran 12 tests … OK`; with both copied in, `FAILED (failures=1)` naming both by path; removed → `OK` — **VERIFIED** independently (the addresses themselves not reproduced here) |
| V84 | `pii-lint` is the wired gate row | `evals/run_evals.py:145` | `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")` — **VERIFIED** |
| V85 | the gap is named in `evidence/makers/README.md` and they stay outside version control | `evidence/makers/README.md:44–70` | *"Two reports are missing from here on purpose"*, the three domains, the guard's own failure text, and *"They are on disk at `~/Work/libration-campaign/build/`, outside version control"* — **VERIFIED**. *Ceiling, measured not argued: the banner reproduces the three DOMAINS, and ruling 6's standing rule is "a document about a person-data violation names the class and the cure, never the value." The guard does not fire on them —* `test_fictional_register` *is green on the prepared tree with this banner already in* `fix_plan.md`*. Whether a domain is a "value" under that rule is his reading, not a door's* |
| V86 | *"Widening is closed by his own ruling of **this morning**"* | `exchange/RULINGS_2026-09-05.md` ¶6; the pin's own commit; `gh pr list --json createdAt` | ruling 6 refuses the two wider cures; the pin (`_COMMIT_TRAILER = {("evidence/", b"noreply@…")}`) entered `main` with the evidence landing, whose **first** capture was RED on `pii-lint` and whose **second** was GREEN and opened **#119, created 2026-09-05T14:12:38Z = 07:12 local** — so the ruling was made before 07:12 local on 2026-09-05, which is the morning — **VERIFIED**. *Ceiling: the banner is stamped ⟢ 2026-09-05 but was filled 2026-09-06 22:50 local, so "this morning" has two possible referents and only one is right; one absolute date closes what the first door flagged as P4 and the third recorded as CNV7* |
| V87 | the window refuses on any record under `build/` matching neither a copy rule, the withheld list, nor an explicit not-landing list | `free-tree-window-arch.sh:135,152,207–216` | `REFUSE: these records under build/ match no copy rule, no WITHHELD entry and no NOT_LANDED entry, so they would land nowhere and nobody would know:` — **VERIFIED** |
| V88 | `fix_plan.md` is appended to, never edited | `git diff --numstat -- fix_plan.md` | `293  0` — **VERIFIED** |

**What this does not do**

| # | claim | command | result |
|---|---|---|---|
| V89 | a pause writes into the working tree, is not committed on its own, and rides the next landing | `evidence/makers/session-tool-report.md:692–695`; live `status` | *"`pause` appends to `session/HANDOFF_LOG.md` in the working tree and prints it; it commits nothing and runs no gate"*; `status` prints it as a DECLARED dirty path — **VERIFIED** |
| V90 | every commit here goes through a ten-minute gate | `exchange/THE_HANDOFF.md:676` | *"A gate runs about ten minutes."* — **VERIFIED** |
| V91 | six of the eight harnesses were never observed running | V58 | 8 − 2 = 6; four say *"nothing below was observed running"*, two have no vendor to install — **VERIFIED** |
| V92 | whether a rule file fires at boot is unverified for every tool not installed here | the four vendor-sourced headers | each carries *"nothing below was observed running"* — **VERIFIED** |
| V93 | the sealed set is checked for existence, not bytes — **twelve** paths, apart from the **five** blocks that carry a content hash | `verify --json` SEALED rows; V49 | 12 SEALED rows, every one *"exists (read-only, founder's hand only)"*; 5 content-hashed blocks — **VERIFIED** |

**The maker's own accounting**

| # | claim | command | result |
|---|---|---|---|
| V94 | an independent round trip returned **ROUND TRIP HOLDS** with **24 findings** | `grep -c 'ROUND TRIP HOLDS'`; `grep -cE '^[0-9]+\. '` | `2`; `24` — **VERIFIED** |
| V95 | a door on the two door files and the revised doctrine returned **DO NOT LAND** with twelve — eleven ranked beside the headline | `arch-door-pair-and-handoff.md:14,18,41`; `grep -cE '^[0-9]+\. '` | `DO NOT LAND`; `## THE HEADLINE`; `## THE REST, ranked as the door ranked them` with items 1–11 → 1 + 11 = twelve — **VERIFIED** |
| V96 | a real `codex exec` session with no history, given only the boot command, sat the **ten**-question cold exam | `arch-cold-exam-codex-run1.md:1–8`; `grep -cE '^[0-9]+\. \*\*'` | *"A real `codex exec` session with no history, given only the boot command: the contents of `START_HERE.md` … followed by the **ten** exam questions. Codex CLI 0.145.0"*; `10` — **VERIFIED** |
| V97 | **The worst finding** — the pair claimed *"a landing that changes one file and not the other does not go green"* while nothing ran that check | `arch-door-pair-and-handoff.md:18–34` | *"The pair says: 'A landing that changes one file and not the other does not go green.' **Nothing runs that check.** … `tools/session.py verify` holds the mirror check and **the gate never calls it**."* — **VERIFIED** verbatim |
| V98 | the cure: a one-line edit to one half now turns the suite red at the shared line, naming the file, both versions and the ruling | driven in a private copy, one word changed in `CLAUDE.md`'s shared body | `THE MIRRORED PAIR HAS DRIFTED … the shared body differs on 1 line(s); first difference at shared line 135: CLAUDE.md: '…is not YOURS to edit…' / AGENTS.md: '…is not yours to edit…' / ruling 4 of 2026-09-05: an edit to one file is made to the other in the same change` — **VERIFIED**: shared line, file names, both versions, the ruling, all four |
| V99 | **The next worst** — it now prints `STALE DECLARATION`, refuses `STATE.toml` as evidence for its own declaration, and calls a branch **ambient** | `grep -c 'STALE DECLARATION'`; `tools/session.py:1087,1104,1155`; live `status` | 1 in source; `ambient` is a first-class signal bucket; `status` prints *"IT IS NOT COUNTED AS EVIDENCE FOR THE DECLARATION IT CARRIES — a file that gets dirty because you edited the claim cannot be the thing that confirms the claim"* — **VERIFIED** live |
| V100 | **Four mutations the round trip found surviving now die**, the last cured by removing the default | `evidence/makers/CURE_VERIFICATION_MINE.md:176–195` | the four are tabled by name — a remembered commit, a corrupted `CARD_SHA256`, a deleted `loop.sh`, and the in-flight renderer's reassuring fallback — each SURVIVED → now failing; *"The renderer was cured by removing the default, not by guarding it"* — **VERIFIED** |
| V101 | **Two findings did not survive being driven and are refuted on the record** | `arch-door-round-trip.md:127–140`; `session/harness/copilot.md:12,21–23` | item 23 *"REFUTED BY THE COORDINATOR — not a defect"* with the dated-act-of-reading argument and *"98 merged before 2026-09-05"*; and copilot's §1 records that Copilot CLI reads *"**`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**"* — **VERIFIED** |
| V102 | one maker's source checker excused **4 of 8 files and 22 of 39 rows** through a clause added because those files failed, and the quotation is exact | `test_adapter_sources.py:43`; `evidence/makers/CURE_VERIFICATION_MINE.md:68,70` | *"4 of the 8 adapters (22 of 39 rows) were excused wholesale by a regex matching their preamble"*; *"That is loosening a rule to make it pass, done inside the instrument built to catch it"* — **VERIFIED** as quoted |
| V103 | a witness that goes red **eleven** ways — **thirteen** methods, of which **two** assert a green: one over the clean set and one over a wrapped-marker fixture | `ast` walk of `class TheCheckGoesRed`, each method read | 13 `test_` methods; exactly two assert a green — `test_the_clean_set_is_green` and `test_a_wrapped_marker_still_counts`; 13 − 2 = **11** — **VERIFIED**, and the whole module runs `Ran 17 tests … OK` |
| V104 | the coordinator's four self-accusations | `exchange/ACCOUNTING_2026-09-05.md:64–75, 105–123` | *"I wrote a remembered number into a banner about not remembering numbers"* (1,921 vs the measurement); *"My own script counted the sealed executables wrong … returned **7** … The right answer is **5** … A cold Codex session with no history got 5 right in its first ten minutes"*; *"I briefed a door to read two files that are not in the commit it was examining"*; *"I asserted a defect from a symptom without opening the file … Line 51 was `sys.exit(1 if bad else 0)`"* — **VERIFIED**, all four |
| V105 | **Two questions go to him**, carried as open questions, printed under WAITS ON THE FOUNDER, on neither the docket nor named by it | `awk` over `[[founder_open]]` and `[[docket]]`; whole-docket text search; live `status` | 11 founder_open ids, last two `section22-count` and `pii-report-gap`; 19 docket ids, neither among them, and the 19 blocks' joined text names neither subject; `status` → `WAITS ON THE FOUNDER — 11 open` and `19 items in the docket` — **VERIFIED** over the whole docket. *See **F3** for a record in the same diff that words it the other way* |
| V106 | §22's bootstrap sentence says *the four files below* while **five** sealed blocks sit below it | `3_Engineering.md:845` and the block line numbers | line 845 *"That materializes the four files below, byte-for-byte."*; `<!-- EXECUTABLE: … BEGIN -->` at 847, 962, 1299, 1486, 1502 — **VERIFIED**, and `exchange/FORK_SECTION22_2026-09-05.md` routes it to him rather than fixing it |
| V107 | the doctrine states the measured five and cites the command, so nothing waits on either answer | `exchange/THE_HANDOFF.md:425–431` | *"**Five** of the twelve carry a CONTENT hash. They are the §22 embedded executable blocks, and `evals/check_pins.py` re-derives their manifest on every gate run"* — **VERIFIED** |

---

# ⑦ HOUSEKEEPING

The real repository is untouched: `git status --short` in `~/Work/Libration AI Platform`
returns nothing, at `574902c`. The prepared tree is untouched by me:
`git status --porcelain -uall` returns 85 entries, all of them the window's, and the only
file in it bearing my round's name is `evidence/briefs/banner-door-arch-round4-prompt.md`,
which the maker's window placed there. `__pycache__/` is ignored (`.gitignore:5`, confirmed
with `git check-ignore -v`). Every mutation — the empty `subs`, the one-name and zero-name
harness lists, the unparseable `verify` output, the one-word `CLAUDE.md` edit, the removed
`mirror_check.py`, and the two withheld person-data records — ran in `/tmp/bd4` or
`/tmp/bd4/scratch` and was reverted or discarded. I ran no gate and opened no pull request.

**Two figures a reader may trip over, recorded so they do not read as collisions.**
`evidence/makers/COORD-CI_RED_131_2026-09-06.md` records `test_session_tool` at **114 tests**
and `CURE_VERIFICATION_MINE.md` at **112**; the banner says **116** and I measure **116** —
all three right about the moment they name, and the suite grew. And `verify` exits **1** in
this clone on two rows that are both artefacts of running in a clone: `campaign.repo` points
at the other repository, and the tree is dirty because the window's files are not committed.
Neither is a banner claim.

---

# ⑧ THE CALL

**All six changed items are cured, and cured the right way.** The killed-gate ordinal is now
the note's own, the qualifier is carried verbatim, and I drove the ordinal over the whole
population rather than trusting the title: eight captures carry no `RESULT:` line, one is the
README's own declared not-a-kill, so the new one is the seventh and the six before it are the
six the README tables and says the cause was never measured for. *"Before any door read it"*
and *"while the round-trip verifier ran on a clone"* are now both verbatim from the cited
file — from its title and its header — and the banner is stricter than its source, scoping to
six where the file's title claims nine. *"Files it could not see"* is the ruling's word.
*"Nothing here was cleared by the hand that built it"* no longer collides with the clause
forty words later, and the thing that makes it hold is an artifact and not an argument: the
cures door read the coordinator's own findings 1–6, confirmed five and **re-opened one**.
The headline's *"one instrument for the state"* closes three rounds of flagging, and it
closes them by measurement — `mirror_check.py` names the state file zero times. And in the
fill script, `len(subs) or 6` and the typed `**two**` are gone; I drove both replacements by
mutation and both do what the docstring promises. The banner is reproducible: a fresh
measurement pass against the tree today writes it back byte for byte.

**Nothing is refused.** I went looking hard for the pattern the brief predicted — a cure
that over-reaches into a universal, or drops a qualifier while compressing a source — because
that is where the last three refusals came from. This round the cures went the other way:
every one of them made the claim *narrower* than the sentence it replaced, or carried the
source's own words instead of a summary of them. That is the shape a cure cannot over-reach
in, and it is the first round of four in which the maker used it consistently.

**Four things are flagged, and one of them is the cure's own doing.** The cure to the
captures clause put an independent clause between *three files* and the *which* that names
them, so the sentence now reads as though the captures README names the dropped qualifier as
three files (**F1**) — a grammatical break, not a false claim, but created by this round's
cure, which is exactly the thing to watch. The third of the fill script's three weaknesses is
uncured: `STATEPATHS` still returns a silent `0` from a bare `except`, in the script whose
docstring says a marker with no measurement is an error and not a default (**F2**). A record
landing in the same diff says the person-data question *is* on the docket while the banner is
emphatic that it is not — and the banner is the accurate half (**F3**). And *"re-measures the
counts in `evidence/doors/README.md`"* is exact for the counts of the directory, all of which
are machine-derived and right, but not for every count in the file: one of them was re-typed
by hand in this landing, is not re-measured, and reads as a count of six doors where the same
file's table lists nine (**F4**). None of the four is a false sentence; two are one clause
from being exact.

Nothing here is a defect in the **work**. The mirror is enforced and I drove the red in both
directions. The instrument is stdlib-only, carries two digests and checks both, and refuses
to hold a count. The law span is exact to the byte under three independent boundaries. The
merged-pull-request set is identical under two oracles, driven as a set. The thirteen handoff
sections still hash to the file they claim and not to the one that replaces it. The adapters
are sourced over the whole population, the withheld pair really does red the guard, and the
window refuses on a record nobody wired up. Four banner doors have now driven 124, 121, 113
and 106 claims against this banner; this is the first of the four that found no sentence to
refuse.

BANNER SAFE
