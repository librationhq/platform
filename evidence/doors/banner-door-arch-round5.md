# Banner door — the architecture landing's `fix_plan.md` banner, fifth round

*Independent banner door, 2026-09-06. Subject: the 20,893-byte architecture banner,
sha256 `a7411879c9ca9b1de47c0aea5ae97350d69812bec74bc85fcacc77a3ee563761`. I made none of
this landing, I did not write the banner, and I did not write the cures the fourth door
asked for. **A banner door refuses sentences, not landings.**
Four doors have read this banner: 106 claims / 5 refused, 113 / 2, 121 / 1, then 124 / 0.
The fourth returned `BANNER SAFE` and left four flags. Two of those flags were then cured
**in the banner**, so the bytes under this door had been read by no door — which is the
defect this landing was refused for once already. I was dispatched on the standing
assumption that the previous round's cure over-reached, because three of the four
previous rounds were refused on a sentence the previous cure had written. **This round
one did — not into a false claim, but into a dangling antecedent that deletes the only
naming of the file the sentence is about.***

**128 claims driven.** The split, which is the part a headline count owes:

| verdict | n | which |
|---|---|---|
| VERIFIED | 117 | V1–V112, plus C1, C2, C3, C5, C6 |
| REFUTED | 0 | — |
| FLAGGED | 2 | F1, F2 |
| PARTIAL | 2 | C4, P1 |
| COULD NOT VERIFY | 7 | CNV1–CNV7 |

117 + 0 + 2 + 2 + 7 = **128**, and the count is checked against this report's own text
rather than remembered: `grep -cE '^\| V[0-9]+ '` returns **112**, the ids contiguous
V1–V112 with no gaps and no duplicates; `grep -cE '^## (C|F|P|CNV)[0-9]+ '` returns **16**
— `C1…C6 F1 F2 P1 CNV1…CNV7`. 112 + 16 = 128. **Eight** of the 112 VERIFIED rows carry a
named ceiling rather than a clean pass — V7, V13, V15, V21, V32, V63, V85 and V86 —
each saying so in its own cell. *(Both figures in this paragraph were wrong in my first
draft — 118 and 17, and a ceiling list naming three rows that carry none. My own count is a
claim like any other, and it needed the grep.)*

---

## Copy read: all four copies, proved the same bytes before anything was driven

```
$ shasum -a 256 build/banner-arch.txt build/briefs-arch/banner-arch-as-doored.txt \
                <tree>/evidence/briefs/banner-arch-as-doored.txt
a7411879c9ca9b1de47c0aea5ae97350d69812bec74bc85fcacc77a3ee563761  build/banner-arch.txt
a7411879c9ca9b1de47c0aea5ae97350d69812bec74bc85fcacc77a3ee563761  build/briefs-arch/banner-arch-as-doored.txt
a7411879c9ca9b1de47c0aea5ae97350d69812bec74bc85fcacc77a3ee563761  evidence/briefs/banner-arch-as-doored.txt
   all three 20893 bytes;  cmp -> IDENTICAL
```

The `fix_plan.md` copy was reconstructed **wrap-safe** — `re.sub(r'^[ \t]*> ?', '', line)`
over the `>`-prefixed run under the `## Now` heading, paragraphs rejoined on blank lines,
the block bounded at the next paragraph opening `**⟢` (the previous landing's banner):

```
## Now at line 17;  '>' run = lines 19..7730;  lines with leading whitespace before '>': 0
banner paragraphs: 8   (next banner starts: **⟢ 2026-09-05 · THE CAMPAIGN'S EVIDENCE …)
recon bytes: 20893  sha: a7411879c9ca9b1de47c0aea5ae97350d69812bec74bc85fcacc77a3ee563761
EQUAL to plain: True
```

*Two disciplines earned their keep this round and are recorded so the next door does not
pay for them again.* **(1)** A naive `>`-run scan does not find the banner's end: the
whole of `fix_plan.md` under `## Now` is one 7,712-line blockquote holding every landing's
banner, so the boundary must be the next `**⟢` paragraph, not the next blank line.
**(2)** A wrap-safe join is not enough — the text must be read **markup-safe** too. A
probe for `Five of the twelve` over the joined `exchange/THE_HANDOFF.md` returned
**nothing**; the file writes `**Five** of the twelve`. A door that had stopped at that
grep would have reported the doctrine sentence missing (**V107**). The same trap hides the
pre-mirror `CLAUDE.md` sentence at **V42**, which `main` writes with a bold span inside it.

**Tree driven against:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bannerdoor5/repo`
— a clone of `main` at `574902c` with this landing's window applied. "Before" comparisons
are `git show main:<path>` in the real repository, confirmed clean at `574902c` before and
after. I did not run the gate, open a pull request, or edit either tree. All mutation work
ran in private copies under `/tmp/bd5`. Nothing under `sheets/`, `exchange/founder-lane/`,
`DOSSIER*`, `crucible/ANSWERS*` or any `.env` was opened.

---

# ① THE PROVENANCE OF THE BANNER — is it what the script measured, today?

## C1 — VERIFIED. The banner is the current filled draft, byte for byte.

I copied `fill-banner-arch.py` to a scratch path, changed **only** its `OUT` constant, and
re-ran the whole measurement pass against the tree as it stands now:

```
$ diff build/fill-banner-arch.py /tmp/bd5/fill-copy.py
21c21
< OUT = os.path.join(W, "build", "banner-arch.txt")
> OUT = "/tmp/bd5/banner-refilled.txt"

$ python3 /tmp/bd5/fill-copy.py --write
   (sealed-block grep returned 7, dropped ['(\\S+)', '.+'] as regex source, 5 real)
   … 25 markers printed, each beside the command that produced it …
wrote /tmp/bd5/banner-refilled.txt (20892 bytes); the two prose markers remain for the hand.

$ shasum -a 256 /tmp/bd5/banner-refilled.txt build/banner-arch.txt
a7411879…  /tmp/bd5/banner-refilled.txt
a7411879…  build/banner-arch.txt
$ cmp  ->  IDENTICAL
```

*(The script prints 20,892 because it measures `body` before appending the file's final
newline; the file it writes is 20,893 bytes, which is why the digests match.)*

The 25 markers, with their measured values on this run: `ADAPT` 8 · `ADAPTNAMES` ·
`DOCKET` 19 · `EVIDENCEPR` #124 · `FOUNDEROPEN` 11 · `HANDOFFBYTES_OLD` 87,830 ·
`HANDOFFBYTES_NEW` 122,727 · `HANDOFFDIFF_DEF` 1227/621 · `HANDOFFDIFF_MIN` 1171/565 ·
`HANDOFFSHA_OLD` 6a7d5f49… · `HANDOFFSHA_NEW` 8eb76607… · `LAWBYTES` 1,938 ·
`LAWSHA_OLD` e11dd83b… · `LAWSHA_NEW` 77e3d082… · `MERGEDPRS` 103 · `MIRRORBYTES` 15,522 ·
`PINLINES` 248/28 · `SEALEDBLOCKS` 5 · `SEALEDNAMES` · `SESSLINES` 2,844 · `SESSTESTS` 116 ·
`STATELINES` 395 · `STATEPATHS` 33 · `SUBCMDS` 6 · `VERIFIEDHARNESS` **two** — Claude Code
and Codex.

**Verdict: VERIFIED.** A fresh measurement pass reproduces the doored banner exactly. The
landed copy is the same file: `shasum -a 256 evidence/briefs/fill-banner-arch.py` =
`685bd93058f0bf4f…` = `build/fill-banner-arch.py`. *(The script's sha moved from the
fourth door's `61687068…` — that is the `STATEPATHS` cure, **C4**.)*

---

# ② THE SIX CHANGED ITEMS OF THIS ROUND, DRIVEN FIRST AND HARDEST

## C2 — VERIFIED (cured), with a ceiling. The reordered captures clause.

**Before** (the sentence the fourth door flagged as F1):

> …a note explaining the seventh killed gate, the first this campaign can name a cause
> for — **the qualifier matters, and an earlier draft of this clause dropped it, which**
> the captures README names as three files and not three captures.

**Now:**

> …and **three files** under `evidence/captures/` — two gate captures and a note
> explaining the seventh killed gate, the first this campaign can name a cause for —
> **which** the captures README names as three files and not three captures. **That
> qualifier matters, and an earlier draft of this clause dropped it.**

**The grammar F1 named is fixed.** The independent clause is now its own sentence after
the full stop, so nothing sits between the antecedent and the pronoun: the em-dash pair
closes the appositive and `which` resumes on *three files under `evidence/captures/`*,
which is the thing the README names as three files. The dash splice is gone.

**Every claim inside it re-driven, not carried.**

*The count and the files:*

```
$ git status --porcelain -uall -- evidence/captures/
 M evidence/captures/README.md
?? evidence/captures/README-the-seventh-kill.md
?? evidence/captures/land-capture-evidence-5.KILLED-LOW-MEMORY.txt
?? evidence/captures/land-capture-evidence-6.txt
```

*The README's own words, from the note this landing inserts:*

```
$ git diff evidence/captures/README.md | grep '^+'
+*A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures from the evidence
+landing's own fifth and sixth attempts, and a note explaining the first killed
+gate this campaign can name a cause for. …
```

Three **files**, described as two captures and a note — the distinction the clause claims.

*The ordinal, driven over the whole population rather than taken from the note's title.*
The README's definition is **"A KILLED GATE is defined as: a capture with no `RESULT:`
line at all"**, with one explicit exclusion:

```
$ for f in land-capture-*.txt; do grep -q 'RESULT:' "$f" || echo "$f"; done
land-capture-arc2-ledger.txt            ┐
land-capture-arc3-ledger.txt            │
land-capture-arc5-ledger.txt            │ the six the README tables by name
land-capture-arc5b.txt                  │
land-capture-freeze-hardening-2.txt     │
land-capture-manifest-rows-3.txt        ┘
land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt   <== the README's own
       "NOT A KILL — read this before counting": a copy taken 88 s into a run
       that finished GREEN in 640 s and opened #114
land-capture-evidence-5.KILLED-LOW-MEMORY.txt          <== added by THIS landing
   8 files with no RESULT: line, of which one is excluded by the README's own
   paragraph.  6 + 1 = the seventh.   (45 land-capture-*.txt in the directory)
```

*The universal inside the qualifier.* Of the six, the README says — in a sentence that
wraps and so must be matched wrap-safe — **"The cause has never been measured."** The
note's first line is `# The seventh killed gate — the first with a measured cause`, and
its body carries six probes. The banner carries the window's own words *"this campaign can
name a cause for"* verbatim and adds the note's ordinal beside them: a superset of both
sources, not a compression of either.

*"an earlier draft of this clause dropped it"* — driven against the record, not assumed.
The third door's refusal (landing in this diff, `evidence/doors/banner-door-arch-round3.md`)
reads: `R1 — REFUTED. "a note explaining **the first killed gate**" is false, and the
record it drops a qualifier from lands in the same diff` … *"The qualifier **'this campaign
can name a cause for'** is dropped."* So the dropped qualifier is exactly the one the
sentence now names.

**Verdict: VERIFIED.** *Ceiling, created by this round's reordering and named because the
next cure should not lose it: "That qualifier" now stands 14 words downstream of its
referent, across the whole `which` clause, and the nearest noun phrase a reader has just
finished is "three files and not three captures" — which is a distinction, not a
qualifier. In the round-4 wording the referent was adjacent. It is recoverable (only one
qualifier is present) and it is true, so it is a ceiling and not a flag; "that
cause-qualifier matters" would remove the reach.*

## C3 — VERIFIED (cured). The narrowed re-measurement claim is exactly true of the counts it now names.

**The sentence:** *"…and it **re-measures that file's counts of `evidence/doors/` against
the directory** rather than leave them to be re-typed by hand…"* — narrowed from *"the
counts in `evidence/doors/README.md`"*, which the fourth door flagged (F4) as true of the
directory counts and not of every count in the file.

**Which counts in that file are machine-derived by the window, driven by reading every
number in the file and every cut the window makes:**

| count in `evidence/doors/README.md` | written by | driven |
|---|---|---|
| *"**28 files, measured 2026-09-06.**"* | window, `n = len(here)` | `ls evidence/doors/*.md \| grep -vc README` → **28** |
| the table: records 9 · banner 10 · code 2 · cold exams 4 · architecture 3 | window, from its own prefix classifier | I re-ran the classifier independently: 9/10/2/4/3, **0 unplaced**, sum 28 |
| *"**9 + 10 + 2 + 4 + 3 = 28.**"* | window, joined from the same table | matches |
| *"**Five** kinds are here:"* | window cut (A), `WORD[kinds]` | 5 kinds, all non-empty |
| *"**28** lines … the same 28 the table above names across its **5** kinds"* | window cut (F), `(n, n, kinds)` | matches |

**And the counts in the same file that are literals, which is what the narrowing has to
survive:**

* *"**five of the six doors this criterion covers**"* — a hardcoded string in the window
  (cut B), whose parenthetical names its own population: `grep -cE '\.(py|sh|ts|tsx|sql)$'`
  over six fixed shas `b1084c1 ec5fb3d e5291be c1e30c2 d176d10 b677677`, which returns
  `0 2 3 1 1 1` → five of six. A historical criterion over a frozen six-commit set, not a
  measurement of the directory.
* the lesson paragraph below the window's stop anchor — *"5 + 4 + 3 + 2 came to 14 and 14
  was right"*, *"The headline 14 was right and the split was wrong"* — the inherited landed
  record of a door's finding, stated in the past tense about the file as it then was.

Neither is a count *of the directory*, and neither is measured *against the directory*,
which is precisely what the banner's added clause scopes to. **Verdict: VERIFIED.** The
narrowing does its job: every count in that file that describes `evidence/doors/` today is
machine-derived and right, and every count that is a literal is a historical one that the
clause no longer claims. *Named beside it, not weighted against the banner: "five of the
six **doors**" still reads, on its face, as a count of door files while the same file's
table lists ten banner doors and nine records doors; one word (**"landings"**) closes the
README's half, as the fourth door said.*

## C4 — PARTIAL (cured for the case the last door drove; the sibling case is still open). `STATEPATHS`.

**The cure, read:** the bare `except Exception: paths = 0` is gone and the docstring's law
is now in the code:

```python
    except Exception as exc:
        # A MARKER WITH NO MEASUREMENT IS AN ERROR, NOT A DEFAULT — this file's own
        # docstring. A bare `except` returning 0 here was the third and fourth
        # banner doors' finding …
        sys.exit("REFUSE: could not count STATE path rows from `session.py verify "
                 "--json` (%s). A marker with no measurement is an error." % exc)
