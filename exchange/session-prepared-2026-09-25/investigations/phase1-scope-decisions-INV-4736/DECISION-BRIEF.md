*Saved by the orchestrator from investigator 4736 (the Phase 1 scope decision brief)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4736: THE DECISION BRIEF on what the Phase 1 completion claim covers, and on the holds that block Phase 1 rows

## Basis

**Trees read (read-only).**
- The product tree is `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. I read it through my own detached worktree W = `<S>/4736/wt`, added from W2 with `git worktree add --detach` and removed at the end.
- The records checkout C is `~/Work/.libration-platform-worktrees/claude-continuation-20260923`. It was `92bec3b6` at my start and `6be19d3e` at my end.
- C moved while I worked: rulings 154–156, PR-184 and PR-185, and seven new unit plans. I read all of them. **Ruling 156 answers the policy half of Q8.**

**The ledger at main, counted by its own counter.**
- Command: `runpy.run_module('packages.spine.tests.test_capability_ledger', run_name='__main__')` with `PYTHONDONTWRITEBYTECODE=1`. Output kept in `<S>/4736/ledger-count.txt`.
- Result: rows 212; GREEN 59 · AMBER 59 · RED 64 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 1.
- This is identical to the program's figures (PROGRAM-PHASE-1.md:18).

**The program.** I read the whole of C `exchange/session-prepared-2026-09-25/investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md` (1,041 lines). Parts A, E, F and G are cited below as `PROG:<line>`.

**How lines are cited.**
- On-main files are cited at `aec4670b`. C-only files are cited at `6be19d3e`.
- **Main's `exchange/DOCKET-2026-09-26.md` is numbered 4 lines higher than C's copy from about line 350 on.** I cite main's numbers, as `D26:<n>`.

**Two corrections to the brief.**
1. The brief quotes the 2026-09-29 prompt as "Do not … publish, or deploy without the required authorization". The bytes at `exchange/CONTINUE-LIBRATION-2026-09-29.md:20` read: *"Do not contact other people or the co-founder session, publish, deploy, or infer approval from silence."*
2. **None of the "rejected" items in Q6 was rejected by the founder.**
   - PR63, PR76, the legacy-token maintenance tool and the walked-reach metadata were refused by the harness's automatic approval review during the Codex continuation (D26:354, :362, :596, :710).
   - The overflow and queued-render authorities are held because a fork put to him was never answered (`exchange/digests/2026-09-26-0900.md:47`; D26:416).
   - His own words are two. The prompt: *"All specific holds in the handoff survive: held verifier/external landing sequence, PR63/PR76 rejected writes, token maintenance, proof/status/register metadata, sealed files, held/private sources, founder decisions and real-use authority. General continuation is not an override."* (CONTINUE-LIBRATION-2026-09-29.md:20). And ruling 124: *"All stand; new work is outside … If one of them ever blocks the path, I bring it to you with its evidence."* (`exchange/RULINGS_2026-09-30.md:23`).
   - The handoff whose holds "survive" is `exchange/HANDOFF-2026-09-29-governed-handoff-stop.md`; the holds are at :98-105.

**What the program and the brief's list miss (added below).**
1. **Q6d.** PR-63's subject, a proof that covers a whole campus's chain (the "tenant-head proof"), is a prerequisite for the shipped verifier to accept any campus that has a record with no card:
   - AC-13's appeal from a person who received nothing;
   - the 0127 emergency-handoff campus records, which are **already on main**.
   The program has no unit for it.
2. **Q6f.** The legacy-token maintenance hold blocks G-A2-b (LK-2). The program lists LK-2 as an ordinary unit.
3. **Q6e.** PR-76 bears on G-A14-a.
4. **Q9.** The record defines "functional completion" two ways: floors met (SR-11, ruling 88) against no RED row (measuring-system §0, the ledger header, and ruling 108's description). Ruling 108's own label says "green".
5. **Q10.** The program's Part E lists the texter equal-protection question (PROG:949); the brief does not. The EM-1 plan adds a second fork: how a named human reaches a texter at all.
6. **Q11.** Four open readings of the timed floors (capability map §5 items 10, 11, 12 and 29). I found no ruling on any of them.
7. **Q12.** Where the dependency register lives.
8. **Q4.** The tree anchors per card on every 30-second beat, so on a real authority under load it cannot stay under a 100-a-day ceiling. Separately, the ratified ≤5-minute cadence needs 576 stamps a day at two authorities for one busy campus.

---

### Q1 — Should Phase 1's audience calculation include the "when in doubt, include them" step, or may Phase 1 be finished with the audience limited to people linked by certain connections only?

**What it decides**
- **Rows:**
  - L-S6 (AMBER, `exchange/CAPABILITY_LEDGER.md:133`);
  - G-LS-3 (AMBER-unsettled, `:155`).
- **Units:** none exists in the program. The answer shapes RT-2 (AC-11's recipient-resolution properties) and AC-15's "SIS-as-the-incident" leg.
- **Stage:** functional completion. Readiness too, because an examiner will attack who was not told.

**The evidence**
- **Canon, step 2** (`ARCHITECTURE.md:418-425`): *"Apply **doubt-expansions** — versioned rules like 'water intrusion: include floor below,' 'route closure: include whole accessible route' — inclusion is the default at the margin; **membership staleness is itself a doubt axis** … a day-old departure list may never silently narrow the audience, because narrowing without an operator act is forbidden here in every form."*
- **The ceiling** (`ARCHITECTURE.md:705-707`): *"any expansion whose resolved set exceeds a fraction of the tenant's population (Registry seed) requires ratification before send."* The value, 10%, is ratified (`GROUNDWORK.md:786`, D-048).
- **The approval covers the ceiling.** The approval token's hash binds "the full Registry-threshold version set … (depth bound, doubt-expansion ceiling, magnitude seeds …)" (`ARCHITECTURE.md:624-630`). Adding step 2 later therefore changes what an approval signs.
- **The phase list:**
  - Phase 1 names "criteria engine v1 (deterministic, synthetic memberships incl. declared dependencies)" (`GROUNDWORK.md:212-213`).
  - Phase 2 names "criteria engine v2 (freshness stamps, ratified doubt-expansion rules)" (`:371-372`).
- **What runs today without it:**
  - `notify/draft.py:6-10`: *"It runs FIVE of the six: step 2 … is not invoked … so the audience is certain-edge-only and the draft says so (`margin_expanded=False`), a disclosed narrowing."* The seal records `doubt_expansion:{doubt:false}` (`:245-246`).
  - Stale memberships are marked and not acted on: *"The bias itself is step 2's decision and step 2 is unbuilt, so this marks and does not act"* (`criteria/people.py:66-69`).
  - The map from issue class to doubt relations "exists nowhere in this repo" (`criteria/expand.py:249-259`).
  - The ceiling is declared unconsumed (`people.py:794-799`).
  - The crucible gap list keeps "The doubt-expansion ceiling consumes nothing" OPEN (`crucible/BOOK_V_THE_GAP_LIST.md:1586`).
- **Who is not told that step 2 would tell:**
  - people reached only through margin edges: the ontology's `adjacent_to` relations below, above, shares_wall, shares_chase and same_surface (`expand.py:68-72`), and "the whole accessible route";
  - people whose membership rows are stale, who get no inclusion bias.
  - The skeleton's own report is an accessible-entrance outage (ruling 76, `exchange/RULINGS_2026-09-24.md:592-597`). Canon's example "route closure: include whole accessible route" is exactly its case.
  - The number of fictional persons affected is not computed.
- **The ledger's mechanics:**
  - A `G-` row, and any loop row, may never be SCOPE-PHASE-n (`CAPABILITY_LEDGER.md:83`; `packages/spine/tests/test_capability_ledger.py:234-237`).
  - The unsettled set "only shrinks" (`:238-241`).
  - So a "Phase 2" answer cannot be recorded by re-labelling G-LS-3. By my reading of those rules it needs a superseding scope row, which is a checker change under ruling 64.
- **Rules only he can ratify.** GROUNDWORK says Phase 2's rules are "ratified" without naming who ratifies. Under ruling 100 a change to "what a member … is promised" is his (`exchange/RULINGS_2026-09-25.md:6`).

**The options**
- **A — all of step 2 in Phase 1:**
  - what it is: doubt rules for every issue class on the fictional campus, the staleness axis, and the 10% ceiling with a ratification park;
  - for the person: the widest protection, with over-notification bounded by the ceiling;
  - for the build: the most work, and the fictional rules are replaced at the pilot.
- **B — step 2 in Phase 1 for the wedge:**
  - what it is: the staleness axis, the 10% ceiling with its park, and doubt rules only for the access-outage issue classes the skeleton walks. The hand drafts the rules and he ratifies them. Other classes wait for Phase 2's real documents;
  - for the person: the wedge's own promise is kept;
  - for the build: bounded.
- **C — step 2 stays Phase 2** (GROUNDWORK's letter):
  - what it is: the claim discloses a certain-edge-only audience, and the ledger is re-scoped by a checker change;
  - for the person: the claim handed to examination carries a known narrowing on the stage whose law is "doubt resolves toward the plausibly exposed" (`ARCHITECTURE.md:394`);
  - for the build: least now, but the approval digest changes later.

**First recommendation: B.** Step 2 is the enforcement point of a sacred principle (`ARCHITECTURE.md:53`), and the skeleton's own report is the case canon's example covers, so Phase 1 should keep that promise for the wedge it proves. The hand drafts and he ratifies, which keeps the promise line his, and rules for classes no campus has written wait for real documents.

**Second recommendation: A.** It keeps the whole canon in Phase 1. Its cost is fictional rules that a pilot will replace, which is still better for the covenant than shipping the narrowing (C).

**What can be built without waiting.** The ratified 10% before-send ceiling check is owed under A and B and is inert under C.

**What I could not establish**
- Who ratifies doubt rules.
- How many fictional persons are excluded today.
- Whether AC-15's floor can be met without step 2. AC-15 includes "SIS-as-the-incident" (`GROUNDWORK.md:321`), and the safeguard canon gives for stale data is step 2's staleness axis.

---

### Q2 — Are the time-limited lockouts Phase 1 must put on a member's own doors "judging a person", so that the Judge-Agent charter must exist first, or are they bounded protection that you record as such?

**What it decides**
- **Rows:**
  - SC-P1.judge-charter (AMBER-unsettled, `:315`);
  - G-A13-a, SC-standing (`:313`), G-A13-b, G-A13-c, J-1.appeals, AC-13.
- **Units:** MB-2, MB-4, MB-5 and MB-7 (their design, before plans). Also OR-2's reading of AC-8.
- **Stage:** functional completion (the design and the charter row) and readiness (the oracle's waiver must be true). The charter itself also bears on real use.

**The evidence**
- **The charter's trigger:**
  - *"Judge-Agent charter written before any feature that judges a person — no such feature exists in Phases 1–4 by design (reliability scores, submission limits, and kin are deliberately absent)"* (`GROUNDWORK.md:402-404`);
  - *"Judge-Agent charter: ⚠ to be written before the first product feature that can judge a person."* (`3_Engineering.md:2217`).
- **What "standing" is.**
  - Ruling 113 selected: *"The member's own standing (held / warned / appeal)"* (`RULINGS_2026-09-25.md:49`).
  - The covenant supplies the three words: *"Any person about whom our systems hold a record may see what is held about them, contest it, and be answered by a named human being"* (`1_Vision.md:100`), and *"anyone our systems leave unwarned … may put the same question … was I covered, and why not?"* (`:80`).
  - Canon: *"The member's own record (E10.6). Any member may view their record: notices addressed to them, delivery states, their reports' dispositions … the access itself is logged"* (`ARCHITECTURE.md:1128-1131`).
  - Reading those together: **standing is a view of one's own record and a right to contest. Nothing in it is a score computed about the person.** This link between 113's three words and the Vision's lines is my reading; the ruling does not cite them.
- **What an appeal appeals:**
  - `appeal.opened{by, concerns — a disposition, a narrowing, an unreached delivery, a verdict-shaped determination}` (`ARCHITECTURE.md:1073-1076`);
  - *"No verdict in this system — including `not_campus`, a narrowing, or `no_impact_beyond_repair` — is unappealable or secret"* (`:1125-1126`).
- **The lockouts Phase 1 must build:**
  - ruling 144's code door, *"throttled, every view logged"* (`RULINGS_2026-09-30.md:156`);
  - appeals *"rate-limited per authenticated member"* (`ARCHITECTURE.md:1081`);
  - the departed door, where *"failed attempts throttle on their own named key — handle + source"* (`:1116-1117`).
  - AC-13's floor makes the throttle legs mandatory (`exchange/MERGED_FLOORS_PROPOSAL.md:65`).
- **The constitution classifies them two ways:**
  - E9.6: *"Banning, throttling, or limiting a person — even an attacker — is an adverse judgment"* (`3_Engineering.md:390`).
  - E6.6: *"Ephemeral, content-based throttling is discernment; durable person-attached state that reduces someone's access to help … is judgment"* (`:248`).
  - The §18 table: *"Per-source rate limit that expires ≤24h, content-triggered | Discernment — ungated"*; *"Excluding a person from receiving guidance | Judgment"*; *"Extend by precedent; ambiguous cases resolve as judgment (E2.4 — when unsure, the higher tier)"* (`:2169`, `:2173`, `:2175`).
  - Canon's appeal paragraph: *"a bounded damper is discernment, a standing per-person score would be judgment (§18's line)"* (`ARCHITECTURE.md:1087-1088`).
  - An identity-keyed, expiring throttle on a person's **own** door is not content-triggered, so under the table's own rule it is an ambiguous case.
- **The waiver in the sealed oracle** (`evals/run_evals.py:154-160`): *"No adverse-judgment surface exists in this repo yet: no authority-citation field, no bounds-check, no appeal path, and §18 still records the Judge-Agent charter as owed … The waiver lifts in the act that builds that surface."*
  - Once MB-4 lands, the clause "no appeal path" is literally false.
  - An earlier record reads a coverage appeal path as *"E5.3 floor 3 … not E6.8's appeal-from-a-verdict"*, and concluded the waiver was still true then (`exchange/AFTER_THE_SITTINGS_MACHINE_TRACK.md:78-80`).
- **What is owed, and whose it is.**
  - If Phase 1 judges a person:
    - the charter is his: *"The authority itself … belongs to a named human"* (E6.8, `3_Engineering.md:256`);
    - the `judgment-invariants` row must be wired in `evals/run_evals.py`, a sealed file: his keystrokes at the weekly slot under ruling 103, with the hand preparing the schema test;
    - E6.6's thresholds are "set with the Judge-Agent's first authority grant" (`:2162`).
  - Either way, the waiver's text needs his amendment once its clause is false.
- **A correction to the program.** It says OR-2 depends on his un-waiving (PROG:650, :934). AC-8's floor admits *"a founder-dated waiver per unwired check"* (`GROUNDWORK.md:288-294`).

**The options**
- **A — record them as discernment, by precedent:**
  - what it is: he adds a precedent row to the §18 table (sealed; his act) saying that an expiring, identity-keyed throttle on a person's own door, which never removes the right to be answered by a named human, is discernment. The builders design to that bound, and the waiver's text is corrected when MB-4 lands;
  - for the person: the right is never denied, and "no judging feature in Phases 1–4" stays true by design;
  - for the build: no charter now.
- **B — treat them as judgment:**
  - what it is: the charter comes before MB-2 and MB-5, and `judgment-invariants` is wired in Phase 1;
  - for the person: the strongest guard;
  - for the build: a governance artifact and a sealed-oracle act inside Phase 1, likely delaying the member doors.
- **C — build no person-keyed throttle:**
  - this conflicts with AC-13's mandatory throttle legs (`MERGED_FLOORS_PROPOSAL.md:65`), and it exposes members' doors to probing.

**First recommendation: A.** It matches canon's own reasoning (`ARCHITECTURE.md:1087-1088`) and keeps the design choice he made, that no feature judges a person in Phases 1–4, true by construction, not by omission. A written precedent removes the ambiguity that E2.4 would otherwise resolve against the build.

**Second recommendation: B.** If he reads E9.6 literally, the covenant's higher tier governs, and the charter is best written before the first throttle, not after it.

**What can be built without waiting**
- MB-1, the receipt door, which has no throttle.
- The appeal producer's core, with no throttle yet.
- The hand can draft the §18 precedent row and the waiver amendment as text for him.

**What I could not establish**
- Whether MB-2's view event will be card-free.
- Whether AC-8's 24 meta-tests can be met for waived rows.

---

### Q3 — Must Phase 1's end-to-end proof include at least one real email sent through Amazon's email service to your own address, or is the loop on simulated wires, labelled as simulated, enough?

**What it decides**
- **Rows:**
  - L-S7 (AMBER, `:134`);
  - AC-1 (AMBER, `:137`);
  - G-I-3g and I-3.
- **Units:** A1-1 (AC-1's floor record), AD-3, AD-4.
- **Stage:** functional completion, and real use.

**The evidence**
- **GROUNDWORK §6, Phase 1:** *"real email via **SES to a designated test-mail domain we own** (sandboxed mailboxes; fictional persons stay fictional…)"* (`GROUNDWORK.md:215-217`). Its non-goals include *"no SMS/push"* (`:221-222`).
- **AC-1's floor:** *"at least one approved notice dispatched on both Phase-1 channels with delivery states present in the export"* (`GROUNDWORK.md:258-262`), with ≥30 clean runs from a fresh tenant (`MERGED_FLOORS_PROPOSAL.md:53`).
- **Ruling 71** (`RULINGS_2026-09-24.md:399-419`): *"Phase 1 demonstrates both on the ruled fake wires … Real reach waits on your items"*; its reading: *"no real wire is connected without his word."*
- **Ruling 85** selected *"SES domain this week"* (`:847-850`). The option he did **not** select read *"Neither yet … AC-1 stays 'not met' on real reach until you say"* (`:854-855`).
- **Ruling 97** grants one fictional SES send per rehearsal to his verified recipient once the domain is verified (`:1359-1373`).
- **Ruling 138:** adapters are built to their seams, and *"Each activation becomes one act of yours"* (`RULINGS_2026-09-30.md:117-119`).
- **The tree:** *"no provider here either (the SES adapter lands at the wire gate)"* (`packages/spine/worker.py:119-127`).
- **SR-11** (ruled by 88) defines functional completion as floors met *"with honest stand-ins where canon allows them … a sandbox provider is component evidence, never a vendor-integration claim"* (`exchange/DECISION-BRIEF-2026-09-24.md:87`).
- **The activation sheet** gives about twenty minutes of his steps, and *"`dispatched` means only that SES accepted the message"* (`exchange/ACTIVATION_SHEET.md:42-80`).
- **The adapters plan** (C `…/adapters-to-seams-PLAN-INV-4730/PLAN.md:572-577`) raises F-1, "who fires the SES rehearsal", and recommends that he runs it under ruling 138.

**The options**
- **A — simulated wires suffice** (ruling 71's letter). The real SES rehearsal is a separate record outside the claim.
- **B — one real SES `dispatched` row before the Phase 1 claim.** AC-1's email leg includes one real row to his verified address; the other runs and SMS stay on the simulated wire, with Twilio waiting for a pilot (ruling 85).
- **C — both channels real.** This needs Twilio and toll-free verification now, which contradicts ruling 85's timing and GROUNDWORK's non-goal.

**First recommendation: B.** GROUNDWORK's Phase 1 promised exactly one real wire, and he has already chosen and granted it (rulings 85 and 97). One row turns "delivery states present" from a simulator's word into a real provider's, at twenty minutes of his and no person reached.

**Second recommendation: A.** If his time is the constraint: the claim's first line says "simulated wires", and the real row follows as its own record.

**What can be built without waiting.** AD-3 and AD-4 to their seams against local fakes (ruling 138), and the export's real-wire disclosure.

**What I could not establish.** The adapter's setting names, which are placeholders until the adapter lands.

---

### Q4 — For Phase 1's test that the proof is never more than five minutes out of date, may the local test timestamp service stand in for DigiCert and Sectigo, given that the real services' limit of 100 stamps a day cannot cover that test?

**What it decides**
- **Rows:**
  - AC-12 (AMBER, `:148`);
  - G-FM-2 (WAITS-FOUNDER, `:219`);
  - G-FM-3 (RED, `:220`);
  - G-I-6g, L-S8, I-6;
  - AC-1's anchoring (capability map §5 item 13).
- **Units:** PF-1, PF-4, and the FM-1 tooling.
- **Stage:** readiness (floors held), and real use (the ceiling against the ratified cadence).

**The evidence**
- **The floor:**
  - *"anchor freshness ≤5 min throughout"* (`MERGED_FLOORS_PROPOSAL.md:64`);
  - the run is *"2,000 ev/s × 60 min on a hot tenant while 3 others hold their rate … 3 runs"* (`CAPABILITY_LEDGER.md:219`);
  - law 4 as amended: *"three runs with the worst complete run graded"*, and *"run again on production-shaped staging at Phase 2's exit"* (`MERGED_FLOORS_PROPOSAL.md:108-116`).
- **Canon:** checkpoints are *"timestamped by **two independent RFC 3161 TSAs**"* (`ARCHITECTURE.md:923`). The ratified cadence is *"Proof-log anchor cadence (= RPO) ≤ 5 min"* (`GROUNDWORK.md:782`).
- **Ruling 139:** *"DigiCert is asked first, Sectigo second. A ceiling of 100 stamps a day, as a provisional number you ratify"* (`RULINGS_2026-09-30.md:123`).
- **The tree today:**
  - every 30-second beat (`worker.py:343`) anchors **every card** with unanchored events (`:1188-1197`, `:1244-1246`), one `sign` call per card checkpoint (`store/anchor.py:201-213`);
  - only `tsa1_ref` is written. The `tsa2_ref` column (`db/migrations/0002_sealed_store.sql:250`) has no writer outside tests.
- **The adapters plan's draft ceiling:** *"at the ceiling nothing is sent and the anchor waits"* (C `…/adapters-to-seams-PLAN-INV-4730/PLAN.md:593-597`).
- **The count** (my Python arithmetic, from the floor's words; lower bounds):
  - A design that anchors each tenant once per ≤5 minutes needs 12 checkpoints per tenant per 60-minute run. For 4 tenants over 3 runs that is **144 stamps at one authority and 288 at two**. With one run per day it is 48 or 96. For the hot tenant alone it is 36 or 72.
  - The tree as built makes at least one card checkpoint per tenant per beat: **≥480 per run and ≥1,440 for three runs, at one authority.**
  - One continuously active campus at the ratified ≤5-minute cadence needs **288 checkpoints a day, which is 576 stamps at two authorities.**

**The options**
- **A — local authority for the floor.** Phase 1 measures freshness, and AC-1's anchoring, on the local authority, disclosed as such, and re-runs on the real authorities at Phase 2's exit (the same shape as law 4's amendment).
- **B — real authorities in Phase 1.** This needs:
  - his activation (activation sheet §3);
  - the `tsa2_ref` writer (G-A12-a);
  - an anchor that batches per tenant, so stamp counts do not grow with card counts;
  - a ceiling of at least 96 a day with one run per day, or 288 for three runs in one day.
- **C — A plus one real rehearsal.** The graded floor uses the local authority, plus one 60-minute run on the hot tenant against both real authorities: 24 stamps, inside the ceiling, recorded separately.

**First recommendation: C.** The floor measures whether our anchor job keeps up under load, which the local authority measures faithfully. One bounded real run catches what only the real path shows (latency, rate policy, the Sectigo ESS quirk at `verifier/README.md:113-114`) without breaching the ceiling.

**Second recommendation: A.** It is the pure law-4 parallel, but the first time the real authorities meet load would then be staging.

**Also for him, whichever option he picks.** The 100-a-day ceiling cannot carry the ratified ≤5-minute cadence for even one busy real campus. That is a Gate-A matter for his weekly ratification of the ceiling (ruling 72).

**What can be built without waiting**
- PF-1 against a local fake.
- A per-tenant, cadence-based anchor.
  - **This anchor changes the proof format, which is PR-63's subject (Q6d).** Whether it sits inside that hold is his.

**What I could not establish**
- Whether freshness counts per tenant or per campus-set.
- Whether the sealed lane's 5,000/s burst is in the merged floor (Q11).
- Real TSA latency and rate policy (no network).

---

### Q5 — May the hand update the public copy of our verifier on GitHub so that it matches what the platform actually ships, and is that a separate permission from your ruling to push and land?

**What it decides**
- **Rows:**
  - G-J5-c (RED, `:211`);
  - I-11 (AMBER, `:249`);
  - capability map §5 item 28 (which verifier "our published verifier" names).
- **Unit:** PF-5.
- **Stage:** readiness, because the stranger's verifier is where the examination starts (`exchange/TESTING_DOCTRINE.md:18`, `:42`). Also real use.

**The evidence**
- **The mirror is public.** `gh repo view` recorded *"visibility PUBLIC"* (`exchange/AFTER_THE_SITTINGS_MACHINE_TRACK.md:416-420`), and investigator JP-2 recorded `"private":false` (`evidence/investigations/for-the-co-founder-2026-09-25/INV-JP-2.md:316`).
- **He published it himself:** *"his 'Take REC 1 now' — https://github.com/librationhq/libration-export-verifier, public, Apache-2.0"* (`evals/records/door-dispatch-lane-2026-08-29.md:11`). Its staging sheet, `sheets/VERIFIER_PUBLICATION.md`, is walled and was not opened.
- **This repository's remote is private** (`exchange/ACTIVATION_SHEET.md:5`).
- **The mirror is stale.** It has one commit, `fd8f5900`, 328 lines, against main's 539 at JP-2's reading (`INV-JP-2.md:316-318`). Main's verifier is now 660 lines (`wc -l`).
- **By JP-2's reading only, not run:**
  - the mirror accepts an imprint by **presence, not equality**;
  - it *"would … accept"* journey 5's planted imprint (`INV-JP-2.md:320-324`).
- **Ruling 122 is about this repository's branches:** *"push both branches to the remote as backups (not main, no pull request) … each unit lands on main"* (`RULINGS_2026-09-30.md:11-13`).
- **The 2026-09-29 prompt forbids publishing:** *"Do not contact other people …, publish, deploy"* (CONTINUE-LIBRATION-2026-09-29.md:20).
- **My reading: 122 does not cover the mirror.** It is a different, public repository, and pushing to it is publishing.

**The options**
- **A — standing authority.** After each landing that changes `verifier/`, the hand syncs the published files byte-identical (the one known README license-link difference is kept, `AFTER_THE_SITTINGS_MACHINE_TRACK.md:430-433`). Each sync is checked by a door and is a digest line.
- **B — he syncs each time.** The hand prepares the exact diff.
- **C — he syncs once now.** Later syncs are asked each time.
- **D — mark the mirror stale in its README until the claim.**

**First recommendation: A.** The public verifier is the stranger's trust anchor. A public copy weaker than the one we test lets a stranger get a false GREEN, and byte-identity by rule, with a door, keeps the doctrine's model artifact honest.

**Second recommendation: B.** It keeps every act of publishing in his hand.

**What can be built without waiting.** The sync diff and a byte-identity check prepared from main's bytes.

**What I could not establish**
- The mirror's current state (no network).
- Whether the hand's GitHub identity can push to that repository.

---

### Q6a — Should a web report that waits in the flood queue get the same "you were shown the safety guidance" record as one that arrives normally, and do you lift the hold on that record once Q6b is decided?

**What it decides**
- **Rows:** G-A4-a's queued-web half (RED, `:165`). It feeds AC-4 and EM-5.
- **Stage:** functional completion.

**The evidence**
- **The row:** *"the writer for the queued web `contact_attempted`"*.
- **The frontier report** (C `…/doors/remaining-public-code-frontier-4651.md:21-23`):
  - the admitted web path already seals the deflection;
  - the queued path *"returns immediate emergency guidance without a report id"*, and `ReportPage.tsx` *"skips sealing when reportId is null"*;
  - the drain *"creates the report and deletes the overflow row … with no transfer of a rendered-surface receipt"*;
  - *"It would be false to cure this by sealing merely because a server computed guidance; a render receipt and queue-to-report binding would be needed."*
- **The hold's words:** *"Overflow DELETE/maintenance and queued render/drain authority remain held"* (governed-handoff-stop.md:102). *"G-A4-a queue-render custody depends on held drain authority"* (D26:609).

**The options**
- **A — lift it with Q6b.** A queue-bound render receipt, which the browser posts back and the drain carries to the report in its own transaction, makes the same claim the admitted path already makes, so it is ordinary engineering under ruling 100.
- **B — lift it without a claim.** Queued guidance renders, and the card carries a visible "guidance shown, not recorded" state.
- **C — keep the hold.** G-A4-a's web half stays RED, and so does the Phase 1 claim.

**First recommendation: A** (after Q6b). The person saw the guidance, and the record should say so with the same evidence the normal path uses, never with less.

**Second recommendation: B.** It is honest, but it leaves a flood-time reporter's record weaker than a quiet-time one.

**What can be built without waiting.** Nothing on the queued path. The drain transaction is the held surface.

**What I could not establish.** Whether AC-4's 32 traces include a queued-web entry.

---

### Q6b — After launch, the app's restricted database role cannot empty the flood queue, so a flood would leave queued reports stuck and every new report on that channel refused. How may the queue be emptied?

**What it decides**
- **Rows:** R-S1.overflow-delete (RED, `:335`), and through Q6a, G-A4-a.
- **Stage:** functional completion (a RED Phase 1 row) and real use (the defect arms at Gate A).

**The evidence**
- **The row:** *"The Gate A role swap loses reports: spine_app has no DELETE on the spine schema (0116:50 …) while the damper deletes overflow rows."*
- **The grant:** `db/migrations/0116_the_role_that_rls_binds.sql:50` grants SELECT, INSERT, UPDATE on spine. Its promise: *"spine's INSERT-only chain stays a schema where the runtime cannot DELETE at all"* (`:57-59`).
- **The DELETEs on main** are `packages/spine/intake/damper.py:980`, `:1015` and `:1103`. **The row's line numbers (`:977`, `:1012`, `:1100`) are stale by 3** since a comment landed (`git diff ac26388c aec4670b -- damper.py`).
- **The gap list:** *"a post-flood submit is WHOLLY LOST … Latent today (ships as superuser); arms on the Gate-A spine_app swap"*, rated P0 (`crucible/BOOK_V_THE_GAP_LIST.md:1581`).
- **What is lost, exactly.** Investigator 4650 measured this at `ac26388c` (C `…/makers/overflow-app-role-INVESTIGATE-4650.md:7`, `:90-108`, `:121-127`); it was **not re-run at `aec4670b`**. The damper, the intake worker and 0116 are unchanged since, except for comments.
  1. No acknowledged queued report was deleted.
  2. The acknowledged queued reports can never drain, so they never reach an operator.
  3. Every new submission on that channel after the flood gets HTTP 500 and is not stored, and a retry fails the same way.
  4. The intake drain worker process exits.
  5. Other channels and other campuses continue.
  - This happens only when the app runs as `spine_app`.
- **What the held "maintenance" was.** The record never defines the phrase. My reading, from the fork put to him, is the cleanup of consumed queue rows, *"retained and swept by a role that may delete"* (`exchange/digests/2026-09-26-0900.md:47`).
- **He was asked twice and has not answered:** the 2026-09-26 digest's fork 8, and on 2026-09-28 *"One new async founder question sent … recommending no-delete with immediate sensitive-content removal design; no answer or approval inferred"* (D26:416).
- **Investigator 4650 laid out three designs** (`:131-149`), and every one needs one companion fix: *"a missing permission must never be filed as poison."*

**The options**
- **A — a narrow transfer-completion operation** (4650's preferred):
  - what it is: one privileged operation consumes exactly one queue row, atomically with its durable transfer; the table grant stays no-DELETE;
  - the cost: it adds a narrow power to destroy records, which needs adversarial review (`:137`).
- **B — no deletion at all:**
  - what it is: in the same transaction the row is marked terminal and the person's raw words are removed; every reader is changed to agree on what "active" means (`:141-143`);
  - the effect: 0116's promise is kept literally.
- **C — grant DELETE on `spine.intake_overflow` to `spine_app`:**
  - the cost: it widens the role against the law the access matrix pins (`packages/spine/tests/test_access_matrix.py:393-432`).
- **D — keep the hold:**
  - the effect: the row stays RED and the Phase 1 claim cannot pass.

**First recommendation: B.** It keeps the promise that the runtime can never destroy records and removes the person's words the moment their report is safe, which is what the hand itself recommended on 2026-09-28. It costs engineering (every reader must agree), not a new power.

**Second recommendation: A.** It is smaller for readers, but it adds a record-destroying power that must earn its own adversarial review.

**What can be built without waiting.** The "permission failure is not poison" companion fix, which is needed under A, B and C.

**What I could not establish**
- A re-run at `aec4670b`.
- Whether any Phase 1 floor run uses `spine_app`.

---

### Q6c — Do you park the held verifier fix, whose review was interrupted, so that new verifier work can proceed, or have it re-reviewed and landed first?

**What it decides**
- **Rows:**
  - R-S8.tamper (AMBER, `:297`), which carries *"a card's own sort can still raise … (door 4628 A8; a cure owed)"*;
  - G-A12-a, G-A12-b, AC-12's verifier leg.
- **Units:** PF-2, PF-3, and PF-1's Sectigo cure (see below).
- **Stage:** functional completion and readiness.

**The evidence**
- **The hold:** *"Original per-card verifier `4b28f9a3…`: incomplete independent review, no SAFE; no new hostile-input/fault-injection/source mutation or proxy retry … The question whether to park it and advance reviewed external landings is unanswered"* (governed-handoff-stop.md:100).
- **Door 4631's review ended as "COULD NOT COMPLETE"** after the harness flagged "possible cybersecurity risk" (D26:292-294).
- **The held unit is not on main** (`git merge-base --is-ancestor` returned 1).
- **It touches six files:**
  - `proof/verify.py`
  - `verifier/verify_libration_export.py`
  - `proof/export.py`
  - `verifier/EXPORT_FORMAT.md`
  - `test_proof_verify.py`
  - `test_third_party_verifier.py`
- **Overlaps with new work:**
  - PF-2 touches the first two of those files (PROG:524-530);
  - PF-3 touches `test_proof_verify.py` (PROG:531-535);
  - since the unit's base, only `EXPORT_FORMAT.md` of the six has moved on main (`git diff --stat 5f149842 aec4670b`).
- **The `tsa2_ref` writer** is in `store/anchor.py`, which the held unit does not touch. **My reading: it is outside the hold.**
- **The adapters plan flags a third overlap:** PF-1's Sectigo cure touches `proof/verify._token_refusal`, and the orchestrator *"must first check whether it falls inside the held verifier sequence"* (C `…/adapters-to-seams-PLAN-INV-4730/PLAN.md:598-601`).

**The options**
- **A — retire the held commit.** Its cure is re-planned as a fresh unit, and PF-2, PF-3 and PF-1's cure are ruled outside the hold.
- **B — lift the hold narrowly.** A fresh door completes the review on main's base, the unit lands, and PF-2 follows.
- **C — keep the hold.** PF-2, PF-3 and AC-12's verifier leg wait.

**First recommendation: B.** The fix cures a real, named defect (a verifier crashing with a traceback where it should print one verdict line), it applies to nearly unchanged files, and landing it first keeps one verifier lineage.

**Second recommendation: A.** It frees the same work and loses nothing but the old commit.

**Also for him.** The harness's refusal of hostile-input review is an operational risk for PF-3's 342-fixture tamper corpus. Under ruling 142 each refusal comes to him and is never routed around.

**What can be built without waiting.** The `tsa2_ref` writer.

**What I could not establish.** Whether the held commit applies cleanly (no merge was attempted).

---

### Q6d — Do you lift the hold on the "whole-campus proof" work (PR-63), which the member appeal and the emergency handoff's campus records both need before an outside verifier can accept them?

**What it decides**
- **Rows:**
  - AC-13, G-A13-b, J-1.appeals;
  - SC-standing's appeal leg;
  - the coherence of AC-1 and AC-4 on one campus;
  - possibly G-A13-a (the view event).
- **Units:** MB-4, MB-7, EM-5, A1-1, and the anchor redesign of Q4.
- **Stage:** functional completion and readiness.

**The evidence**
- **The verifier refuses card-free records.**
  - `verifier/EXPORT_FORMAT.md:199-205`: *"An event carrying `card_id = null` … has no anchor in this format and therefore **fails COVERAGE**."*
  - The exporter sends the whole campus chain, and names the fix as *"NOT DONE (named residual) … would need a per-tenant checkpoint over the chain head"* (`packages/spine/proof/export.py:19-22`).
- **Card-free records Phase 1 must produce:**
  - `appeal.opened`, `access.member_view` and `access.door_answered` (canon's card-free arm, `ARCHITECTURE.md:1571-1576`);
  - 0127's `emergency_handoff.artifact_ratified` and `artifact_revoked`, which are *"card-free always"*, **already on main** (`:1580-1586`).
  - The tree disclaims coverage itself: *"no claim that the held verifier accepts card-free COVERAGE"* (`packages/spine/tests/test_governed_handoff.py:2864`; see also `:2746`).
- **Therefore, by reading and not by a run:** a fictional campus that ratifies the handoff's standing record exports chains the shipped verifier refuses.
- **The member-appeal investigation recommends this unit first** (C `…/makers/member-appeal-INVESTIGATE-4650.md:5`, `:72-84`).
- **PR-63 was that unit's witness step.** Its brief lists a twelve-path scope, including both verifiers and "one new db/migrations/0127_*.sql" (now taken; it would be renumbered) (C `…/briefs/tenant-head-proof-WITNESS-4650.md`).
- **It was refused twice by the automatic review** (D26:596).
- **The hold's words:** *"Exact overrides remain unanswered; files remain absent on held W1/W3. No root/alternate-tool proxy retry"* (governed-handoff-stop.md:101). A fresh unit building the same capability would arguably be the "alternate" route the hold forbids.

**The options**
- **A — lift the hold for the capability.** A fresh plan against main, with ordinary and bypass doors and a ruling-123 re-binding for the verifier's bound files.
- **B — lift it for the two witness files only** (the exact refused write). The rest of the unit follows by plan.
- **C — keep the hold.** AC-13 and card-free coverage wait, and so does the Phase 1 claim.

**First recommendation: A.** An appeal from a person who received nothing is the covenant's promise to the least-served person, and without this proof the platform either cannot record that appeal or cannot prove any record on a campus that makes one. It also unblocks the batched anchor Q4 needs.

**Second recommendation: B.** It restores the exact refused step and keeps each later step reviewable.

**What can be built without waiting**
- MB-1.
- The appeal's content and retention design (member-appeal investigation `:64`, `:100`).

**What I could not establish**
- A run showing the COVERAGE refusal on a campus that ratified the handoff record.
- Whether MB-2's view event is card-free.

---

### Q6e — Do you lift the hold on the "living audience comparison" witnesses (PR-76), or should the living-audience recompute be designed afresh?

**What it decides**
- **Rows:** G-A14-a (RED, `:194`), which is AC-14's leg "over-magnitude recompute deltas park for ratification".
- **Unit:** RA-1.
- **Stage:** functional completion.

**The evidence**
- **What PR-76 was:** a comparison of the approved, signed audience against the observed one, for `living_candidate.py`; the witnesses only, with the design signed SAFE (D26:699-710).
- **It was refused by the automatic review:** *"Founder approval requested for exact new test + derived map only and pending, not inferred"* (D26:710).
- **The frontier report calls G-A14-a** *"real gap, not a caller-only unit"*, needing "active revisions, identity-set comparison, ratification" (C `…/doors/remaining-public-code-frontier-4651.md:15-18`).
- **An adjacent open item:** `living_candidate.py:3` reads *"Production purpose/access-audit custody is unresolved"*; the program marks it "possibly his" (PROG:675).

**The options**
- **A — lift it.** The witness file and the generated map land as the design specified.
- **B — design G-A14-a afresh.** The comparison is re-derived inside RA-1's own plan.
- **C — keep the hold.** G-A14-a waits.

**First recommendation: A.** The comparison of the audience a human approved against the one now observed is exactly the identity-set comparison the gap needs, and its design was already signed SAFE.

**Second recommendation: B.** It is cleaner if RA-1's plan chooses another comparison.

**What can be built without waiting.** RA-1's plan.

**What I could not establish**
- That G-A14-a requires this particular component.
- Whether the access-audit custody question is his.

---

### Q6f — Approvals made before the approval-token system existed: must a human re-approve them, or may a one-time tool mint tokens for them, given that the hold on that tool blocks the send-path check?

**What it decides**
- **Rows:** G-A2-b (RED, `:161`) and J-3.stale-approval (`:233`).
- **Unit:** LK-2.
- **Stage:** functional completion.

**The evidence**
- **The refusal:** *"Adds a persistent maintenance API that can mint dispatch-authorizing case tokens for legacy approvals and takes database-wide EXCLUSIVE locks; transcript lacks trusted user authorization"* (D26:354).
- **The hand then asked for** *"the alternative of leaving legacy notices refused pending fresh human action"* (same line).
- **The unit** *"remains blocked by the absent helper and pending explicit development approval"* (C `…/doors/remaining-public-code-frontier-4651.md:13`).
- **The hold:** *"Persistent legacy token capability and DB-wide EXCLUSIVE maintenance were rejected. No workaround"* (governed-handoff-stop.md:102).

**The options**
- **A — no minting.** A legacy approval without a token is refused at the wire and needs a fresh human approval; G-A2-b is built on that basis.
- **B — authorize a bounded, one-time tool** for the fictional campus only.
- **C — keep the hold.**

**First recommendation: A.** It is the principle he ruled for ended sends: *"sending again needs a fresh human approval"* (ruling 130), and on a fictional campus it costs no person anything.

**Second recommendation: B.** Only if a legacy approval must survive, bounded and reviewed.

**What can be built without waiting.** LK-1 (G-1 plus D10, re-cut).

**What I could not establish.** How many legacy approvals exist in the fictional seed.

---

### Q7a — May the hand add newly landed end-to-end tests to the official end-to-end list by the doctrine's own rule, checked by a door, or must each addition (the Walking test, FF-1, among them) wait for you?

**What it decides**
- **Rows:** every row's move to GREEN.
- **Units:** EV-1's 15 rows.
- **Stage:** readiness, and functional completion under SR-11.

**The evidence**
- **GREEN needs such a witness:** *"at least one witness is E\* or carve-out"* (`CAPABILITY_LEDGER.md:69`).
- **The list grows only by dated append,** *"E\* grows only by a dated append here"* (`exchange/TESTING_DOCTRINE.md:18`). The hand made appends §8.7–§8.9 itself (`:105-142`). E\* has stood at 200 since 2026-09-26.
- **FF-1:** *"whether the Walking test is admitted to E\*"* (`exchange/HANDOFF-2026-09-29-cut-c-performer.md:45`). The Cut C plan's reasoning: *"the admission is a metadata act already refused once under delegated authority"* (C `…/governed-cut-c-PLAN-v2-4656.md:791-795`).
- **The rejected action** changed a ledger row *"and admits a new E\* witness"* (D26:362). Ruling 152 lifted only the row move: *"Nothing else of the rejected metadata … is reopened"* (C `RULINGS_2026-09-30.md:236`).
- **PR-185 has presumed admissions are the hand's:** *"E\* admissions are their own records unit (the program's EV-1)"* (C `exchange/PRESUMED_RULINGS.md:1888-1895`).

**The options**
- **A — the hand admits by the doctrine's letter.** Admissions are made by dated append in a records unit, each judged by a door; FF-1 and the walked-reach witness are included (this confirms PR-185).
- **B — each admission waits for his word in the digest.**
- **C — the list stays at 200 until the claim.** Rows go GREEN only through carve-outs.

**First recommendation: A.** The admission rule is already law and mechanical, and a door checks each one. Holding it freezes every newly built row at AMBER for no protection a door does not already give.

**Second recommendation: B.**

**What can be built without waiting.** The EV-1 unit's preparation.

**What I could not establish.** The doctrine keeper's classification of the Walking test.

---

### Q7b — Should the architecture's sentence saying that records without a card are only system events be corrected to name the emergency handoff's two campus-level records? (FF-4b)

**What it decides**
- **Rows:** no row directly. The canon text must match the store, and the gloss in `verifier/EXPORT_FORMAT.md:203` (residual E-18) depends on it.
- **Stage:** readiness.

**The evidence**
- **The sentence:** *"`card_id` is nullable only for the enumerated system-scoped namespaces"* (`ARCHITECTURE.md:943-944`, `:1561-1563`). Dated paragraphs qualify it but do not amend it (`:945-949`, `:1564-1586`).
- **The fork:** *"whether canon's rule becomes 'system-scoped or the named tenant-scoped pair' is the founder's (FF-4b)"* (D26:905).
- **Ruling 151 does not reach it.** It gives the hand cells, *"not authority over canon's prose"* (C `RULINGS_2026-09-30.md:230`).
- **FF-4 itself** (whether the contract lands) was taken by the hand as a records matter. The contract is on main at `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`, and he may strike that (C `exchange/digests/2026-09-30-evening.md:27`).

**The options**
- **A** — the hand drafts the amended sentence, he ratifies it by digest, and the hand enacts it under ruling 95.
- **B** — leave it qualified.

**First recommendation: A.** Canon should state what the store does in one sentence, not a sentence and its exceptions.

**Second recommendation: B.**

**What I could not establish.** Nothing.

---

### Q7c — Do you confirm that the simulated safety-desk contact service stays frozen as built? (FF-5)

**What it decides**
- **Rows:** possibly AC-4's "duplicate handoff receipt" obligation (`MERGED_FLOORS_PROPOSAL.md:56`).
- **Unit:** EM-5.
- **Stage:** functional completion.

**The evidence**
- **FF-5:** *"a second fake store initialized under the same `store_uuid` yields a second simulated contact … outside the contract's stated model; the fake is frozen"* (cut-c-performer note :49).
- **Two preserved options** are recorded in PR-121: unfreeze the fake for `backend_conflict`, or add the reason `artifact_proof_refused` (`exchange/PRESUMED_RULINGS.md:1373-1380`).

**The options**
- **A** — confirm the fake stays frozen and disclosed.
- **B** — unfreeze it narrowly, with a witness.

**First recommendation: A,** unless EM-5's plan shows that the duplicate-receipt obligation needs it, in which case it returns to him.

**Second recommendation: B.**

**What I could not establish.** Whether AC-4's duplicate-receipt trace needs the second-store case.

---

### Q8 — The floors' missing test lists: ruling 156 has already decided how they reach the build (no question asked). What remains is the classification that ruling calls for.

**What it decides**
- **Units:** 13 floor units.
- **Stage:** readiness, and functional completion under SR-11.

**The evidence**
- **Ruling 156** (C `RULINGS_2026-09-30.md:258-262`): *"The hand drafts the floor enumerations that can be derived; he ratifies or corrects each; he publishes only what cannot be derived."*
- **"Eighteen" is not reproduced.** Parsing PROG Part F with Python gives 15 table rows (AC-3 excluded) and 24 separate lists.
- **Derivable** (canon names a list whose size equals the floor's; that the walled lane's list is the same is NOT ESTABLISHED):
  - AC-4's 8 non-terminal base phases: 12 Base states minus the 4 terminals (`packages/spine/statespec/model.py:46-48`; `ARCHITECTURE_MAP.md:1275`);
  - AC-15's 11 perturbations: GROUNDWORK.md:321-338 names 6 in the incident, 2 in-gap legs, 2 wave-7 legs and 1 wave-8 leg;
  - AC-16's 8 surfaces: queue, card, CMMS packet, delivery projections, exports, U5 panels, merge history, semantic recall (`GROUNDWORK.md:342-350`).
- **Candidate only** (a derivation exists, but its count or members are not fixed):
  - AC-1's 8 scenarios: variation axes at `MERGED_FLOORS_PROPOSAL.md:53`, with α and β named by ruling 76;
  - AC-4's 4 handoff outcomes: the §5.8 sub-machine, `ARCHITECTURE.md:1379-1386`;
  - AC-9's 8 shapes: nine candidates at C `…/as-of-valid-time-PLAN-INV-4693/PLAN.md:206`;
  - AC-10's 12 boundaries: the send-crash plan gives **11**, B0–B10, one of them outside the beat (C `…/send-crash-recovery-PLAN-INV-4684/PLAN-V4.md:226-238`);
  - AC-13's 12 cells: the axes are named at `MERGED_FLOORS_PROPOSAL.md:65`;
  - AC-15's 16 assertions: the count depends on how compound clauses are split;
  - AC-14's 12 lanes: only 4 are named (`MERGED_FLOORS_PROPOSAL.md:66`).
- **Not in any permitted source** (he publishes):
  - AC-2's 9 mutations;
  - AC-6's top-3 languages (campus-dependent, `GROUNDWORK.md:802`; CP-1 plan F-B1 asks him which three);
  - AC-7's 24 journeys, 6 profiles and 4 assistive-technology pair browsers (`design/ACCESSIBILITY_MATRIX.md:107`);
  - AC-8's 9 surfaces × 8 families;
  - AC-9's 4 domains and 24 probes;
  - AC-10's 5 kill points;
  - AC-11's 20 classes, 24 axes and harm-critical 8;
  - AC-12's 30 families (families 11 and 17 are named);
  - AC-13's 10 variants and 8+8+8;
  - AC-14's 48 state cases;
  - AC-3's 12 conditions (ruling 149).

**The options.** None are needed: ruling 156 has decided the path.

**First and second recommendations:** not applicable.

**What can be built without waiting.** Drafts of the three derivable lists with their derivations, each checked by a door and then taken to him.

**What I could not establish**
- Whether the lanes' lists equal these derivations.
- Where the 12th AC-10 boundary lies.

---

### Q9 — When the Phase 1 claim is made, must every Phase 1 row be fully green with all sixteen floors measured, or is "no red row" the claim, with the floors as a separate, later readiness step?

**What it decides:** the bar every other question is judged against. It also names which of the three stages the Phase 1 claim is.

**The evidence**
- **Ruling 146:** *"the skeleton and all sixteen floors, sealed and handed to the adversarial examination"* (`RULINGS_2026-09-30.md:170`).
- **SR-11** (ruled by 88, `RULINGS_2026-09-24.md:983`): *"Functional completion = every committed capability demonstrated against its AC floor"* (`DECISION-BRIEF-2026-09-24.md:451`).
- **The measuring system §0:** *"Functional completion = the capability ledger … has no red row"*; *"Readiness … = … the ledger green, the floors held (measured on the pinned box for Phase 1) … the stranger's clone … reproduces all of it"* (`exchange/THE_MEASURING_SYSTEM-2026-09-25.md:6-7`). The ledger quotes the first of these (`CAPABILITY_LEDGER.md:97`).
- **Ruling 108's label is "Adopt, after the ledger is green"; its description is "once the ledger has no red row"** (`RULINGS_2026-09-25.md:34`).
- **Built `ac` rows read AMBER until a floor record exists** (PROG:30). WAITS-FOUNDER rows, such as the paid graded runs and the auditor, are not RED either. **So "no red row" can arrive with no floor measured.**

**The options**
- **A — no RED row.** This is functional completion (§0). Floors come in a later readiness claim.
- **B — every Phase 1 row GREEN.** This is readiness: all floors measured, every witness in E\* or carved out, the stranger's clone reproduced. It waits on his paid runs and the auditor.
- **C — no RED row plus every `ac` floor measured.** AMBER is allowed only for disclosed hedges.

**First recommendation: B.** Ruling 146 hands the Phase 1 claim to the examination, and SR-11 already requires the floors, so the claim he chose is readiness. Anything less hands examiners a claim they could refute from the ledger alone.

**Second recommendation: C.** If the external lead times (the auditor's 72 runs, the paid fires) are not to hold the claim, disclose them by name.

**What can be built without waiting.** Everything. This question governs the claim, not the work.

**Stage mapping for all questions**
- **Functional completion:** Q1, Q2, Q3, Q6a, Q6b, Q6c, Q6d, Q6e, Q6f, Q7c, Q10a, Q10b, Q12.
- **Readiness:** Q1, Q2, Q4, Q5, Q6c, Q6d, Q7a, Q7b, Q8, Q11.
- **Real use:** Q2 (the charter), Q3, Q4 (the ceiling), Q5, Q6b (arms at Gate A), Q10a.

**What I could not establish.** Whether he means 146's "completion claim" as §0's first stage or its second.

---

### Q10a — Should a person who texts about an emergency eventually get the same automatic contact ladder as a person who reports on the web, and is that part of Phase 1?

**What it decides**
- **Rows:** G-A4-a's SMS half and J-1.distress.
- **Units:** EM-1, and a later unit.
- **Stage:** functional completion if it is in Phase 1; real use otherwise.

**The evidence**
- **Ruling 126's reading:** *"the hand believes the destination is equal protection — a texter's emergency running the same automatic ladder on the evidence of a carrier's delivery receipt — and brings that to him before it is built"* (`RULINGS_2026-09-30.md:41`).
- **The EM-1 plan's F-1** (C `…/em1-texted-emergency-end-PLAN-INV-4728/PLAN.md:645-665`):
  - a carrier's delivery receipt establishes at most carrier delivery, never that anyone read the message;
  - equal protection needs a real SMS wire, a new contact variant, a widening of 0127's eligibility and a contract amendment, and SEC-5's issuance limit (EM-4).
- **PR-184 lists it for his next batch** (C `PRESUMED_RULINGS.md:1882`).

**The options**
- **A — equal protection as the destination,** after AD-1/AD-2 and EM-4, as its own unit. It is not in Phase 1.
- **B — in Phase 1 on the simulated wire.** A simulated delivery receipt stands as the evidence.
- **C — texters keep the human path permanently.**

**First recommendation: A.** One standard of protection whatever the channel is the covenant's aim, but its evidence (a real carrier's receipt) cannot exist before a real wire. Building it on a simulator's receipt would prove nothing.

**Second recommendation: C.** It is honest, and it keeps the page and the reserved-word hold as the texter's protection.

**What can be built without waiting.** All of EM-1 (ruling 126).

**What I could not establish.** Carrier receipt fidelity, which is measured only at a pilot (`ARCHITECTURE.md:843`).

---

### Q10b — How may a named human reach a person who texted an emergency, when the platform deliberately hides the texter's number from every console role?

**What it decides:** EM-1's words, and ruling 126's own example ("a call-back"). **Stage:** functional completion.

**The evidence**
- **The EM-1 plan's F-2** (`PLAN.md:667-683`): the reporter shield hides the number from every console role (`queue.py:13-27`), so *"The ruling's example, '(a call-back, say)', therefore has no lawful channel in the platform today."*

**The options**
- **(i) Record-only.** The human reaches the person by the campus's own means.
- **(ii) A named, reasoned, sealed reveal of the number** to an operator, for a live texted hold only. This widens person-data access, bears on AC-16, and needs a new access record.
- **(iii) A masked call bridge.** This needs a real wire, which is his activation.

**First recommendation: (ii).** It is the only way the ruling's own call-back example becomes lawful, and a sealed, reasoned reveal is exactly the bounded power the covenant allows.

**Second recommendation: (i).**

**What can be built without waiting.** EM-1, built as (i).

**What I could not establish.** Nothing.

---

### Q11 — May the hand settle four open readings of the timed floors by always taking the stricter reading, or will you rule each one?

**What it decides**
- **Rows:** G-FM-1, G-FM-2, G-FM-3, AC-5, AC-12, AC-4, AC-10, AC-1.
- **Units:** FM-1, PF-4.
- **Stage:** readiness.

**The evidence** (capability map, `exchange/investigations/capability-map-INV-4526.md`):
- **Item 10** (`:650-651`): AC-5's two possible clocks, intake landing against pipeline-pass landing. It was *"not put to him."*
- **Item 11** (`:652-653`): whether a fault-injecting fake provider satisfies AC-5's onset leg.
- **Item 12** (`:654-656`): whether AC-12's "hot-tenant bar" includes the sealed lane's sub-numbers: *"p99 append ≤250 ms, visibility ≤2 s, backlog-zero ≤10 min, a 10 M-event preload and 7 background tenants."*
- **Item 29** (`:686`, detail at `:588-593`): whether law 4 governs AC-4's seed clock, AC-10's 15-minute window, and AC-1's zero-flakes requirement.
- **I found no ruling on any of the four.** Law 7 says lowering a floor needs his recorded amendment (`MERGED_FLOORS_PROPOSAL.md:45-47`).

**The options**
- **A — the stricter reading of each, as a presumed ruling he can strike.**
  - The stricter reading of item 11 means real-provider onset samples, which are paid fires and his act (ruling 143).
- **B — he rules each one.**
- **C — defer until the FM-1 and PF-4 plans raise them.**

**First recommendation: A.** No floor can be lowered by accident, the hand never waits, and every choice is struck or kept in the digest.

**Second recommendation: B.**

**What can be built without waiting.** The load generator and the fault-injecting provider tooling.

**What I could not establish.** Nothing further.

---

### Q12 — Where does the dependency register live: in the sealed constitution (your keystrokes), or in a file the hand maintains that the constitution points to?

**What it decides**
- **Rows:** SC-P1.dependency-register (RED, `:314`).
- **Unit:** DR-1.
- **Stage:** functional completion.

**The evidence**
- The constitution: *"Dependency register (E5.7): ⚠ Stub — first entry at the first pinned dependency"* (`3_Engineering.md:2156`). That file is sealed.
- GROUNDWORK: the register is *"live from Phase 1"* (`GROUNDWORK.md:400`).
- The program: *"If its home is `3_Engineering.md:2156`, that file is sealed and the home is his"* (PROG:726-728).

**The options**
- **A** — the hand maintains a register file, generated from the lock files and justified per entry, and his pointer line goes in §18 at the weekly slot (ruling 103).
- **B** — the entries go in §18 by his own keystrokes.

**First recommendation: A.** The register changes with every dependency and should be generated and checked, not hand-typed into a sealed file.

**Second recommendation: B.**

**What I could not establish.** Nothing.

---

## The order to ask them in

- **Batch 1** unblocks the most, soonest: **Q9** (the bar), **Q6d** (the whole-campus proof: AC-13, card-free coverage, and Q4's anchor), **Q7a** (every GREEN move), **Q6b** (a RED row rated P0 for person risk).
- **Batch 2:** **Q2** (before the MB-2 and MB-5 plans), **Q6c** (PF-2, PF-3, PF-1's cure), **Q6f** (LK-2), **Q6a** (right after Q6b).
- **Batch 3:** **Q1**, **Q3**, **Q4**, **Q5**.
- **Batch 4:** **Q10a**, **Q10b**, **Q6e**, **Q11**.
- **Batch 5:** **Q7b**, **Q7c**, **Q12**.
- Q8 is not asked (ruling 156). The derivable drafts go to him for ratification as they are made.
- **Also his, and not prepared here as questions.** They touch Phase 1 units, not the scope of the claim:
  - EM-2's emoji and separated forms, and reserved words in other languages;
  - OR-1's all-skip hole in the sealed oracle;
  - CP-1's harm-direction grading;
  - MB-1/NP-1 F-2…F-6;
  - the screens' F2…F7;
  - the adapters' F-2…F-9 (PR-184, C `PRESUMED_RULINGS.md:1882`).
  - His acts, not rulings: the SES domain, the paid fires, the two procurement conversations, and AC-3's twelve.

## Could not verify

- **The overflow measurement was not re-run** at `aec4670b` (Q6b).
- **The COVERAGE refusal** on a campus that ratified the handoff record was established by reading, not by a run (Q6d).
- **The public mirror's current state,** and the "would accept" defect, are JP-2's reading; I used no network (Q5).
- **Whether the walled lanes' lists equal the derived ones** (Q8).
- **The stamp counts are lower bounds** derived from the floor's words and the worker's code; no run was made (Q4).
- **Whether the held per-card commit applies cleanly** to main (Q6c).
- **Who ratifies doubt rules** (Q1).
- **Whether the access-audit custody question is his** (Q6e).
- **Whether AC-8's meta-tests can be met for waived rows** (Q2).

## Closure

- **Tips.**
  - Main was `aec4670b` at start and end.
  - C was `92bec3b6` at start and `6be19d3e` at end. It moved, and I read the new rulings 154–156, PR-184, PR-185 and the EM-1 and adapters plans.
  - The clock read 2026-09-30 18:06 IST at close.
- **Commands.**
  - All were read-only.
  - I ran one Python run of the ledger's own counter and Python arithmetic for Q4 and the Part F count.
  - I ran `git worktree add` and `git worktree remove`, as the brief required. The worktree is removed (`worktree list` shows 0 entries for it).
  - No container, no network, no `gh`, no `cd` chains, no `&` chains.
- **Wrote:** only `<S>/4736/ledger-count.txt`.
- **Walls.**
  - None opened.
  - Cited by path only: `exchange/sealed-lane/DIRECTED_FLOORS.md`, `exchange/founder-lane/DIRECTED_FLOORS.md` and `sheets/VERIFIER_PUBLICATION.md`.
  - Every search excluded the walled paths.
  - Fictional data only. The account name is written as `~` and `<S>`.
- **Slips.** One `grep` whose output was cut short made me briefly think §18 lacked the charter line; a full read found it at `3_Engineering.md:2217`, and no claim rests on the slip.
- **Effort.** My definition pins extra-high effort; the founder asked for high. I ran as defined.
- **Cost.** Not measured by me.

The whole brief is this message. The harness refuses a sub-agent's report file.
