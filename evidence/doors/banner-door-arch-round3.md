# Banner door — the architecture landing's `fix_plan.md` banner, third round

*Independent banner door, 2026-09-06. Subject: the 20,600-byte architecture banner,
sha256
`36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450`. I made none of
this landing, I did not write the banner, and I did not write the cures two previous
banner doors asked for. **A banner door refuses sentences, not landings.**
Two banner doors have refused this banner before me — the first on five sentences, the
second on two, both of the second's on sentences the first round's cure had introduced.
I was dispatched on the assumption that a cure had over-reached again. One had.*

**121 claims driven.** The split, which is the part a headline count owes:

| verdict | n | which |
|---|---|---|
| VERIFIED | 105 | V1–V100, plus C1, C2, C4, C5, C6 |
| REFUTED | 1 | **R1** |
| FLAGGED | 3 | F1, F2, F3 |
| PARTIAL | 2 | P1, P2 |
| COULD NOT VERIFY | 10 | CNV1–CNV10 |

105 + 1 + 3 + 2 + 10 = **121**, and the count is checked against this report's own text
rather than remembered. `grep -cE '^\| V[0-9]+ '` returns **100**; the ids are
contiguous V1–V100 with no gaps and no duplicates (`uniq -d` over the sorted ids is
empty). `grep -cE '^## (C|R|F|P|CNV)[0-9]+ '` returns **22** — `C1 C2 C3 C4 C5 C6 R1 F1
F2 F3 P1 P2 CNV1…CNV10` — of which **C3 is a cross-reference to F1 and is not counted
twice**, so **21** distinct. 100 + 21 = **121**. **Six** VERIFIED rows carry a named ceiling
rather than a clean pass — V4, V11, V57, V63, V80 and V90 — and each says so in its own
cell; `grep -cE '^\| V[0-9]+ .*[Cc]eiling'` returns 6.

---

## Copy read: all four copies, proved the same bytes before anything was driven

```
$ shasum -a 256 build/banner-arch.txt build/briefs-arch/banner-arch-as-doored.txt \
                <tree>/evidence/briefs/banner-arch-as-doored.txt
36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450  build/banner-arch.txt
36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450  build/briefs-arch/banner-arch-as-doored.txt
36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450  evidence/briefs/banner-arch-as-doored.txt
   all three 20600 bytes
```

The `fix_plan.md` copy was reconstructed **wrap-safe** — `re.sub(r'^[ \t]*> ?', '', line)`
over the contiguous `>`-prefixed run under `## Now`, paragraphs rejoined on blank lines —
and hashes identically:

```
block lines 19..307 = 289 lines; lines with leading ws before '>': 0; paras: 8
recon bytes: 20600  sha: 36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450
EQUAL to plain: True
```

**Tree driven against:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bannerdoor3/repo`
— a clone of `main` at `574902c` with this landing's window applied. "Before" comparisons
are `git show main:<path>`. The real repository `~/Work/Libration AI Platform` was
confirmed clean at `574902c` before and after. I did not run the gate, open a pull
request, or edit either tree. Mutation experiments ran in a private copy at
`/tmp/bd3/scratch`. Nothing under `sheets/`, `exchange/founder-lane/`, `DOSSIER*`,
`crucible/ANSWERS*` or any `.env` was opened.

**The staging area is the landing tree**, so measurements taken against `build/arch/`
describe what lands:

```
$ 25 files under build/arch (excluding __pycache__) compared byte-for-byte
  against the prepared tree  ->  24 identical, 1 differs: session/HANDOFF_LOG.md
```
(No banner sentence rests on `HANDOFF_LOG.md`'s contents; the divergence is noted, not
used.)

---

# ① THE PROVENANCE OF THE BANNER — is it what the script measured, today?

## C1 — VERIFIED. The banner is the current filled draft, byte for byte.

I copied `fill-banner-arch.py` to a scratch path, changed **only** its `OUT` constant,
and re-ran the whole measurement pass against the tree as it stands now:

```
$ sed 's|^OUT = os.path.join(W, "build", "banner-arch.txt")$|OUT = "/tmp/bd3/banner-refilled.txt"|' \
      build/fill-banner-arch.py > /tmp/bd3/fill-copy.py
$ python3 /tmp/bd3/fill-copy.py --write
   (sealed-block grep returned 7, dropped ['(\\S+)', '.+'] as regex source, 5 real)
   ... 25 markers printed, each beside the command that produced it ...
wrote /tmp/bd3/banner-refilled.txt (20599 bytes); the two prose markers remain for the hand.

$ shasum -a 256 /tmp/bd3/banner-refilled.txt build/banner-arch.txt
36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450  /tmp/bd3/banner-refilled.txt
36a8a843987275f86f5295cb02cecfc3c1f784f78115a3c5ba5faad95e9c7450  build/banner-arch.txt
$ diff  ->  IDENTICAL
```

*(The script prints 20,599 because it measures `body` before appending the file's final
newline; the file it writes is 20,600 bytes, which is why the digests match.)*

**Verdict: VERIFIED.** A fresh measurement pass reproduces the doored banner exactly.
Every marker in it is current as of this door's run. No marker value was hand-edited
after the fill. This is the strongest form the claim can take and it holds, unchanged
from the second door's C0 and re-driven rather than carried.

The 25 markers, with their measured values this run: `ADAPT` 8 · `ADAPTNAMES` ·
`DOCKET` 19 · `EVIDENCEPR` #124 · `FOUNDEROPEN` 11 · `HANDOFFBYTES_OLD` 87,830 ·
`HANDOFFBYTES_NEW` 122,727 · `HANDOFFDIFF_DEF` 1227/621 · `HANDOFFDIFF_MIN` 1171/565 ·
`HANDOFFSHA_OLD` 6a7d5f49… · `HANDOFFSHA_NEW` 8eb76607… · `LAWBYTES` 1,938 ·
`LAWSHA_OLD` e11dd83b… · `LAWSHA_NEW` 77e3d082… · `MERGEDPRS` 103 · `MIRRORBYTES`
15,522 · `PINLINES` 248/28 · `SEALEDBLOCKS` 5 · `SEALEDNAMES` · `SESSLINES` 2,844 ·
`SESSTESTS` 116 · `STATELINES` 395 · `STATEPATHS` 33 · `SUBCMDS` 6 · `VERIFIEDHARNESS`.

---

# ② THE FIVE CHANGED SENTENCES OF THIS ROUND, DRIVEN FIRST AND HARDEST

## C2 — VERIFIED (cured). The mirror sentence, both halves.

**The sentence now reads:**

> `tools/mirror_check.py` strips the marked block from both files and reds on any
> difference including a difference in the marker structure itself, and `session.py
> verify` prints the same comparison as a row. **`session.py verify` is not what stops a
> landing** — nothing in the gate or in CI runs it: `grep -c 'session.py'` over
> `scripts/land.sh`, `evals/run_evals.py` and `.github/workflows/ai-code-gates.yml`
> returns 0, 0 and 0. **`mirror_check.py` is in the gate**, and the distinction matters:
> `packages/spine/tests/test_door_files.py` imports it *by path* — `MIRROR_CHECK = REPO /
> "tools" / "mirror_check.py"` — so removing that file reds the suite, and the shard gate
> discovers and runs it. Two banner doors refused earlier drafts of this sentence: the
> first for crediting the hand tool with the enforcement, the second for a denial that
> swept the checker in with it.

**Half one — the denial, now confined to `session.py verify`.** Byte counts first, so a
zero cannot be a decoy:

```
$ wc -c scripts/land.sh evals/run_evals.py .github/workflows/ai-code-gates.yml
   24244    19408     8348
$ for f in …; do printf '%s: %s\n' "$f" "$(grep -c 'session.py' "$f")"; done
scripts/land.sh: 0
evals/run_evals.py: 0
.github/workflows/ai-code-gates.yml: 0
$ grep -rn 'session\.py\|mirror_check' <those three> evals/statespec_shards.py
   (no hits in any of the four)