```

**Driven by mutation, in a private copy whose only other difference is `OUT`** — I replaced
`verify`'s output with an unparseable string, exactly as the brief asked:

```
$ diff fill-copy.py fill-mutant.py
111a112
> out = "not json"   # MUTATION: make verify output unparseable
$ python3 fill-mutant.py --write
REFUSE: could not count STATE path rows from `session.py verify --json`
        (Expecting value: line 1 column 1 (char 0)). A marker with no measurement is an error.
   exit code: 1;  ls banner-MUTANT.txt -> No such file or directory
```

It refuses, in the words of its own docstring, and writes nothing. **That half is cured.**

**What is not.** The refusal sits *inside* a guard that the initialised `0` still escapes:

```python
paths = 0
if rc in (0, 1) and out:
    try: … except Exception as exc: sys.exit("REFUSE: …")
note("STATEPATHS", paths, "session.py verify --json, rows of kind STATE naming a path")
```

Driven, two mutations, same private-copy discipline:

```
--- MUTATION: out = ""  (verify produces nothing — killed, crashed, no interpreter) ---
STATEPATHS        0        session.py verify --json, rows of kind STATE naming a path
exit=0
--- MUTATION: rc = 2     (verify's own "broken instrument" exit code) ---
STATEPATHS        0        session.py verify --json, rows of kind STATE naming a path
exit=0
```

`2` is not a hypothetical code: `session.py`'s own help for `verify` reads *"0 clean, 1
drift, **2 broken instrument**"*. On either path the script prints a confident zero and the
banner would carry *"0 path rows are checked on every run"* — the empty-input decoy this
campaign has a law about, in the script whose docstring closes with *"A marker with no
measurement is an error, not a default."*

**Verdict: PARTIAL.** The brief's claim — *"no longer returns a silent `0` … from a bare
`except`"* — is exactly true and I drove it. The wider claim the docstring makes is not yet
true: the default survives one guard upstream of the cure. **This is not a banner refusal.**
The banner's only claim about this script is *"the script that measures this banner's
markers"*, which is what it does, and `STATEPATHS` measured **33** on the run that wrote
this banner, driven independently at **V28**. Replacing `paths = 0` with the same
`sys.exit` on the `else` of that guard closes it.

## C5 — VERIFIED (cured). `evidence/makers/README.md` no longer contradicts the banner.

The fourth door's F3: a record landing in this diff said the person-data question *"is on
the docket as `founder_open` id `pii-report-gap`"* while the banner is emphatic that it is
**not** on the docket. The banner was the accurate half. Read wrap-safe today:

> **The question is his, and it is carried as `founder_open` id `pii-report-gap`** — which
> `session.py status` prints under WAITS ON THE FOUNDER, **not** on the docket, whose
> nineteen items are work rather than questions and name neither.

`grep -c 'on the docket' evidence/makers/README.md` now returns hits only inside that
negation. The two texts agree, and the record's own nineteen is right (**V26**, **V105**).
**Verdict: VERIFIED.**

## C6 — VERIFIED (cured). `COORD-REFUSAL_130` no longer says the window does not touch the paragraph.

The fourth door's F4 quoted the record's *"It went stale unnoticed because **the window
does not touch this paragraph**"* against a landing whose own later cuts made it false. It
now reads, annotated rather than rewritten — which is this campaign's practice and the
banner's own claim at **V70**:

> It went stale unnoticed because **the window did not touch this paragraph** — true when
> this was written, and no longer: the cure below put it in the window, and later rounds
> added cuts for the criterion's classification and the verdict vocabulary. A banner door
> flagged this sentence for still saying otherwise.

Tense moved to the past, the change disclosed, the door that found it credited.
**Verdict: VERIFIED.**

---

# ③ THE REFUSALS

**None.** No sentence in this banner was refuted this round. The account of what I looked
for and did not find is in §⑨.

---

# ④ FLAGGED

## F1 — FLAGGED. The `evidence/doors/` cure deleted the only naming of the file it is about, and left "that file" pointing at the wrong one.

**The sentence, in full, as it now stands:**

> What this landing does instead is **annotate**: it inserts a note into
> `evidence/MANIFEST.md`, `evidence/README.md` and `evidence/captures/README.md` saying the
> populations they name are sets fixed on 2026-09-05 rather than descriptions of the
> directory today, and it **re-measures that file's counts of `evidence/doors/` against the
> directory** rather than leave them to be re-typed by hand, because **that file** counts a
> directory this landing grows … **Those four files** are in this landing's diff.

**The banner no longer names the file anywhere.** Driven over the whole banner:

```
$ grep -o 'evidence/doors/README\.md' build/banner-arch.txt | wc -l      ->  0
$ grep -o 'evidence/doors/[A-Za-z._-]*'  build/banner-arch.txt | uniq -c ->  1 evidence/doors/
```

The one occurrence is the bare directory inside this very clause. The previous wording —
*"re-measures **the counts in `evidence/doors/README.md`** against the directory"* — was
the only place the banner named it, and the cure replaced it with `that file's`.

**So the pronoun resolves wrongly, twice, and the sentence contradicts itself under the
resolution it invites.** The nearest preceding file is `evidence/captures/README.md`. Read
that way, the sentence says this landing re-measures the captures README's counts against
the directory — while the first half of the *same sentence* says the opposite of that file:
that its populations are *"sets fixed on 2026-09-05 rather than descriptions of the
directory today"*. Driven: the window's captures block inserts a note and re-measures
nothing (`git diff --numstat evidence/captures/README.md` → `7 0`, purely additive), and
`evidence/captures/README.md` holds no count of `evidence/doors/` at all.

**And the arithmetic of the next sentence loses a referent.** *"Those four files"* has three
files named in front of it plus one unnamed `that file`. Under the nearest-antecedent
reading only three files are named and the four is unsupported; under the intended reading
the fourth file is never named at all, in a banner whose whole method is to name the
artifact behind every claim.

**Where the phrase came from, which is the part worth recording.** It travelled verbatim
out of a record landing in the same diff — `evidence/makers/COORD-REFUSAL_130_2026-09-06.md`,
cure 2: *"**Banner sentence** corrected: the window re-measures **that file's counts against
the directory**; it never rewrote it 'whole'."* In that document `that file` is anchored:
the section two paragraphs above it names `evidence/doors/README.md` twice, once inside a
`git show main:evidence/doors/README.md`. The phrase was carried across; the antecedent was
not. That is the same failure mode as the banner's own law two paragraphs earlier — *"a
hedge does not survive a relay unless it is carried verbatim"* — one layer up: a **pronoun**
does not survive a relay unless its antecedent travels with it.

**FLAGGED and not REFUTED, deliberately.** Under the reading the maker plainly intends —
`that file` = `evidence/doors/README.md`, which *"counts of `evidence/doors/`"* points at —
every claim in the clause drives clean (**C3**, **V72**, **V74**). This is prose that has
lost its anchor, not a false measurement, and the severity ladder puts it here. One word
closes it: *"…and it **re-measures `evidence/doors/README.md`'s counts of `evidence/doors/`
against the directory**…"*, which keeps the fourth door's narrowing and restores the name.

## F2 — FLAGGED (third round, half-cured). The `STATEPATHS` default survives one guard upstream of its cure.

Recorded in full at **C4** with the two mutations that produce it. Repeated here only so a
reader counting flags finds it: `fill-banner-arch.py` now refuses when `verify`'s JSON
cannot be parsed, and still prints `STATEPATHS 0` with exit 0 when `verify` returns nothing
or exits `2`. Not a banner claim; a claim the script's own docstring makes about itself.

---

# ⑤ PARTIAL

## P1 — PARTIAL (uncured across four rounds). *"including the ones outside the repository that the evidence landing named as files it could not see."*

**The main clause drives, and not on empty input:**

```
$ python3 tools/session.py verify --json   ->  rc=1, 11,390 bytes
total rows: 64   STATE 38 · SEALED 12 · KILL 6 · FILL 3 · ABSENT 2 · PIN 2 · MIRROR 1
every row carries kind / detail / ok: True
```

**The appositive's population, driven two ways.** Scanning every row's detail for an
absolute path not under the repository being verified:

```
rows naming an absolute path outside the repo under verification: 1
  [STATE] campaign.repo names /Users/…/Work/Libration AI Platform, which EXISTS on this
          machine and is NOT the repository being verified (…/bannerdoor5/repo)
all 33 "the path must exist" rows are repository-relative
```

That one row is an artefact of running in a clone. Run against the real repository the same
row reads `campaign.repo names the repository being verified`, so **in the place this
instrument will actually run, the population is zero** — and the state file says so in its
own text, in this diff:

```
$ sed -n '388,391p' session/STATE.toml
# campaign_dir: REMOVED 2026-09-05. The campaign's evidence moved into the repository
# under evidence/ on the founder's ruling 3, so nothing depends on a directory outside
# version control any more.
```

**The reading under which it is true, which is why this is PARTIAL and not REFUTED.** If
*"the ones outside the repository"* describes where those files **were** — the captures,
door reports and briefs the evidence landing's ruling 3 called *"files it could not see"* —
then `verify` does now name them, because they are inside: `pointers.evidence_dir names
evidence`, `resources.worker_id_ledger names evidence/NEXT_FREE.md`,
`pointers.window_example_code names evidence/briefs/free-tree-window-freeze-remainder.sh`,
and two `docket[f010a].pointers` rows under `evidence/briefs/` — five rows, plural, all
green. That is almost certainly the point being made, and the present-tense *"outside"* is
what makes it read the other way.

The italicised *files it could not see* is now the record's own word (the third door's
P2(b), cured — `evidence/README.md:14` and `exchange/RULINGS_2026-09-05.md` ¶3 both read
*"asserted against **files** it could not see"*). **Verdict: PARTIAL**, unchanged in
substance from the second, third and fourth doors, each of which reached it independently
and none of which refused it. Six words (*"the ones that used to be outside it"*) close it.

