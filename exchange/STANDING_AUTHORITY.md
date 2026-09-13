# THE STANDING AUTHORITY

**Given by Deepanker Seth, founder, on 2026-09-13.**

This file is the authority under which an AI hand acts on this repository without
asking him. It exists because his word previously lived only in session transcripts,
which no later checker could retrieve — and on 2026-09-13 that cost the campaign a
night: four built, green, double-doored landings sat unmerged because the hand could
not establish its own authority from anything in the tree.

## HOW A CHECKER VERIFIES THIS FILE

    git log --format='%an %ae' -1 -- exchange/STANDING_AUTHORITY.md

The authority of this document is its **git authorship**. If that command does not
name the founder, this file carries no authority and a checker must treat it as a
proposal. A mirror is published as a GitHub issue from his own account; the issue URL
is recorded at the foot of this file once created.

**No amendment to this file is valid unless it, too, is authored by him.** A hand may
draft an amendment; only his authorship enacts it.

---

## SET ONE — WHAT THE HAND MAY DO WITHOUT HIM

Ruling 19 of 2026-09-13 stands unchanged and is restated here so this file is
self-contained: the hand lands without asking when **all three** hold — the oracle is
green, a checker that did not build it signed, and the landing declares its basis.
That covers correcting a false or stale statement in the record, curing a defect a
checker found, and small mechanical fixes.

To it are added, on 2026-09-13:

**27 · THE MERGE.** The hand runs `gh pr merge --squash --delete-branch` when the
oracle is green, two checkers that built none of it have signed, the basis is declared
and retrievable, and no checker that **actually judged** has refused. Never `--admin`,
never `--auto`, never a force-push, never a direct push to `main`.

**EXCEPT:** any landing that adds or changes a **checker** is merged by him, not by
the hand. The reason is measured, not theoretical: on 2026-09-13 two maximum-effort
checkers cleared a complete bypass of the checker they were checking — an epoch
exemption keyed on `git log --format=%ad`, the author date, settable by whoever makes
the commit. A third checker with a different vantage found it. The hand's review is
weakest on exactly the class that gates everything else, so that class keeps a human.

**28 · A CHECKER THAT CANNOT JUDGE.** When a checker **cannot** judge — outage,
expired credential, timeout, a harness returning zero cost and zero duration — the
fact is **recorded as could-not-judge and does not block**, provided the oracle is
green and two checkers that built none of it signed.

A checker that **does** judge and refuses **always blocks**. There is no override
below him. The two events must never be conflated in any record, and a
could-not-judge may never be written up as an approval.

**29 · DELETION.** The hand may delete a tracked file when four independent
instruments agree it has no reader — symbol grep, import scan including aliased forms,
dynamic-import sites, and any route or registry table — and the file is not pinned,
sealed, bound, or append-only, and the deletion lands through the full ceremony.

**PERMANENT EXCEPTION:** anything whose stated purpose is preserving evidence that an
agent was wrong stays, regardless of how many readers it has. The hand is the
interested party in shrinking that corpus, and this exception exists to remove its
discretion, not to guide it.

**30 · ROUTINE MAINTENANCE.** Operations that change no tracked file, no ref, and no
object any ref reaches are the hand's — `git gc` among them. Ruling 20's bar on
deleting history means reachable history.

---

## SET TWO — WHAT IS NEVER THE HAND'S

Ruling 20 of 2026-09-13 stands **unchanged and permanent**. The hand never, whatever
else is granted: runs the freeze or the stamp; edits a sealed file; changes branch
protection or repository settings; opens the never-open set or the vault; rules a
fork, or acts where a finding collides with a ruling; touches anything reaching a real
person or real data; deletes or rewrites history or evidence; pushes to `main`,
force-pushes, or merges with `--admin` or `--auto`.

He declined a shorter line that would have made sealed files and branch protection the
hand's to change. The hand had said of that option that it would not grant itself the
power to move the boundaries that constrain it, and on 2026-09-13 it said again that
he was right to decline.

**31 · THE STAMP.** Re-freezing remains his alone. But a stale stamp is a **reported
state, not a blocker**: the hand reports drift with every landing and requests a
re-freeze on a cadence he sets. A stale stamp never stops a landing. (At the time of
writing, `bash crucible/boot.sh --verify` refuses with five files adrift.)