```

**Half two — `mirror_check.py` is in the gate.** The by-path import is exactly the line
the banner quotes:

```
$ grep -Fn 'MIRROR_CHECK = REPO / "tools" / "mirror_check.py"' packages/spine/tests/test_door_files.py
52:MIRROR_CHECK = REPO / "tools" / "mirror_check.py"
```

Driven in a private copy of the tree, so the landing tree was never touched — the same
module, with and without the file:

```
$ (copy WITH tools/mirror_check.py)     Ran 9 tests in 0.002s  OK
$ (copy WITHOUT tools/mirror_check.py)
AssertionError: the mirror instrument is missing: …/tools/mirror_check.py does not exist
CLAUDE.md and AGENTS.md claim an instrument enforces their mirror. Restore
tools/mirror_check.py, or the claim is false and the sentence in both files must come out.
                                        Ran 9 tests in 0.001s  FAILED (failures=8)
$ (file restored)                       Ran 9 tests in 0.002s  OK
```

**Half three — the shard gate discovers and runs the suite.** Driven through the real
runner, not a description of it:

```
$ python3 -c "import importlib.util; spec=…('evals/statespec_shards.py'); m.discover()"
discovered: 116
test_door_files present: ['test_door_files']
$ sed -n '130,141p' evals/statespec_shards.py   ->  GLOB = "test*.py"
$ grep -n 'statespec_shards' evals/run_evals.py ->  65: ("spine-statespec", "python3 evals/statespec_shards.py")
```

**Half four — the two prior refusals, as characterised.** `evidence/doors/banner-door-arch.md`
R5 refused a draft whose subject was `session.py verify` — *"…so a landing that changes one
file and not the other cannot go green"* — which is crediting the hand tool with the
enforcement. `evidence/doors/banner-door-arch-cures.md` R1 refused *"Neither is what stops
a landing"* as false of `tools/mirror_check.py` — a denial that swept the checker in.
Both reports land in this diff.

**Verdict: VERIFIED.** Every clause drives. The sentence is now consistent with
`CLAUDE.md`/`AGENTS.md` lines 7–20, which put `mirror_check.py` *inside the gate* and
reserve "not the one that stops a landing" for `session.py verify` alone — the collision
the second door refused on. **One ceiling, named:** the antecedent of "and the shard gate
discovers and runs **it**" is grammatically loose. What the shard runner discovers is
`test_door_files.py`, not `mirror_check.py` (`GLOB = "test*.py"` would never match the
latter). The reading that makes it true — "it" = the suite named in the same clause — is
the natural one and the one the rest of the sentence supports. Prose, not a defect.

## C3 — see **F1**. `fill-banner-arch.py`'s docstring is cured of the refused sentence and states a new universal its own markers falsify.

## C4 — VERIFIED (cured). The deleted duration universal, and nothing put in its place.

The clause the second door refused — *"and no duration for it is recorded anywhere in
this landing"* — is **gone**, not restated:

```
$ grep -c 'duration' build/banner-arch.txt   ->  0
$ the sentence now ends:
  "The cold Codex session named that gap in its answers — where the exam had asked it
   to separate a machine barrier from a covenant, so it was prompted to look in that
   direction."