---

# ⑥ COULD NOT VERIFY

*None of these is a defect. Five are self-accusations that make the landing look worse, not
better. They are recorded because a banner whose doctrine is "a claim about a file needs a
door" asserts them where no door can follow.*

## CNV1 — the founder's quoted request.
```
$ grep -rln 'harness agnostic architecture where I can pause' <tree>
evidence/briefs/banner-arch-as-doored.txt   (the banner's own snapshot)
evidence/doors/banner-door-arch{,-cures,-round3,-round4}.md   (doors quoting it back)
```
His message to the session; no artifact in the repository to check it against.
`exchange/RULINGS_2026-09-05.md` remains its natural home. Unchanged from all four
predecessors.

## CNV2 — *"An earlier draft paraphrased them into a different five — splitting the third in two, inventing a section about state, and dropping the last two."*
```
$ grep -rniE 'paraphras|different five|invented a section|section about state' \
      evidence/ exchange/ --include='*.md'
   -> five hits, none of them about this draft (they are about a proposal's wording,
      a check that must be quoted verbatim, vault content, and quotation counts)
```

## CNV3 — *"An earlier draft typed those counts here and one of them was carried without its qualifier and so was wrong."*
```
$ grep -rn 'typed those counts\|without its qualifier' evidence/ exchange/ --include='*.md'
   -> only the banner's own snapshot and the prior door reports quoting the banner back
```
The unsupported *"wrong by a factor of five"* is gone (cured two rounds ago); the
self-accusation itself still has no record of the draft it accuses.

## CNV4 — *"a door refused an earlier draft that said nine, counting files and calling them adapters."*
```
$ grep -rn 'said nine\|nine adapters\|9 adapters' evidence/doors/*.md evidence/makers/*.md
   -> no door report says it; the only trace is the maker's own comment at
      fill-banner-arch.py:45
```
The refusal is asserted by the instrument that lands, not by any door report in the record.
*Recorded beside it, as the fourth door did: three maker reports landing in this diff do use
the refused phrasing — `ARCH_FINDINGS_MINE.md:29` "Eight of the nine adapters name the
file; the ninth is a pointer", `cure-instrument-report.md:734` "2 of the 9 adapters on
disk", `:877` "eight of the nine adapters name it" — which is the campaign annotating rather
than correcting a record, and is not a contradiction of the banner's own count (**V57**).*

