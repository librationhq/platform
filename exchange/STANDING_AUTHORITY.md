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

*Amended 2026-09-24 (ruling 66): from that date a change enacted by selection is
authoritative when the RULED entry it cites exists in the rulings file of its date; the
command above then names the hand, and the file is not thereby a proposal. The last
founder-authored change is the 2026-09-24 enactment (executed by the accountable hand under
his supervised exception, ruling 98, the words adopted by him); every later change cites
its ruling.*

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

A hand may draft an amendment. Until 2026-09-24 only a commit authored by him enacted
one, and this file's first two enactments (2026-09-13 and 2026-09-24) are his commits, the
second executed by the accountable hand under his supervised exception, ruling 98, the
words adopted by him. From ruling 66 of 2026-09-24: his selection in session, recorded verbatim as a RULED entry
in that day's rulings file, plus the hand's commit carrying his words verbatim and the
session reference, enacts a standing amendment. The covenant (`1_Vision.md`), the Card and
the §22 blocks move only by his hand and the vault's pin ceremony. Run the verification
command against the amending commit, not this one; for an enactment by selection the
authority is the RULED entry it cites, not the committer.

## THE LEDGER

`exchange/PRESUMED_RULINGS.md` — append-only, maintained by the hand under ruling 33,
overturned only by him. Five fields per entry. No entry is ever deleted.

## THE MIRROR

A GitHub issue mirroring this file **has not yet been created**. When it is, its URL is
recorded on this line and it becomes an admissible source under rule 36.

---

## THE RULINGS OF 2026-09-24 — THE BUILD-PHASE AMENDMENTS (enacted by the founder's commit, by the hand under ruling 98, his words adopted)

*Enacted 2026-09-24 by the founder's own commit (ruling 66 of 2026-09-24), executed by the
accountable hand under his supervised exception, ruling 98, the words adopted by him: R2,
the standing addendum answer 30 of 2026-09-14 approved for enactment
(`exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md`, sha256
`18f25e79…`), verbatim from its heading except one sentence, which ruling 67 struck and
replaced with ruling 13's rule; the approved text read
"Delegated or unattended landings retain the approving independent `libration-door` identity that the maker cannot wear".
His READ WITH note and this file's entries for the rulings of 2026-09-24 follow it.*

## Buildout execution and checker scope amendment — 2026-09-14

**Basis and enactment.** This amendment implements D2 answers 2 and 29 in the prior `fix_plan.md` record, “Buildout sequence and execution — selections recorded 2026-09-14”. It is a clarification and bounded extension of rules 19 and 27, subject to the selected software sequence. The existing authorship test still applies: only a commit genuinely authored by the founder enacts an amendment to this file. A draft or an agent-authored commit does not supply that authorship. A merge click alone does not establish the resulting commit's author identity.

After the decision session, the accepted functional buildout carries sustained ordinary feature/cure implementation and technical milestone progression, subject to its recorded boundaries and the required sequence amendment. Ordinary product regression tests that preserve existing acceptance rules, thresholds, required-check selection and safeguards may accompany an independently reviewed feature or cure under the ordinary merge authority.

The founder-reserved checker-change exception covers gate/reviewer machinery, acceptance rules or thresholds, required-check selection, and anything that weakens or replaces a safeguard. Every sealed-file change remains reserved regardless of whether it is placed in a test, implementation file or record. Calling a change a regression test does not exempt a change to a safeguard.

Ordinary merges still require the full oracle, a declared retrievable basis, at least two independent approving checkers who built none of the change, and no refusal by a checker that actually judged it. Could-not-judge remains a distinct recorded result, never an approval. Delegated or unattended landings declare their basis and carry the review of a checker that built none of it (ruling 13 of 2026-09-12; ruling 67 of 2026-09-24). Rule 27's prohibited merge modes and rule 36's prior-artifact requirement remain.

All other expressly reserved acts and all four parked packages remain excluded; doctrine's §4.8b HOLD is not lifted. Per-act cliff, tier, plan and pre-authorization requirements remain; this amendment creates no new §18 class. Silence does not approve a consequential choice, and rule 33 cannot supply a missing answer to a consequential question reserved to the founder or pending in this decision session. Preparation or recording of this amendment does not itself close the session or establish any acceptance, appointment, setup, spend or activation.

**READ WITH — the founder's note of 2026-09-24; it changes no approved word.** Later rulings,
recorded in `exchange/RULINGS_2026-09-24.md`, bear on the addendum above as follows:
- "only a commit genuinely authored by the founder enacts an amendment to this file" is
  amended by ruling 66's second step: after this commit, his selection in session, plus the
  hand's commit carrying his words verbatim and the session reference, enacts a standing
  amendment (§AMENDMENT above, as this commit amends it); the covenant, the Card and the five
  §22 blocks stay his own hand.
