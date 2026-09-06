<!-- the coordinator's record, not the door's own file -->

*This door returned each of its examinations as a message rather than writing a
file. What follows is the coordinator's record of them, written on receipt. The
shape is the door's own: **one section per pass, in order, each carrying the
verdict line verbatim, the grounds, and one line naming what changed in the tree
between that pass and the one before it.** The door asked for the sequence rather
than a flattened summary, and gave a drivable reason for it, quoted in the closing
section. Passages in quotation marks are the door's words. Corrections the
coordinator made to the door, and errors the coordinator made that the door
caught, are marked in place.*

*Subject: the cures applied to the evidence migration after its records door
refused pull request #119, and the banner paragraph recording that refusal.*

---

## Pass 1 · `BANNER REFUSED`

**What had changed since the records door refused #119:** the three defects that
door found were cured — `evidence/captures/README.md`'s pull-request count from
34 to 35 with a definition and a split; `evidence/README.md`'s "The checker"
section rewritten whole to remove an orphan clause; `evidence/landings/README.md`'s
wrap-safe recipe rewritten whole so its fences begin lines — and a paragraph was
added to the `fix_plan.md` banner recording the refusal.

**Grounds, three:**

1. **A cure published a command that does not run.** The rewritten checker
   paragraph said `git show --name-only HEAD | grep check_handoff` "returns
   nothing". It returns the path: `HEAD` is `b677677`, the landing before this
   one, and that landing modified the file. *"A recipe that does not run, added in
   the same cure round whose own new prose says a recipe that does not run is
   worse than no recipe."*
2. **A new instance of the recurring defect, four lines above the count just
   cured.** `evidence/captures/README.md`'s section header declares its population
   to be *"the 50 files in this directory other than this README"*, while bullet 4
   — *"7 files contain no `RESULT:` line"* — is true of the 43 gate captures and
   is **13** over the 50. So the banner's claim that the cured count "sat among
   five others that all verified" is false.
3. **The banner cited a record that existed nowhere.** It said the records door
   *"recorded four errors of its own in the same report"*. No such report was on
   disk; the door had returned it as a message. *"A claim unfalsifiable from any
   artifact a later reader will have — which is itself worth curing, since the
   banner cites it as a record."*

Also, not a refusal: *"its `WORK` constant is an absolute path **under**
`~/Work/libration-campaign`"* — it **is** that path, not one under it.

**What it could not refuse:** the 34→35 correction, attacked three ways including
the shipped command, an independent range-and-gaps derivation, and a per-file
loop; the rewritten recipe, which it ran over all eighteen banner drafts and got
the 17-and-1 the file claims; that nothing but the three cured files and
`fix_plan.md` had moved.

## Pass 2 · `BANNER REFUSED`

**What had changed:** all five bullets of the captures section re-derived over
both populations and the whole section rewritten — the coordinator found that
**three** of the five differ between the 43 and the 50, not one; the published
command withdrawn rather than repaired; the `WORK` sentence corrected; the banner
paragraph rewritten whole to carry both refusal rounds; the records door's report
transcribed into `build/doors-arch/records-door-119.md`.

**Ground, one:** the transcription as staged carried the verdict and the three
refusals **and no errors-of-its-own section**, so *"the records door four"* was
still undrivable. *"Last time the banner cited nothing, now it cites something
that says otherwise."*

**This ground was stale and the door said so itself.** It measured the file at
4,115 bytes at 20:28:15, while the coordinator was still writing it, and stamped
the clock precisely because *"the artifact I read is being written as I read it…
a door reports what it measured and when."* Re-measured at 16,194 bytes it carries
all five sections and four errors. **The guard the door built for itself is the
reason this is a withdrawn refusal rather than a wrong one.**

**Riders, all real:** the round-trip report matched none of the window script's
copy rules and would have landed nowhere; the banner's attribution was off by one,
crediting the door with one finding where it made two; the captures section's
closing paragraph was wrong about one of its three, since the pull-request bullet
read **34**, which is true of neither population; and the rewrite had silently
dropped the sentence recording that #119 closed unmerged.

## Pass 3 · `BANNER REFUSED`

**What had changed:** the transcription completed and a transcriber's footnote
added to it; the round-trip and pair-door records staged as door reports; the
banner's attribution corrected to credit the door with two of three; the
"true-of-the-43 versus simply wrong" distinction added; the #119 sentence
restored.

**Ground, one, and it was in a cure rather than in the banner:** the twin
paragraph in `evidence/captures/README.md` *"names one bullet twice and calls it
two"* — its two credited findings were both the pull-request count, and **the
no-verdict bullet, the only reason the paragraph exists, was never named**.
*"The fourth rewrite fixed the banner and broke the file it describes."*

**What it could not refuse, and went looking for:** the footnote, which it wanted
to be a disguised edit and found was not; *"the MANIFEST 161/34 pair, which is the
cleanest correctly-scoped population statement in this landing"*; the door's own
four errors, two of which it drove; and the coordinator's-record framing on the
two staged records, *"which I expected to be a fig leaf and which is instead the
most careful provenance statement in the set."*

