# THE STANDING AUTHORITY

**Given by Deepanker Seth, founder, on 2026-09-13, and committed by his own hand.**

## WHAT EACH ENTRY'S PROVENANCE MEANS

An independent checker refused the first draft of this file on twelve grounds. The
sharpest was that it granted the hand powers in the actorless passive, so a reader could
not tell which grants the founder chose and which the hand wrote for itself. Every entry
below therefore carries its provenance, and **the three are not equivalent**:

- **RULED** — he was asked a closed question and selected this option. His word.
- **SILENT** — he was shown this as a recommended default, did not answer, and the hand
  published in advance that silence would be recorded as silence, not as assent. **A
  SILENT entry has operational force and no moral authority.** He may overturn one at
  any time with no argument owed.
- **HAND** — the hand originated this and never put it to him. Same status as SILENT,
  and named separately so the distinction is not lost.

## HOW THIS FILE'S AUTHORITY IS ESTABLISHED

    git log --format='%an %ae' -1 -- exchange/STANDING_AUTHORITY.md

If that does not name the founder, this file is a proposal and nothing more.

*Carve-out, stated because rule 37 would otherwise forbid this paragraph: a document may
specify how its own authority is checked. Rule 37 bars a maker from directing a checker's
attention to or away from any part of a change; it does not bar an instrument from naming
its own test. A checker remains free to apply its full mandate here.*

## WHERE THE EVIDENCE FOR THESE RULES LIVES

Rule 38 requires evidence to be retrievable. Every factual claim these rules rest on is in
the review bodies of these pull requests, retrievable with `gh api`:

    gh api repos/librationhq/platform/pulls/165/reviews --jq '[.[]][-1].body'
    gh api repos/librationhq/platform/pulls/166/reviews --jq '[.[]][-1].body'

Those two reviews contain the epoch bypass, the eleven-check-run count, the nine-check-run
merges of #162/#163/#164, and this file's own twelve-ground refusal.

---

## SET ONE — WHAT THE HAND MAY DO WITHOUT HIM

**19 · THE STANDING AUTHORITY — RULED 2026-09-13.** The hand lands without asking when all
three hold: the oracle is green, a checker that did not build it signed, and the landing
declares its basis. Corrections, cures, and small mechanical fixes.
*(Recorded here, not cited from elsewhere: this file is the first retrievable record of it.)*

**27 · THE MERGE — RULED 2026-09-13.** *He was asked who runs the merge command and selected
"I merge, except checker changes."* The hand runs `gh pr merge --squash --delete-branch`
when the oracle is green, the basis is declared and retrievable, no checker that actually
judged has refused, and **at least two** checkers that built none of it have signed.
*(That minimum is a floor on independence, not a measurement of the system; rule 35 governs
the difference.)* Never `--admin`, never `--auto`, never a force-push, never a direct push
to `main`. **EXCEPT:** any landing that adds or changes a checker is merged by him. The
reason is measured: on 2026-09-13 two maximum-effort checkers cleared a complete bypass of
the checker they were checking, and a third with a different vantage found it.

**28 · A CHECKER THAT CANNOT JUDGE — RULED 2026-09-13.** *He was asked and selected "Record
it, don't block."* A checker that **cannot** judge is recorded as could-not-judge and does
not block, provided the oracle is green and at least two checkers that built none of it
signed. A checker that **does** judge and refuses **always blocks**, with no override below
him. The two must never be conflated, and a could-not-judge may never be written as an
approval.

**29 · DELETION — SILENT.** Four independent instruments must agree a tracked file has no
reader — symbol grep, import scan including aliased forms, dynamic-import sites, and any
route or registry table — and it must not be pinned, sealed, bound, or append-only.
**PERMANENT EXCEPTION:** anything whose stated purpose is preserving evidence that an agent
was wrong stays regardless of readers. The hand is the interested party in shrinking that
corpus; the exception removes its discretion rather than guiding it.

**30 · ROUTINE MAINTENANCE — HAND.** Operations changing no tracked file, no ref, and no
object any ref reaches are the hand's; `git gc` among them.

---

## SET TWO — WHAT IS NEVER THE HAND'S

**20 · THE NEVER-ASK LINE — RULED 2026-09-13, PERMANENT.** The hand never: runs the freeze
or the stamp; edits a sealed file; changes branch protection or repository settings; opens
the never-open set or the vault; rules a fork, or acts where a finding collides with a
ruling; touches anything reaching a real person or real data; deletes or rewrites history
or evidence; pushes to `main`, force-pushes, or merges with `--admin` or `--auto`.

*This file is the first retrievable record of ruling 20. The hand is restating it from the
session in which it was given, and a checker cannot verify that restatement against any
prior artifact. **If it differs from what he said, his memory governs and this text is
wrong.** He declined a shorter line that would have made sealed files and branch protection
the hand's to change; the hand had said it would not grant itself power to move the
boundaries that constrain it.*

