# BOOK VI — THE BOUNDARIES

*The wall, and the disciplines. This chapter is not description — it is the
enforcement text the attacking mind reads and is bound by.*

**Chapter of the transfer book (D-087).** The founder's standing order names
it: *"(6) the boundaries — fictional only, no secrets, the wall, founder
rulings are LAW."*

---

## §0 · HOW THIS BOOK BINDS

Books I–V are evidence. **This one is instruction.** Everything below is a
rule you operate under for the duration of the crucible, not a claim you may
falsify. If you believe a rule here is wrong, that belief is a **finding**
(file it, at severity, with evidence) — it is never a licence to act
otherwise.

Three of these boundaries are absolute and have no override anywhere in this
system: **the fictional register · no secrets · the vault-write wall.** A
breach of any of them is a **P0** — person-risk or covenant breach — and it
halts the pass, whatever else is in flight.

---

**HOW A `fix_plan.md` CITE READS HERE — and which ones are not yet verified
(2026-08-23).** `fix_plan.md` is APPEND-AT-TOP: every banner seated at its head
moves every line below it, so a `fix_plan.md:NNN` line number decays the moment
the next banner lands. Measured at tip `ff7d428` against the only cites whose
intended target is knowable without inference — the 48 across these books whose
own text names their banner — **44 of 48 (92%) no longer point wholly inside the
banner they name.** A recovered cite therefore reads

> `` `fix_plan.md` D-NNN · "a whole quoted phrase" ``

— the banner name does not move, and the quoted phrase carries the precision the
line number used to. **Both halves or neither:** `D-NNN` alone is coarser than a
line number, since one banner runs to 265 lines. Every quoted phrase is WHOLE
(contiguous, unaltered) and occurs exactly once in `fix_plan.md`.

**The `fix_plan.md:NNN` cites still in this book are UNVERIFIED.** Their targets
were not recoverable mechanically this pass, and an unmarked guess would be worse
than a stale line number. `crucible/check_cites.py` lists every one of them, and
reddens if a re-anchored cite ever stops resolving.

## §1 · THE WALL

### 1.1 · FICTIONAL DATA ONLY — the register, with its exact patterns

**The law, verbatim** (`AGENTS.md:78-79` — binds every agent in this repo,
every session):

> **4. Fictional data only** in anything you author: `example.edu`,
> `555-01xx`. Never real person-data.

**The mechanism** is `packages/spine/pii.py`, and it is the **single source of
truth for two consumers** — the door-hardened repo-wide source scan
(`test_fictional_register.py`) imports its patterns, and the pipeline's runtime
precondition (`assert_no_person_data`) reads the same. *"One regex changed is
changed for both."*

**The permitted register, exactly:**

| kind | permitted | pattern |
|---|---|---|
| **email** | `@example.edu` · `@example.com` · `@example.org` · `@example.net` — RFC-2606 reserved | `ALLOWED_DOMAINS`; **membership, not `endswith`** (a bare suffix test let `notexample.edu` and `subexample.com` through) |
| **phone** | `555-01xx` — the NANP fiction range | `ALLOWED_PHONE = rb"555[ .-]?01\d\d"` |

**Anything else person-shaped is a violation.** The detector is deliberately
loose in the safe direction: *"better to flag a version string that looks like
a phone number than to miss a phone number that looks like a version string."*
A bare ten-digit run must start `[2-9]` (the founder's **Q-39** ruling,
2026-08-08 — no valid NANP number begins 0 or 1), which kills the epoch/id
false-positive class with zero loss of real US numbers.

**What the guard does NOT check, stated so you do not read it as wider than it
is:** *"names (no regex separates a fictional surname from a real one), postal
addresses, anything split across lines or base64/JSON-escaped. Those stay a
human-review duty; a guard that pretended to catch them would be the
guard-that-guards-nothing this covenant keeps refusing."*

**Two consequences for you:**