## Pass 4 · `BANNER REFUSED`

**What had changed:** the README's attribution sentence took the door's own clause
and added the figures 7 and 13 so the bullet is named by its numbers; the banner's
noun for the staged records made specific; the footnote given two runnable
commands; and the claim to have hunted a fourth and fifth differing bullet
reattributed as shared work.

**Ground, one, introduced by the rewrite that cured the last one:** the new
taxonomy sentence listed *"three other kinds of record, distinguished because they
are not the same thing"* — and two of the three were the same kind, while the one
kind genuinely different from all of them, **a door's own file written in the
first person**, was omitted. Two such files were staged and countable at the time.
*"The count 'three other kinds' comes out right by accident, which is worse than
coming out wrong, because it reads as verified. The distinction does not survive
the pointer; it inverts."*

**It also caught a duplicated sentence** left by a half-applied edit inside the
transcriber's footnote — *"the R2 defect class… inside the transcriber's note
whose entire subject is careful correction of a record"* — and correctly noted it
blocks the architecture landing rather than this one, since the file is staged for
that one.

## The reason the sequence is kept, in the door's words

> *"Three of the four cure rounds introduced a new defect in the very text that
> cured the previous one… Compressed into one record, that reads as 'a door found
> N things.' As a sequence it reads as the actual finding of the night, which is
> that **curing a precision defect is itself a precision-defect-generating act**,
> and that is the thing a later hand needs."*

Two things it named that exist only as sequence: the pass-2 refusal made on a
mid-write measurement at 20:28:15 and withdrawn on re-measurement, *"the clock
stamp is the lesson, and it is invisible once flattened"*; and that the first
refusal was cured by **withdrawing** a command rather than repairing it, *"which a
reader needs to see was a deliberate choice."*

## The door's own errors, in its words

Pass 1: two, both wrong numbers caught before either reached a finding — a `comm`
against field 1 of `manifest.tsv`, which is the sha256 and not the path, reporting
all 163 evidence files as unmanifested; and a desynchronized `comm` that would
have given 159 authored files instead of 7. Pass 3: none, *"one guard worth
naming: I re-stated `records-door-119.md` across the read… because convicting on a
mid-write measurement is the error I made two passes ago and the only defence is
the clock."* Pass 4: one — a regex whose first two alternatives lacked `.*`, so a
briefs breakdown came back 28 instead of 1; *"the number was absurd against a
46-file directory, which is what caught it."*

## Pass 5 · `BANNER SAFE`

**What had changed:** the taxonomy sentence rewritten to name four kinds against
what `doors-arch/` actually holds, with the count explicitly disclaimed as not the
useful part and the previous failure recorded inside the sentence itself; the
duplicated sentence removed from the transcriber's footnote; the hunt's
attribution left as shared work; and this record begun in the shape the door
specified.

**The verdict, and what it drove to reach it.** Four kinds over seven files, every
one accounted for. It read the first lines of the two doors' own files to confirm
neither carries a coordinator's-record header. It then tested the claim *"the kind
every report already under `evidence/doors/` belongs to"* over all fourteen
reports there, found two `grep` hits for the phrase "coordinator's record", opened
both, and established that they are doors *quoting* the label inside their own
findings rather than headers — *"Every report there is a first-person file written
by the agent that produced it, the two cold exams included."*

It then re-drove the whole banner rather than the delta, including six figures
from earlier paragraphs it had not re-checked since its first pass: the moved
bytes at 3,176,619 summed from the manifest; tracked files at 855 = 692 + 163; the
largest landing file at 79,292; `fix_plan.md` at 1,285,736 in the parent commit;
`gh pr view 119` returning CLOSED with a null merge commit; and nine of nine CI
rows passing. All held.

**One under-description it named and did not refuse on:** the banner called the
second staged record *"the door on the two documents"* where that door also
reviewed the revised handoff — *"The label is partial but unambiguous… and no false
belief about the repository follows from it. Yours if you want it; I do not refuse
on it."* Taken: the banner now reads *"the door on the two door files and the
revised handoff"*, which is the only change made after this pass and before the
gate.

**Its own error:** one, cosmetic — an `awk` expression that threw a syntax error
rather than producing a wrong number, re-run as `cut -f2 | sort | uniq -c`.
*"No wrong number reached a finding."* It also re-stated the transcription twice
within the pass on principle, *"since convicting on a mid-write measurement is the
error I made in pass three and the clock is the only defence."*

Its closing line: **"Nothing further from me. Gate it."**

## What this door cost, and what it bought

Five examinations, four refusals, one clean pass. Every refusal found something
that was true: a published command that returns the path it says returns nothing;
a count true of one population offered against another, four lines above the count
that had just been cured for the same fault; a citation to a record that existed
nowhere; an attribution that named one bullet twice and called it two; and a
taxonomy that listed the same kind twice, omitted the one that mattered, and still
counted correctly.

Set against that: **three of the five rewrites introduced the defect the next pass
found**, and the banner now stands at 173 lines and roughly 2,100 words for one
landing. The coordinator's accounting carries the question that follows from
this — whether a record that needs thirteen door passes across two rounds is a
record too dense to be right — and it is the founder's to rule on, not this door's
and not the coordinator's.

