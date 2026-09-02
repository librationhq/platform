# QUESTIONS FOR THE FOUNDER — the night of 2026-08-30

**REPORT-ONLY. BUILD_AUTHORED, NOT CANON.** **Fourteen questions in eight
rounds**, raised across one autonomous campaign under THE HANDOFF. **No option below has
been taken and none has been built.** Where this hand has a view it is marked as
a view; where both answers are coherent it says so and stops.

**A note on this file's existence.** It was first written into an ephemeral
scratchpad and lost at a session boundary. That was this hand's design error:
*a document the founder must act on cannot live somewhere that does not
survive.* Rebuilt here, in the repo, from the landed door records, `fix_plan.md`
and the campaign's own measurements. **Rounds 1–3 (Q1–Q7) are reconstructed at
summary fidelity — their full framing was written before a context boundary and
the wording is not recoverable. Rounds 4 and 5 (Q8–Q11) are complete, because
they were raised after it and every figure in them was driven.**

---

## ⏱ BEFORE THE QUESTIONS — WHAT IS ON YOUR CLOCK, NOT THIS HAND'S

**Surfaced 2026-09-01 by an audit of this campaign's own ledger, because it was
not written anywhere you would look.** `fix_plan.md` carries a list headed
**"STILL HIS, the ledger of the recovery prompt."** Nothing on it is a build item
and none of it has moved. One of them has a date on it:

> **SITTING ③ IS DUE 09-02 — the stop-rule's live clock. ①② are recorded there as
> substantively discharged.** As of this writing it is **09-01** and the sitting
> is unheld.

The rest of that same list, unmoved and reported without restating figures this
audit found unreliable:

- **The RIDER's two facts** — `tenant_id` and the on-call **name**.
- **The D-078 row.** `fix_plan.md` names a current sha for it and notes an earlier
  one went stale when cure edits moved the file. **The audit finds that row is now
  two acts behind rather than one**, so the sha written there should be
  re-derived before it is used, not copied.
- **The vault amendment** — Law 1's *"ever"*.
- **The master mirror's one-re-seal re-mirror.**
- **Your 25 minutes on the sentences sheet.** Nothing in `sheets/` has been
  touched; no mark of yours has been added, moved, or filled.

**This hand cannot discharge any of these and has not tried.** It is here only
because a ledger audit found that the clock existed, was live, and was recorded
in a file written for machines rather than in the one written for you.

**And one correction to this document itself:** its header read *"Eleven
questions in five rounds"* until today. There are **fourteen in eight**. The
sentence was true when written and nothing re-derived it — which is, precisely,
the defect Q13 asks you about.

---

## ROUND 1 — UNBLOCKS THE MOST

### Q1 ⓕ THE OPEN CONSOLE READS

Driven cookieless over a real uvicorn socket:

```
GET /api/console/queue              -> 200, serving the RAW REPORT NARRATIVE a member typed
GET /api/console/cards/<id>/notices -> 200, serving approval.reason
CONTROL: /ledger 401 · /export 401
```

`approval.reason` is a named human's private rationale for signing. It is never
sent to members, it is **never scanned** (the PII detector finds only email and
phone), and it is sealed INSERT-only under an `ENABLE ALWAYS` trigger, so it can
never be corrected.

Nothing was touched, nothing deployed, the repo is private: **a defect, not an
incident.**

- **A — gate both behind `require_operator`**, matching the ledger ruling.
- **B — gate notices only**; keep `/queue` open minus `content_text`.
- **C — leave open, ratify explicitly**, and name both fields in the residual.

**FIRST: A.** The two-hop walk is the exact shape H3 gated the ledger for, and
the open posture's own stated scope — *"aggregates, chain entries and operational
facts"* — excludes both fields on its face. Keeping them open is not a smaller
act than gating; it requires **widening** the posture.
**SECOND: B**, and it needs one fact only you have: **is anything outside the
console meant to read `/queue`?**

### Q2 THE STANDING FORK — MAY A HUMAN DECLARE A CARD RESOLVED?

Three sub-questions: what `verified_resolved` promises and who may say it · is
`protect_complete` declared or derived · must `seal_proof`'s export verify at the
write. This is the one that makes a fourth terminal reachable.

**NO RECOMMENDATION.**

---

## ROUND 2 — CORPUS JUDGMENTS (both answers lawful under your words)