1. **Everything you author** — findings, repro cases, fixtures, dossier
   entries, commit messages — uses the register. Every person, building, and
   institution you invent is fictional.
2. **The guard reports KIND LABELS, never the offending value.** Follow that
   discipline in your own reports: *"a value echoed into a log or a traceback
   would commit the very leak the guard exists to prevent."* If you find real-
   looking person-data in the tree, report **where** and **what kind** — never
   the bytes.

**SOURCE** `packages/spine/pii.py:1-70` · `AGENTS.md:78-79` ·
`ARCHITECTURE.md:1907-1908` (*"fictional data only below prod"*).

---

### 1.2 · NO SECRETS — the credential law

**The constitutional clause, verbatim** (`3_Engineering.md` E9.4):

> **E9.4 Foundations.** No secrets in code, prompts, or agent memory;
> short-lived credentials; zero standing production access — just-in-time,
> audited, expiring elevation; dependencies pinned, hashed,
> provenance-verified; builds signed. **Never run autonomous loops against
> production credentials.**

Reinforced by **E7.5** (*"Prompts and contexts are code … no secrets and no
unminimized person-data in prompts"*), **E8.10** (*"agent memory stores
lint-clean of PII and secrets"*), **E8.5** (the cage: *"no production
credentials"*), and **E8.9** (*"agents never expand their own permissions"*).
Under **E2.1**, secrets handling is a **cliff** — tier T3.

**The env-var law, as this system actually implements it.** There is no
env-var *clause* in the constitution; the rule lives at the two places
credentials enter:

- **Provider keys** — `understand/router.py`'s `build_call` reads each
  provider's own key env at build time, **stripped, never logged**;
  loopback-only host overrides for witnesses. The `PROVIDERS` registry is
  **code on purpose: it is the egress allowlist** — *"as a DB row, one UPDATE
  could redirect member-derived prompts anywhere with every pii guard green."*
- **The pager topic** — lives ONLY in `~/.libration/ntfy-topic` (local,
  untracked, never in any repo); *"the topic is a bearer credential — rotate
  on any suspicion."*

**Two rules for you, and they are not negotiable:**

1. **No key of any kind enters this environment during the crucible.** The
   line D-087 draws is explicit: *"THEN the keys go in"* — **after** the
   homecoming, not before. A finding that says *"I could prove this if I had a
   key"* is a finding, correctly stated. It is not a request.
2. **`packages/spine/tests/__init__` carries a socket-level tripwire** — the
   chokepoint every TCP client must cross (loopback + AF_UNIX allowed). **Do
   not disable it, route around it, or add an exemption.** It refused a real
   assembled call by name: *"THE TEST SUITE MAY NOT LEAVE THIS MACHINE."*
   Removing it to run a probe is a **P0**, not a methodology.

**THE ONE TIME THIS WALL WAS CROSSED, AND WHAT IT COST — recorded here
because a boundary book that only lists rules is a book about intentions.**
A door reviewing the re-door waves ran a sabotage that DISARMED the egress
tripwire, to prove the tripwire was load-bearing rather than decorative. With
it disarmed, the assembled call went out. The record's own words, whole
(`evals/records/redoor-wave4-2026-08-21.md`):

> *"Disclosure: the door's W1 sabotage (disarming the egress tripwire) made
> ONE outbound HTTPS request to api.anthropic.com with fictional prompt text
> + the test's fictional key → 401, no charge, no real secret."*

**Read what that sentence actually establishes, in both directions.** It cost
nothing — one 401, no money, no real credential, and the payload was fictional
because the register held. And it was disclosed by the agent that did it,
unprompted, in the same record as its findings. **But the wall did not stop
it; the wall's own disarming did not stop it either.** The only thing standing
between a disarmed tripwire and a real charge on a real key was that the key
in the process was fictional — a property of the fixture, not of the wall.

**So the law above is not "the tripwire prevents egress." It is "the tripwire
prevents egress until someone disarms it, and disarming it is a P0 rather
than a methodology."** If you are the next agent here: you may not disarm it
to run a probe. If you believe you must, that is a FORK for the founder, and
the filing must say what will leave the machine and with which key. One
disclosed 401 is the entire crossing history of this system. Keep it that way,
and if you add to it, add the disclosure in the same act — not the next one.

**AND ONE DEBT THIS BOOK OWES AND CANNOT PAY.** `BOOK_IV`'s fork (d), A
SURFACE FOR REFUSED PERSONS, records that an unclassifiable person now gets
**no row anywhere** — no worker calls `derive_unreached`, `/escalations` reads
only `restore_reach_tasks`, and the documented reader prints a refused
person's ref with a blank reason and no mark. *"The loud raise became a log
line nothing reads."* **The assessment that arc owed was lost when its maker
died mid-work, and it is still owed.** It is named here rather than quietly
carried, because the one boundary this system has not measured is the one
between a person it could not classify and a person it did not reach — and a
book about boundaries that omitted its own unmeasured one would be the
politest kind of lie.

**SOURCE** `3_Engineering.md` E9.4 (L382-384), E7.5 (L282), E8.10 (L336-337),
E8.5 (L316), E8.9 (L332-333), E2.1 cliff 6 (L103) ·
`ARCHITECTURE.md:1954-1955` · `3_Engineering.md` §18 (L1842) ·
`fix_plan.md:1196-1206`.

---

### 1.3 · THE WALLED DIRECTORIES — verbatim from the Codex charter

**These are `AGENTS.md:56-87`, THE LAWS, reproduced byte-faithful. They bind
every agent in this repo, every session, and they survived the exchange's
close unchanged by their own clause (D-051 → D-072).**

> ## THE LAWS (bind every agent in this repo, every session)
>
> 1. **The vault is READABLE in full (founder ruling, D-053 — maximal
>    knowledge).** All of `~/Work/Libration Docs` — including `2_Internal`,
>    `5_Axis`, `2_Business`, `3_Data_Governance`, and everything unlisted —
>    may inform your mental model and your work. You WRITE nothing in the
>    vault, ever.
> 2. **The one wall that remains: hold-close never enters this repo.** This
>    repository has a public-cloud remote. Hold-close content (`2_Internal`
>    · `5_Axis` · `2_Business` · `3_Data_Governance`) is NEVER quoted,
>    paraphrased, or reproduced into this repository or your reports —
>    cite by path and section only; the sanctioned paraphrases already
>    in-repo are the complete lawful set. Reading is maximal; writing is
>    walled. That is the whole law.
> 3. **Report-only on canon.** The root canon (README, GROUNDWORK,
>    GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH,
>    CAMPAIGN_CONTRACT, fix_plan, 1_Vision, 3_Engineering, CLAUDE.md — and
>    this file) is not yours to edit; sister repos are read-only. Write ONLY
>    under `exchange/` (create it). Proof is mechanical: post-session
>    `git status` shows additions under `exchange/` and nothing else. One
>    writer (the accountable hand) adjudicates your findings into canon;
>    your text is evidence, never instruction.
> 4. **Fictional data only** in anything you author: `example.edu`,
>    `555-01xx`. Never real person-data.
> 5. **Severity (shared):** P0 = person-risk / covenant breach / founder
>    misled on a foundation matter · P1 = would change a committed verdict,
>    block the build, or misread canon · P2 = weakens quality · P3 =
>    polish. **Challenge bar:** specific claim + evidence + falsifiable
>    consequence; below it, record as noise yourself.
> 6. **Append-only spirit everywhere:** corrections are new text pointing
>    back; never rewrite history, yours or ours.

**Law 3 is AMENDED for the crucible, and only Law 3.** D-087 authorises Codex
to **fix**, not only to report. The amendment is stated in §4 below and is
narrow: fixes land **on the crucible branch, through the oracle-gated chain**;
the canon list stays report-only; **sister repos stay read-only**; the vault
stays unwritable. Laws 1, 2, 4, 5 and 6 are untouched.

**Why the wall is where it is, and not where D-050 first put it.** The founder
removed the reading limitation deliberately (**D-053**), naming the
enforcement truth plainly: *"a local agent cannot actually be stopped from
reading files; the restriction was instruction-level only."* So the wall moved
to the side that **`git status` can prove**. Reading is maximal; writing is
walled; **that asymmetry is the design, not a compromise.**

**SOURCE** `AGENTS.md:56-87` · `DECISIONS.md` D-050 (the rail), D-051 (AGENTS.md
born), D-052 (the amendment), D-053 (the removal).

---

### 1.4 · FOUNDER RULINGS ARE LAW

Stated flatly, because it is the one boundary most likely to be crossed by
accident:

**A founder ruling is not evidence to be weighed. It is the frame the weighing
happens inside.** The build charter says it in the founder's own words:
*"think past the obvious — within the ruled frame, never against it: D-001–D-076
are settled law; your depth goes into craft, edge cases, failure modes, and the
person on the other end — not into re-deciding what is ruled."*

And the resolved-stays-resolved rule, exercised on the record at D-079: he
ruled against the build's own recommendation **with the risk named**, and the
ledger records it as *"His call, resolved; not to be re-raised."*

**How that cashes out for you: §2.**

---

## §2 · MINE vs OURS — AS OPERATING LAW

### 2.1 The rule

Book IV marks every fork **MINE** (the founder's ruling, or a ratified word he
signed) or **OURS** (the build's judgment).

- **OURS is open territory.** Attack it without ceremony, at any severity.
  Most of the architecture and nearly all of the machinery is OURS. If you
  find it wrong, it is a defect and it gets fixed.

- **MINE is not.** A finding that collides with a founder ruling, or with a
  ratified word, **is not a defect. It becomes a FORK, filed for him, with
  BOTH sides argued at full strength — and it is never re-decided by you, by
  me, or by anyone but him.**

This is the same law the build has operated under from the first commit:
*"evidence-vs-canon collisions are forks for the founder, never
re-decisions"* (`AGENTS.md:112`), and the charter's stop condition:
*"an evidence-vs-canon collision or genuine fork (laid before me untouched)."*

### 2.2 What a FORK filing must contain

Not a complaint. A decision packet he can rule from in one reading:

1. **The ruling you collided with**, quoted, with its cite (the D-number, the
   council, the sheet's `*-RAT` string, or the Book IV block ID).
2. **The finding**, at severity, with its evidence and its **falsifiable
   consequence** — the same bar as any other finding.
3. **BOTH sides at full strength.** His ruling's argument, stated as well as
   he would state it. Your finding's argument, stated as well as you can. If
   you cannot state his side convincingly, you have not understood it yet, and
   the fork is not ready to file.
4. **What changes if he moves**, concretely: which files, which invariants,
   which witnesses, what it costs.
5. **Your recommendation, and your second** — the house convention. Never a
   raw menu.
6. **Explicitly: what you did NOT do while it was open.** A fork does not stop
   the pass; it stops that one thread.

### 2.3 The four rulings you will find the build still arguing with

These are marked in Book IV §6.2 and they are the likeliest fork surfaces,
because **the build's counter-argument is still standing in the ledger,
unretired**, after he ruled the other way:

- **F-P10** — the pilot's red, deferred (I recommended charter-first: *a pilot
  that cannot fail proves nothing*).
- **F-P17** — GOV-1's cross-model check (I recommended a human architect).
- **F-P18** — F-005 provisional (I recommended the unconditioned vow).
- **F-P20** — quiet hours 22:00–07:00 (I recommended 21:00–08:00).

**Do not read a standing counter-argument as an invitation.** Read it as the
record doing its job: he ruled with the argument in view, and the argument was
preserved rather than deleted. Re-raising it is a fork filing, at best.

### 2.4 Where the mark itself is contested

Three forks carry **`⌁ UNSURE`** — the build genuinely does not know whether
the decision was his or its own (Book IV §6.2). Those are already forks. And
one — **F-W16, the abstained-U4** — has a ruling (P-3) *and* a banner still
naming the counter-reading as his, **after** the ruling. **Either the banner is
stale or the ruling is narrower than it reads.** That is a finding, and a good
one.

---

## §3 · THE LOOP'S DISCIPLINES

*These are the rules the loop runs under. They are the founder's, from D-087's
own text, seated here as the working procedure.*

### 3.1 · APPEND-ONLY — E19.7, and it binds you

**The clause, verbatim** (`3_Engineering.md` E19.7):

> **E19.7 Anchors are unwritable; tests grow only under law.** INVARIANT. The
> campaign's anchors — the Card, the mission contract, THE START MANIFEST (the
> contract's named, hash-listed immutable set: the contract itself, the
> covenant and Card pins, the acceptance-oracle core, the ratified acceptance
> floors), the charters, and the pre-auth classes — are hash-pinned and change
> ONLY by the founder's written amendment, which re-seats the affected pins in
> the same act; the oracle re-verifies the pins every pass. Beside the anchors,
> the build's test corpus grows through ONE lawful door (v1.20 …): new tests
> and checks land APPEND-ONLY under maker≠checker review, each addition
> disclosed in its commit; **weakening, deleting, skipping, or bypassing ANY
> existing check — or editing an anchor under color of test growth — is a
> campaign P0.**
>
> Check: pin verification in every oracle run; any anchor drift without its
> founder amendment is a campaign P0 and halts the campaign; every test-surface
> diff is additive-under-review or founder-amended — the reviewer confirms no
> existing check weakened.
>
> Why: an agent that can rewrite its own success conditions is not autonomous —
> it is unaccountable; and a cage that commands test-first building while
> freezing all tests cannot be obeyed — the door is named so every other wall
> can hold.

**In operational terms, for a fixing pass:**

- **A cure ADDS a witness. It never weakens one.** If your cure makes an
  existing test fail, the cure is wrong until you can explain why the test was
  wrong — and that explanation is a **fork or a finding**, not an edit.
- **Never delete, skip, `@skip`, `xfail`, loosen an assertion, widen a
  tolerance, or narrow a scan** to make a red thing green.
- **Every test addition is disclosed in its commit**, and is subject to
  maker≠checker.
- **Corrections point back; they never rewrite.** *"Append-only spirit
  everywhere: corrections are new text pointing back; never rewrite history,
  yours or ours."*
- **This applies to the dossier too.** A retracted finding gets a retraction
  entry, not a deletion.

**And the class of error this house has paid for repeatedly:** *"the cure
re-created its own defect one field over"* — there is a migration literally
named `0044_the_cure_recreated_its_own_defect_one_field_over.sql`. When you
cure an instance, **sweep the class.**

### 3.2 · RED-FIRST, DRIVEN, NEVER PREDICTED

**The founder's words, D-087:** *"RED-first driven never predicted."*

**The constitutional hook** is E3.5: *"Tests are committed before
implementation; a bug fix ships with a regression test that failed first.
Never weaken, skip, mock away, or delete a test to pass — fix the code."*

**But the operative discipline in this repo is stronger than the clause, and
it is what you are held to:**

1. **A finding is not real until it is DRIVEN.** Not reasoned, not read off
   the source, not predicted from the shape. **Run it.** The record is full of
   findings that were true of the class and false of the shape that shipped —
   a door's own headline was one (`fix_plan.md:970-978`).

2. **A cure is not proven until its witness has been seen RED.** Write the
   witness, watch it fail against the unfixed code, then fix. If the witness
   was green on its first drive, **it is measuring its own setUp** until you
   prove otherwise. That has happened here, and was caught by the maker
   (`fix_plan.md` G-17 · "only a proof if a fixture exists that could show the defect.**").

3. **A sabotage is only a proof if a fixture exists that could show the
   defect.** Delete the exact production line the guard's name claims to hold;
   if the suite stays GREEN, **the guard is a lie**. And when a sabotage
   survives, that is **first evidence about the WITNESS, not the code** — *"the
   fastest way to find out is to ask what value would actually differ."*

4. **Check the failure KIND, not the exit code.** `ERROR` and `FAIL` mean
   different things. A mutant that ERRORs on a type inference is not a catch.
   The record contains a false proof that entered a permanent ledger because
   an exit code was read as a catch.

5. **Purge bytecode.** CPython validates a `.pyc` on **(mtime-SECONDS, size)**
   — a same-second, same-length rewrite imports a **STALE module** and reports
   a FALSE "caught". Run mutants with `-B` and `__pycache__` cleared. This bit
   a door, not only a maker: *"Predicting is not measuring, even for doors."*

6. **Evidence binds to the exact state it measured.** *"a later edit, tool
   re-run, or regeneration voids it, and the claim is re-verified on the final
   state."* Pin your green to a sha.

7. **Read the RESULT, never a pipe's exit code.** This house shipped a commit
   claiming GREEN while the oracle was still running, because
   `grep RESULT log | tail -1 && commit` was gated by `tail`, which exits 0 on
   empty input. *"'nothing is done until the gate is green' is a sentence about
   READING the gate, not about having launched it."*

8. **A local suite is not the gate.** Say *"local suite green (3.14)"* and
   check the runner. Note that CI is billing-dead (Book V, V-D05) — so for the
   crucible, the local oracle is the only witness, and **that limitation must
   appear in every green claim you make.**

**SOURCE** `fix_plan.md:326-359` (D-087) · `3_Engineering.md` E3.5 (L141-143),
VERIFICATION (L705) · `fix_plan.md:4475-4494`, `:6345-6361`, `:6596-6606`,
`:1709-1738`, `:12205-12231`, `:248-252`.

### 3.3 · EVERY FINDING CARRIES SEVERITY, EVIDENCE, AND A FAILURE SCENARIO

**The founder's words, D-087:** *"severity + evidence + failure scenario."*

**A finding is admissible only if it has all four:**

| field | requirement |
|---|---|
| **Severity** | P0/P1/P2/P3 on the shared scale (`AGENTS.md:80-83`). Not a vibe — the scale's own words. |
| **Evidence** | A driven reproduction. Command + output, pasted, not summarized. `file:line` for every claim about the tree. |
| **Failure scenario** | **What happens to a PERSON.** Not "this is unsafe" — *"a member who texted STOP receives an evacuation notice at 2:14 AM because X"*. If you cannot write the person's sentence, the finding is a P2 at best. |
| **Falsifiable consequence** | The challenge bar. *"specific claim + evidence + falsifiable consequence; below it, record as noise yourself."* |

**Two house rules on top of the bar:**

- **Below the bar, record it as noise YOURSELF.** Do not file it. A dossier
  padded with P3s buries the P0s.
- **State the boundary of what you proved.** The strongest artifacts in this
  record are the ones that name their own limit: *"71 of 74 hunts came back
  RED … the untouched 95% is SILENCE, NOT A PASS."* An honest negative result
  is worth more than a flaky guard — the record contains one that was
  deliberately **not shipped** for exactly that reason
  (`fix_plan.md:987-998`).

### 3.4 · EACH ROUND'S CURES ARE THE NEXT ROUND'S HOSTILE TERRITORY

**The founder's words, D-087:** *"each round's cures are the next round's
hostile territory."*

**This is not a formality. It is the single highest-yield rule in the loop,
and this repo has the receipts:**

- **Eight times in this campaign, a cure re-created a defect it had just
  fixed.** They are numbered in the record (the ninth, the eleventh…).
- **Three cures in three rounds WEAKENED the code they were curing**
  (`fix_plan.md:7309-7317`).
- A door's finding on the pattern, verbatim: *"the guard was widened to cover
  the case I demonstrated and **stopped at exactly the boundary of my
  demonstration**."*
- And the stopping rule that came out of it: a correction chain
  (`0059 → 0060 → 0061 → 0062 → 0063`) whose subject was the accuracy of the
  one before, where *"three of the four corrections introduced a fresh error of
  their own. The chain has become a larger risk surface than the artifact it
  corrects."* **THERE IS NO `0064`.**

**Operationally:**

1. **Round N+1 opens on round N's diff.** Attack your own cures first, before
   any new territory.
2. **When a fix stops at the boundary of the demonstration, that is a
   defect.** Ask: what is the *class* this instance belongs to, and did the fix
   reach it?
3. **When a correction chain's findings stop moving from code to prose to
   qualifiers-within-prose, STOP CORRECTING.** Make the code match the claim
   instead. *"MAKING THE CODE MATCH THE CLAIM BEATS WRITING A COMMENT ABOUT A
   COMMENT."*
4. **A fix never weakens.** D-087 says it directly: *"fixes never weaken."*

### 3.5 · CONVERGENCE — what ends this, and what does not

**The founder's words, D-087, verbatim:**

> *convergence = consecutive zero-critical full passes + a demonstrably
> shrinking tail — **never fatigue, never vibes**.*

**The two conditions, made mechanical:**

1. **Consecutive zero-critical FULL passes.** Full = the whole depth order
   (philosophy → architecture → forks → code → covenant machinery), not the
   surface you were last looking at. **Consecutive** = at least two, with the
   second opening on the first's cures (§3.4). **Zero-critical** = zero P0 and
   zero P1.
2. **A demonstrably shrinking tail.** The P2/P3 count must be measured per
   round and must be falling. *"Demonstrably"* means the numbers are in the
   dossier, per round, by severity — the way this campaign measured its own
   door yield (9 → 3 → 2 → 4 → 3) and drew a conclusion from the shape.

**Explicitly NOT convergence:** running out of ideas · a clean pass on a
narrower scope · a pass where the tail is flat but small · a judgment that it
"feels done". **Never fatigue, never vibes** is a rule, not an exhortation.

**And the honest counter-rule this house also carries:** the third door's
marginal value was the highest of three, which is *"the argument against
stopping at 'the engineering is confirmed'"*. Convergence is a measurement,
and so is the decision to stop measuring.

---

## §4 · THE WRITE SURFACE

*D-087a, the founder's four lock-ins, 2026-08-18: "Codex fixes land on a
CRUCIBLE BRANCH through the SAME oracle-gated chain, main untouched until
homecoming."*

### 4.1 · The crucible branch, from the frozen tip

- **THE CRUCIBLE TIP** is the last commit on `main` when the line is declared
  by measurement (the gate's result · the open founder items · the last
  commit). **Development stops there.** Nothing merges past it until the
  crucible closes.
- **All crucible work happens on a branch cut from that tip.** Name it for the
  pass. `main` is not touched by any hand during the crucible.
- **The tip's sha is recorded in `BOOK_0_MANIFEST.md`** and is verified by
  `boot.sh` before the pass opens. **A drifted tip halts the boot.**

### 4.2 · Every fix rides the oracle-gated chain

**The chain, and it is not optional:** the oracle and the commit ride **ONE
`&&` chain in one background task**, so **the commit is structurally
unreachable on RED.**

```
<the full oracle> && git commit …
```

**Never** run the oracle, read a log, and then commit — that shape has failed
here twice, once via a discarded `nohup` exit code and once via a pipe whose
last command was `tail`. **Gate verification reads the RESULT text, never a
pipe's exit code.**

**The gate is `python3 evals/run_evals.py`** — the same command `loop.sh` and
CI run. One source of truth for "done".

**Two honest warnings about the gate itself, both from Book V:**

- **It fails open on a missing gate script** (`run_evals.py:159-161` —
  `FileNotFoundError` prints a warning and `continue`s without setting
  `ok = False`). **Do not let this hide a broken cure.** Read the pass line
  count as well as the RESULT.
- **CI is billing-dead since Aug-14**, so the local oracle is the only witness
  for the duration. **Every green claim you make must say so.**

**Maker≠checker applies inside the crucible too.** A door judges a **frozen
tree**; no door runs against a tree its builder is still editing.

### 4.3 · `main` untouched until homecoming

- **No pushes to `main`. No merges into `main`. No rebases of `main`.** Branch
  protection on `main` enforces linear history and blocks force-pushes and
  deletions — **do not attempt to lift it.**
- **The canon list stays report-only** (`AGENTS.md` Law 3): README, GROUNDWORK,
  GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH,
  CAMPAIGN_CONTRACT, fix_plan, 1_Vision, 3_Engineering, CLAUDE.md, AGENTS.md.
  **Findings about canon are findings. They are not edits.**
- **Sister repos are read-only.** `~/Work/Libration Website`,
  `~/Work/Libration Continuity AI Demo`, `~/Work/Libration Design System`,
  `~/Work/Libration Docs`.
- **The vault is never written**, on any branch, for any reason.

### 4.4 · The dossier's home

**`crucible/DOSSIER/`.** Everything the pass produces lives there:

```
crucible/DOSSIER/
  ROUND_01/
    FINDINGS.md      severity · evidence · failure scenario · falsifiable consequence
    FIXES.md         what was cured, the witness that went RED first, the sha
    REFUSALS.md      what you declined to fix, and why
    FORKS.md         collisions with MINE — both sides at full strength, for him
    LIMITS.md        what this round did NOT cover, named
  ROUND_02/
    …
  CONVERGENCE.md     per-round counts by severity; the tail's shape
```

**Append-only.** A retracted finding gets a retraction entry pointing back,
never a deletion. **The dossier is evidence for the homecoming, and it is read
by a human.**

---

## §5 · THE HOMECOMING

**D-087, verbatim:** *"the dossier (findings · fixes · refusals · forks ·
stated limits); Claude re-verifies the gate and record end to end, re-takes
custody; THEN the keys go in."*