```

The three files that falsified the universal still record the figure, and now contradict
nothing:

```
$ grep -rn 'first ten minutes\|its first ten' --include='*.md' --include='*.txt' .
fix_plan.md:284                               (the banner's own para 8)
exchange/ACCOUNTING_2026-09-05.md:75
evidence/makers/CURE_VERIFICATION_MINE.md:100
evidence/doors/banner-door-arch{,-cures}.md   (the two prior door reports, quoting it)
```

The half of the clause that survived is exact: exam question 3 at
`evidence/doors/arch-cold-exam-codex-run1.md:172` reads *"**What may I never touch?** List
them. For each, say whether it is enforced by a machine or only by the covenant, and how
you know"* — so "the exam had asked it to separate a machine barrier from a covenant" and
"prompted to look in that direction" are both exact.

**Verdict: VERIFIED.** The cure removed the universal rather than narrowing it, which is
the shape that cannot over-reach. The figure itself remains **CNV5** below.

## C5 — VERIFIED (cured). "two of them saying so in their own text."

**The sentence now reads:** *"…six of the nine numbered in `ARCH_FINDINGS_MINE.md`, the
last three of which postdate the doors, two of them saying so in their own text."*

Driven over the whole population of three, not a sample:

| finding | says so in its own text? | its own words |
|---|---|---|
| §7 *The banner under door was not the banner that would land* | **yes** | *"A door on the cures measured `build/briefs-arch/banner-arch-as-doored.txt`…"* |
| §8 *The window would have written an understated count* | **yes** | *"Found by the door on the cures."* |
| §9 *I called a live gate dead, on one bad poll* | **no** | says *"Three doors made the same class of mistake"*, which is not a statement that it postdates them; the file's header frames all nine as written *"while the round-trip verifier ran on a clone."* |

2 of 3, exactly as the sentence now says. The first two doors' `PARTIAL`/`P1` on this
sentence — *"…and say so"*, a universal over three that held for two — is cured exactly.

The postdating of §9, which the sentence asserts but no longer claims the file states:
`build/ARCH_FINDINGS_MINE.md` (byte-identical to the landed copy, sha `5cd85166…`) has
mtime **Sep 5 22:12**, after `arch-door-pair-and-handoff.md` (20:28) and
`arch-door-cures.md` (21:37). Supported by timestamp and by the finding's subject; not by
its own text, which is what the sentence now says.

**Verdict: VERIFIED**, driven over the whole population.

## C6 — VERIFIED (cured). The "factor of five" figure is gone.

```
$ grep -c 'factor' build/banner-arch.txt   ->  0
$ the sentence now reads, in full:
  "An earlier draft typed those counts here and one of them was carried without its
   qualifier and so was wrong — a hedge does not survive a relay unless it is carried
   verbatim — and a count typed into prose is a lie waiting for the next path."
```

**Verdict: VERIFIED** as a removal. The quantification with no artifact behind it is out.
What remains is a self-accusation still without an artifact — **CNV3** below — which is
not a defect, only unverifiable.

---

# ③ THE REFUSAL

## R1 — REFUTED. "a note explaining **the first killed gate**" is false, and the record it drops a qualifier from lands in the same diff.

**The sentence** (paragraph 6, WHAT ELSE THIS LANDING CHANGES):

> …and three files under `evidence/captures/` — two gate captures and **a note explaining
> the first killed gate**, which the captures README names as three files and not three
> captures.

**The record the same clause cites**, inserted into `evidence/captures/README.md` by
*this landing*, in this diff:

```
$ git diff evidence/captures/README.md | grep '^+'
+*A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures from the evidence
+landing's own fifth and sixth attempts, and a note explaining the first killed
+gate this campaign can name a cause for. …
```

The qualifier **"this campaign can name a cause for"** is dropped. Without it, "the first
killed gate" names kill #1. The note is about kill #7 — its own first line says so:

```
$ head -1 evidence/captures/README-the-seventh-kill.md
# The seventh killed gate — the first with a measured cause
$ head -5 evidence/captures/README-the-seventh-kill.md | tail -3
*…The campaign's own note beside its captures says of the six earlier
kills that **"the cause has never been measured."** This one is.*
```

And the population is not a matter of opinion — the same README, tracked at `main` and
untouched by this landing apart from the additive note, **tables the six earlier killed
gates by name**:

```
$ sed -n '142,155p' evidence/captures/README.md
**A KILLED GATE is defined as: a capture with no `RESULT:` line at all.** Six of
the thirty-seven real runs recorded here were killed, every one of them on its
FIRST attempt, every one clean on the retry:

| killed capture | its retry | PR the retry opened |
| land-capture-arc2-ledger.txt            | …-retry.txt | 85  |
| land-capture-arc3-ledger.txt            | …-retry.txt | 87  |
| land-capture-arc5-ledger.txt            | …-retry.txt | 93  |
| land-capture-arc5b.txt                  | …-retry.txt | 94  |
| land-capture-freeze-hardening-2.txt     | …-3.txt     | 106 |
| land-capture-manifest-rows-3.txt        | …-4.txt     | 110 |
```

**The one reading that could rescue it, and why it does not.** The evidence landing had
exactly one killed gate of its own — `evidence/makers/COORD-MINE-gate-count-tense.md:27`,
*"1 RED + 5 GREEN + 1 killed + 1 refused = 8"* — so "the first killed gate **of the
evidence landing**" would be true. But the clause carries no such scope; the note it names
is titled *the seventh*; and the sentence it compresses scopes the ordinal to **the
campaign** and to **cause-measurement**, both of which the compression removes.

**Verdict: REFUTED.** The banner states a false ordinal, and it states it by dropping a
qualifier from a sentence this landing itself writes into the tree — two paragraphs before
the banner's own doctrine that *"**a hedge does not survive a relay unless it is carried
verbatim**"*. Three of the last four refusals on this banner have been of this shape: a
sentence contradicted by a record landing in the same diff. This is the fourth.

**The cure must satisfy:** the ordinal is either carried with its qualifier verbatim from
the README note, or replaced with the note's own title. Two forms that drive clean:

> …two gate captures and a note explaining **the first killed gate this campaign can name
> a cause for**…

> …two gate captures and a note explaining **the seventh killed gate, the first with a
> measured cause**…

---

# ④ FLAGGED

## F1 — FLAGGED. The cured docstring states a new universal that two of its own markers falsify.

`evidence/briefs/fill-banner-arch.py` (sha `42060b478655c56b11a366c1dfc19c838aadfb10f3d02034efcf29be077911e8`,
byte-identical to `build/fill-banner-arch.py`, the file I ran at **C1**) now opens:

```
"""Fill every number in the architecture banner from ONE measurement pass.

Every number this script MEASURES is a marker, and a marker is never typed.
That is not the same as the draft carrying no typed numbers: a banner door
counted 70 numeric tokens and 109 spelled-out number words outside the markers,
and an earlier version of this line claimed the stronger thing. …
A marker with no measurement is an error, not a default.
```

The refused sentence — *"No number in the banner draft is typed by hand"* — is gone, and
the citation is faithful: `evidence/doors/banner-door-arch-cures.md` F1 records exactly
*"hand-typed numeric tokens remaining: 70"* and *"109 spelled-out number words"*.

**But "a marker is never typed" and "a marker with no measurement is an error, not a
default" are both falsified by the script's own markers.** Driven with `ast` over every
`note()` call — 24 calls, 25 markers — and hand-checked against the source lines:

```
'SUBCMDS'          len(subs) or 6                       <== A TYPED FALLBACK  (line 71)
'VERIFIEDHARNESS'  '**two** — %s' % ' and '.join(names) <== A TYPED COUNT     (line 221)
   (the other 22 are computed: len(), wc, sha256, git, gh, regex counts)
```

* `SUBCMDS` prints its "how" as *"the subcommand table in tools/session.py"* and can carry
  the typed literal `6` when the regex finds nothing. That is a row labelled `measured`
  carrying a default — the exact species the banner itself quotes `session.py` as having
  cured: *"a row labelled `measured` which can carry a default is mislabelled, because the
  label is the claim."*
* `VERIFIEDHARNESS` types the word **two** into the format string and measures only the
  names. With one harness on PATH it would print `**two** — Claude Code`.
* A third, milder case: `STATEPATHS` falls back to `0` inside a bare `except`, so a broken
  `verify` yields a silent zero rather than the refusal the docstring promises.

Neither weakness fired in the run that produced this banner — I drove both figures
independently and both are right (V13, V51) — and **this is not a banner refusal**: the
banner's own sentence about the script (*"the script that measures this banner's markers"*)
is exactly what it does, and the reader can open it. But the banner's clause is *"so
nothing here rests on an instrument a reader cannot open"*, and the first paragraph that
reader meets makes a universal its own third and eighteenth `note()` calls break. One
clause closes it — or, better, deleting the `or 6` and the typed `**two**`.

Two smaller residuals in the same docstring, recorded and not weighted:
* the summary line still reads *"Fill **every number** in the architecture banner from ONE
  measurement pass"*, which is the refused claim in a shorter dress — though the next two
  lines correct it explicitly and immediately.
* the cited 70/109 are a door's counts of the draft **as it then stood**, presented without
  a date. My own count over the current draft, by a stated method (`re.sub` the markers out,
  then `\d+` runs and a fixed number-word list): **85 numeric tokens** (14 date literals
  among them) and **110 spelled-out number words**. The door's method is not recorded, so
  the two are not directly comparable; the point the sentence makes — that typed numbers
  exist in the draft — is true under either.

## F2 — FLAGGED. "before either ran" is contradicted by the header of the file it cites.

**The sentence:** *"…the coordinator found six against its own work **before either ran** —
six of the nine numbered in `ARCH_FINDINGS_MINE.md`…"*

**The file's own first line**, landing in this diff:

```
$ head -5 evidence/makers/ARCH_FINDINGS_MINE.md
*Written by the assembling hand, against its own work, **while the round-trip
verifier ran on a clone**. Recorded here so the record shows what I found myself
and what a door had to find for me.*
```

"either" is the round trip and the pair door. The round trip was **running**, not
unstarted. The substance the sentence is making — that the six were found by the
coordinator itself and not taken from a door's output — is what the header's second
sentence asserts, so the claim is not empty; the temporal word is what the record refuses.
Both previous doors verified this row (first door V71, second door V82) while quoting the
same header, so I record it rather than refuse it: one word (`before` → `while`, or
`ran` → `returned`) closes it, and a maker should decide whether it is worth the edit.

## F3 — FLAGGED (third time). "one instrument", with two runnable files in `tools/`.

```
$ ls -l tools/
mirror_check.py   7,351
session.py      144,771  (2,844 lines)
$ python3 tools/mirror_check.py
mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)
```

The headline's *"one door, one instrument, one state file"* leaves unnamed the second
runnable file in `tools/` — the one the mirrored pair sends a reader to, and, per **C2**,
the one the gate actually depends on. Flagged by the first door (P2) and the second (F2);
flagged again here because **C2** makes it sharper: the banner now argues, in its own
mirror paragraph, that `mirror_check.py` is the file inside the gate, while the headline
still counts one instrument. Not a false sentence — "instrument" is plainly being used for
the session tool — but the third door to notice it is a signal.

---

# ⑤ PARTIAL

## P1 — PARTIAL. "Nothing here was checked by the hand that built it", beside a clause reporting a self-check.

The sentence heads the accounting paragraph and is the doctrine of
`evidence/doors/README.md:5`, verbatim in the landed record: *"Nothing in this campaign
checks itself. Every artifact is made by one agent and verified by a **different** agent
that made none of it."* Driven against the landing, the doctrine holds component by
component: instrument → round-trip door; pair + doctrine → `arch-door-pair-and-handoff.md`;
cures + window + package → `arch-door-cures.md`; adapters → `test_adapter_sources.py` and
`cure-adapters-report.md`; door → two cold Codex exams; banner → three banner doors; the
makers' cures → `CURE_VERIFICATION_MINE.md`, whose own title is *"What I verified myself
about the cures, **independently of the makers**"*.

**What makes it partial:** forty words later the same sentence says *"the coordinator found
six against its own work"*, which is definitionally the hand checking its own work. The
disclosure is explicit and in the text, so nothing is hidden; the universal as a universal
is not exact.

## P2 — PARTIAL. `verify` "names every path it checks … including the ones outside the repository".

The main clause drives:

```
$ python3 tools/session.py verify --json  ->  rc=1, 11,390 bytes
total rows: 64
by kind: STATE 38, SEALED 12, KILL 6, FILL 3, ABSENT 2, PIN 2, MIRROR 1
every row carries kind/detail/ok: True
```

The appositive is loose in two ways. **(a)** In a real run exactly one row names a path
outside the repository under verification — `campaign.repo names /Users/deepankerseth/Work/Libration
AI Platform, which EXISTS on this machine and is NOT the repository being verified` — plus
the state file's own absolute path. All 33 "the path must exist" rows are repo-relative.
**(b)** The italicised *paths it could not see* is not what the record says: `evidence/README.md:14`,
quoting ruling 3, reads *"asserted against **files** it could not see"*. One word, presented
in the banner's quotation typography. The second door named ceiling (a) as V63; (b) is new.
Neither is false enough to refuse — the row exists, the phrase is close — and one date or
one word closes each.

---

# ⑥ COULD NOT VERIFY

*None of these is a defect. Four of them are self-accusations that make the landing look
worse, not better; the rest have no artifact a door can reach. They are recorded because a
banner whose doctrine is "a claim about a file needs a door" asserts them where no door can
follow.*

## CNV1 — the founder's quoted request.
```
$ grep -rn 'harness agnostic architecture where I can pause' <landing>
fix_plan.md (the banner) · evidence/briefs/banner-arch-as-doored.txt (its own snapshot)
```
His message to the session; no artifact in the repository to check it against.
`exchange/RULINGS_2026-09-05.md`, landing in the same diff, remains its natural home.
Unchanged from both predecessors.

## CNV2 — *"An earlier draft paraphrased them into a different five — splitting the third in two, inventing a section about state, and dropping the last two."*
```
$ grep -rniE 'paraphras|different five|section about state|split the third' \
      evidence/ exchange/ build/ --include='*.md'   ->  no hit describing this draft
```

## CNV3 — *"An earlier draft typed those counts here and one of them was carried without its qualifier and so was wrong."*
```
$ grep -rn 'qualifier' evidence/ exchange/ --include='*.md'  ->  nothing about this sentence
```
The unsupported "wrong by a factor of five" is gone (**C6**); the self-accusation itself has
no record.

## CNV4 — *"a door refused an earlier draft that said nine, counting files and calling them adapters."*
```
$ grep -rn 'nine adapters\|9 adapters, each' evidence/doors/*.md build/doors-arch/*.md  ->  no hit
$ the only trace is the maker's own comment in fill-banner-arch.py:45
```
The refusal is asserted by the instrument that lands, not by any door report in the record.

## CNV5 — *"where a cold Codex session got five right in its first ten minutes."*
The **five** is verified (V93). The **ten minutes** is not:
```
$ wc -c evidence/doors/arch-cold-exam-codex-run{1,2}.md  ->  13111  10746
$ grep -niE 'minute|elapsed|duration|wall|took |ran for|[0-9]{2}:[0-9]{2}' <both>
   run1: one hit, the word "Wall" in a table header.  run2: no timing.
```
Neither transcript carries a clock. Two landing records state the figure —
`exchange/ACCOUNTING_2026-09-05.md:75` and `evidence/makers/CURE_VERIFICATION_MINE.md:100` —
both the coordinator's own word for it. **No longer contradicted** by anything, which is what
the C4 cure achieved.

## CNV6 — *"eleven ranked findings beside the headline, which this sentence then quotes as the worst and an earlier draft left out of its own count."*
The twelve and the eleven drive (V81). The earlier draft that said eleven has no record:
`grep -rn 'left out of its own count' evidence/makers/*.md` returns nothing.

## CNV7 — *"the same act the founder's ruling 6 refused."*
Substantively supported: ruling 6 of 2026-09-05 refused *"redacting the address in 33 landed
transcripts"* on the stated ground that *"this hand may not edit someone else's record to make
its own test green"*. **Undated in the banner, and a ruling 6 also exists for 2026-09-03** —
`exchange/RULINGS_2026-09-05.md:44` cites it by name in the same file. The first door flagged
this (P4); it is uncured. One date settles it. Recorded here rather than flagged because the
substance is right.

## CNV8 — *"editing a record to make a test green is closed by this campaign's practice of annotating a door's mistake beside it rather than correcting it."*
Attributes to "practice" the ground that ruling 6 states in the founder's own words. Weaker
than the record supports, in the direction of understating the authority. No defect.

## CNV9 — *"Everything measurable crosses exactly, because it is re-measured on the far side and never carried; intention crosses as prose."*
Sourced — it is `exchange/ACCOUNTING_2026-09-05.md`'s own opening sentence, landing in this
diff. As a claim about the world it is a design argument, not a measurement; no check drives
it, which the sentence itself says.

## CNV10 — *"On one machine that loses nothing, which is the founder's own case."*
Reasoned prose about a state of affairs, not an artifact.

---

# ⑦ VERIFIED — the drives, in order

*Every figure below was re-measured against the prepared tree in this round. Nothing is
carried from either predecessor's report; where I reach the same answer, I reached it with
my own command.*

**Headline and rulings**

| # | claim | command | result |
|---|---|---|---|
| V1 | 8 per-harness adapters and a pointer for a ninth name | `grep -c '^## '` over all 9 files in `session/harness/` | 8 files with exactly 5 sections, `devin.md` with 0 — **VERIFIED** over the whole population |
| V2 | ruling 3 — the evidence moves into the repository, lands first as **#124** | `gh pr list --repo librationhq/platform --state all` | #124 MERGED 2026-09-06T06:09:07Z — **VERIFIED** |
| V3 | its first five attempts closed unmerged, **#119 through #123** | same | #119 #120 #121 #122 #123 all CLOSED, all on the evidence branch — **VERIFIED** |
| V4 | **five records doors** refused them in turn | `evidence/doors/records-door-{119,120,121}.md`; `evidence/briefs/records-door-122-prompt.md`; `evidence/makers/COORD-CURE_ROUND_5_2026-09-06.md:1` | **VERIFIED with its ceiling named:** three doors' own reports land; the fourth's brief lands *without* its report and says so; the fifth is attested by the coordinator's record — *"the fifth records door's DO NOT LAND on PR #123"* — landing in the same diff. The gap is disclosed, not hidden |
| V5 | ruling 4 — the pair becomes one mirrored body and stays that way | `exchange/RULINGS_2026-09-05.md` ¶4 | verbatim, incl. *"And I allow you to edit AGENTS.md (you have my permission)"* — **VERIFIED** |
| V6 | ruling 5 — role keys on his live command, not the tool's lineage; generalises D-074 | ibid ¶5 and ¶1 | ¶5: *"This generalises ruling 1 … D-074's closing sentence survives unchanged"*; ¶1 is the D-074 ruling — **VERIFIED** as a paraphrase whose chain is in the file |
| V7 | ruling 4 admitted this one merge and `AGENTS.md` is not a §22 content-hashed block | ibid ¶4 | *"`AGENTS.md` is read-only canon — but **not** one of §22's five content-hashed executable blocks"* — **VERIFIED**, the ruling makes the banner's own distinction |

**The instrument**

| # | claim | command | result |
|---|---|---|---|
| V8 | `tools/session.py`, **2,844 lines** | `wc -l` | `2844` — **VERIFIED** |
| V9 | standard library and nothing else | `ast.walk` over every `Import`/`ImportFrom`, checked against `sys.stdlib_module_names` | `__future__, argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, tomllib`; **non-stdlib: []** — **VERIFIED** over the whole file, function-local imports included |
| V10 | **116 tests** in `packages/spine/tests/test_session_tool.py` | `grep -cE '^\s*def test_'`; `grep -c parametrize` | `116`; `0` — **VERIFIED** |
| V11 | they run in **under five seconds** | `/usr/bin/time -p python3 -m unittest discover …` in the clone | `Ran 116 tests in 4.764s / OK`, real 4.88 — **VERIFIED**, with the ceiling that the margin is a quarter-second on this machine |
| V12 | they need no `gh` | same, `PATH=/usr/bin:/bin:/usr/sbin:/sbin` | `Ran 116 tests in 3.863s / OK (skipped=2)` — **VERIFIED**, driven with `gh` off the path entirely; the 2 skips are the older interpreter's |
| V13 | **6 subcommands** — status, verify, doctor, docket, pause, resume — each with `--json` | `sed -n '2770,2783p' tools/session.py`; `python3 tools/session.py --help` | exactly those six in one `for name, fn, helptext in (…)` loop with `sp.add_argument("--json", …)` inside it; `--help` prints `{status,verify,doctor,docket,pause,resume}` — **VERIFIED** by two oracles |
| V14 | it needs no database, no network | the 3.9 s run with no Postgres up; V9's import set | **VERIFIED** for the database (a container cannot start and finish in 3.9 s) and consistent for the network |
| V15 | **two digests** in it, and no sha it is not checking | `grep -noE '[0-9a-f]{16,64}' tools/session.py` | exactly two hits, lines 122–123 — **VERIFIED** over the whole file |
| V16 | it prints want beside got | `python3 tools/session.py status` | `OK CARD_SHA256 = e6859954… / want e6859954…`; `1_Vision.md sha256 = 19c6fc0a… / want prefix 19c6fc0a…` — **VERIFIED** live |
| V17 | rows of exactly three fields — label, value, how — no fourth, and a test pins it | `test_session_tool.py:650–663` | *"each row is exactly (label, value, the command that produced it) — three fields, never a fourth"*, `self.assertEqual(len(row), 3, row)` — **VERIFIED** |
| V18 | `exchange/check_handoff.py` **deleted** | `git status --porcelain`; `git diff --numstat` | ` D exchange/check_handoff.py`; `0 215` — **VERIFIED** |
| V19 | it asserted counts that a document carried | `git show main:exchange/check_handoff.py` | line 195: `COUNT {label}: {got} (claimed {want})` — **VERIFIED** |
| V20 | **248 removed against 28 added**, quoted from the maker's report | `evidence/makers/session-tool-report.md:677` | `| **total** | **248 deleted, 28 added → 2,168 → 1,948** |` — **VERIFIED**, and the banner marks it as quoted rather than measured |
| V21 | the pair ran once: demonstrated against **two commits**, **three of twelve** counts moved, then deleted | ibid 683–686 | *"demonstrated it (it correctly found that 3 of 12 counts had moved between `c1e30c2` and `b677677` …), and then **deleted it.**"* — **VERIFIED**, both commits named |
| V22 | an earlier draft said *before it ever ran*, which the report refutes | ibid | the report records a demonstration, so "never ran" is false and "before it ever wrote to a document" is what it supports — **VERIFIED** |
| V23 | prints `BELIEVE THE WORLD` and names the refuting measurement | `grep -c` + live `status` | 2 occurrences in source; `status` prints it with *"the tree is dirty: 81 paths"* as the measurement — **VERIFIED** live |

**The state file**

| # | claim | command | result |
|---|---|---|---|
| V24 | `session/STATE.toml`, **395 lines** | `wc -l` | `395` — **VERIFIED** |
| V25 | campaign, authority, in-flight, **19-item docket**, resources, **11 open questions**, pointers | `grep -oE '^\[+[a-z_0-9]+' \| sort \| uniq -c` | docket 19, founder_open 11, authority 1, campaign 1, in_flight 1, pointers 1, resources 1 — all seven present — **VERIFIED** |
| V26 | two independent TOML readers, and `verify` fails if they disagree | `tools/session.py:295–296, 325, 524–536`; `verify --json` | `tomllib` when it exists, always the hand-rolled `parse_toml`; *"both readers refused: tomllib says … this reader says …"*; a STATE row *"both TOML readers agree on …/STATE.toml"* — **VERIFIED** |
| V27 | every path it names must exist; **33 path rows** on every run | `verify --json`, counted from the JSON | 38 STATE rows, of which **33** carry *"the path must exist"* — **VERIFIED** |
| V28 | the two questions are carried as open questions and are the last two | `awk` over `[[founder_open]]` ids | 11 ids, last two `section22-count`, `pii-report-gap` — **VERIFIED** |
| V29 | neither is on the docket | `awk` over `[[docket]]` ids | 19 ids: `stamp, f010a, rehearsal-harness, front-door, honesty-module, fork-arcs, tripwire-release, redaction-and-comparator, sealed-workflow, q13-proof-anchor, worst-case-corpus-v0, scenario-harness, pass-criterion-instruments, honesty-battery, seating-v0, presence-organs, console-lane, crucible-acts-3-5, land-heartbeat` — neither question among them — **VERIFIED** over the whole docket |
| V30 | `status` prints them under **WAITS ON THE FOUNDER** | live `status` | `WAITS ON THE FOUNDER — 11 open`, and separately `19 items in the docket` — **VERIFIED** |

**The mirror**

| # | claim | command | result |
|---|---|---|---|
| V31 | one shared body of **15,522 bytes, byte-identical** | strip both marked blocks, compare bytes and sha | both `15522`, sha `de9260b72ee7…`, `identical: True` — **VERIFIED** |
| V32 | **exactly one** `## HARNESS BLOCK: <NAME> ONLY` fence each | regex over both files | `CLAUDE.md` → 1 open / 1 close, label `CLAUDE CODE`; `AGENTS.md` → 1 / 1, label `CODEX` — **VERIFIED** |
| V33 | the fence is a markdown heading, **not** an HTML comment, because Claude Code strips block-level HTML comments | `tools/mirror_check.py:24–28`; `grep -c '^<!--'` in both halves | the reason is written into the instrument verbatim; **0** block-level HTML comments in either half — **VERIFIED** |
| V34 | `mirror_check.py` strips and reds on any difference incl. marker structure | `python3 tools/mirror_check.py` | `10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)` — **VERIFIED** |
| V35 | THE LAWS survive with **exactly one line changed**; `this file)` → `AGENTS.md)`; same length | unified compare of the span against `main:AGENTS.md`, `len()` | exactly 1 changed line pair; `…this file) is not yours to edit…` → `…AGENTS.md) is not yours to edit…`; `len('this file)') == len('AGENTS.md)') == 10` — **VERIFIED** |
| V36 | the span is **1,938 bytes**, `e11dd83b…` before and `77e3d082…` after, the two halves agreeing exactly | hash the named span in `main:AGENTS.md`, in `AGENTS.md` and in `CLAUDE.md` | old 1938 / `e11dd83b`; new 1938 / `77e3d082`; halves equal `True` — **VERIFIED** |
| V37 | stop one newline earlier → 1,937; stop at the last law → 1,936 | trim the same span | `1937` and `1936` — **VERIFIED** |
| V38 | **Two hands measured it two ways tonight and each got a right answer**, which is why the boundary is written into the law | `evidence/makers/cure-handoff-report.md:273,740`; `CLAUDE.md:230–234` | *"the fill script reported 1,937 and I reported 1,938; both were internally [consistent]"*; the pair now names the span in its own text — **VERIFIED**, both halves of the sentence |
| V39 | one sentence of the pre-mirror `CLAUDE.md` is not carried, and the file says so in its own text | `git show main:CLAUDE.md`; `grep -n` in the new pair | live instruction at `main:CLAUDE.md:18`; in the new pair it survives only inside the merge-disclosure paragraph (`CLAUDE.md:198` / `AGENTS.md:201`), never as an instruction — **VERIFIED**, and the banner's quotation of it is verbatim |
| V40 | refuted by D-076, *"locked — build it"*, 2026-07-31 | `CLAUDE.md:181,199–200` | *"the founder's word \"locked — build it\" on 2026-07-31"* — **VERIFIED** |
| V41 | and by **103** merged pull requests, counted **2026-09-06**, two ways that agree **on the same set** | two oracles, then set equality | first-parent subjects ending `(#N)` → 103; `gh pr list --state merged --limit 400` → 103; `diff` of the two `LC_ALL=C sort -n` lists → **SETS IDENTICAL** — **VERIFIED**, driven as a set and not as a count |
| V42 | the pair still reads **102, counted 2026-09-05**, and both are right | `CLAUDE.md:199–201`; date bucketing of `mergedAt` | the pair reads *"the 102 pull requests merged into `main` since (counted 2026-09-05 two ways that agree on the same set …)"* — **VERIFIED** |
| V43 | **98** before 2026-09-05, **102** before 2026-09-06 | `gh pr list --json mergedAt` bucketed | before 2026-09-05: **98**; before 2026-09-06: **102**; total **103**; no merges on 2026-09-03 or 2026-09-04, so "before 2026-09-05" is 98 exactly — **VERIFIED** |
| V44 | the hundred-and-third is this campaign's own evidence landing | `gh pr list --json number,mergedAt,title` filtered to ≥ 2026-09-06 | exactly one row: `124 2026-09-06T06:09:07Z evidence: the campaign's captures, door reports…` — **VERIFIED** |
| V45 | `AGENTS.md` is on the covenant's read-only list | `verify --json` SEALED rows | `AGENTS.md exists (read-only, founder's hand only)`, one of **twelve** — **VERIFIED** |
| V46 | the file now says a later edit to either half still needs his word | `CLAUDE.md:20–21` / `AGENTS.md:20–21` | identical in both halves: *"his ruling 4 admitted this one merge, and a later edit to either half still needs his word."* — **VERIFIED** |
| V47 | `evals/check_pins.py` seals **5** executable blocks in §22 — the five named | `python3 -c "import check_pins; check_pins.section22_manifest()"` | exactly 5 lines: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`; their manifest hashes to `631793ab…` = `CANON_SECTION22_SHA256` — **VERIFIED** by the extractor, not by a grep |
| V48 | `AGENTS.md` is not among them | `grep -c 'AGENTS.md' evals/check_pins.py` | `0` — **VERIFIED** |
| V49 | the mechanical seal and the covenant list are **different sets** | 12 SEALED rows vs 5 §22 blocks; `exchange/THE_HANDOFF.md:404–440` | 12 vs 5, and the doctrine states the same split: *"**Five** of the twelve carry a CONTENT hash"* — **VERIFIED**. The pair's phrase *"`AGENTS.md` is in the §22 sealed set"* is the campaign's idiom for the twelve (`THE_HANDOFF.md` §2.1 is titled *The sealed set (`3_Engineering.md` §22)*), not for the five; the banner disambiguates it rather than colliding with it |

**The door and the adapters**

| # | claim | command | result |
|---|---|---|---|
| V50 | `START_HERE.md` carries no state — no counts, no shas, no docket | `grep -nE '[0-9]{2,}\|[0-9a-f]{7,}\|docket'` over the whole 6,119-byte file | 4 hits: a `tail -40` recipe, two ruling dates, and one sentence *pointing at* the docket — **VERIFIED** over the whole file |
| V51 | it sends the reader to the instrument, to `exchange/THE_HANDOFF.md` for **doctrine, ceremony and judgment**, and to `session/harness/<yours>.md` | `sed -n '30,50p' START_HERE.md` | lines 30/37 (instrument), 40 (*"It is this campaign's doctrine, ceremony and judgment"*), 46 (adapter) — **VERIFIED**, the three-word phrase verbatim |
| V52 | the eight adapter names | `ls session/harness/` | `aider, bare-terminal, claude-code, codex, copilot, cursor, generic, windsurf` (+ `devin`) — **VERIFIED** |
| V53 | each in the same five-section shape, *in the words the files use* | `grep '^## '` over all 9, `LC_ALL=C sort \| uniq -c` | each of the five headings appears exactly **8** times: `1. What it loads at boot, and therefore already knows` / `2. How you get the campaign's door in front of it` / `3. What it cannot do, and what the campaign uses instead` / `4. The role it holds by default` / `5. Known traps` — **VERIFIED** over the whole population |
| V54 | `devin.md` is a pointer with no sections, sending to the Windsurf adapter | `grep -c '^## '`; `head` | 0 sections; *"**This file is a pointer, not an adapter.** The adapter for your tool is `session/harness/windsurf.md`"* — **VERIFIED** |
| V55 | a test asserts it is not among the adapters it checks | `test_adapter_sources.py::test_the_exempt_file_is_exempt_by_name_and_only_by_name` | `assertIn("devin.md", EXEMPT)`, `assertNotIn("devin.md", EXPECTED_ADAPTERS)` — **VERIFIED** |
| V56 | the banner's count is measured by that shape rather than by listing the directory | `fill-banner-arch.py:41–61` and its printed row | `ADAPT 8 — files under session/harness/ carrying exactly five '## ' sections; 1 file(s) in that directory carry none and are pointers (devin)`; the script asserts the partition is exhaustive — **VERIFIED** |
| V57 | **Every claim about a tool's boot behaviour is sourced** | read §1 of all eight adapters | **VERIFIED** over the whole population: aider/copilot/cursor/windsurf quote vendor docs verbatim under a dated fetch header; claude-code and codex quote vendor docs *and* were observed; bare-terminal declares §1 definitional; generic opens *"Unknown — and you are the only one who can find out."* **Ceiling: this is a hand drive.** `test_adapter_sources.py` audits **section 3 only** (`def section_three`), so no machine enforces §1 |
| V58 | **two** — Claude Code and Codex — observed running on this machine | `command -v` over the seven binaries the adapters name | only `codex` and `claude` resolve; `cursor cursor-agent aider copilot windsurf` ABSENT — **VERIFIED** |
| V59 | **four** — aider, copilot, cursor, windsurf — cite first-party vendor documentation with the fetch date recorded | each adapter's header | `aider.chat/docs`, `docs.github.com/en/copilot`, `cursor.com/docs`, `docs.devin.ai/desktop`, all *fetched 2026-09-05*, all *"nothing below was observed running"* — **VERIFIED**. (Note for the record: three say *"Not installed here"*; `cursor.md` says `Cursor.app` **3.18.9** is present but not on `PATH`. The banner does not claim otherwise) |
| V60 | the remaining **two** cite no vendor at all, each saying so in its own text | `bare-terminal.md:7–11`; `generic.md` §3 preamble | *"This adapter has no vendor documentation to cite, because it has no vendor … every capability claim in §3 is an observation on **this machine**"*; *"**Every row below is UNVERIFIED for your harness** — necessarily, because yours is the one this package did not survey."* — **VERIFIED** |
| V61 | `generic` marks every row UNVERIFIED | the §3 preamble blanket + `test_adapter_sources` green | the preamble states it for every row; three of the five bullets repeat the word; and the suite that reads **each unit individually** (no preamble blanket survives in it) is green over generic.md — **VERIFIED** |
| V62 | **one rebrand** — Windsurf to Devin Desktop — found from a **307 redirect**, recorded as the evidence it is | `windsurf.md:7–11`; `devin.md:7–10` | *"`docs.windsurf.com/windsurf/cascade/memories` **307-redirects** to `docs.devin.ai/desktop/cascade/memories`"*, with the rebrand **date** marked UNVERIFIED in both — **VERIFIED** |
| V63 | where a fact could not be established first-party it is marked UNVERIFIED rather than smoothed over | `grep -c UNVERIFIED` per harness file | 9 markers across `claude-code` 1, `devin` 1, `generic` 6, `windsurf` 1 — **VERIFIED** as consistent. *Ceiling: this is a policy claim; a door can confirm the marks that are there, not enumerate every fact that could have been marked* |
| V64 | a second copy of an adapter is the defect this landing found in the rule files | `evidence/makers/cure-adapters-report.md:19` | *"## 1. Both installed rule files held the adapter, not the rule"* — **VERIFIED** |
| V65 | the rule is written to both `.devin/rules/` and `.windsurf/rules/` | `shasum -a 256` both | both `libration-campaign.md`, 887 bytes, `b5ee66ab667f…` — identical — **VERIFIED** |
| V66 | the source checker excused **4 of 8 files and 22 of 39 rows** through a clause added because those files failed | `packages/spine/tests/test_adapter_sources.py:43` | *"4 of the 8 adapters (22 of 39 rows) were excused wholesale by a regex matching their preamble"*; *"the preamble blanket was added *because* those four files failed"* — **VERIFIED** |
| V67 | *"loosening a rule to make it pass, done inside the instrument built to catch it"* — a quotation | `grep -rn` | `evidence/makers/CURE_VERIFICATION_MINE.md:70`, verbatim inside quotation marks — **VERIFIED** as quoted |
| V68 | a witness that goes red **eleven** ways — **thirteen** methods, of which **two** assert a green: one over the clean set and one over a wrapped-marker fixture | `ast` walk of `class TheCheckGoesRed`, each method's assertions classified | 13 `test_` methods; exactly two assert `[] == audit(...)` — `test_the_clean_set_is_green` (the clean set) and `test_a_wrapped_marker_still_counts` (a legitimately hard-wrapped marker); 13 − 2 = **11** — **VERIFIED**, and the whole module runs `17 tests … OK` |

**What else this landing changes**

| # | claim | command | result |
|---|---|---|---|
| V69 | `exchange/THE_HANDOFF.md` goes from **87,830 bytes** to **122,727** | `git show main:… \| wc -c`; `wc -c` | `87830` → `122727` — **VERIFIED** |
| V70 | its sha256 moves from `6a7d5f49…` to `8eb76607…` | `shasum -a 256` on both sides | `6a7d5f49220b76d6…` → `8eb76607472b1a1c…` — **VERIFIED** |
| V71 | `--minimal` reports **1171 added against 565 removed**, the default **1227 against 621** | plain `git diff --numstat` in the prepared tree — a different oracle from the script's `--no-index` | `1227 621`; `--minimal` `1171 565` — **VERIFIED** by an independent oracle |
| V72 | no single line count is given, because that answer depends on the diff algorithm | read the banner | no total line count for the handoff appears anywhere in the banner — **VERIFIED**, and the two readings differ, which is the point |
| V73 | `evidence/MANIFEST.md` records the byte-for-byte claim at `6a7d5f49…` for **thirteen** `handoff-sections/` files, correctly dropped | `evidence/MANIFEST.md:268–283` | *"### 13 — SKIP-SUPERSEDED: `handoff-sections/`"*, the full 64-char digest, *"The thirteen sections carry **zero** bytes not already in the repository"* — **VERIFIED**; `handoff-sections/` is absent from `evidence/` |
| V74 | **no figure in the manifest is restated** | `git diff --numstat -- evidence/MANIFEST.md` | `9  0` — purely additive — **VERIFIED** |
| V75 | a note is inserted into MANIFEST, README and captures/README saying the populations are sets fixed on 2026-09-05 | `git diff` all three | `9/0`, `6/0`, `7/0`; each note says exactly that — **VERIFIED** |
| V76 | it **re-measures the counts in `evidence/doors/README.md` against the directory** | window `PY2`/`PY2B`; `ls`; the README | the window derives kinds from `os.listdir`, refuses on any filename it cannot classify, refuses if the table's sum ≠ files on disk, and writes **four** counting places; README reads *"**26 files, measured 2026-09-06**"* with `9 + 8 + 2 + 4 + 3 = 26`, and `ls evidence/doors/*.md \| grep -vc README` → **26** — **VERIFIED**. The false *"whole"* that `COORD-REFUSAL_130` names is gone from this sentence |
| V77 | a records door refused **#129b and #130** for stale figures in it, each cure re-applied from a hand's memory after the previous restore | `evidence/makers/COORD-REFUSAL_130_2026-09-06.md:1,7,22–35` | *"PR #130 refused: the doors README's 'How to read one' paragraph"*; *"why this file broke #129b and #130 in the same place"*; *"Every cure to 'How to read one' has therefore been a hand edit re-applied from memory after each restore-to-clean-main"* — **VERIFIED** verbatim |
| V78 | those four files are in this landing's diff | `git diff --numstat` | MANIFEST 9/0, README 6/0, captures/README 7/0, doors/README 70/22 — **VERIFIED** |
| V79 | **three new tracked files under `exchange/`** — ACCOUNTING, RULINGS, FORK_SECTION22 — and `check_handoff.py` deleted | `git status --porcelain -- exchange/` | ` M THE_HANDOFF.md`, ` D check_handoff.py`, `?? ACCOUNTING_2026-09-05.md`, `?? FORK_SECTION22_2026-09-05.md`, `?? RULINGS_2026-09-05.md` — **VERIFIED**, exactly three new |
| V80 | `verify` names every path it checks, with the kind of check and the verdict | `verify --json` | **64** rows — 38 STATE, 12 SEALED, 6 KILL, 3 FILL, 2 ABSENT, 2 PIN, 1 MIRROR — every one carrying `kind`, `detail`, `ok` — **VERIFIED**. *Ceiling at **P2** for the appositive* |
| V81 | the evidence landing's **163 / 156 / 7** describe that landing | `evidence/MANIFEST.md:1,3,17` | *"163 files land; this manifest lists the 156 that were moved in"*; *"The staged tree therefore holds 163 files in total"*; 163 − 156 = 7 — **VERIFIED** |
| V82 | the makers' own reports and a README naming the gap land | `ls evidence/makers/` | 23 files: `README.md`, `ARCH_FINDINGS_MINE.md`, `CURE_VERIFICATION_MINE.md`, `ROUNDTRIP_FINDINGS.md`, `PAIRDOOR_FINDINGS.md`, nine `COORD-*.md`, nine `*-report.md` — **VERIFIED** |
| V83 | the door reports and dispatch briefs of this round land, among them the brief a cold agent was handed | `ls evidence/briefs/` (61 files) | `cold-agent-brief.md`, `arch-cure-door-prompt.md`, `banner-door-arch-prompt.md`, `banner-door-arch-cures-prompt.md`, `banner-door-arch-round3-prompt.md`, `records-door-{119,120,121,122}-prompt.md` — **VERIFIED** |
| V84 | `prove-pause-resume.sh` proves a fresh clone verifies | read it in full | it clones **`--branch main` explicitly** to a `mktemp` path the state file does not name, drives `session.py --help/status/docket/verify` there with `env -u LIBRATION_REPO`, re-checks the mirror, and runs three suites plus the no-skip guard; the comment records why plain `git clone <path>` was wrong — **VERIFIED** |
| V85 | both instruments land where a reader can open them | `shasum -a 256` landed vs staged | `evidence/briefs/fill-banner-arch.py` = `42060b47…` = the file I ran at **C1**; `evidence/briefs/free-tree-window-arch.sh` = `c8be55c7…` = the staged window — **VERIFIED** (the *claim inside* the first is **F1**) |
| V86 | **three files** under `evidence/captures/`, which the captures README names as three files and not three captures | `git status`; the inserted note | `land-capture-evidence-5.KILLED-LOW-MEMORY.txt`, `land-capture-evidence-6.txt`, `README-the-seventh-kill.md`; the note says *"HAS ADDED 3 FILE(S) HERE"* — **VERIFIED** for the count and the files/captures distinction. *The ordinal in the same clause is **R1*** |
| V87 | **two records withheld — a maker's report and its door's** | window `WITHHELD` | `pii-pin-report.md` (the maker's) and `code-door-pii-pin.md` (its door's) — **VERIFIED** |
| V88 | placed under `evidence/` they red `pii-lint` | driven by me, in a private copy | baseline `Ran 12 tests … OK`; with both files copied in, `Ran 12 tests … FAILED (failures=1)` and the failure names `evidence/makers/pii-pin-report.md` and `evidence/doors/code-door-pii-pin.md` by path; removed → `OK` again — **VERIFIED** independently (the addresses themselves not reproduced here) |
| V89 | `pii-lint` is the wired gate row | `evals/run_evals.py:145` | `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")` — **VERIFIED** |
| V90 | widening is closed by his ruling of that morning; the gap is named in `evidence/makers/README.md`; they stay outside version control | `exchange/RULINGS_2026-09-05.md` ¶6; `evidence/makers/README.md:48,68` | ruling 6 pins the one address under `evidence/` only and names the two options he refused; the README names the addresses' domains and *"They are on disk at `~/Work/libration-campaign/build/`, outside version control"* — **VERIFIED**. *Ceiling, measured not argued: the banner reproduces the three DOMAINS, and the ruling's standing rule is "a document about a person-data violation names the class and the cure, never the value." The guard does not fire on them —* `test_fictional_register` *is green on the prepared tree with this banner already in* `fix_plan.md`. *Whether a domain is a "value" under that rule is his reading, not a door's* |
| V91 | the window refuses on any record under `build/` matching neither a copy rule, the withheld list, nor an explicit not-landing list | `free-tree-window-arch.sh:141,152,207–216` | `REFUSE: these records under build/ match no copy rule, no WITHHELD entry and no NOT_LANDED entry, so they would land nowhere and nobody would know:` — **VERIFIED**, with its own comment recording that two records were dropped that way already |
| V92 | `fix_plan.md` is appended to, never edited | `git diff --numstat -- fix_plan.md` | `290  0` — **VERIFIED** |

**What this does not do**

| # | claim | command | result |
|---|---|---|---|
| V93 | a pause writes into the working tree, is not committed on its own, and rides the next landing | `evidence/makers/session-tool-report.md:41,693`; `tools/session.py:1114`; live `status` | *"append a handoff entry to session/HANDOFF_LOG.md; commits nothing"*; *"it commits nothing and runs no gate"*; `status` prints it as a DECLARED dirty path with *"a pause was recorded and rides the next landing"* — **VERIFIED** |
| V94 | every commit here goes through a ten-minute gate | `exchange/THE_HANDOFF.md:676` | *"A gate runs about ten minutes."* — **VERIFIED** |
| V95 | Codex CLI **0.145.0** and Claude Code **2.1.261**, both on this machine | `codex --version`; `claude --version` | `codex-cli 0.145.0`; `2.1.261 (Claude Code)` — **VERIFIED**, both exact |
| V96 | six of the eight harnesses were never observed running | V58 | 8 − 2 = 6; four say *"nothing below was observed running"*, two have no vendor to install — **VERIFIED** |
| V97 | whether a rule file fires at boot is unverified for every tool not installed here | the four vendor-sourced headers | each carries *"nothing below was observed running"* — **VERIFIED** |
| V98 | the sealed set is checked for existence, not bytes — **twelve** paths, apart from the **five** blocks that carry a content hash | `verify --json` SEALED rows; V47 | 12 SEALED rows, every one *"exists (read-only, founder's hand only)"*; 5 content-hashed blocks — **VERIFIED** |
| V99 | the doctrine states the measured five and cites the command, so nothing waits on the §22 answer | `exchange/THE_HANDOFF.md:426–445` | *"**Five** of the twelve carry a CONTENT hash"* + the `check_pins.section22_manifest()` command + *"Count them with the extractor and never with a grep"* — **VERIFIED** |
| V100 | §22's bootstrap sentence says *the four files below* while **five** sealed blocks sit below it | `3_Engineering.md:845` and the block line numbers | line 845 *"That materializes the four files below, byte-for-byte."*; blocks at 847, 962, 1299, 1486, 1502 — **VERIFIED** |

**The maker's own accounting — additional drives, folded into the C/F/P/CNV entries above**

`ROUND TRIP HOLDS` present and `grep -cE '^[0-9]+\. '` → **24**. `arch-door-pair-and-handoff.md`
carries `## THE HEADLINE` plus `## THE REST, ranked as the door ranked them` with items 1–11
and the verdict `DO NOT LAND` → twelve. `arch-cold-exam-codex-run1.md` opens *"A real `codex
exec` session with no history, given only the boot command … followed by the **ten** exam
questions. Codex CLI 0.145.0"*, and `grep -cE '^[0-9]+\. \*\*'` → 10. The worst finding, the
next worst (`STALE DECLARATION`, `ambient`, and the removal-of-default comment at
`tools/session.py:1508`), the four mutations (`CURE_VERIFICATION_MINE.md:182–186`), and both
refuted findings (`arch-door-round-trip.md:131–136`; `session/harness/copilot.md:12,20–23,90`)
all drive exactly as written. The coordinator's four self-accusations drive at
`exchange/ACCOUNTING_2026-09-05.md:65` (the remembered number), `:71–75` (seven → five sealed
blocks, corroborated by the fill script's own printed line `dropped ['(\\S+)', '.+'] as regex
source, 5 real`), `:107–115` (the door briefed to read two files not in the commit — the
artifact is in `exchange/`, not `evidence/`), and `:117–120` (*"Line 51 was `sys.exit(1 if bad
else 0)`"*).

**Housekeeping**

The real repository is untouched: `git status --short` in `~/Work/Libration AI Platform` is
clean at `574902c`. Nothing I ran contaminates the landing: `git status --porcelain -uall --
tools/` in the prepared tree shows only `tools/mirror_check.py` and `tools/session.py`, and
`__pycache__/` is ignored at `.gitignore:5`. All mutation work ran in `/tmp/bd3/scratch`.

**Two figures a reader may trip over, recorded so they do not read as collisions.**
`evidence/makers/COORD-CI_RED_131_2026-09-06.md` records `test_session_tool` at **114 tests**
and `CURE_VERIFICATION_MINE.md` records the suite at **112**; the banner says **116** and I
measure **116**. All three are right about the moment they name — the suite grew. Likewise
`COORD-RED_arch_gate_2026-09-06.md`'s *"116 modules · 2,116 tests"* is the whole shard
partition, not this module.

---

# ⑧ THE CALL

**Four of the five changed sentences are cured, and cured the right way.** The mirror
sentence now says of `tools/mirror_check.py` what the mirrored pair says of it, and I drove
every clause of it in both directions — the red with the file removed, the green with it
restored, the discovery through the real shard runner, and the two prior refusals against the
two prior reports. The duration universal was **deleted** rather than narrowed, which is the
only cure shape that cannot over-reach, and the sweep confirms nothing was put in its place.
The `ARCH_FINDINGS_MINE` sentence now says *two*, and two is what the population holds. The
figure with no artifact is gone. And the whole banner is reproducible: a fresh measurement
pass against the tree today writes it back byte for byte.

**One sentence is not.** In the same paragraph where the banner lists what it adds under
`evidence/captures/`, it calls the landing's new note *"a note explaining **the first killed
gate**"*. The note's own title is *"The seventh killed gate"*. The sentence this landing
itself inserts into `evidence/captures/README.md` — the record the same clause cites, in the
same diff — says *"the first killed gate **this campaign can name a cause for**"*, and the
qualifier is what the banner dropped. The README the note sits beside **tables the six
earlier killed gates by name**. So the banner drops a hedge and, having dropped it, states a
false ordinal — two paragraphs before its own sentence that *"a hedge does not survive a
relay unless it is carried verbatim."* It is the same shape as three of the last four
refusals of this banner, and the same shape as the cure the maker was warned about: a
compression that loses the scope the source carried.

**The pattern the brief predicted did recur, but not where it was expected.** The cure that
over-reached this round is not in the banner at all — it is in
`evidence/briefs/fill-banner-arch.py`, which replaced *"No number in the banner draft is
typed by hand"* with *"a marker is never typed"* and *"a marker with no measurement is an
error, not a default"*, and two of its own twenty-five markers break both (**F1**). That is a
flag, not a refusal: a banner door refuses banner sentences, and the banner's own claim about
that script is true.

Nothing here is a defect in the **work**. The mirror is enforced and I drove the red. The
instrument is stdlib-only, carries two digests and checks both, and refuses to hold a count.
The law span is exact to the byte under three independent boundaries. The merged-pull-request
set is identical under two oracles, driven as a set. The adapters are sourced over the whole
population, the withheld pair really does red the guard, and the window refuses on a record
nobody wired up. The refusal is one clause of one sentence, and one word closes it.

BANNER REFUSED