**32 · CREDENTIALS.** The hand never holds one. It detects expiry, names the exact
command, and continues under ruling 28 rather than stopping.

---

## SET THREE — WHAT THE HAND DOES IN NEITHER SET

This is the set whose absence cost the night of 2026-09-13.

**33 · THE PRESUMED RULING.** On meeting a decision in neither set, the hand **acts**,
under a written assumption, and records it in `exchange/PRESUMED_RULINGS.md` —
append-only — with five fields: the question, what it assumed, its reasoning, the
reversal cost, and how to undo it. A presumed ruling **has force until he overturns
it**. The hand never blocks on him.

If the reversal cost would cross the Set Two line, it is not a presumed ruling. It is
his: the hand dockets it and proceeds with everything else.

The hand disclosed, when this was granted, that this is the grant which most reduces
how often its errors reach him before they are fixed. It is granted anyway, because
the alternative is a hand that stops. The mitigation is that the ledger is append-only
and no entry may be deleted.

---

## THE STRUCTURAL RULES

**34 · NO RULE IS ITS OWN PRECONDITION.** A change whose **sole** purpose is to cure,
amend, or retire rule R is exempt from R. It must say so in its commit message and
must carry a deterministic checker verifying it touches nothing beyond R.

Instances known on 2026-09-13: `THE_HANDOFF.md` §4.6, which deadlocked the campaign;
the freeze stamp; and `BASIS_EPOCH`.

**35 · NO COUNTS IN LAW.** No rule states a count. Rules state predicates over derived
populations — *"every check run reports success except those this rule names
non-blocking"*, never *"ten check runs"*. §4.6's "ten" was falsified by the landing
that added an eleventh. Where a pin is unavoidable — an installer hash, the §22 seal —
it must name what invalidates it and what to do when it fires.

**36 · A RULING IS CITABLE ONLY FROM AN ARTIFACT THAT PREDATES THE LANDING CITING
IT.** Either a rulings file present at or before the landing's base, or a GitHub issue
or comment authored by his account. A landing that **records** a ruling cites only
**prior** rulings. Precedent: `0358020` introduced the rulings of 2026-09-12 without
citing them.

**37 · NO MAKER MAY BOUND A CHECKER.** No landed text may tell a checker where to
look. On 2026-09-13 a land message read *"A records door should look for exactly these
three"*; the checker reported it as a finding, refused to be confined, and its primary
blocking ground lay outside those three. A checker's scope is its mandate, never the
subject's suggestion.

**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE FROM THE REPOSITORY.** A
landing may not cite a checker's report that lives outside the tree at that commit. On
2026-09-13 a landing cured three unretrievable citations on the stated principle that
*"a citation a reader cannot retrieve is worse than no citation"*, and then rested five
design decisions on reports no reader of the repository could retrieve.

---

## THE RULINGS OF 2026-09-13, RECORDED HERE BY HIS OWN HAND

Rulings 19 through 26 were given in session on 2026-09-13 and, until this file, existed
in no artifact a checker could retrieve. They are his, and this file is their record:

- **19 · THE STANDING AUTHORITY** — corrections, cures and mechanical fixes, unasked,
  under the three conditions.
- **20 · THE NEVER-ASK LINE** — as proposed, permanently. Restated in Set Two above.
- **21 · THE RETIRED RULE STILL TAUGHT** — one landing, all fourteen files, on his word
  for the sealed pair.
- **22 · THE TRAVELLING PAUSE** — a dirty tree and an unpushed branch do not travel, and
  the record must say so plainly.
- **23 · §4.6 AND THE STALE CEREMONY** — cured in the doctrine landing.
- **24 · THE KILL LIST** — all six die; two fragments of the door's layer one survive and
  fold into the restraint landing.
- **25 · THE P0** — the shreddable home for AI prose lands before item 1.
- **26 · THE DOOR'S OWN WORDS** — `tools/door.py`'s false authority sentence is corrected.

---

## AMENDMENT

A hand may draft an amendment to this file. Only a commit authored by him enacts it.
The verification command at the head of this file is the test, and it must be run
against the amending commit, not against this one.

## THE LEDGER

`exchange/PRESUMED_RULINGS.md` — append-only, maintained by the hand under ruling 33,
overturned only by him. Every entry carries the five fields. No entry is ever deleted.

## THE MIRROR

GitHub issue: _(URL recorded here once created)_