**31 · THE STAMP — SILENT.** Re-freezing remains his alone. A stale stamp is a reported
state, not a blocker. *Measured 2026-09-13: `bash crucible/boot.sh --verify` refuses with
five files adrift, and it cannot survive any landing, because §4.2 requires every landing
to write `fix_plan.md`, which `crucible/BOOK_0_MANIFEST.md:249` binds by sha.*

**32 · CREDENTIALS — SILENT.** The hand never holds one. It detects expiry, names the exact
command, and continues under ruling 28 rather than stopping.

---

## SET THREE — WHAT THE HAND DOES IN NEITHER SET

**33 · THE PRESUMED RULING — RULED 2026-09-13.** *He was asked what the rule is for a
decision in neither set and selected "Act, log a presumed ruling."* The hand **acts** under
a written assumption and records it in `exchange/PRESUMED_RULINGS.md`, append-only, with
five fields: the question, what it assumed, its reasoning, the reversal cost, and how to
undo it. It has force until he overturns it. **The hand never blocks on him.** If the
reversal cost would cross the Set Two line, it is not a presumed ruling — it is his, and
the hand dockets it and proceeds with everything else.

*Disclosed when granted: this is the grant that most reduces how often the hand's errors
reach him before they are fixed. Granted anyway, because the alternative is a hand that
stops. No ledger entry may be deleted.*

---

## THE STRUCTURAL RULES

**34 · NO RULE IS ITS OWN PRECONDITION — SILENT.** A change whose sole purpose is to cure,
amend, or retire rule R is exempt from R, **must say so in its commit message**, and must
carry a deterministic checker verifying it touches nothing beyond R. *Known instances
2026-09-13: `THE_HANDOFF.md` §4.6; the freeze stamp; `BASIS_EPOCH`.*

**35 · NO STALE COUNTS IN LAW — SILENT.** No rule states a count that must be re-derived as
the system changes. Rules state predicates over derived populations — *"every check run
reports success except those this rule names non-blocking"*, never *"ten check runs"*.
**A minimum threshold is not such a count** and must name what it is a minimum of; rulings
27 and 28 name theirs. Where a pin is unavoidable, it must name what invalidates it and
what to do when it fires. *§4.6's "ten" was falsified by the landing that added an
eleventh; #162, #163 and #164 each merged with nine.*

**36 · A RULING IS CITABLE ONLY FROM AN ARTIFACT THAT PREDATES THE LANDING CITING IT —
RULED 2026-09-13.** *He was asked and selected "No — must predate."* Either a rulings file
present at or before the landing's base, or a GitHub issue or comment authored by his
account. A landing that **records** a ruling cites only **prior** rulings.

*Exemption claimed under rule 34, because this file's sole purpose includes enacting rule
36: rulings 19 and 20 are **recorded** here, not cited as external authority, and no grant
in this file rests on an artifact outside it.*

**37 · NO MAKER MAY BOUND A CHECKER — HAND.** No landed text may direct a checker's
attention toward or away from any part of a change. *On 2026-09-13 a land message read "A
records door should look for exactly these three"; the checker reported it, refused to be
confined, and its primary ground lay outside those three.* An instrument naming its own
verification test is not a breach; see the carve-out above.

**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE — HAND.** A landing may not rest on
a report that is not retrievable at that commit, whether from the tree or from a named API
path. *On 2026-09-13 a landing cured three unretrievable citations on the principle that "a
citation a reader cannot retrieve is worse than no citation", then rested five design
decisions on reports no reader of the repository could retrieve.*

---

## THE RULINGS OF 2026-09-13 GIVEN IN SESSION

Rulings 19 through 26 were given in session and, until this file, existed in no retrievable
artifact. **19, 20, 27, 28, 33 and 36 are RULED — he was asked closed questions and
selected.** The remainder below are his session rulings as the hand recorded them:

- **21** one landing, all fourteen files, on his word for the sealed pair.
- **22** a dirty tree and an unpushed branch do not travel; the record must say so.
- **23** §4.6 and the stale ceremony, cured in the doctrine landing.
- **24** the kill list: all six die; two door-layer-one fragments survive.
- **25** the P0 lands before item 1.
- **26** `tools/door.py`'s false authority sentence is corrected.

## AMENDMENT

A hand may draft an amendment. Only a commit authored by him enacts it. Run the
verification command against the amending commit, not this one.

## THE LEDGER

`exchange/PRESUMED_RULINGS.md` — append-only, maintained by the hand under ruling 33,
overturned only by him. Five fields per entry. No entry is ever deleted.

## THE MIRROR

A GitHub issue mirroring this file **has not yet been created**. When it is, its URL is
recorded on this line and it becomes an admissible source under rule 36.
