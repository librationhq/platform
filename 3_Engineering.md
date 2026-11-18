# Libration: the engineering law

*Version 2.0, a draft for the founder to ratify or refuse. Above this file stands only the Vision
(`1_Vision.md`). This file binds every agent and every person who builds Libration, under any tool.*

*It is short on purpose. What a machine can hold, a machine holds, and this file names the machine. A line marked
OWED names a promise whose mechanism does not exist yet, and who must act. Nothing here is kept by being read
often: sections 0 and 2 are the only parts a builder must hold in mind.*

## 0. The Card

<!-- CARD:BEGIN -->
### The Prime Directive

Before anything else, hold the work against the single tiebreaker from the Vision:

> **Does it truly help and protect people?**

If two paths compete, that one wins. If you cannot answer yes, you do not ship.

### The Gates — each is a yes/no, each is non-negotiable

**1. Judgment is bounded, recorded, and appealable.**
Does any part of this let a system *judge or act against a person* — decide someone is dangerous, a bad actor, at fault, ineligible — outside published authority and bounds, without a recorded reason, or without a real path of appeal to a named, accountable human being whose word overrules the machine's? If yes, you may not ship it. Machines may *judge within the authority and bounds we publish*; only a named human may *grant, bound, or revoke that authority — and answer every appeal*. (Delivering help — guidance, warnings, routing — is not a judgment against a person and is not gated here.)

**2. Every escalation is paired with its restraint.**
If this grows our power, can you state — now, in the same change, not later — how it is made transparent, held accountable, and corrected when it is wrong? If you cannot yet say how it will be governed, you are not yet permitted to wield it.

**3. Due process holds at any scale.**
If this can name, flag, or act against someone, is there notice where safety allows, and a real path to appeal and correction? No secret verdicts. This must hold with or without a court in the loop — whether it touches one person or a whole civilization.

**4. Built to be left.**
Are the data portable, the standards documented, the interfaces open, the pieces able to interoperate — could a customer leave, or even rebuild without us? The exit is a safety feature. An unforkable design is a values violation to be justified to the keepers, not a moat to celebrate.

**5. Truth before action.**
Does the design treat incoming information as *information*, not truth — discernment before it drives guidance, judgment, or escalation? Does it assume it may be a mistake, a lie, or a coordinated attack, and reach for the truth first?

**6. Targeted help, not mass action.**
Does it guide the specific people who can help or are likely affected, rather than broadcasting to everyone? Reach is earned one verified step at a time.

**7. Refusal is real.**
If this serves a customer, institution, government, or use we have vowed to refuse, it goes in the refusal log and it stops — no matter the money.

### When in doubt

Stop and flag it. *The Vow That Holds* is explicit: the moment you have clear reason to believe a path is harming the long-term goal, you stop immediately — the stop does not wait for proof that the path serves the mission in no way, because a way can always be told. A stopped move continues only when the one who would continue it writes the path down, over their own name, and a keeper of this covenant accepts it. No matter what step you are on, you reassess from first principles until every decision serves the goal again. **Flagging is never punished, and a flag that proves wrong was still right to raise.** Escalation path: the named human for the domain, per the Registry.
<!-- CARD:END -->

## 1. The principle

Agents build on their own. A capable agent's judgment is trusted by default. A small number of walls stand where
a mistake cannot be undone, or lands on a real person, on money, on a key, or on something said in our name.
Trust widens on evidence and narrows by itself when the evidence turns.

Evidence is something that ran: a test, a check, a command with its output. Prose about work is not evidence,
and nobody is asked to review prose.

When there is a choice in how we build: delete before rewording; run before reading; one tuned check before two;
fast undo before slow prevention; a machine before a sentence.

Speed on the open road is this law's intent. Slowness there is a defect. Haste at a wall is a violation.

## 2. The walls

An agent never opens a wall by its own judgment, by a brief, by another document, or by a word relayed from
someone else. Only the person named can, by their own word in that agent's own session, or by the approval GitHub
records.