- "at least two independent approving checkers" is narrowed for the build phase by ruling 89
  to one review by an agent that built none of it, in which only a behaviour or security
  finding blocks. The founder-reserved checker-change exception is narrowed by ruling 64: an
  instrument change lands by the hand with one more door charged only with the bypass
  question, its register entry, a revert path and his digest, while the five §22 blocks, the
  Card, `1_Vision.md`, the contract's manifest, `evals/check_pins.py`, branch protection and
  every sealed file stay his (entries 64 and 89 below).
- "doctrine's §4.8b HOLD is not lifted" is moot: doctrine-min landed as `50e5fd61` (#176),
  and ruling 89's process has no banner door, so no HOLD can arise; the parked amendment's
  status is his (his selections of 03:40 and 04:09).
- "rule 33 cannot supply a missing answer to a consequential question reserved to the founder"
  stands whole: SR-7 (ruling 88) presumes only a finding that collides with a ruling, after 72
  hours of silence and only where a revert restores the prior state, nothing reaches a person,
  no anchor moves and no never-line item is touched; it supplies no answer to a question
  reserved to him.
- "all four parked packages remain excluded": of the four, P0 landed as `555d21e4` (#177),
  restraint as `187deac9` (#174) and doctrine-min as `50e5fd61` (#176), and item 1 was handed
  to the build hand by his 04:09 selection. The ceremony amendment (his 04:09 selection) and
  the stamp, the evidence landing, the thirteen-file cure and the handoff note (his 03:40
  selection) are parked; their status is his.
- The `fix_plan.md` record it cites, "Buildout sequence and execution — selections recorded
  2026-09-14", resolves to `exchange/decision-enactment-2026-09-14/public-selections-preview.md`
  (D2 answers 2 and 29), landed with the records.

## THE 2026-09-24 ENTRIES AGAINST THIS FILE

Given in session on 2026-09-24 and recorded verbatim, question, options and selection, in
`exchange/RULINGS_2026-09-24.md` (rulings 63–98; each RULED, except 91 and 98, which he gave
in his own words). The entries below say what each changes in THIS file and nothing else; the
record is there.

**63 · THE SCANNER'S MACHINE EXCEPTION — RULED 2026-09-24; narrows 20.** The repository's
unmodified person-data scanner, run by machine as part of the oracle, may read every
tracked path, the never-open set included, and reports file names and violation classes
only. No hand reads, prints or relays what it scanned; the hand still never opens the
never-open set. Changing the scanner is a checker change.

**64 · INSTRUMENT CHANGES LAND BY THE HAND — RULED 2026-09-24; narrows 27's EXCEPT.** A
change to a checker, gate, guard, workflow or `tools/` instrument lands by the hand when a
door of a different vantage, charged only with "enumerate every check before and after;
does any weaken or gain a bypass?", answers NO in writing; the change is entered in the
append-only `exchange/CHECKER_CHANGES.md` (what changed, why, the doors, the revert
command); a revert path exists; and he is told in the digest. The five §22 blocks, the
Card, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`'s manifest, `evals/check_pins.py`, branch
protection and every sealed file stay his — read with 95 below, which narrows the pin constants
`VISION_SHA256` and `CONTRACT_SHA256` to the hand's mechanical re-seat when his selection enacts
a text he ratified by digest.

**66 · ENACTMENT — RULED 2026-09-24; amends §AMENDMENT above.**

**68 · THE VAULT'S ONE WIDTH — RULED 2026-09-24; narrows 20.** The session he personally
drives may read the whole vault, read-only, and writes nothing in it. A delegated agent
receives no vault path in any brief. Hold-close never enters this repository or a report
except cited by path and section. 20's clause reads "opens the never-open set".

**87 · THE PERSON-DATA REPORT RULE — RULED 2026-09-24; standing.** A document about a
person-data violation names the class and the cure, never the value.

**88 · SEVEN STANDING RULES — RULED 2026-09-24.** SR-2(ii) the scanner's subject is the
tracked tree of the commit under test, never the filesystem (a checker change). SR-2(iii)
raw rehearsal records stay on pushed evidence branches, pinned by digest from the landed
report, never on `main`; no per-record exemption is asked. SR-3 migration numbers are
allocated at landing time by the landing hand; never a founder act. SR-6 rulings 18 of
2026-09-12 and 56 of 2026-09-23 are standing. SR-7 extends 33: on a collision with a ruling
the hand files the fork and takes the conservative reading; after 72 hours from the digest
naming it, and only where a revert restores the prior state, nothing reaches a person, no
anchor moves and no never-line item is touched, it proceeds under its first recommendation
as a PRESUMED RULING and says so; the never-line is never crossed by silence. SR-10 a
one-page digest daily at 09:00 IST; the weekly batch in Monday's digest; a phase-gate
digest; a page only for a P0 or a never-line collision. SR-11 the three stages of "done" as
the brief states them.

**89 · THE LIGHTER PROCESS — RULED 2026-09-24; narrows 27, 61 of 2026-09-23, and 64 for the
build phase.** A product or records landing needs green CI (the oracle and the deterministic
checker, three trailers), one review by an agent that built none of it in which only a
behaviour or security finding blocks, a declared basis, a short commit body and a one-line
log entry; the CI door is advisory; the build hand merges on green. An instrument change
needs the same and one more door charged only with the bypass question, its register entry,
a revert path and his digest. Maker ≠ checker by agent is unchanged; the sealed set, branch
protection, the freeze and the stamp stay his (20).

**94 · THE ADDENDA'S SHAPE — RULED 2026-09-24.** The two addenda answer 30 bound by digest
are enacted verbatim, with 67's one substitution and dated READ WITH notes that change no
approved word.

**95 · SR-12 — RULED 2026-09-24; extends 66's second step, narrows 64.** A text he ratified by
digest in session is enacted by the hand's commit carrying the bytes verbatim, the session
reference and a dated READ WITH note, reviewed by one independent door, the pin constants
the enactment moves (`VISION_SHA256`, `CONTRACT_SHA256`, `VISION_SHA_PREFIX`, the seven
Vision pin sites) re-seated by the same script his own commit (by the hand under ruling 98,
his words adopted) uses. Not covered: `1_Vision.md`, the Card, the five §22 blocks and their
seal, `FLOORS_SHA256` and any narrowing of a floor.

**96 · FLOORS LAW 4 FOR PHASE 1 — RULED 2026-09-24.** His amendment under floors law 7,
enacted by his own hand (act 11; by the hand under ruling 98, his words adopted): the timed
and load floors run on the pinned small box for Phase 1 and again on production-shaped
staging at Phase 2's exit; no floor number changes.

**97 · THE SES SANDBOX GRANT — RULED 2026-09-24; a bounded grant under 20.** One fictional
send per rehearsal to his own verified recipient, SES in its sandbox, the key in his `.env`
read by the application process only, each row disclosed in the export as a real wire; on
his word "the SES domain is verified" (85).

**98 · THE SUPERVISED ONE-TIME EXCEPTION — RULED 2026-09-24, in session by remote control;
amends 20 and 66 for one sitting only.** The hand runs the enacting package's steps in his
checkout under his live watch, the commit authored under his identity with the words adopted
by him in the session; not a new default; the merge and the vault acts on his word.

**Also RULED that day, recorded there and not repeated here:** 65 (one accountable hand per
repository at a time), 69–86, 90, 92 and 93 — readings of the floors, the plan, the clocks,
the words, the offices and the §22 seal, not of this file — and 91, the mind at the top and
the hands below, which he gave in his own words.

## THE 2026-10-31 ENTRIES AGAINST THIS FILE

Given in session on 2026-10-31, his answers coming by way of the question tool, and set
down in the record of that day (`exchange/RULINGS_2026-10-31.md`, rulings 326–350; each
RULED, except 339 and 349, which he gave in his own words), where each selection he made is
quoted word for word and ruling 328 carries the option he selected whole, as ruling 66
asks. The entries below say what each changes in THIS file and nothing else; the record is
there.

**328 · THE SUBSTITUTE FOUNDER — RULED 2026-10-31; narrows 20.** His selection in session,
under ruling 66, of “Enact A41 as written (Recommended)”: his directive of 2026-10-26 on
full autonomy is enacted as a standing amendment. The clause of 20 barring the hand from
ruling a fork is narrowed: a fork decided for him by a substitute founder, convened and
acting under the directive as this entry states it, is lawful, and it may be cited, but only
as what a substitute decided and never as his own word. The directive's conditions, in this
file's words:

- He is asked only when three things all hold: the choice is a genuine fork; it weighs on
  the people served, on what is promised, or on what would be hard to reverse; and the
  vision and his rulings leave it unanswered.
- The question goes by a route that does not stop the work (a notification, and an entry in
  the decision record) and carries the evidence, the recommendation the North Star points
  to, the real alternatives and what each would mean for a real person; everything not
  hanging on the answer goes on being built.
- A real timer of ten minutes is set, and an answer from him inside it stands.
- If he has not answered, a substitute founder is convened: a separate agent, on whichever
  model is most capable and at the deepest reasoning it offers, and which has not yet
  adopted, as its answer, the way the asker framed the question. It is briefed with the
  vision, the laws, all of his rulings, the whole evidence and what is at stake. It
  considers the decision from all the sides that count: a frightened person in need of help,
  a person who might go unwarned, the restraint owed to the platform's own power, the laws,
  privacy, dignity and safety, and a horizon of a hundred years. It then decides as he
  would, choosing the ambitious course that the vision asks for, never a timid or a reckless
  one.
- A heavy decision gets two substitutes, reasoning apart; where they differ, the more
  protective of their paths is followed and the difference is stated.
- Its reasoning is written out in full.
- Its decision is acted on at once, within the limits below (the split on promises, ruling
  347's line and the reserved matters), recorded as a decision a substitute founder made on
  his behalf, and he is told of it in the next digest.
- If he later answers otherwise, his word replaces it: what can be unwound is unwound, the
  rest is corrected openly, in a record that is only ever appended to; the first decision is
  never treated as though it did not happen. Decisions made by substitutes are built,
  wherever possible, so that they reverse cleanly.

The directive's own sentence about the stop rule is not carried. The Card's stop rule
(`3_Engineering.md:67`) binds every substitute as it binds the hand; it is cited here, not
restated.

Under ruling 329, which narrows 324(b) (`exchange/RULINGS_2026-10-29.md:97`) for changes to
a promise, a change a substitute makes to what was promised to a person becomes final after
seven days of his silence only if it enlarges a protection and takes nothing from any
promise already given; a change that cuts a promise back, or withdraws one, follows the most
protective course and waits until he gives his word himself.

Ruling 347 adds to the directive, as enacted here, the line he selected as written:

“(1) Accepting a written path that continues a stopped move is a keeper's act, never a substitute's; (2) a substitute's decision on a high-stakes (on-cliff) matter is a proposal under E16.2, or is reserved; (3) A41 cites the stop rule rather than paraphrasing it.”

E16.2 is `3_Engineering.md:557`. Whatever a substitute decides on an on-cliff matter is
therefore only a proposal under it, or the matter is reserved, and what the line keeps for a
keeper is never a substitute's to do.

The matters no one decides in his absence are these seven, in the directive's own words:

- “amending the covenant”;
- “authorizing real use, a real campus or real people's data”;
- “spending money or touching any real account”;
- “publishing anything outside the repository's own ceremony”;
- “deleting or rewriting history”;
- “re-sealing canon, which is a founder act by our own law”;
- “seating the words a member reads”.

The only carve-outs from them are the ones rulings 315 to 317 and 324(a) made
(`exchange/RULINGS_2026-10-29.md:105-107`). A substitute decides nothing on this list; for
each of these matters the most protective stance open to reversal holds, the work goes on
around it, what touches the matter itself is prepared in draft only where a draft is
permitted, and the question goes into his next digest.

Ruling 20 otherwise stands as it stood, and nothing here lets a substitute act on any other
clause of the never-ask line.

**330 · THE CI DOOR UNDER 28 — RULED 2026-10-31; narrows 89, 12, 16 and 26 for the CI
door.** Ruling 28 governs the CI door. Where that door could not judge, the merge is not
held up while 28's conditions are met, on the reading that the amendment to the handoff's
§4.6 sets out, which is the orchestrator's until the founder confirms or replaces it at a
sitting, and under which a printed reason counts only where it passes the cause question,
whether the change under review caused it or could have, with at most the founder's two
grants excepted; once it has judged, a refusal from it blocks. The entry for 89 above, which
made the CI door advisory, no longer reaches that door's verdicts. Neither do rulings 16
(`exchange/RULINGS_2026-09-12.md:300`) and 26 (`exchange/RULINGS_2026-09-13.md:96`), which
kept the AI read advisory, nor ruling 12 (`exchange/RULINGS_2026-09-12.md:235`), confirmed
by ruling 67 (`exchange/RULINGS_2026-09-24.md:234`), whose clause on merging over a refusal
28 had already reached. 28 itself is unchanged, and the handoff's §4.6 is amended to match.

**Also RULED that day, recorded there and not entered here:** 326, 327, 329 (above only as
it bears on 328), 331–338, 340–346, 348 and 350 — and 339 and 349, which he gave in his own
words. The class of standing re-seals created by ruling 331 is not entered here: it is
never used until his hand enacts the amendment of E8.12 and `evals/check_pins.py` that
ruling 348 records.