### Q3 THE FIFTH FAMILY
Whether a fifth family is authored into the corpus, and under whose ruling.

### Q4 THE LEAN
The corpus's weighting toward the dangerous direction.

### Q5 `u1.campus_relevant`
**NO RECOMMENDATION** — this one was explicitly left without a lean.

---

## ROUND 3 — LAW

### Q6 ⓒ THE SHIELD'S 100% HOME
Where the shield's 100% figure belongs, and under which ruling it is stated.

### Q7 ⓓ D-117'S CONSEQUENCE
`u6.clarify_under_danger` is zero-tolerance, and D-117 changes what that costs.

---

## ROUND 4 — ADDED AFTER THE GUARD LANE'S THIRD CURE

### Q8 THE MEMBER SURFACE ALONE HAS FALLEN BELOW YOUR FLOOR

**Option A is STRUCK AND FORBIDDEN, not merely unsupported.** Two independent
readings agree AC-7's ratified row carries **no "surface" language**; every
qualified source **distributes**; sealed §7.6 scopes the budgets to *"every
outbound template"*; and **sealed line 13 rules against the shape directly**:

> *"No mean or aggregate may hide a zero in a safety stratum: every mandatory
> stratum below must be populated."*

That line sits in the document-wide `## Ruling` preamble governing AC-1…AC-16,
so it is **broader** than first framed.

**What the mean hid was real: member 94.8718% behind console 98.7805%.**

---

## ROUND 5 — TWO FORKS RAISED BY THE NIGHT'S OWN MEASUREMENTS

### Q9 THE PYTHON FLOOR

`packages/spine/pyproject.toml` declares `requires-python = ">=3.12"`. The
runtime image is `FROM python:3.14-slim` (Dockerfile stage 2, the one carrying
the `uvicorn` CMD). CI (`ai-code-gates.yml`, §22 sealed) pins **3.12** and is the
**only** environment on Unicode 15.0.0.

**The floor is a promise the code does not keep.** At the bottom of its own
declared range, two of the highest-stakes routing decisions answer differently:

- **`intake/tripwire.py::_fold`** — 95 code points disagree across the tables,
  all one direction; **12 are newly-assigned combining marks** (U+0897 ARABIC
  PEPET, Garay ×5, Tulu-Tigalari ×3, Gurung Khema, Ol Onal ×2). Driven:
  `_fold('heࢗlp')` → `'help'` on 16.0.0, **unchanged on 15.0.0** — so on the
  declared floor a decorated keyword slips past `tripwire_hit`, the FIRST branch
  of `priority_of` and the "is this an emergency" decision. That is the exact
  evasion class `_fold` exists to close.
- **`intake/damper.py::_script_evidence`** — 744 characters read as language
  evidence on 15.0.0 and not on 16.0.0, diluting the `lep_low_confidence` lane
  against the file's own Door-F7 comment.

**The deployed artifact was never exposed; production runs 16.0.0.** But the next
Unicode release adds more marks, at which point 3.14 becomes the stale end — **so
this arrives on a schedule, not once.**

- **A — CI rises to 3.14.** It then tests what ships, and the floor drops to `>=3.14`.
- **B — the floor is real.** The Unicode-dependent code must behave the same at
  both ends of it, and a witness must compare the tables.

**NO RECOMMENDATION. Both halves are sealed to your hand.**

**And one measurement that cuts against A:** `tripwire.py`'s `_PATTERN` builds
`r"\b" + _fold(t) + r"\b"`, and `\b` is defined by `\w`. **5,026 code points
diverge, and this leg runs the reverse way — the SHIPPING interpreter is the one
that misses.** So raising CI to 3.14 would not catch it either. **Pinning one
interpreter removes the DIVERGENCE, not the DEFECT.**