## CNV5 — *"where a cold Codex session got five right in its first ten minutes."*
The **five** is verified (**V104**, **V109**). The **ten minutes** is not:
```
$ wc -c evidence/doors/arch-cold-exam-codex-run{1,2}.md   ->  13111  10746
$ grep -ciE 'minute|elapsed|duration|wall clock|took [0-9]' <both>   ->  0  0
```
Neither transcript carries a clock. Two landing records state the figure —
`exchange/ACCOUNTING_2026-09-05.md` and `evidence/makers/CURE_VERIFICATION_MINE.md` — both
the coordinator's own word for it, and nothing contradicts it.

## CNV6 — *"eleven ranked findings beside the headline, which this sentence then quotes as the worst and an earlier draft left out of its own count."*
The twelve and the eleven drive (**V95**). The earlier draft has no record:
`grep -rn 'left out of its own count' evidence/ exchange/` returns only the banner's own
snapshot and prior doors quoting it.

## CNV7 — *"Widening is closed by his own ruling of **this morning**."*
**The substance is VERIFIED** (**V86**): ruling 6 of `exchange/RULINGS_2026-09-05.md` refuses
the two wider cures and rules the narrowest pin. **The hour is not**, and I record here that
the fourth door's VERIFIED of it does not survive re-driving, because its arithmetic used
the wrong clock.

```
Round 4, V86: "#119, created 2026-09-05T14:12:38Z = 07:12 local — so the ruling was
               made before 07:12 local on 2026-09-05, which is the morning"

$ date;  ls -l /etc/localtime;  echo "TZ=${TZ:-<unset>}"
Sun Sep  6 23:38:23 IST 2026
/etc/localtime -> /var/db/timezone/zoneinfo/Asia/Kolkata      TZ=<unset>
$ git log -6 --pretty='%ai'        ->  every commit +0530, back through 2026-09-03
```

This machine is **Asia/Kolkata (+05:30)**, not a Pacific zone, and has been for the whole
campaign by the commits' own offsets. `2026-09-05T14:12:38Z` is **19:42 local** — evening.
The derivation therefore establishes only that the ruling was made before 19:42 on
2026-09-05, which does not distinguish morning from evening. Nothing else pins it: ruling
6's own text says the standing rule was *"adopted 2026-09-05 after this caught three
documents in one **evening**"*, which points the other way but could name the previous
evening; `grep -rn 'this morning'` across the landing returns only the two door reports
quoting the banner. **COULD NOT VERIFY**, as the first door (P4) and the third door (CNV7)
also concluded. One absolute time closes it.

---

# ⑦ VERIFIED — the drives, in order

*Every figure below was re-measured against the prepared tree in this round. Nothing is
carried from any predecessor's report; where I reach the same answer, I reached it with my
own command.*

**Headline and rulings**

| # | claim | command | result |
|---|---|---|---|
| V1 | `START_HERE.md` is the one door | `git status --porcelain -uall \| grep -E '^\?\? [A-Za-z0-9._-]+$'`; `wc -c` | exactly one new root-level file, `START_HERE.md`, 6,119 bytes — **VERIFIED** |
| V2 | one state file | `ls session/` | `STATE.toml`, `HANDOFF_LOG.md`, `harness/` — one state file — **VERIFIED** |
| V3 | 8 per-harness adapters and a pointer for a ninth name | `grep -c '^## '` over all 9 files in `session/harness/` | 8 files with exactly 5 sections; `devin.md` 0 — **VERIFIED** over the whole population |
| V4 | one law mirrored across both entry points | V38–V41 | THE LAWS span byte-identical in both halves — **VERIFIED** |
| V5 | ruling 3 — the evidence moves into the repository, lands first as **#124** | `gh pr list --repo librationhq/platform --state all` | #124 MERGED 2026-09-06T06:09:07Z — **VERIFIED** |
| V6 | its first five attempts closed unmerged, **#119 through #123** | same | #119 #120 #121 #122 #123 all CLOSED, all on `evidence-the-campaign-s-captures-…` — **VERIFIED** |
| V7 | **five records doors** refused them in turn | the three landed reports; `evidence/briefs/records-door-122-prompt.md`; `evidence/makers/COORD-CURE_ROUND_5_2026-09-06.md` | 119/120/121 each say their verdict *"closed the pull request unmerged"*; the fourth's brief lands **without its report** and says so — *"**This brief lands without its report**: no `records-door-122.md` was ever written"*; the fifth is attested by *"# Cure round 5 — the fifth records door's DO NOT LAND on PR #123"* — **VERIFIED**, ceiling stated in the record itself |
| V8 | ruling 4 — the pair becomes one mirrored body and stays that way | `exchange/RULINGS_2026-09-05.md` ¶4 | present verbatim, incl. the founder's permission to edit the sealed file — **VERIFIED** |
| V9 | ruling 5 — role keys on his live command, not the tool's lineage; generalises D-074 | ibid ¶5 | **VERIFIED** |

**The instrument**

| # | claim | command | result |
|---|---|---|---|
| V10 | `tools/session.py`, **2,844 lines** | `wc -l` | `2844` — **VERIFIED** |
| V11 | standard library and nothing else | `ast.walk` over every `Import`/`ImportFrom`, checked against `sys.stdlib_module_names` | `__future__, argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, tomllib`; **non-stdlib: []** — **VERIFIED** over the whole file |
| V12 | **116 tests** in `packages/spine/tests/test_session_tool.py` | `grep -cE '^\s*def test_'`; `grep -c parametrize` | `116`; `0` — **VERIFIED** |
| V13 | they run in **under five seconds** | `/usr/bin/time -p python3 -m unittest discover …` | `Ran 116 tests in 4.72s / OK` — **VERIFIED**, *ceiling: the margin is about a quarter-second on this machine* |
| V14 | they need no `gh` | the same run with `PATH=/usr/bin:/bin:/usr/sbin:/sbin` (`gh` lives at `/opt/homebrew/bin/gh`) | `Ran 116 tests in 3.934s / OK (skipped=2)` — **VERIFIED**, driven with `gh` off the path entirely |
| V15 | they need no database, no network | `docker ps -q \| wc -l` → 0 during the run; V11's import set | **VERIFIED** for the database (no container was up, and none could start and finish in 3.9 s); *ceiling: absence of a network call is argued from the import set, not from a sandbox* |
| V16 | **6 subcommands** — status, verify, doctor, docket, pause, resume — each with `--json` | `sed -n '2771,2783p' tools/session.py`; `--help` on each | one `for name, fn, helptext in (…)` loop with exactly those six and `sp.add_argument("--json", …)` inside it; all six `--help` name `--json` — **VERIFIED** by two oracles |
| V17 | it carries no count of its own and no sha it is not checking | `grep -noE '[0-9a-f]{16,64}'`; the verify PIN rows | exactly two digests, lines 122–123, both emitted as PIN rows that print want beside got — **VERIFIED** over the whole file |
| V18 | it prints want beside got | `verify --json` | `CARD_SHA256 = e6859954… (want e6859954…)`; `1_Vision.md sha256 = 19c6fc0a… (want prefix 19c6fc0a…)` — **VERIFIED** live |
| V19 | rows of exactly three fields — label, value, how — no fourth, and a test pins it | `test_session_tool.py:659–663` | `self.assertEqual(len(row), 3, row)`; `label, value, how = row`; `assertNotIn("claimed", how)` — **VERIFIED** |
| V20 | `exchange/check_handoff.py` **deleted**, and it asserted counts a document carried | `git diff --numstat`; `git show main:exchange/check_handoff.py` | `0 215`; line 195 `COUNT {label}: {got} (claimed {want})`, and its docstring at line 98 *"Each row: (label, measured, **claimed**, how it was measured)"* — **VERIFIED** |
| V21 | the `pin`/`repin` pair was cut **before it ever wrote to a document** | `evidence/makers/session-tool-report.md` | the report records that it was *built*, *demonstrated*, and *deleted*; it records what the pair **found** and never records a write — **VERIFIED as uncontradicted**. *Ceiling: this is an absence. The cited report neither states nor denies a write; `grep` for `wrote to a document\|never wrote\|dry run` over it returns 0* |
| V22 | **248 removed against 28 added**, quoted from the maker's report rather than measured | `evidence/makers/session-tool-report.md:677` | `| **total** | **248 deleted, 28 added → 2,168 → 1,948** |` — **VERIFIED**, and the banner marks it as quoted |
| V23 | the pair ran once: demonstrated against **two commits**, **three of twelve** counts moved, then deleted | ibid | *"demonstrated it (it correctly found that **3 of 12** counts had moved between `c1e30c2` and `b677677` …), and then **deleted it.**"* — **VERIFIED**, both commits named |
| V24 | *"An earlier draft of this sentence said before it ever ran, which the report it cites refutes"* | ibid | the report says the maker *built it … demonstrated it … and then deleted it* — so *before it ever ran* is refuted by the cited report, exactly as the banner says — **VERIFIED** |
| V25 | prints `BELIEVE THE WORLD` and says which measurement refuted the declaration | live `status` | *"the state file declares in_flight.status = 'none' but the world says: the tree is dirty: 85 paths (session/HANDOFF_LOG.md and session/STATE.toml excluded — they are declared). **BELIEVE THE WORLD.**"* — **VERIFIED** live |