---

## After this door's `BANNER SAFE`: a second records door refused the landing anyway

`BANNER SAFE` cleared the banner, and the landing gated GREEN, passed nine of
nine CI runs, and opened as pull request **#120**. Its records door returned
**DO NOT LAND** on two defects that nine banner passes and one records door had
all read and none had seen.

**Both are the campaign's recurring defect, and one of them is the sharpest
instance the record holds.** `evidence/MANIFEST.md` states that its post-staging
sweep covered *"the 161 files that actually land"* where **163** land, with three
counts standing under that label — in the one file that records the founder's
requirement to sweep every file before the landing, and **two paragraphs above
the passage where the same author correctly refuses to state the vault count over
the 163 because "stating the count would change the count."** The trap was seen
for one count and walked into for the other, by the same hand, in the same file.

The second is quieter and worse for a reader. `evidence/doors/README.md` filed
`door-manifest-rows-report.md` as a code door; its own first line reads
`# Records door — PR #113`. **The headline 14 was right and the split was wrong**,
and 5 + 4 + 3 + 2 still summed to 14 — which is how it survived every pass. A
split that sums is not a check.

**And the same misfiling was in the coordinator's instrument.** The window script
that re-measures that README classifies by filename prefix and carried the
identical wrong rule, so it would have reproduced the error while claiming to
derive it. The door found the document. Finding the instrument was the
coordinator's, and only possible because the document was found first.

*Recorded here rather than only in the banner because this door's own subject is
the sequence, and the sequence now ends with a `BANNER SAFE` that did not stop a
landing. What a banner door checks and what a records door checks are different
oracles, and this is the second time tonight that a pass from one was overturned
by the other — the first being the eighth pass's SAFE, voided by a RED gate on
person-data.*

---

## Passes 6 through 12 · six more refusals, then `BANNER SAFE`

After the second records door refused pull request #120, this door examined the
cures seven more times. **Every one of the seven found something true**, and the
shape of what it found changed as the rounds went on.

**Pass 6 · `BANNER REFUSED`** — *"two of these six door a landing that changed
code"*. Five of six do. The number was the size of the sample **this door had
examined in its own previous pass**, offered without being labelled a sample, which
the coordinator then wrote down as a count of the population. Its own words:
*"That is the defect I have refused five times tonight, committed by the door and
propagated by the maker, and I would rather say so plainly than let it land."*

**Pass 7 · `BANNER REFUSED`** — a 156-population e-mail figure labelled *"in the
landed set"*, and *"over the six merge commits"* where #117 closed unmerged and has
no merge commit. The first cure of the first of these then **removed an address by
rewording and so took the count from 36 to 35 in the act of stating it.**

**Pass 8 · `BANNER REFUSED`** — the stale 36 left standing beside the record of its
own movement, an orphan `)*` from an unfinished edit, and a blanket *"every count in
this section"* that was false of the section's own table.

**Pass 9 · `BANNER REFUSED`** — the IP-address paragraph, which said both addresses
were in one file when over the 163 they are in two, because the manifest quotes the
line to disclose it. *"A location claim, in the section that exists to tell a reader
where sensitive-shaped content sits."* Plus two internal pointers that did not
resolve.

**Pass 10 · `BANNER REFUSED`** — four grounds, **three of them created by the round
before**, and two inside the paragraph carrying this door's own instruction. A
fragment left dangling from a deleted governor; a methodology note inserted between
a finding and its siblings; *"nine passes"* returning bound to a narrower
population; *"three figures below"* where there are six or nine. Its diagnosis:
**the paragraph you insert to record a lesson is itself a cure with the same blast
radius.**

**Pass 11 · `BANNER REFUSED`** — the instruction paragraph stated as a universal.
*"Every ground raised here was in text no diff had touched"* is false for seven of
thirteen. Its reason, given for the third time against a paragraph written to record
its own findings: **a rule stated as a universal is a count, and a count needs its
population.** Below it, a second finding the coordinator had reached only half of:
the private-key disclosure named matches-versus-mentions as the cause when the
regex was the other half, since the table's own stricter pattern returns zero.

**Pass 12 · `BANNER SAFE`** — with two notes and neither a refusal: a shipped
command broken across a hard wrap in the raw file, and the two counts having no
witness a reader could reach. Both taken. Its closing:

> *"Twelve examinations and eleven refusals is not a bad ratio, it is what a working
> door looks like on a record this dense. Nine of the eleven were in prose written
> to describe a fix, and three were in paragraphs written to record my own findings
> — which is the same fact stated twice: **the most dangerous text in a record is
> the text a cure just added, because it is the only text nobody has read cold.**"*

## What this door cost across both rounds

Twelve examinations, eleven refusals, one clean pass. Three of the eleven were
against paragraphs written to record this door's own findings. It found and
withdrew one refusal of its own on a mid-write measurement, corrected the
coordinator's attribution of a finding in its own favour twice, and reported four
errors of its own — every one a malformed pattern that produced an absurd number,
and every one caught because the number was absurd rather than because the pattern
was reread.