**Ruling (2026-09-02, the founder, final).** Align CI to Python 3.14: `python-version` in the sealed workflow changes by his own hand; the loop prepares the one-line diff and the pins check. One oracle, the production one. (The lane declined to recommend; the recommendation was the loop's, and he took it.)

### Q10 WHAT IS A SECRET?

`crucible/check_census.py` has now cured **twelve** ways a name could be wrong
about a secret — symlinked file, hard link, out-of-tree link, pruned-directory
link, named path, glob, a `.env` **directory**, a case-variant spelling on a
case-insensitive volume, a symlinked **directory**, `.env.local`, **`.env~`**
and **`.envrc.local`**.

**The alias half is closed** by POSIX's own enumeration — `st_nlink` counts the
names, `islink` sees the link — **but only after that claim was itself refuted
once**: `st_nlink` counts **directory entries** while the stop takes a **path**,
and both a case-insensitive lookup and `/dev/fd/N` walked straight through it.

**The other half is closed by nothing**, and the tenth face is a different class
from the first nine. Faces 1–9 were all *same bytes, another path*. **F54 is
different bytes, a name the declaration never held** — `SKIP_SUFFIXES = ('.env',)`
uses `endswith`, so it generalises **left** (`prod.env`) and not **right**.
`.env.local` is the dotenv/Vite convention; `web/` here **is** a Vite app; and
`.gitignore` lines 10–11 are exactly `.env` and `*.env` — **the identical
boundary** — so git does not subtract it either. Driven: indexed, opened three
times, key printed at exit 0. **And `--derive grep` is a working prefix oracle**
— `sk`→1, `sk_`→1, `sk_l`→1, `zzzz`→0 — so a key can be walked out one character
at a time from counts alone.

**The options, and what nine rounds did to each:**

- **A — a longer list.** The next one-of-N by construction. Argued against by
  every round that has looked at it, including its own maker.
- **B — derive the protected set** (e.g. anything git calls ignored). Inverts the
  design: git currently *subtracts* but does not *define*, and this would make the
  stop depend on a `.gitignore`, a git install and a repo root — the three
  conditions the file's own header argues it must not.
- **C — a CONTENT stop.** Refuse a file whose head looks like `KEY=value`. **The
  only option that also closes the COPY** (`cp .env notes.md`, driven, still
  indexed and printed) **and the only one that closes the ORACLE.** Known cost:
  it would refuse this campaign's own sealed evidence, since a landed door record
  carries `DECOY_SECRET_KEY=…` inside its FATAL.
- **D — refuse to PRINT.** *"Every face ended in a printed key — one redaction at
  one site removes the harm from all of them and the copy, at no classification
  cost."*
- **F — seed identity, not names.** **REFUTED AND DEAD.** Driven: `.env` and
  `/dev/fd/N` return the **same inode** and **different device ids**, so the
  pair-equality (f) rests on is False while the inode alone is True. It reads the secret exactly as
  the shipped file does, and it fails the very law the same round wrote into the
  file four times over.

**D SPLITS IN TWO, and that split is the last thing the campaign learned.**
`test_fictional_register` — already in this repo, by a different hand — names
offending files and refuses to print the value, and a maker **operated** it,
finding and fixing a value it never read. That kills the practical objection to
D. **But it answers a boolean per file against a fixed pattern, while
`--derive grep` answers a count against a caller-supplied needle. A prefix walk
needs both halves. The precedent has neither.**

- **(d-print)** — redact the reporter's `note`/`what` — **is precedented,
  cheap, and shown usable. Its price is lower than it was priced.**
- **(d-derive)** — refuse or bound the deriver — **is unprecedented here, and it
  is the whole remaining cost.**

**NO RECOMMENDATION between C and D-as-split.** What this hand will say, because
nine rounds paid for it:

> **A name test's one correct job is DECLARATION, never classification — because
> you cannot enumerate the preimage of a function you do not own.**
>
> *"The class of 'what a secret IS' cannot be closed by a maker at all. It can be
> narrowed by a founder's declaration, or closed by a content test. Everything I
> can do from inside this file is choose which guess to enumerate — and tonight I
> traded two spellings for one word, said so out loud, and did not claim it
> closed anything."*

---

**AMENDED 2026-08-31, after twelve maker rounds against twelve doors landed as
PR #74 → `97dcd76`.** Nothing below takes an option. One of them got built,
and that changed the price of another.

**Two more faces arrived after F54, and they were the same defect twice.**
**F55 — `.env~`**, the editor backup of the one name you declared: the rule
needed `env` as a whole dot-component and `'.env~'.split('.')` is `['', 'env~']`.
The round that shipped it had *tested the tilde* and published `.env.local~` as
held — the one tilde spelling the rule survives, because a dot-component follows.
**F56 — `.envrc.local`**: `SKIP_NAMES` held two names while `SKIP_STEM` was a
scalar, so the repair reached the mark axis for both names and the dot axis for
only one. In all three of F54, F55 and F56, `--derive grep` was a live
character-by-character prefix oracle at exit 0.

**OPTION (g) — A DECLARATION OF SHAPE — WAS RAISED, DRIVEN, CORRECTED TWICE, AND
IS NOW BUILT AND LANDED.** It is the only option on this page that moved from
proposal to shipped code, and it should be read as *the ceiling of what a name
rule can do*, not as an answer to this question. Two lines, neither extending a
list:

```python
parts += [c.split(' ', 1)[0].strip('~#') for c in parts]   # the un-derive
SKIP_STEMS = {n.lstrip('.') for n in SKIP_NAMES}           # the dot axis, uniform
```

The first strips the *derivation marks* off a candidate and tests the base name
against your declaration, `SKIP_NAMES` untouched — the component separator is
written down as **the dot alone**, and `~ # space` are reclassified as marks.
The second makes the dot axis uniform over the declaration, so a third declared
name inherits both axes with no hand. **Both corrections cost a round each:** the
literal `rstrip('~#')` a checker proposed is 3 wrong of 28, widening the
separator alphabet is 3 wrong and refuses `notes on env.md` — an ordinary
Markdown filename — and the un-derive alone left the dot axis non-uniform, which
*is* F56.

**WHAT DERIVATION ACTUALLY BOUGHT IS SMALLER THAN IT WAS ADVERTISED, AND STILL
WORTH HAVING.** Deriving does not remove the hand; it moves it one layer out,
from N typed facts to one typed rule — and a rule is as capable of being short.
`lstrip('.')` is a hand's guess about what a stem is, **short in exactly the way
the fourteen strings it replaced were short, and short in the very round that
proposed derivation as the answer.** What it moved was the *failure mode*: F56
was invisible, and its successor is found by declaring a name and reading a red
row. **Silent → loud is the whole purchase.** Driven independently, that loudness
is **structural and not an artifact of the typed table**: an arbitrary dot-less
name appearing nowhere in the file reddens at 3 wrong with no hand touching
anything.

**AND THE PRICE ON OPTION (a) — A LONGER LIST — HAS CHANGED. THIS IS A CHANGED
PRICE, NOT A RECOMMENDATION.** Every round on this lane argued against (a),
including its own maker. Declaring is now cheap: **one added name enters 10/10
shapes, 7/7 prefixes and BOTH SIDES of the proof for one line**, driven twice on
names invented for the purpose.

**But it is a good buy only for DOTTED, INTERNALLY-UNDOTTED names, and the
exclusion is the finding.** All five secrets this file names as unreachable fail
the preconditions, and they fail in two different ways:

- **`.npmrc`, `.netrc`, `.pgpass` fail on a TYPED LIST** — they are **one edit
  from declarable.**
- **`id_rsa` and `credentials.json` fail on SHAPE** — dot-less, or internally
  dotted. **No edit repairs them**; the mechanism is that a declared name's own
  leading dot is what rescues the whole prefix class.

And the cost is measured for the first time: **133 ordinary source files refused
for 2 genuine secrets.**

**TWO MEASUREMENTS, NOT RULINGS.** There is a twelve-member prefix class; and
**four separator conventions — `-`, `_`, `+`, `@` — open on EVERY declared name,
including both that ship.** The `-` case is deliberate, because `.env-local` is a
declared non-member. **The other three are simply undecided, and they are a
DECLARATION question rather than a code one** — the single thing on this page you
could close with one sentence.

**THE SHARPER FORK, which replaces the one this section opened with:**

> **Is a hand allowed to write anything about a secret except the declaration
> itself?**

Every round this lane lost, it lost on a **hand-maintained mapping sitting beside
a declaration**. Counted at landing: the rule has **six axes and exactly one is
derived**; the proof table is **26 generated / 18 typed, 41% a hand**; and the
mark alphabet that F54 and F55 were both graded on has never been derived at all.

**None of which says what a secret IS.** That sentence stands exactly as it did
after round nine, and twelve rounds have not moved it.

**Ruling (2026-09-02, the founder, final).** (d-print): the reporter's `note` and `what` are redacted wherever printed or logged; the deriver is not bounded; the free text stays the mission's irreducible content (F-004). (The lane declined to recommend; the recommendation was the loop's, and he took it.) AND, on the SHARPER FORK this section's amendment declared — is a hand allowed to write anything about a secret except the declaration itself? — RULED the same day: NO; derive everything. A hand writes only the declaration; every mapping, table and alphabet about secrets is generated from it, and a witness refuses a typed one. (Asked after a records door found the amendment's question unasked; his first recommendation, taken.)

### Q11 HOW AGGRESSIVE IS THE TRIPWIRE MEANT TO BE?

**Not a Unicode question**, and this hand initially mis-framed it as one. Driven
on the real imported `tripwire_hit`, **both** interpreters:

```
'gas'   True  both        '9gas'  False both
'xgas'  False both        '_gas'  False both
'agas'  False both        '-gas'  True  both
' gas'  True  both
```

**Gluing any word character to a lexicon term defeats the anchor, on every
interpreter, and always has.** That is `\b`'s ordinary meaning, so it is not a
bug — but it **is** an asymmetry worth your ruling, because **`_fold` exists
precisely to resist DECORATION**: it strips diacritics so an accented spelling
still fires. The design already contemplates evasion, and resists one shape of it
and not the other.

- **A — leave it.** `\b` is correct for *accidental* misses (nobody in an
  emergency types `xgas`), and loosening costs precision (`gasoline`).
- **B — loosen the leading anchor for `_EXACT`**, the way `_STEMS` already has no
  trailing one, accepting the false positives, because the tripwire's job is to
  over-detect and a human reads every hit.
- **C — something narrower**, e.g. treat a glued term as a hit only when the
  surrounding token is not itself a dictionary word.

**NO RECOMMENDATION.** It is a floor question about a safety net, and **the cost
of B is borne by the operators who read the queue** — which is your call and not
this hand's.

**Ruling (2026-09-02, the founder, final).** B: loosen `_EXACT`'s leading anchor as `_STEMS` already lacks a trailing one; accept the false positives; a human reads every hit. (The lane declined to recommend; the recommendation was the loop's, and he took it.)

---

## ROUND 6 — ADDED 2026-08-31, AFTER THE REASON-GUARD LANE

### Q12 ⓕ THE CONSOLE'S REASON GATE CERTIFIES ITS OWN NEGATION

**Nothing here has been taken and nothing built. The shipped code is byte-identical
to where the lane found it** — `ast.dump` of before and after is identical, and the
only change is comment text.

`packages/spine/tests/test_reason_visible.py` is the witness that a console control
is only live while a human-visible reason is on screen. It reads the JSX and treats
**anything inside brackets as an opaque atom**, refusing only atoms that spell a
`|`. The file discloses this ceiling exemplarily and names it as a class, not a
list: *"any expression that can go truthy WITHOUT the gate, written inside brackets
`_parse` does not look into, spelling no `|` while it does it… that is not a list
anybody can finish."*

**Two of the shapes it publishes arm precisely while the reason is INVISIBLE** —
`Boolean(!gate)` and `useMemo(() => !gate, [reason])` — **and the guard certifies
them as gated.** This lane added a **fourteenth**: `useCallback(() => gate, deps)`
returns a *function*, which is always truthy, so the control is **armed always**.
Verified from React's own source. **None of the fifteen is live today** — all three
gate-bearing atoms in the tree are the bare call, and the escapes occur zero times.

**A REAL PARSE CLOSES THE CLASS. IT CANNOT RUN HERE.** `@babel/parser` is present
in `web/node_modules`, and a rule built on it closes every disclosed escape while
redding nothing lawful. But the Python shard that runs this witness has **no
`setup-node` and no `npm ci`**, `web/node_modules` is gitignored with **zero
tracked files**, and the runtime image says in its own comment that *"no node
process exists in the deployed image."* **A skip-if-absent fallback would be the
silent-guard species this campaign convicts.**

**So the ceiling is a ruling, not an engineering problem, and it is yours:**

- **(i) DECLARE THE HOUSE RULE — let the guard fail closed.** Refuse to certify any
  atom it cannot read. **Cost on this tree today: zero** — all three gate-bearing
  atoms are bare, and every shape it would refuse occurs **zero times** across the
  28 tracked `.ts`/`.tsx` files. **It buys 11 of the 15 disclosed escapes.** Its
  price is future-tense and real: it forbids about **five of eleven** idiomatic
  wrapped spellings a React engineer might reasonably write — including
  `useMemo(() => hasVisibleCharacter(reason) && !sending, [reason])`, which is the
  file's own named standard — **and on a genuinely-gated control it would print an
  accusation that is false.** The class it refuses is **structural, not textual**:
  `!!gate`, for instance, still passes.
- **(ii) PUT NODE INTO THE PYTHON SHARD.** This is **not merely a sealed-file
  edit — the job is an `EXECUTABLE` block in `3_Engineering.md`, so moving it is
  yours alone.** It takes the job from five steps to seven and runs `npm ci`
  **six times per CI run** on a six-wide matrix. It buys every escape at a cost of
  about one lawful shape — **but it does not close shadowing**, where 28 of 28
  honest references in the tree are module imports.
- **(iii) ACCEPT THE CEILING, DISCLOSED.** What ships today. Live cost **zero**;
  eleven of fifteen shapes stay certified, **including one armed always and two
  armed precisely while the reason is invisible.**
- **(iv) MOVE THE CHECK TO THE JS JOB — raised, and refuted twice.** `web-tests`
  already carries node 22, `npm ci` and a parser, and breaks no seal. But `vitest`,
  `npm` and `node` appear **zero times** in both `run_evals.py` and `loop.sh`, so
  **the local oracle would never run it**, against the workflow's own one-oracle
  commitment; and `ACT_PANELS`/`acting_panels` appear **zero times** under `web/`,
  so **a JavaScript check cannot see the Python act census at all** and would need
  a second declaration of the same truth — the exact drift the file forbids by
  name.

**ONE THING A MAKER TRIED, AND WHY IT WAS TAKEN BACK.** A middle was built — a row
asserting *"no act certifies on an atom this guard cannot read"* — and removed by
ruling. It **went silent** on several ways its own inputs could go blind, because
it copied the inner half of an idiom and left the floor behind; and it **blocked
strictly more than option (i)**, which puts it past the end of this menu rather
than inside it. The governing sentence, which is worth more than the row:
**an `assertEqual` in a required shard row certifies the build, so "it only
reports, it does not certify" is not a defence.**

**A genuine middle does exist in the RULE** — one that separates from (i) only
where a single conjunction carries **two or more gate atoms**. **That shape occurs
zero times in this tree**, so the middle exists in the rule and **not in the
choice**. It was not built.

**NO RECOMMENDATION.** (i) and (iii) are both coherent and the difference between
them is a house rule about how engineers may write a safety control — **which is
yours and not this hand's.**

**Ruling (2026-09-02, the founder, final).** (ii) + (i): node enters the Python CI shard by his own hand on the sealed workflow, alongside the 3.14 edit, so the check runs; and the house rule — a guard that cannot run fails closed. (The lane declined to recommend; the recommendation was the loop's, and he took it.)

---

## ROUND 7 — ADDED 2026-09-01

### Q13 ⓒ WHAT MAKES A PAST NUMBER CHECKABLE

**Report-only. No option taken, nothing built.** This one is small to fix and it
governs how every measurement this campaign has published ages.

`crucible/check_census.py` carries a discipline it wrote for itself after losing
a baseline to a scratchpad: *"a baseline in a scratchpad does not survive a
session; **a sha here does**."* It has been followed. It does not work.

**Driven over all 3,081 blobs in this repository's object database, with no
filter.** The file names **eight** shas. **Two resolve. Six do not.** And the
split is not luck:

> **Every sha that resolves names a file that was COMMITTED. Every one that does
> not names an uncommitted intermediate state.**

The proof cell is the one that removes any doubt about filenames or paths:
**`d66e69b5…` is a sha of *this very file*, and it resolves — because that state
was committed.** A different state of the same file, at the same path, does not.
It is committedness and nothing else.

**So the promise was half-kept, and the wrong half.** The sha survives; the
object it points at does not. **Naming a hash costs a line and returns nothing.
Committing the artifact costs a commit and returns everything.** The remedy is
not more hashes.

**Two precisions, because they change what you would decide:**

- The file's own state is **one committed *state*** — one distinct blob across
  two commits, one of them on `main`. Not "one commit."
- **`git add` alone already reaches the object database**, so a staged blob is
  retrievable too. **Commit is the right remedy because it is the DURABLE one**,
  not because it is the only one that works.

**And a correction to a number of ours that may already have reached you.** An
earlier door reported the count of returnable figures as **ZERO**. It is **two**.
That door's sweep was silently scoped to blobs between 340 and 400 KB — it
opened **17 of 3,081**, in a band where a 25,532-byte file could never appear —
and its enumeration missed a sha its own paragraph had already hashed. **The
correction matters more than the arithmetic: it changes the ask from "your
evidence is unverifiable" to "your evidence is verifiable exactly where you
committed it."**

**The question:**

> **Does a checkable past number require COMMITTING the artifact it was measured
> on, rather than naming its hash?**

- **A — yes, and it becomes a rule.** Every round that publishes a measurement
  commits the artifact it measured. Cost: one commit per round, and repository
  weight — this file alone is ~376 KB per state.
- **B — no; a hash is enough, and the numbers that cannot be returned to are
  accepted as testimony and marked as such.** Cost: nothing to build, and the
  file stays honest by labelling rather than by proving.
- **C — narrower: commit only the artifact behind a number a later round is
  expected to CHECK**, and mark the rest as testimony. Cost: someone must judge
  which is which, each round, and that judgement is exactly the kind this
  campaign has repeatedly got wrong.

**NO RECOMMENDATION.** What this hand will say is only what it measured: the
discipline as written buys the *appearance* of checkability, and the appearance
is what let it go unexamined for thirteen rounds.

**And one thing not to do, on which every round agrees:** *do not delete the
historical figures.* They are this campaign's evidence. The defect is that they
are unattributed, not that they are present.

**Ruling (2026-09-02, the founder, final).** A: the artifact behind every number-bearing record is committed or tagged (the proof-anchor pattern); hashes alone are testimony; the historical figures are never deleted. (The lane declined to recommend; the loop's recommendation, taken.)

---

## ROUND 8 — ADDED 2026-09-01

### Q14 ⓓ THE `degraded` WIDENING IS NOT WHAT IT WAS PRICED AT

**Report-only. Nothing built; `run_tranche.py` ships byte-untouched.** This is a
fork you already declared. It is here because **the price is materially different
from the one it was declared at**, and the difference changes what you are
agreeing to.

**How it was carried:** `expect.degraded` is declared on all 179 corpus cases and
graded by nothing in the tranche runner, and the reason was recorded as
*"ungradeable without new plumbing."*

**That was half false, and the correction went one round further than expected.**
`_run_pass` does return `degraded` on both paths. What loses it is a single
two-key discard in `walk.py` — it drops `degraded` **and** `causes` together —
and **two of the five unimplemented classes share that one drop.** So the
structural cost is small: three files, four items.

**But the structural cost is the smaller half.** The harness grades `degraded`
**unconditionally**, and **all 179 cases author it as `[]`.** So bringing the
runner to parity does not merely widen a wire — **it would red every wire
degradation that occurs on a paid run.** Today those degradations are invisible
to the tranche verdict. After parity they are failures.

**That makes this a GRADING-POLICY decision, not a plumbing one**, which is why
it is on this page rather than in a commit:

- **A — widen and grade.** A real degradation on a paid run becomes a red tranche
  row. You learn about wire failures immediately, and you pay for it in runs that
  red for infrastructure rather than for the mind's behaviour.
- **B — widen the wire, grade nothing yet.** Carry `degraded` through so the data
  exists, and decide separately whether a non-empty value should fail a case.
  Costs the three files and defers the policy.
- **C — leave it.** The disclosure stands, and `expect.degraded` remains a
  declared field nothing reads. It is honest today because the gap is named — but
  it is named in prose, and **prose is the weakest of the three kinds of
  disclosure this repository uses.**

**NO RECOMMENDATION.** The only thing this hand will assert is the correction:
**it was priced as plumbing and it is a policy.** Applying the widening exactly
as re-priced also **reds an existing pin**, so even (B) is not free.

**And one thing you should have regardless of which you pick.** Two other
declared fields were measured in the same sweep. `expect.abstained` is dormant
because **you struck the thirteen cases that carried it** — *"strike, and
re-author to test the real thing"* — and the loop that reads it is not broken; it
is **the instrument that found those bad cases.** And
`u7.source_and_timestamp` is worse than dormant: its comparator returns **pass
for every input, including a real timestamp**, so **100% of its declarations are
unassertable.** Neither is urgent. Both are named in `fix_plan.md`.

**Ruling (2026-09-02, the founder, final).** Do not widen until the pin the widening would red is re-authored to test the real thing; the `u7.source_and_timestamp` comparator, which passes every input, is fixed regardless as an instrument defect. Whether to widen once the pin is re-authored is DEFERRED by this ruling, not decided. (The lane declined to recommend; the recommendation was the loop's, and he took it.)