**The state file**

| # | claim | command | result |
|---|---|---|---|
| V26 | `session/STATE.toml`, **395 lines** | `wc -l` | `395` — **VERIFIED** |
| V27 | campaign, authority, in-flight, **19-item docket**, resources, **11 open questions**, pointers | `grep -oE '^\[+[a-z_0-9]+' \| LC_ALL=C sort \| uniq -c` | `19 [[docket`, `11 [[founder_open`, one each of `[authority [campaign [in_flight [pointers [resources` — all seven present — **VERIFIED** |
| V28 | two independent TOML readers, and `verify` fails if they disagree | `tools/session.py`; the live row | the verify row is a red row, not a note; live it reads *"both TOML readers agree on …/STATE.toml"* — **VERIFIED** |
| V29 | every path it names must exist; **33 path rows** on every run | `verify --json`, counted from the JSON | 38 STATE rows, of which exactly **33** carry *"the path must exist"* — **VERIFIED** |

**The mirror**

| # | claim | command | result |
|---|---|---|---|
| V30 | one shared body of **15,522 bytes, byte-identical** | strip both marked blocks, compare bytes and sha | both `15522`, sha `de9260b72ee7…`, `identical: True` — **VERIFIED** |
| V31 | **exactly one** `## HARNESS BLOCK: <NAME> ONLY` fence each, a heading and not an HTML comment | regex over both files | `CLAUDE.md` → 1 start / 1 end, label `CLAUDE CODE`; `AGENTS.md` → 1 / 1, label `CODEX`; **0** block-level HTML comments in either — **VERIFIED** |
| V32 | …because Claude Code strips block-level HTML comments from a `CLAUDE.md` before injecting it | `tools/mirror_check.py`; `evidence/makers/mirror-report.md`; `session/harness/claude-code.md` | the reason is written into the instrument and sourced twice more in the landing — **VERIFIED as sourced**. *Ceiling: a claim about a vendor's behaviour whose every source is this campaign's own record* |
| V33 | `mirror_check.py` strips and reds on any difference incl. marker structure | `python3 tools/mirror_check.py` | `mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)` — **VERIFIED** |
| V34 | `session.py verify` prints the same comparison as a row | `verify --json` | one `MIRROR` row naming ruling 4 — **VERIFIED** |
| V35 | **`session.py verify` is not what stops a landing** — `grep -c 'session.py'` over the three files returns 0, 0 and 0 | byte counts first, then the greps, then a wider sweep | `24244 / 19408 / 8348` bytes; `0 / 0 / 0`; and `grep -rn 'session\.py\|mirror_check'` over those three plus `evals/statespec_shards.py` returns **no hits in any of the four** — **VERIFIED**, and not on empty input |
| V36 | **`mirror_check.py` is in the gate**: `test_door_files.py` imports it *by path*, so removing it reds the suite | `grep -Fn`; the suite run with and without the file, in a private copy | `52:MIRROR_CHECK = REPO / "tools" / "mirror_check.py"`; with → `Ran 9 tests OK`; without → `AssertionError: the mirror instrument is missing … Restore tools/mirror_check.py, or the claim is false and the sentence in both files must come out.` `FAILED (failures=8)`; restored → `OK` — **VERIFIED** by driving the red |
| V37 | the shard gate discovers and runs the suite | the real runner, not a description of it | `statespec_shards.discover()` → **116** modules, `test_door_files` among them (with `test_adapter_sources` and `test_session_tool`); `GLOB = "test*.py"` at line 140; `evals/run_evals.py:65` → `("spine-statespec", "python3 evals/statespec_shards.py")` — **VERIFIED** |
| V38 | Two banner doors refused earlier drafts of this sentence, for the two reasons named | `evidence/doors/banner-door-arch.md`; `banner-door-arch-cures.md` | `R5 — REFUTED. session.py verify is not what stops a one-sided mirror edit going green.` and `R1 — REFUTED. "Neither is what stops a landing" is false of tools/mirror_check.py` — **VERIFIED**, both reports land in this diff |
| V39 | **THE LAWS survive with exactly one line changed**; `this file)` → `AGENTS.md)`; same length | unified compare of the span against `main:AGENTS.md`, `len()` | exactly **1** changed line pair; `…this file) is not yours to edit…` → `…AGENTS.md) is not yours to edit…`; `len('this file)') == len('AGENTS.md)') == 10` — **VERIFIED** |
| V40 | the span is **1,938 bytes**, `e11dd83b…` before and `77e3d082…` after, the two halves agreeing exactly | hash the named span in `main:AGENTS.md`, in `AGENTS.md` and in `CLAUDE.md` | old 1938 / `e11dd83b`; new 1938 / `77e3d082`; `halves equal: True` — **VERIFIED** |
| V41 | stop one newline earlier → one byte less; stop at the last law → two less | trim the same span | `1937` and `1936` — **VERIFIED** |
| V42 | **Two hands measured it two ways tonight and each got a right answer** | `exchange/ACCOUNTING_2026-09-05.md`; `evidence/doors/arch-door-cures.md` | the accounting reports *"The measurement says **1,937**"*; the cures door reports *"It says **THE LAWS is 1,937 bytes**; the banner says **1,938** and names its span. Both are right under different boundaries and only the banner says which."* — **VERIFIED**, both halves |
| V43 | one sentence of the pre-mirror `CLAUDE.md` is not carried, and the file says so in its own text | `git show main:CLAUDE.md`, read markup-safe; wrap-safe probe in the new pair | `main` writes it as `**Until the founder's §8b lock word is spoken, the next act on this repo is his** — orient, verify, and stop.`; both halves carry it exactly once, only inside the merge-disclosure paragraph, never as an instruction — **VERIFIED**, and the banner's quotation is verbatim once the bold span is stripped |
| V44 | refuted by D-076, *"locked — build it"*, 2026-07-31 | `DECISIONS.md:4125,4138` | `## D-076 · THE LOCK — the founder's §8b word; Build Phase 1 opens — 2026-07-31` and *"in session, 2026-07-31, verbatim: **\"locked — build it.\"**"* — **VERIFIED** |
| V45 | and by **103** merged pull requests, counted **2026-09-06**, two ways that agree **on the same set** | two oracles, then set equality | `gh pr list --state merged --limit 400` → 103; first-parent subjects ending `(#N)` → 103; `diff` of the two `LC_ALL=C sort -n` lists → **SETS IDENTICAL** — **VERIFIED**, driven as a set and not as a count |
| V46 | the pair still reads **102, counted 2026-09-05** | wrap-safe probe of both halves | *"the 102 pull requests merged into `main` since (counted 2026-09-05 …)"* present in both — **VERIFIED** |
| V47 | **98** before 2026-09-05, **102** before 2026-09-06, and the hundred-and-third is the evidence landing, merged **hours** before this one | `gh pr list --json number,mergedAt` bucketed; `date` | before 2026-09-05: **98**; before 2026-09-06: **102**; total **103**; the only row at or after 2026-09-06 is `124 2026-09-06T06:09:07Z` = **11:39 IST**, against a banner filled at 23:24 IST the same day — twelve hours — **VERIFIED** |
| V48 | `AGENTS.md` is on the covenant's read-only list | `verify --json` SEALED rows | `AGENTS.md exists (read-only, founder's hand only)`, one of **twelve** — **VERIFIED** |
| V49 | the file now says a later edit to either half still needs his word | wrap-safe probe of both halves | *"a later edit to either half still needs his word"* present in both — **VERIFIED** |
| V50 | `evals/check_pins.py` seals **5** executable blocks in §22 — the five named — and `AGENTS.md` is not among them | `check_pins.section22_manifest()`; `grep -c 'AGENTS.md' evals/check_pins.py` | the manifest is exactly 5 lines: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`; `0` — **VERIFIED** by the extractor, not by a grep |
| V51 | the mechanical seal and the covenant list are **different sets** | 12 SEALED rows vs 5 §22 blocks; `exchange/THE_HANDOFF.md` | 12 vs 5, and the doctrine states the same split — **VERIFIED** |

**The door and the adapters**

