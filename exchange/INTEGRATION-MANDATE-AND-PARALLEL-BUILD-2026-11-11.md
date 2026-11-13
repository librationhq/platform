# Integration mandate and a parallel build-out: root's answer to the founder's message of 2026-11-11

Root 6319, 2026-11-11. For the founder's ruling. Nothing here is in force until he rules.

Measured by five investigators (W/8147 to W/8151) and tested by two independent checkers (W/8152 re-derived the numbers; W/8153 attacked the design). Both checkers REFUSED parts of the investigators' work; this text uses the corrected figures and says where a figure is an estimate. Main was d7baec247 when the measures began and d2644e115 when they ended (the gate documents landed in between).

---

## 1. The root cause

**In one sentence:** units were counted as done when they passed review, not when they were in main; nothing limited how many could stand reviewed and unlanded; and root kept starting.

**The landing route was not the limit.** Its serial part is 68 minutes per landing (local gate 39, CI 28), about 15 landings a day. Units were started at about 3.4 a day. The lane was in use about 12% of the campaign's hours (W/8152, B3). It mostly stood empty, waiting for a unit that was ready to land.

**What happened instead, with the figures:**

| What | Figure | Whose |
|---|---|---|
| In the first three days (2026-10-25 to 10-27), 516 workers were registered and 33 units opened, with 0 merges. The landing engine was itself an unfinished unit. | 20 reviewed units were waiting before anything could land | root |
| The count of reviewed-and-unlanded units never fell below 20 afterwards. | 20 to 27, every day since 10-27 | root |
| Root opened 25 more units while 22 or more reviewed units waited. | 25 of 58 units | root |
| Root applied ruling 241 (no landed text restates the founder's words) as a blocking check on wording. It reopened 11 of the 20 ready units. | 15 of the 17 cure rounds after "ready" were about text, not behaviour | the ruling is the founder's; making it a blocking screen was root's |
| Of 1,114 maker and checker runs, about 10% were first builds. About 45% were cure rounds, 17% re-cuts because main had moved under an old unit, 9% signing, 19% tooling for the landing route (keyword classes, about one in eight misclassified). | 10% building | root |
| The tools that would speed the route were built as more units in the same queue, and none has landed. "CI is the gate" was ruled on 2026-10-25 (A26); its unit was ready on 11-03; root held it that evening; the question was decided again on 11-10 (A57.1); it is still not in main. | 17 days | root |
| Nine ready units fell off root's own lists for two weeks. | NA-1, RP-1, RA-1, LOGIN-LOG-1, SR-1, OC-1, the MD stack, REG-1, AC-5md | root |
| The console sign-in gate (QG-1, ruling 213 of 2026-09-30) was built at least three times and never landed. Root's register called it unbuilt. | 3 builds, 0 landings | root |
| Two pauses and a drain covered 8.0 of the campaign's 17.3 days with no merge. They do not explain the debt: the 20-unit queue existed before the first of them. | 8.0 days | the pauses were the founder's orders or account limits |
| Stream P's charter counted a unit done at "reviewed and handed to L". Stream C's cited lines did too, though C's charter also says delivered means landed. | two of three charters | root wrote them |

**Rules the founder made that carried weight:** ruling 241 as written (amended 11-10); the pauses. The other rules the investigators first credited to him (the substitute procedure, keeping the bridge, one unit per pull request, the continuous pace) were options root recommended and he accepted (W/8152, B4). The "faster and wider" directive is not a cause: the registration rate was the same the day before it (W/8152).

**Not established:** no pull request merged between 2026-10-17 and 10-28, and 534 workers were registered in the four days before root 6319 began. Whether that was an earlier root session is not established.

**Still in force today, each of which makes starting cheaper than finishing:**

1. No limit on unlanded work exists anywhere. The only caps are on concurrent agents, and no slot is reserved for finishing.
2. Nothing forbids stacking new work on an unlanded unit.
3. The landing route's own tools are units in the same queue, and under the freeze they are the only new work allowed.
4. Records are owed after each landing instead of landing with it: 192 reports from 18 landings are owed today.
5. One landing at a time through a local gate, until gate-to-ci-1 lands.
6. A signature is bound to one main commit and one date, until the carry tool lands.
7. The pace rule (A58.3): run the fleet continuously at whatever the machine allows.
8. Stream P's charter still counts done at "reviewed".

## 2. Where the founder's framing needs correcting

He asked to be told. Four things:

1. **Most of the debt is not on local branches and clones.** 29 of the 35 unlanded units have their current head on GitHub. The debt is that GitHub's branches are not main. The laptop-only part is real but smaller: 6 unit heads (two reviewed and ready), plus 400 branch heads on this machine that no record classifies.
2. **The landing route does not take hours of serial work per unit.** The serial part is 68 minutes and the lane was 88% idle. What takes days is everything before a unit is ready to land. A faster lane alone will not fix this.
3. **The frontier and the consolidation are not two separate efforts.** The last capability built before the freeze (the stopped-beat alarm) is not in main. Six of the next eight capabilities the records name are the go-live blockers. They sit on the files the unlanded units touch most (`api/app.py` is changed by 13 unlanded heads, `worker.py` by 12), and several depend on units still in consolidation.
4. **Main cannot boot a second harness today.** Main's own statement of what comes next was last changed on 2026-09-12. A Codex session that boots from main, as the handoff documents tell it to, would read September's plan. The current order lives only in root's working folder.

## 3. The numbers

Definitions are part of the number. The checker found two of the investigator's definitions flattering and they are corrected here.

| Number | Value | What it leaves out |
|---|---|---|
| Unlanded units | **35** (13 reviewed and ready or in signing, 4 in rounds, 18 held) | The laptop-only tools, the decision record, the founder's rulings since A43, the constitution draft; 192 owed reports; 279 GitHub branch heads and 400 laptop heads that nobody has classified |
| Oldest unintegrated work | **29.5 days** since its first commit (LOGIN-LOG-1 and REG-1); **16.8 days** since passing a first check | Beyond the unit list it is not established: unclassified heads go back to 2026-07-28 |
| "Works" to "in main" | For the 21 units that landed: median **5.5 days**. Counting the 22 still waiting: median **at least 6.9 days**. Clocked from first ready, 90th percentile **14.7 days**. | Only **14 of 34** units reached main within a week of passing a first check |
| Signing report to merge | median 1.2 hours | not re-derived by the checker |
| Lane in use | about 12% of campaign hours | |
| GitHub Actions cost | **378 minutes per landing** this month, all in (6,802 minutes, 18 landings) | Within the included allowance that is about **4.4 landings a day** |

A program prints the first three daily: W/8147/tools/debt.py (7.5 minutes to run today; it needs to be faster and to live in main).

---

## 4. The integration mandate (text for the founder's ruling)

**M1. One main.** Work counts only when it is in main. "In main" means merged into `main` on GitHub through the landing engine and the required checks, together with its record: a manifest that names an independent checker's report by digest. A branch, a clone, a passed review or a report is not integration.

**M2. The unit.** The unit of integration is one slice of a capability that leaves main true and green by itself: one behaviour or one tool change, with its tests, its migration if it has one, and its record. A unit is small enough to build and review within one working day; if it is not, it is split before it starts. A capability that needs several units lands them one at a time, switched off until the last one is in. Nothing waits on a branch for its siblings.

**M3. All work is on GitHub.** Every commit of every unit is pushed to its unit's branch, under its harness's prefix (`claude/` or `codex/`), within the hour it is made, behind the disclosure scans. A unit head that exists only on a laptop is itself a breach of this mandate.

**M4. Starting is counted.** A unit starts only by taking its id from one allocator that every harness uses. The allocator refuses when the harness is over a limit in M5. New work is never stacked on an unlanded unit.

**M5. The limits, per harness.**
- At most **5** units started and not in main.
- At most **2** units that have passed review and are not in main.
- No unit more than **3 days** from its start to main.
- No unit more than **24 hours** from passing review to main.
- No commit of a unit on a laptop only at the end of a session.

**M6. When a limit is hit: stop starting, start finishing.** The harness over a limit starts nothing. All its free capacity goes to its oldest unit first. Within 24 hours every unit past its age is landed, cut smaller and landed, or closed with a written reason and its branch archived by tag. A closed unit leaves the count; its work is kept and may be restarted later as a new unit. No unit is held without a date.

**M7. The old debt.** The units and records unlanded on the day of this ruling are counted apart. Their count never rises. Each receives its disposition (landed, or closed with a reason) by a date the founder sets. The units the frontier depends on go first.

**M8. The numbers are always visible.** Three numbers (unlanded units, age of the oldest, time from passing review to main, with the units still waiting counted in) are printed at the start of every session of every harness, posted on main as a status that turns red past a limit, and lead every digest to the founder.

**M9. The landing route owes its side.** The limits are only fair if landing is cheap. The route therefore counts only landings in its lane, uses CI on the exact head as its gate, writes each landing's records to files no other landing touches, lands a unit's records with the unit, numbers entries in one place (the engine), scales the number of readings to the risk of the unit, and never blocks on wording that is not false about behaviour, data or safety.

**M10. Scale.** The limits are per harness, not per agent. Adding agents does not raise them. They are raised only by a ruling, on a measure: the time from passing review to main under two days at the 90th percentile for two weeks.

**M11. Where it is written.** In a rulings file; in the sealed instruction pair every harness loads at start (AGENTS.md and CLAUDE.md); in the engineering constitution by its amendment procedure; in the session-start program; and in the founder's own global instruction files for each harness.

### Is "stop starting, start finishing" right?

Yes, with two additions the measures demand.

- **Finishing must include closing.** 18 units are held today. Under a count limit they would pin the limit forever. A unit that cannot land in its time is cut smaller or closed with a reason.
- **The stop must bind where work starts, not where it lands.** A limit enforced by refusing landings deadlocks: it refuses the very landings that bring the count down (W/8153, section 4).

### What enforces it, and what does not (said plainly)

| Mechanism | Binds whom | How it is evaded |
|---|---|---|
| The allocator refuses a new unit id past a limit | every harness that uses it; Codex is told to by the sealed instruction pair | by not using it |
| Every head on GitHub within the hour (M3) | makes local-only work a visible breach | by not pushing, which the session-start print shows on that laptop |
| A scheduled job on main posts the numbers as a status, red past a limit | anyone who looks at main, the founder included | only by not pushing |
| The session-start print | Claude through its start hook; Codex only if its instructions route it there | by not reading it |
| The landing engine | every landing that goes through it | by landing with a plain pull request |

**GitHub itself enforces none of this today** (W/8153, B3). Both harnesses act as one admin account. The required checker runs from the pull request's own copy, so a pull request can edit the check that judges it. No checker's report is required. A unit made and merged by one agent would pass every required check. Closing that needs the checker judged from main's copy and the records check made required, which are settings on the founder's GitHub account (his answer A57.1 already ordered the second). Until then the mandate is held by the engine, the allocator and visibility, not by GitHub.

### What must change in the landing route (root's work; tooling is free under A56.4)

In order. Each is a small unit through a checker.

1. **CI is the gate** (gate-to-ci-1, reviewed and ready). Removes the 39-minute local gate and the bridge.
2. **The lane counts landings only.** Today the engine refuses to land while any pull request is open, drafts included. That one rule would let a second harness's test run stop every landing.
3. **Each landing's records go to its own files.** Four shared files (the plan banner, the handoff log, the register, the map) put every pair of landings on a common path: 105 of 105 pairs. Without them, 14 of 105. Then a signature rarely needs a second reading.
4. **Readings scaled to risk.** Today a unit gets a precheck, two doors, a signing reading and CI's reader: five. Proposed: one independent checker plus CI's reader for an ordinary unit; two checkers of different vantage for anything touching notices, paging, sign-in, migrations, or a checker itself. Maker and checker stay different agents.
5. **Records land with the unit**; the 192 owed reports land in bulk.
6. **The checker is judged from main's copy and names a checker's report** (closes the hole above).

### How it holds at 10 times and 100 times the agents, and where it breaks first

Estimates, from W/8149's model with the checker's correction.

1. **GitHub Actions minutes break first, and already bind.** 378 minutes per landing is about 4.4 landings a day inside the included allowance. Two harnesses will pass that. Beyond it is money, which is his, or a cheaper CI (the full suite runs twice per landing today: once on the pull request, once on main).
2. **This laptop.** It holds eight test-running agents. Ten times that needs machines elsewhere, which is money and accounts.
3. **The hot files.** `api/app.py` and `worker.py` are touched by a third of all unlanded heads. At scale they must be split by route and by job so that units stop meeting in them.
4. **Sequences.** Migration numbers, register entries, ruling numbers and the trail's chain are each "take the next number". Three unlanded units already claim migration 0135.
5. **The single lane**, at about 21 a day after step 1 and about 36 a day at most while one pull request lands at a time. Past that, a merge queue that tests batches, which needs his ruling because the queue performs the merge.
6. **At 100 times no single-lane design holds.** It needs batches, split files, sequence-free numbering and compute off this machine. That is a redesign to do when 10 times is working, not before.

The limits in M5 are what keep the system honest while those are built: they cap what can pile up no matter how many agents exist.

---

## 5. Running both efforts at once

### What Codex can build on

- The frontier leans on four unlanded units: **hr2-tell-first** (in rounds), **the stopped-beat alarm** (in re-cut), **PG-2** (held, refused once, stacked on an old base) and **REG-1** (ready since October).
- Only one of the next capabilities truly leans on nothing unlanded: **the deflection-rendered callback bound to a capability** (a go-live blocker). Unlanded prior work exists for it from 2026-10-11 and needs a decision: reuse or rebuild.
- The console sign-in gate (QG-1) looked independent and is not: hr2's unlanded test holds an exact table of public routes, including the four QG-1 would gate. Whichever lands second breaks the other (W/8153, B1). It opens when hr2 lands.
- The records name five different items as "first". The order is a question for the founder (section 7).

### The design root recommends

**One landing route. Units split between the harnesses by name, recorded in main. Two phases.**

**Phase 1, from his ruling until three things are in main** (root's estimate: two to four days): gate-to-ci-1; the lane counting landings only; and an entry record in main with the current roadmap, the operating guide, this mandate and the protocol.
- Codex builds on branches under `codex/`, pushed within the hour. It opens no pull request (a pull request of any kind stops the lane today). It runs targeted tests locally inside its share of the laptop's capacity.
- Root lands every unit, Codex's included, first ready first served, with units the frontier depends on ahead of others. A Codex unit counts against Codex's limits until it is merged.

**Phase 2, after those three land.**
- Codex opens draft pull requests to run full suites, and lands its own units through the same engine, one landing at a time across both harnesses.
- Each harness's "done" is "merged".

**Who builds what first.**
- **Codex:** the deflection-rendered callback; then PG-2 and REG-1, transferred by a recorded note (both are idle in root's queue, so nothing is handed over mid-flight); then the distress page's backup, which depends on those two and so waits on nobody else.
- **Root:** hr2-tell-first and the alarm (both in rounds now); the landing-route tooling; the rulings records; the path masking; the dispositions of the 18 held units; the owed records.
- **After hr2 lands:** the console sign-in gate, the stranded-notice fix and the withheld-correction fix go to Codex.

### Every surface where they collide

| Surface | Owner | Rule |
|---|---|---|
| The landing lane | root in phase 1; shared in phase 2 | One landing at a time. Every landing goes through the engine. Nobody lands by a plain pull request. |
| Entry numbers, ruling numbers, trail rows | the engine, and root for rulings | Codex writes no rulings file and no trail row and touches no sealed or governed path. |
| Migration numbers | whoever lands first | A number is taken at landing prep on the main of the day. A unit that adds a migration says so at its start. 0135 goes to the alarm. |
| `tools/landing/`, `evals/check_landing.py`, `scripts/land.sh`, `.github/` | root | Codex does not change them. It asks by a note on the lane board. |
| `api/app.py`, `worker.py`, `console_api.py`, the statespec model, the console lexicon, `design/console/DESIGN.md` line 930 | whoever holds the unit | Before a unit starts, list every unlanded head whose changed paths or added test lines read the surface it changes. The unit that lands second re-cuts. |
| GitHub Actions | shared | No pull request from Codex in phase 1. Minutes are reported in every digest. |
| This laptop | split | Eight test-running agents in all: five for root, three for Codex. Codex checks the gate marker before any test until gate-to-ci-1 lands. |
| Test containers and worker ids | split | Root keeps 6319 and 6400 to 8899. Codex takes 9000 to 9499 and never the ids main's documents suggest (266, or 3, which is a gate shard). |
| The founder's checkout | nobody writes it | Fast-forward pull only, by whoever just landed, when it is clean. |
| The founder's git store, which 150 working clones borrow | nobody | No garbage collection, no pruning, no worktree cleanup. Codex works in fresh clones in its own folder, never in a worktree of the founder's store. |
| The hand's checkout and record folder (inside a Codex-managed folder) | root | Codex never touches it. Root keeps a second copy outside that folder (made today) and the iCloud increments. |
| Root's working folder, clones and branches | root | Read only for Codex. |
| The old `codex/*` branches from before 2026-10-16 | nobody | Still off limits. Codex's new branches are `codex/f-<id>-<name>`. |
| Member-facing words | the founder | Drafts only, listed for him. |

### The protocol

- **Learning that main moved:** `git ls-remote` before every start, every push and every landing step. The engine and GitHub's up-to-date rule refuse a stale base. Main's own log is the only signal; the sessions do not message each other.
- **The lane board:** one GitHub issue in the private repository. Each harness adds one line when a unit is ready (unit, branch, head) and when it lands.
- **Order in the lane:** a red main stops every landing by both until it is green. Then units the frontier depends on. Then first ready, first served.
- **When they conflict on a file:** the unit that lands second re-cuts on the new main.
- **When one waits on the other:** a dependency that has not landed within 48 hours of being named may be taken over by the waiting harness, by a recorded transfer. Neither harness keeps a pull request open while it waits.

### The failure modes, and what shows each early

| Failure | What shows it | Rule |
|---|---|---|
| Codex builds on something the consolidation later changes | the list of unlanded heads that share its paths or read its surface in a test, made before the unit starts; CI on the merged tree | the unit that lands second re-cuts; age limit keeps the gap short |
| The consolidation lands something that breaks new work | CI on main after every merge | red main stops all landings |
| Each waits on the other | the lane board; units older than 48 hours waiting on a named dependency | takeover by recorded transfer |
| The same pile grows inside Codex | Codex's three numbers at its session start and on main | M5 and M6 bind Codex from its first unit |
| A unit made and merged by one agent | today nothing on GitHub | every landing through the engine; the checker fix in section 4 |
| Two landings take the same entry number | nothing today | one numbering authority, the engine; the checker refuses a duplicate |
| The record folder or the shared git store is cleaned away | nothing until something reads it | the rules in the table above; the second copy |
| Work stays local | the session-start print | M3 |

### What in the founder's rulings must change (for his ruling)

1. **The freeze** (A48 as amended by A56.4): new product units are allowed again, for Codex from now and for root once root is under the limits of M5, in the order the founder sets.
2. **The pace rule** (A58.3): pace is bounded by the limits of M5, not by what the machine allows.
3. **"An operating guide and roadmap in main at completion"** (A56.4): brought forward. They land before Codex's phase 2.
4. **Who decides the order** (A56.2 gives product and order to root): with two harnesses there is one roadmap in main, changed only by a landing. Root keeps it. Codex proposes changes on the lane board.
5. **Compute** (A58.2): full suites stay in GitHub Actions. Two harnesses will pass the included minutes. Either he sets a monthly ceiling for paid minutes, or root first cuts the duplicate run on main, which changes a sealed workflow file and needs his basis.
6. **The stream charters:** done means merged, in all three. Root's to fix; listed so he knows.
7. **Later, not now:** whether GitHub's merge queue counts as the automatic merge his law forbids; whether Codex gets its own GitHub identity (a second seat).

### What stays his alone

Nothing here loosens it. Real people's data and going live with users. Money, accounts and paid services, which includes Actions minutes beyond the allowance, a second GitHub seat and any setting on his GitHub account that he has not already ordered. Anything published or sent in Libration's name. Keys and tokens. Force-push or deleting main's history. Hold-close vault content. Member-facing words. The sealed set and any founder basis. The fixed laws stay fixed for both harnesses: no direct push to main, no admin or automatic merge, the disclosure scan before every push, fictional data only, maker and checker never the same agent.

---

## 6. Next steps

**The next hour (root, without him).** The rulings record of 2026-11-10 finishes its second reading and goes to its gate, CI and merge. Root finishes the entry record for Codex and has a checker read it.

**Today (root, without him).** Sign and land gate-to-ci-1 if its prep returns in time. Start the unit that makes the lane count landings only. Write the roadmap and operating guide as a unit for main. Fix the three stream charters. Put the six laptop-only unit heads on GitHub after their scans.

**Today (needs him).** His answers to the questions root is asking through the question tool. Then he pastes the Codex prompt.

**This week (root).** Land hr2-tell-first and the alarm. Give each of the 18 held units its disposition. Land the record of today's rulings, then the mandate into the sealed instruction pair, then the path masking. Land the records to their own files, the checker fix, and the owed reports in bulk. Report the three numbers in every digest.

**This week (Codex).** Phase 1 units as above; phase 2 when the three prerequisites are in main.

**What root does not know.** Whether any held unit still passes after a re-cut. How long a second reading takes when main moved under a unit's own files. GitHub's limit on concurrent jobs for this plan. Whether Codex, as installed, runs a project hook or only reads AGENTS.md. What the 279 unclassified GitHub heads and 400 laptop heads hold.