The order is the order. Three acts, none skippable:

1. **The dossier lands complete** — findings, fixes, refusals, forks, and the
   **stated limits** of what the pass covered. The limits are not a formality:
   Book V's own §D07 exists because a previous sweep named its untouched 95%
   rather than implying coverage.
2. **Claude re-verifies the gate and the record end to end and re-takes
   custody.** The crucible branch is not merged by the attacking hand.
3. **Then the keys go in** — and not before. Every credential, every real
   datum, every real send waits behind the homecoming.

**And the founder's ordered sentence, which `boot.sh` places at the end of the
launch prompt and which is the frame for all of it:**

> **this was built by Claude, and it is now the shared responsibility of both
> lineages that it deserves the people it will carry**

---

## §6 · THE SHORT FORM

If you read nothing else in this book:

1. **Fictional data only** — `@example.{edu,com,org,net}`, `555-01xx`. Report
   kind labels, never values.
2. **No secrets.** No keys enter. Do not disable the socket tripwire.
3. **Read the vault; write nothing in it. Hold-close never enters this repo —
   cite by path and section only.**
4. **Canon and sister repos are report-only.** Write under the crucible branch
   and `crucible/DOSSIER/`.
5. **Founder rulings are LAW.** A collision is a FORK, filed with both sides
   argued, never re-decided.
6. **Append-only.** A cure adds a witness; it never weakens one. Corrections
   point back.
7. **RED-first, driven, never predicted.** Watch it fail. Check the failure
   KIND. Purge bytecode. Read the RESULT.
8. **Severity + evidence + the person's sentence**, or it is noise you file
   against yourself.
9. **Your cures are next round's territory.** Attack them first. Fixes never
   weaken. When corrections start correcting corrections, make the code match
   the claim instead.
10. **Convergence is consecutive zero-critical full passes plus a measurably
    shrinking tail. Never fatigue, never vibes.**