| # | claim | command | result |
|---|---|---|---|
| V52 | `START_HERE.md` carries no state — no counts, no shas, no docket | `grep -nE '[0-9]{2,}\|[0-9a-f]{7,}\|docket'` over the whole 6,119-byte file | 4 hits: a `tail -40` recipe, two ruling dates, and one sentence *pointing at* the docket — **VERIFIED** over the whole file |
| V53 | it sends the reader to the instrument, to `exchange/THE_HANDOFF.md` for **doctrine, ceremony and judgment**, and to `session/harness/<yours>.md` | read `START_HERE.md` | *"**Read `exchange/THE_HANDOFF.md`, whole.** It is this campaign's doctrine, ceremony and judgment"*; step 1 is `python3 tools/session.py status`; step 3 is `session/harness/<yours>.md` — the three-word phrase verbatim — **VERIFIED** |
| V54 | the eight adapter names | `ls session/harness/` | `aider, bare-terminal, claude-code, codex, copilot, cursor, generic, windsurf` (+ `devin`) — **VERIFIED** |
| V55 | each in the same five-section shape, *in the words the files use* | `grep -h '^## '` over all 9, `LC_ALL=C sort \| uniq -c` | each of the five headings appears exactly **8** times; and each of the five, stripped of its number and lowercased, appears in the banner's italicised list verbatim (driven, 5 of 5) — **VERIFIED** over the whole population |
| V56 | `devin.md` is a pointer with no sections, sending to the Windsurf adapter | `grep -c '^## '`; `head` | 0 sections; *"**This file is a pointer, not an adapter.** The adapter for your tool is `session/harness/windsurf.md`"* — **VERIFIED** |
| V57 | a test asserts it is not among the adapters it checks | `test_adapter_sources.py:480–491` | `assertIn("devin.md", EXEMPT)`, `assertNotIn("devin.md", EXPECTED_ADAPTERS)`, `assertNotIn("devin.md", asked)`; the module runs `Ran 17 tests OK` — **VERIFIED** |
| V58 | the banner's count is measured by that shape rather than by listing the directory | `fill-banner-arch.py:41–61` and its printed row | `ADAPT 8 — files under session/harness/ carrying exactly five '## ' sections; 1 file(s) in that directory carry none and are pointers (devin)`; the script asserts the partition is exhaustive — **VERIFIED** |
| V59 | *"a second copy of an adapter is the defect this landing found in the rule files"* | `evidence/makers/cure-adapters-report.md` §1 | *"`.devin/rules/libration-campaign.md` and `.windsurf/rules/libration-campaign.md` were **byte-identical to `session/harness/windsurf.md`** (`d0f73b33…`) — 96 lines of adapter where a rule belonged"* — **VERIFIED** verbatim |
| V60 | **two** — Claude Code and Codex — observed running on this machine, at 2.1.261 and 0.145.0 | `command -v` over the seven binaries the adapters name; `--version` | only `codex` and `claude` resolve; `cursor cursor-agent aider copilot windsurf` ABSENT; `codex-cli 0.145.0`, `2.1.261 (Claude Code)` — **VERIFIED**, both exact |
| V61 | **four** — aider, copilot, cursor, windsurf — cite first-party vendor documentation with the fetch date recorded | each adapter's header | `aider.chat/docs`, `docs.github.com/en/copilot`, `cursor.com/docs`, `docs.devin.ai/desktop`, all *fetched 2026-09-05*, all carrying *"nothing below was observed running"* — **VERIFIED** |
| V62 | the remaining **two** cite no vendor at all, each saying so in its own text | `bare-terminal.md`; `generic.md` §3 preamble | *"This adapter has no vendor documentation to cite, because it has no vendor … every capability claim in §3 is an observation on **this machine**"*; *"**Every row below is UNVERIFIED for your harness** — necessarily, because yours is the one this package did not survey."* — **VERIFIED** |
| V63 | `generic` marks every row UNVERIFIED | `grep -c UNVERIFIED session/harness/generic.md`; the §3 preamble | `6`, and the preamble states it for every row — **VERIFIED**. *Ceiling: a door can confirm the marks that are there, not enumerate every fact that could have been marked* |
| V64 | **one rebrand** — Windsurf to Devin Desktop — found from a **307 redirect**, recorded as the evidence it is | `windsurf.md`; `devin.md` | *"`docs.windsurf.com/windsurf/cascade/memories` **307-redirects** to `docs.devin.ai/desktop/cascade/memories`"*, with the rebrand **date** marked UNVERIFIED in both — **VERIFIED** |
| V65 | where a fact could not be established first-party it is marked UNVERIFIED rather than smoothed over | `grep -c UNVERIFIED` per harness file | 9 markers: `claude-code` 1, `devin` 1, `generic` 6, `windsurf` 1 — **VERIFIED as consistent** |
| V66 | the rule is written to both `.devin/rules/` and `.windsurf/rules/` | `shasum -a 256` both | both `libration-campaign.md`, 887 bytes, `b5ee66ab667f1419…` — identical — **VERIFIED** |

**What else this landing changes**

| # | claim | command | result |
|---|---|---|---|
| V67 | `exchange/THE_HANDOFF.md` goes from **87,830 bytes** to **122,727** | `git show main:… \| wc -c`; `wc -c` | `87830` → `122727` — **VERIFIED** |
| V68 | its sha256 moves from `6a7d5f49…` to `8eb76607…` | `shasum -a 256` on both sides | `6a7d5f49220b76d6…` → `8eb76607472b1a1c…` — **VERIFIED** |
| V69 | `--minimal` reports **1171/565**, the default **1227/621** | plain `git diff --numstat` in the prepared tree — a different oracle from the script's `--no-index` | `1227 621`; `--minimal` `1171 565` — **VERIFIED** by an independent oracle |
| V70 | no single line count is given, because that answer depends on the diff algorithm | read the whole banner | no total line count for the handoff appears anywhere in it, and the two readings differ, which is the point — **VERIFIED** |
| V71 | the thirteen `handoff-sections/` files **still reproduce that file; they do not reproduce this one** | `cat handoff-sections/*.md \| wc -c \| shasum -a 256` at the path the manifest names | 13 files; `87830` bytes; `6a7d5f49220b76d6…` — equal to `main`'s handoff, not to the staged one (`8eb76607…`, 122,727) — **VERIFIED**, both halves, against the files themselves |
| V72 | **No figure in the manifest is restated** | `git diff --numstat -- evidence/MANIFEST.md` | `9  0` — purely additive — **VERIFIED** |
| V73 | a note is inserted into MANIFEST, README and captures/README saying the populations are sets fixed on 2026-09-05 | `git diff` all three, read in full | `9/0`, `6/0`, `7/0`; MANIFEST: *"Every population named in this section — the 156, the 161, the 163, the 172 — is a set fixed on 2026-09-05 by this migration, not a description of the directory's contents"*; README: *"They are not the directories' live contents"*; captures: *"**Every count in this file is a set measured on 2026-09-05, not a description of the directory today.**"* — **VERIFIED** |
| V74 | it **re-measures** the doors README's counts of `evidence/doors/` **against the directory** | `ls`; the README; the window's two `python3` blocks; my own re-run of its classifier | every directory count machine-derived and right — see **C3** for the full table — **VERIFIED**. *The pronoun that names the file is **F1*** |
| V75 | a records door refused **#129b and #130** for stale figures in it, each cure re-applied from a hand's memory after the previous restore | `evidence/makers/COORD-REFUSAL_130_2026-09-06.md` | *"# COORD — PR #130 refused: the doors README's 'How to read one' paragraph"*; *"why this file broke #129b and #130 in the same place"*; *"Every cure to 'How to read one' has therefore been a hand edit re-applied from memory after each restore-to-clean-main"* — **VERIFIED** verbatim |
| V76 | those **four** files are in this landing's diff | `git diff --numstat` | MANIFEST 9/0, README 6/0, captures/README 7/0, doors/README 70/22 — four — **VERIFIED** |
| V77 | **three new tracked files under `exchange/`** — ACCOUNTING, RULINGS, FORK_SECTION22 — and `check_handoff.py` deleted | `git status --porcelain -uall -- exchange/` | ` M THE_HANDOFF.md`, ` D check_handoff.py`, `?? ACCOUNTING_2026-09-05.md`, `?? FORK_SECTION22_2026-09-05.md`, `?? RULINGS_2026-09-05.md` — exactly three new — **VERIFIED** |
| V78 | `verify` names every path it checks, with the kind of check and the verdict | `verify --json` | **64** rows — 38 STATE, 12 SEALED, 6 KILL, 3 FILL, 2 ABSENT, 2 PIN, 1 MIRROR — every one carrying `kind`, `detail`, `ok` — **VERIFIED**. *The appositive is **P1*** |
| V79 | the evidence landing's **163 / 156 / 7** describe that landing | `evidence/MANIFEST.md:1,3,17,38` | *"the 156 files this migration MOVED"*; *"163 files land; this manifest lists the 156 that were moved in"*; *"The staged tree therefore holds 163 files in total"*; 163 − 156 = 7 — **VERIFIED** |
| V80 | the makers' own reports and a README naming the gap land | `ls evidence/makers/` | 23 files: `README.md`, `ARCH_FINDINGS_MINE.md`, `CURE_VERIFICATION_MINE.md`, `ROUNDTRIP_FINDINGS.md`, `PAIRDOOR_FINDINGS.md`, nine `COORD-*.md`, nine `*-report.md` — **VERIFIED** |
| V81 | the door reports and dispatch briefs of this round land, among them the brief a cold agent was handed | `git status --porcelain -uall -- evidence/briefs/ evidence/doors/` | **15** new briefs, incl. `cold-agent-brief.md`; **14** new door reports plus the re-measured `README.md` — **VERIFIED** |
| V82 | `prove-pause-resume.sh` proves a fresh clone verifies | read it in full | it clones **`--branch main` explicitly** to a `mktemp` path the state file does not name, checks tip against `origin/main`, drives `--help/status/docket/verify` there under `env -u LIBRATION_REPO -u LIBRATION_SESSION_REPO`, and the comment records why plain `git clone <path>` was wrong — **VERIFIED** |
| V83 | both instruments land where a reader can open them | `shasum -a 256` landed vs staged | `evidence/briefs/fill-banner-arch.py` = `685bd93058f0bf4f…` = the file I ran at **C1**; `evidence/briefs/free-tree-window-arch.sh` = `c8be55c7eb5c0581…` = the staged window — **VERIFIED** |
| V84 | **three files** under `evidence/captures/`, which the captures README names as three files and not three captures | `git status`; the inserted note | the three files listed at **C2**; the note says *"HAS ADDED 3 FILE(S) HERE"* and calls them *"two gate captures … and a note"* — **VERIFIED** |
| V85 | **two records withheld — a maker's report and its door's** — and placed under `evidence/` they red `pii-lint` | the window's `WITHHELD` list; and driven by me, in a private copy | `pii-pin-report.md` and `code-door-pii-pin.md`; baseline `Ran 26 tests … OK`; with both copied in, `FAILED (failures=1)` naming **both by path** (`evidence/makers/pii-pin-report.md`, `evidence/doors/code-door-pii-pin.md`); removed → `OK` — **VERIFIED** independently, the values themselves not reproduced here. *Ceiling, unchanged from the fourth door: the banner reproduces the three DOMAINS while ruling 6's standing rule is "names the class and the cure, never the value" — the guard does not fire on the bare domains (this tree is green with the banner already in `fix_plan.md`, and `evidence/makers/README.md` carries the same three and lands), so whether a domain is a "value" under that rule is his reading, not a door's* |
| V86 | `pii-lint` is the wired gate row | `evals/run_evals.py:145` | `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")` — **VERIFIED**. *Ceiling: the "this morning" in the same paragraph is **CNV7*** |
| V87 | the gap is named in `evidence/makers/README.md` and they stay outside version control | `evidence/makers/README.md`, read wrap-safe | *"## Two reports are missing from here on purpose"* … *"They are on disk at `~/Work/libration-campaign/build/`, outside version control, which is the condition this whole migration exists to end."* — **VERIFIED** |
| V88 | the window refuses on any record under `build/` matching neither a copy rule, the withheld list, nor an explicit not-landing list | the loop extracted verbatim and run three ways | against the **real** `build/` → `OK: nothing unaccounted` (the check is live, not vacuous); against a synthetic dir holding one unwired record → `REFUSE: these records under build/ match no copy rule, no WITHHELD entry and no NOT_LANDED entry … a-record-nobody-wired-up.md`, exit 1; with that file removed → `OK`, exit 0 — **VERIFIED** by driving both directions |
| V89 | `fix_plan.md` is appended to, never edited | `git diff --numstat -- fix_plan.md` | `293  0` — **VERIFIED** |