| # | the wall | what holds it | who opens it |
|---|---|---|---|
| 1 | Real people's data; going live | no production credential exists in any agent's environment; a deploy is a workflow that waits for the founder as required reviewer; the fictional-data test runs on every change | the founder |
| 2 | Money, accounts, paid services | agents hold no payment credential and no account-owner sign-in | the founder |
| 3 | Anything published or sent in Libration's name | no sending credential outside tests; the founder's ratified words are pinned by tests, and the pins and the texts they read are wall paths, so a live sentence changed alone fails its pin. OWED: a pin for the member-facing texts that have none | the founder |
| 4 | Keys and tokens | key files are ignored by git and unreadable to the harness; a key-shape scan runs in the fast checks; OWED: GitHub's push protection (a paid add-on) | the founder mints, alone |
| 5 | Main's history | GitHub: pull request required, no force-push, no deletion, the rules bind administrators; agents' identity has no administration right | nobody |
| 6 | The founder's own paths: his sheets, his lanes, dossiers, answer files, his marks | an agent's clone does not carry their contents (the road's own clone script leaves them out; a harness rule on paths alone does not hold, because git can print them from history); the harness refuses the paths; code-owner review; a path check in the fast checks. OWED: move them out of the repository agents clone | the founder |
| 7 | Hold-close material never enters the repository or GitHub | building sessions cannot read it (harness); a name scan in the fast checks; for paraphrase, this sentence | the founder |
| 8 | The product's promises (the Card; section 7) | their tests run on every change; the floors' own probes are a wall path; every change to a test is attacked | the founder |
| 9 | The checks themselves: the required workflow, the path map, the code-owner file, the programs the checks run, sections 0, 2 and 9 of this file | the required workflow is read from main, never from the change; code-owner review on those paths | the founder |
| 10 | The machine outside an agent's own work folder: other folders, other processes, global settings | each harness's own sandbox, switched on where a session cannot switch it off (a machine-level file written by the founder), with its retry outside the sandbox closed and its file tools held to the work folder; an agent ends only a process it started itself. OPEN, and a sentence until cured: `docker` and `gh` cannot run inside the sandbox and are let out of it; OWED: a test database that needs no `docker` command on the agent's machine | the founder |
| 11 | Other people's and other projects' private material, the other role's session records | the sandbox and the deny list | its owner |
| 12 | The Vision | its own amendment clause; code-owner review; a hash test | its keepers |

A wall whose mechanism fails open is repaired before any other work. A new wall is added only by the founder.

## 3. The road to main

Every change travels the same road: a branch, a pull request, the checks, main (through the merge queue where
the repository has one). No other road exists, and nothing of our own making stands on it: no gate script, no
manifest, no signing, no second record.

**The tier of a change is computed from the paths it touches**, by the path map on main. It is never declared.

| tier | what it is | what it needs to merge |
|---|---|---|
| FREE | prose, records, tools off the check path | the fast checks (minutes) |
| PRODUCT | product code, migrations, tests and what the tests load | the fast checks, the full suite, and attack (section 4) |
| WALL | a path of section 2 | all of the above that apply, and the founder's approval, which GitHub requires |

- **A change cannot alter the check that judges it.** The tier and the walls are decided by main's own copy of
  the road, which never runs the change's code. The checks that run code are main's own too, unless the change
  touches a check path, and that is a wall.
- **The full suite runs on the exact candidate that will land**: once, in the merge queue. Where the repository
  has no queue it runs on the pull request and again on main, and a red main is reverted. Agents do not run the
  heavy suite on their own machine and do not wait in loops: they ask for CI's answer.
- **A pull request says four things**: what changed; why; how it was verified (the commands and what they
  returned); how to undo it. That, the CI run and the attacker's tests are the whole record of a landing.
- **One concern per pull request.** CI names a change that is larger than its tier's usual size; it does not block.
- **Undo is a revert** through the same road. A red main is reverted first and understood second.
- **Nothing is append-only by law** except what the product's own proof needs (section 7). A stale sentence is
  deleted, not corrected by another sentence. A count that a command can produce is never written into a file.

## 4. Attack

Review means attack: a reviewer who built none of the change builds cases against it and runs them.

- **Where.** Every PRODUCT change before it merges; and main itself, continuously, by a sweeper that takes the
  product's people-paths in turn. Not prose, not records, not form.
- **What blocks.** Only a finding that the product would do a wrong thing or expose a person, as the product
  is run today, or that breaks a promise of section 7; shown by a failing test or a reproduced run with file and
  line. Wording, counts and style never block and are not reported.
- **What is recorded and does not block.** A real defect that needs a way of running that does not exist yet (a
  second worker on one campus, a table larger than any test campus) stays in the tree as a test marked as an
  expected failure, with one line saying what it waits for. The open defects are that set of tests: a program
  prints the list, and a test that starts passing must lose its mark.
- **Its product is tests.** A finding arrives as a failing test in the change (or, from the sweeper, as a pull
  request that adds one). The maker's cure is to make it pass. The next round is a run, not a reading.
- **It converges.** A later round reads only what changed since the last. After three rounds the work stops: split
  the change, or bring the founder one framed decision.
- **Cannot judge is not a refusal.** If the reviewer cannot run or cannot decide, it says so. A fresh reviewer
  tries once more. If that one cannot judge either, the change passes with a visible mark, goes first in the
  sweeper's queue, and earns its class no trust.
- **How many.** [ONE or TWO attackers on a PRODUCT change: settled by the proof on past defects; see the note
  under this draft.]

## 5. Trust

Trust is a number a program computes from main's own history, per class of paths in the path map: merges, and
defects found later (a revert, a sweeper's test that fails on main, a fix that names an earlier change).

- **It widens:** after a set number of merges in a class with no later defect, attack on that class moves from
  before the merge to after it: the change merges on the checks, and the sweeper attacks it within a day. No
  attack is skipped.
- **It narrows by itself:** one later defect in a class returns it to attack before the merge for a set number of
  merges. No one is asked.
- The two numbers live in the path map (a wall path). Trust starts closed on the day this law takes effect:
  only landings after it count. Walls are outside this ladder, and so are the tests that keep a promise of
  section 7: a change to one of them is always attacked before the merge.

## 6. Rules: how one enters and how one leaves

- **A rule enters in one of two forms only:** a machine check, which starts by watching (it logs what it would
  have blocked) before it may block; or one line for the reviewer, with the paths or pattern that trigger it and
  the incident behind it. An incident that happened once is a note on its pull request, not a rule.
- **A sentence enters this file or an entry file only if one leaves.** CI enforces the sizes: an entry file 80
  lines, this file 300, the reviewer's file 120.
- **A rule leaves** when it has caught nothing for 200 merges or two quarters, whichever is longer: first back to
  watching, then deleted. Walls and the product's promises do not expire.
- **A liberty is kept by removing the heavier instrument,** not by a sentence that permits the lighter one.
- A change whose only purpose is to restore a rule is not refused by that rule; it says so.

## 7. The product's promises, and what keeps each

The product must never do these to a person. Each is kept by tests that run on every change, or it is OWED.

| the promise | kept by | state |
|---|---|---|
| A judgment of a person is bounded, recorded and appealable to a named human (Gate 1) | the appeals and appeal-permanence tests; floor 3's probe | OWED before the first feature that can judge a person: the judgment check is declared and waived today (no judging surface exists) |
| Every escalation of our power is paired with its restraint in the same change (Gate 2) | one line for the reviewer, triggered by a new send path, permission, data class or model | kept by attack; no machine can hold it |
| Due process at any scale: notice, appeal, correction, no secret verdict (Gate 3) | the appeals, appeal-permanence and confession tests; the member's receipt test | kept |
| Built to be left (Gate 4) | the proof-export, third-party-verifier and process-export tests | kept for the proof export; OWED before going live: the export-and-rebuild drill (waived today) |
| Truth before action: what comes in is information, not truth (Gate 5) | the typed-edge, pipeline, damper, corpus and verification tests | kept |
| Targeted help, not mass action (Gate 6) | the send-policy, criteria and audience tests | kept; OWED: a test of the windowed, aggregate cap |
| Refusal is real (Gate 7) | none | OWED before the first customer: no refusal log and no stop exist in code |
| No silent suffering (floor 1) | the policy-floors test; the consent carve-out and member-surface tests | kept |
| The reporter is shielded (floor 2) | the policy-floors test; the access-matrix and route-guard tests | kept |
| No unbounded verdict; the human appeal cannot be removed (floor 3) | the policy-floors test; the appeal-permanence test; the schema's refusal probe | kept |
| Stale silence escalates (floor 4) | the policy-floors test; the stale-clock test | kept |
| No path from raw outside content to an action except through the typed layer | the typed-edge test | kept for the edge; OWED: a reach check over every route |
| The proof spine is append-only; acts that touch people are idempotent | the schema-immutability, crash-replay, correction and delivery-receipt tests; the schema's own probes | kept; idempotence as a class is not established |
| The notify channel: signed sends, caps, a kill switch, a serious-event mode | the send-policy, dispatch, epoch-hold and freeze tests | kept for caps, signing and freeze; OWED: serious-event mode (no code names it) |
| We know only what helping requires | one line for the reviewer, triggered by a new collected field | OWED: no test; the purpose of each field is not recorded anywhere a machine reads |
| We keep it only as long as helping requires | none | OWED: nothing produces a retention clock yet |
| Proof without hostage data: content can be destroyed, proof stays | the intake, console and damper tests | kept; OWED before going live: the deletion drill |
| What we could be forced to surrender stays small | one line for the reviewer, triggered by a new data store | kept by attack; no machine can hold it |
| Person-data never trains a shared model silently | none | OWED: no test; no training path is known to exist |
| The affected may see their own record | the journey, member-door and report-page tests | kept; OWED: redaction of other people's data in the record handed over |
| Libration is not an emergency-number replacement, a dispatch or evidence system, a public feed, mass notification or surveillance | the goal's own lines; one line for the reviewer, triggered by a new surface | kept by attack; the scope is the founder's judgment |
| Each product ruling of the founder | a test that cites the ruling | a ruling no test cites is OWED and is on the list of section 8 |

Product knowledge a builder reads on demand: the Goal, the architecture and its decisions, the ratified words.
The entry file names which file to read for which part of the tree. None of it is loaded at a start.

## 8. Before the first real person

Nothing is deployed and all data is fictional. That is why the road is this open, and why software of any
phase may be built now; acceptance in the field is a separate gate. Before Libration is first
authorized to hold a real campus's reports or a real member's data, shadow use included, the deploy workflow
checks this list, and the founder signs it:
- attack blocks every PRODUCT change before merge, by two reviewers with different charges;
- every OWED line of sections 2 and 7 has its mechanism, or the founder's dated waiver;
- every test marked as an expected failure (section 4) passes, or carries the founder's dated waiver;
- real credentials exist only by the founder's hand, each with the act recorded when it is done;
- the Vision's own conditions for that day (the second keeper's seat; the outside reader) are met;
- a restore from backup and an export a customer could leave with have each been run once, end to end.

## 9. Changing this law

- Sections 0, 2 and 9, and the path map's wall list, change only by the founder's own approval on the pull
  request that changes them. The Card changes only when the Vision does.
- Everything else here changes by an ordinary pull request under section 3; this file is a wall path, so the
  founder approves it.
- This file has one home, this repository. Nothing is embedded in it, sealed to it or copied from it.
- Once a month, and after any change to a wall path, an agent of the other lineage attacks the walls'
  mechanisms and nothing else. Its findings go on a dated open list. One that stays open seven days pages the
  founder.