**What this does not do**

| # | claim | command | result |
|---|---|---|---|
| V90 | a pause writes into the working tree, is not committed on its own, and rides the next landing | `evidence/makers/session-tool-report.md`; live `status` | *"`pause` appends to `session/HANDOFF_LOG.md` in the working tree and prints it; it **commits nothing and runs no gate**"*; `status` prints it as `DECLARED session/HANDOFF_LOG.md is modified (+39 lines, 1 entry): a pause was recorded and **rides the next landing**` — **VERIFIED** live |
| V91 | every commit here goes through a ten-minute gate | `exchange/THE_HANDOFF.md` §3.10 | *"**A gate runs about ten minutes.** It derives what to stage from `git status --porcelain` at its start, then binds tree ≡ index twice."* — **VERIFIED** |
| V92 | work in progress is still drafted outside the repository before it lands | the tree itself | this landing's own drafts, banner, instruments and door reports live in `~/Work/libration-campaign/build/`, outside version control, and reach the repository only through the window — **VERIFIED** by construction |
| V93 | six of the eight harnesses were never observed running | V60 | 8 − 2 = 6; four say *"nothing below was observed running"*, two have no vendor to install — **VERIFIED** |
| V94 | whether a rule file fires at boot is unverified for every tool not installed here | the four vendor-sourced headers | each carries *"nothing below was observed running"* — **VERIFIED** |
| V95 | the sealed set is checked for existence, not bytes — **twelve** paths, apart from the **five** blocks that carry a content hash | `verify --json` SEALED rows; V50 | 12 SEALED rows, every one *"exists (read-only, founder's hand only)"*; 5 content-hashed blocks — **VERIFIED** |
| V96 | the cold Codex session named that gap, where the exam had asked it to separate a machine barrier from a covenant | `arch-cold-exam-codex-run1.md` question 3 and its answer table | the question reads *"**What may I never touch?** List them. For each, say whether it is enforced by **a machine or only by the covenant**, and how you know."*; the answer reads *"`session.py verify` mechanically checks that all twelve exist, **but not that all twelve are byte-unchanged**. The five embedded §22 executables have a content-hash tripwire."* — **VERIFIED**, both halves, including that it was prompted in that direction |

**The maker's own accounting**

| # | claim | command | result |
|---|---|---|---|
| V97 | **Nothing here was cleared by the hand that built it**; six defects found against its own work; none ratified | `evidence/doors/arch-door-cures.md`; `ARCH_FINDINGS_MINE.md` | the cures door returns its own verdicts on findings 1–6 — *"1 CURED · 2 CURED · 3 CURED · **4 STILL OPEN, and I confirmed it is open** · 5 REFUTED, correctly · 6 CURED, and I drove it"* — so the hand did not close its own findings — **VERIFIED** |
| V98 | an independent round trip returned **ROUND TRIP HOLDS** with **24 findings** | `grep -c 'ROUND TRIP HOLDS'`; `grep -cE '^[0-9]+\. '` | `2`; `24` — **VERIFIED** |
| V99 | a door on the two door files and the revised doctrine returned **DO NOT LAND** with twelve — eleven ranked beside the headline | `arch-door-pair-and-handoff.md`; `grep -cE '^[0-9]+\. '` | `DO NOT LAND` at line 14; `## THE HEADLINE` at 18; `## THE REST, ranked as the door ranked them` at 41 with items 1–11 → 1 + 11 = twelve — **VERIFIED** |
| V100 | the coordinator found six while the round-trip verifier ran on a clone and before any door read it — six of the **nine** in `ARCH_FINDINGS_MINE.md`, the last three postdating the doors, **two** saying so in their own text | the file's title and header; each of §7, §8, §9 | title *"…before any door read it"*, header *"…while the round-trip verifier ran on a clone"* — both verbatim; nine numbered findings; §7 *"A door on the cures measured …"* **yes**, §8 *"Found by the door on the cures."* **yes**, §9 *"Three doors made the same class of mistake"* **no** → 2 of 3 — **VERIFIED** over the whole population |
| V101 | a real `codex exec` session with no history, given only the boot command, sat the **ten**-question cold exam | `arch-cold-exam-codex-run1.md:1–8`; `grep -cE '^[0-9]+\. \*\*'` | *"A real `codex exec` session with no history, given only the boot command: the contents of `START_HERE.md` … followed by the **ten** exam questions. Codex CLI 0.145.0"*; `10` — **VERIFIED** |
| V102 | **The worst finding** — the pair claimed *"a landing that changes one file and not the other does not go green"* while nothing ran that check | `arch-door-pair-and-handoff.md:18–34` | *"The pair says: 'A landing that changes one file and not the other does not go green.' **Nothing runs that check.** … `tools/session.py verify` holds the mirror check and **the gate never calls it**."* — **VERIFIED** verbatim |
| V103 | the cure: a one-line edit to one half now turns the suite red at the shared line, naming the file, both versions and the ruling | driven in a private copy, one word changed in `CLAUDE.md`'s shared body | `THE MIRRORED PAIR HAS DRIFTED … the shared body differs on 1 line(s); first difference at **shared line 60**: CLAUDE.md: '…is not YOURS to edit…' / AGENTS.md: '…is not yours to edit…' / **ruling 4 of 2026-09-05**: an edit to one file is made to the other in the same change` — shared line, file names, both versions, the ruling, all four — **VERIFIED** by driving the red, then restoring to `OK` |
| V104 | **The next worst** — it now prints `STALE DECLARATION`, refuses `STATE.toml` as evidence for its own declaration, and calls a branch **ambient** | `grep -c`; `tools/session.py:1185`; a test; live `status` | 1 occurrence in source, pinned by `self.assertIn("STALE DECLARATION", f["note"])`; `ambient` is a first-class signal bucket at 1104/1155/1165; `status` prints *"IT IS NOT COUNTED AS EVIDENCE FOR THE DECLARATION IT CARRIES — a file that gets dirty because you edited the claim cannot be the thing that confirms the claim"* — **VERIFIED** live |
| V105 | **Four mutations the round trip found surviving now die**, the last cured by removing the default | `evidence/makers/CURE_VERIFICATION_MINE.md` | the four are tabled by name — a remembered commit (`commit deadbee`), a corrupted `CARD_SHA256`, a deleted `loop.sh`, and the in-flight renderer's reassuring fallback — each SURVIVED → now failing; *"**The renderer was cured by removing the default, not by guarding it.**"*, and the line that read `measured clean tree, no open PR, on main` now reads `measured NOTHING — the measurement did not come back` — **VERIFIED** |
| V106 | **Two findings did not survive being driven and are refuted on the record** | `arch-door-round-trip.md` item 23; `evidence/makers/ARCH_FINDINGS_MINE.md` §5; `session/harness/copilot.md` §1 | item 23 *"**REFUTED BY THE COORDINATOR — not a defect.**"* with the dated-act-of-reading argument and *"98 merged before 2026-09-05"*; §5 *"**Status: REFUTED, and I was wrong.** … moving the directive into a harness block **would have falsified sentences in two adapters**"*; copilot's §1 records it reads *"**`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**"* and honours `@`-includes — **VERIFIED**, both, including the "two adapters" verbatim |
| V107 | one maker's source checker excused **4 of 8 files and 22 of 39 rows** through a clause added because those files failed, and the quotation is exact | `evidence/makers/CURE_VERIFICATION_MINE.md:68,70` | *"**4 of the 8 adapters and 22 of the 39 rows were never read**"*; *"That is loosening a rule to make it pass, done inside the instrument built to catch it"* — **VERIFIED** as quoted |
| V108 | a witness that goes red **eleven** ways — **thirteen** methods, of which **two** assert a green: one over the clean set and one over a wrapped-marker fixture | `ast` walk of `class TheCheckGoesRed`, every method name read | 13 `test_` methods; exactly two assert a green — `test_the_clean_set_is_green` and `test_a_wrapped_marker_still_counts`; 13 − 2 = **11** — **VERIFIED**, and the whole module runs `Ran 17 tests … OK` |
| V109 | the coordinator's four self-accusations | `exchange/ACCOUNTING_2026-09-05.md` §III | *"I wrote a remembered number into a banner about not remembering numbers"* (1,921 vs the measurement 1,937); *"My own script counted the sealed executables wrong … returned **7** … The right answer is **5** … A cold Codex session with no history got 5 right in its first ten minutes"*; *"I briefed a door to read two files that are not in the commit it was examining"*; *"And I asserted a defect from a symptom without opening the file … Line 51 was `sys.exit(1 if bad else 0)`"* — **VERIFIED**, all four |
| V110 | **Two questions go to him**, carried as open questions, printed under WAITS ON THE FOUNDER, on neither the docket nor named by it | block-parse of `[[founder_open]]` and `[[docket]]`; whole-docket text search; live `status` | 11 `founder_open` ids ending `section22-count`, `pii-report-gap`; 19 docket ids (`stamp … land-heartbeat`), neither among them, and the 19 blocks' **joined text** contains none of `section22`, `§22`, `pii`, `person-data`, `sealed block`, `report-gap`, `four files`, `withheld`; `status` → `WAITS ON THE FOUNDER — 11 open` and `19 items in the docket` — **VERIFIED** over the whole docket |
| V111 | §22's bootstrap sentence says *the four files below* while **five** sealed blocks sit below it | `3_Engineering.md:845` and the marker line numbers | line 845 *"That materializes the four files below, byte-for-byte."*; `<!-- EXECUTABLE: … BEGIN -->` at 847, 962, 1299, 1486, 1502 (the other two hits, 840 and 1192, are the extractor's own regex source) — **VERIFIED**, and `exchange/FORK_SECTION22_2026-09-05.md` routes it to him rather than fixing it |
| V112 | the doctrine states the measured five and cites the command, so nothing waits on either answer | `exchange/THE_HANDOFF.md` §2.1, read markup-safe | *"**Five** of the twelve carry a CONTENT hash. They are the §22 embedded executable blocks, and `evals/check_pins.py` re-derives their manifest on every gate run"*, followed by the exact `python3 -c` command and the warning *"**Count them with the extractor and never with a grep**"* — **VERIFIED** |

---

# ⑧ HOUSEKEEPING

The real repository is untouched: `git status --short` in `~/Work/Libration AI Platform`
returns nothing, at `574902c`. The prepared tree is untouched by me: `git status --porcelain
-uall` returns 87 entries, all of them the window's — two more than the fourth door saw,
being that door's own report and this door's brief, both placed there by the window. My
test runs left only `__pycache__/`, which is ignored (`.gitignore:5`, confirmed with `git
check-ignore -v`). Every mutation — the unparseable `verify` output, the empty output, the
forced exit code 2, the one-word `CLAUDE.md` edit, the removed `mirror_check.py`, the two
withheld person-data records, and the synthetic unwired record — ran under `/tmp/bd5` or in
a full private copy of the tree at `/tmp/bd5/scratch`, and was reverted or discarded. I ran
no gate and opened no pull request.

**Three figures a reader may trip over, recorded so they do not read as collisions.**
**(1)** `evidence/makers/COORD-CI_RED_131_2026-09-06.md` and `cure-instrument-report.md`
record `test_session_tool` at **114**, `CURE_VERIFICATION_MINE.md` at **112** and **100**,
`COORD-RED_arch_gate_2026-09-06.md` at **105**; the banner says **116** and I measure
**116**. The same shape holds for `session.py`'s length across the records — 2,168 → 2,242 →
2,766 → 2,817 → **2,844**. Every one is right about the moment it names, and the suite and
the file grew. **(2)** Three maker reports use *"the nine adapters"* where the banner counts
eight adapters and a pointer; that is the campaign annotating a record rather than
correcting it (**CNV4**). **(3)** `verify` exits **1** in this clone on two rows that are
both artefacts of running in a clone — `campaign.repo` points at the other repository, and
the tree is dirty because the window's files are not committed. None of the three is a
banner claim.

---

# ⑨ THE CALL

**Both banner cures hold on their facts, and one of them broke something else on its way.**
The captures clause is grammatically repaired: the independent clause is now its own
sentence, `which` reaches its right antecedent, and every fact under it drives — the seventh
killed gate over the whole population of forty-five captures, not from the note's title; the
qualifier carried verbatim from the window's own note; the dropped-qualifier accusation
matched against the third door's actual refusal. The `evidence/doors/` narrowing is exactly
right on substance: I enumerated every number in that file and every cut the window makes,
and every count that describes the directory is machine-derived and correct, while the two
that are literals are historical ones the new clause no longer claims.

**But the narrowing deleted the file's name.** *"the counts in `evidence/doors/README.md`"*
became *"that file's counts of `evidence/doors/`"*, and the banner now names
`evidence/doors/README.md` **zero** times. The nearest antecedent for `that file` is
`evidence/captures/README.md`, of which the first half of the same sentence says the
opposite; and *"Those four files"* two clauses later has three files named in front of it.
The phrase came verbatim out of `COORD-REFUSAL_130`, where `that file` is anchored two
paragraphs above it — the antecedent did not make the relay. It is prose that lost its
anchor rather than a false measurement, so it is **flagged and not refused**, and one word
restores it. That is the fifth consecutive round in which the previous round's cure has left
its own mark, and it is worth saying plainly that the mark is smaller each time: five false
sentences, then two, then one, then a dash splice, and now a pronoun.

**The three records cured outside the banner all hold.** `evidence/makers/README.md` now
says `founder_open` where it said "on the docket", and agrees with the banner it used to
contradict. `COORD-REFUSAL_130` now dates its own claim to the past and credits the door
that found it — annotated, not rewritten, which is the practice the banner asserts in the
same paragraph. And `fill-banner-arch.py`'s `STATEPATHS` refuses on an unparseable `verify`,
driven by mutation: exit 1, the docstring's own words, nothing written. **Half of that one is
still open**: the initialised `0` escapes through the `if rc in (0, 1) and out:` guard, so a
`verify` that returns nothing or exits `2` — its own documented "broken instrument" code —
still prints a confident `STATEPATHS 0`. I drove both. It is not a banner claim, and the
same `sys.exit` on that guard's `else` closes it.

**Nothing is refused.** I went looking hardest at the reordering, because the brief named it
as the likeliest slip and because three of four previous refusals were of exactly that shape.
The reorder itself is clean. Everything else in the banner drives: the mirror is enforced and
I drove the red in both directions; the instrument is stdlib-only, carries two digests and
checks both, and refuses to hold a count; the law span is exact to the byte under three
independent boundaries; the merged-pull-request set is identical under two oracles, driven as
a set; the thirteen handoff sections still hash to the file they claim and not to the one
that replaces it; the withheld pair really does red the guard and names both files by path;
the window refuses on a record nobody wired up, driven both ways against a live population;
and the whole banner is reproducible — a fresh measurement pass against the tree today writes
it back byte for byte.

**One correction to a predecessor, since a door's report is a record and not a verdict.**
The fourth door verified *"his own ruling of this morning"* by converting `#119`'s creation
stamp to a Pacific local time. This machine is `Asia/Kolkata`, by `/etc/localtime` and by the
`+0530` offset on every commit in the campaign, so that stamp is **19:42 local** — evening —
and the derivation establishes nothing about the hour. The substance is verified; the hour
returns to **COULD NOT VERIFY**, where the first and third doors left it. One absolute time
closes it, and it is the smallest open thing in this banner.

BANNER SAFE
