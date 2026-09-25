*Landed copy: the co-founder's name is removed from this copy — 1 occurrence(s) in the body written as [the co-founder], 1 in the offering's folder name written as for-the-co-founder-2026-09-25 (records door 4578, B2: a real person's name is person-data; whether a first name alone is inside the class is the founder's to rule).*

*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): the first round measured at `origin/main` `96a6c051`; the re-check and third check confirmed `b0a3bc54` (records only); the object judged is the draft for the co-founder, which does not transfer; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); the founder's and the co-founder's names are written as their roles (2 places, inside quoted draft sentences too); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# DOOR JP-8 — the account for the co-founder, checked against the bytes

*Door JP-8 (Opus 5.5, xhigh). Report only: I made nothing, changed nothing in any repository, committed and pushed nothing, and spawned no agents. Started 00:06:43 IST 2026-09-26 (`date`); written 00:30 IST.*

**What I judged.** The draft `~/Work/libration-campaign/for-the-co-founder-2026-09-25/draft/LIBRATION-FOR-[the co-founder]-DRAFT.md` as it stands after the coordinator's re-edit: mtime 00:20:09 IST, sha256 `a00ee4cd05e73af7…`, 306 lines. I read it twice (00:06 and 00:21) and re-checked the hash at 00:29:47; it had not moved again. Line numbers below are that file's.

**Where I read.** `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305` after `git fetch -q origin` (exit 0) at 00:06 and again at 00:29 (unmoved), in a throwaway worktree `~/Work/.libration-platform-worktrees/jp-8`. Branches read with `git show` only. The website `~/Work/Libration Website` at `556d9bc` and the demo at `aa20248`, read-only. GitHub by `gh`, read-only. The investigators' reports JP-1…JP-7 (JP-4 arrived at 00:17 and I read it), the hand's run logs and the cost register.

**What I ran.** One pure-function run of `tripwire_hit` (no database, no container, no `SPINE_TEST_WORKER` needed), plus parses of the ledger, the eval records and `git log`. No test module, no oracle, no container.

**My triage rule, stated so the hand can re-sort.** BLOCKING = a false or unsupported statement of fact that a reader would act on, a PROVEN that fails a condition, or a could-not-verify turned into a fact. A false statement that only understates, a wrong citation behind a true sentence, wording and tone are Advisory.

## BLOCKING

**B1. "The published verifier" is not the verifier the tests ran.** Draft lines 11 ("a published verifier that a stranger runs on their own machine"), 15 ("a sealed export that the published verifier checks in a separate process"), 29 ("a stranger verifies it with our published tool") and 245, in the list the co-founder may say and stand behind ("verifiable by a stranger with our published tool"). Checked: the rehearsals run `verifier/verify_libration_export.py` in the platform repository (539 lines, `wc -l`), and `gh repo view librationhq/platform --json visibility` → `PRIVATE`, so a stranger cannot download it. The only published copy is `librationhq/libration-export-verifier`, one commit `fd8f5900` at 2026-08-28T20:25:33Z, `verify_libration_export.py` 328 lines (my `gh api` fetch). JP-2 §3.6 measured substrings of the cures absent from it and, by reading, found it would accept journey 5's planted imprint; the ledger keeps the sync as RED G-J5-c (`exchange/CAPABILITY_LEDGER.md:206`). The draft's own line 63 says the downloadable one "lacks September's cures", so lines 11, 15, 29 and 245 contradict it. **Correction:** "…a verifier, in our repository, that checks the export in a separate process; the copy we have published is the 28 August program and lacks September's cures (G-J5-c)", and strike "with our published tool" from line 245 until G-J5-c lands.

**B2. Things placed as "proven" that fail the draft's own rule.** Line 92 states the rule: where the ledger keeps a row amber, "I placed it in 'built, not proven'"; and "Built, not proven" includes "a finding is open". Line 98 then says "Also proven, though carried by amber rows: the four journey rehearsals' hops that their reviewers drove and sabotaged … and the migration release runner in a local container (18 tests, reviewed)", and the failure-path table (lines 70–74) labels "proven on a stubbed model" (ambiguity), "member fallback proven", "clocks proven in isolation" and "proven on fakes". Checked: (a) the hops include ones with open door findings — journey 3's signature hop (`DOOR-4551.md:241`, A1: a route sealing a constant approver name "stayed GREEN"; D2, the confessions route without its session guard, also GREEN, `:137-138`); journey 3's last inch (A9(a): a task a named human closed is reopened by the next beat); journey 2's page answer (`DOOR-4552.md:173`, A1); journey 1's stranger hop (`DOOR-4550.md:223`, A2: D6 survives) and every stranger hop under the OpenSSL hedge. (b) The migration runner is carried by no amber row: the only ledger line naming door 4447 is RED G-J4-a (`CAPABILITY_LEDGER.md:203`), and door 4447 ran it at `68351ac5` over "current corpus 124" migrations (`DOOR-4447.md:80-82`); main has 125. (c) The labelled failure paths map to J-1.ambiguity AMBER (`:223`), J-1.interrupted RED (`:225`), J-2.unavailable AMBER (`:227`; no GREEN clock row exists) and J-3.delivery AMBER (`:229`). **Correction:** delete the "Also proven" bullet or retitle it "Driven and passed by a reviewer, not proven by our bar (open findings: 4551 A1/A2/A9, 4552 A1, 4550 A2; the OpenSSL hedge)"; move the migration runner to "Built, not proven (no ledger row)"; relabel the four failure-path cells "built, not proven (driven by door 45xx)".

**B3. "54 of the 204 rows meet that bar" and L-S5 as a proven loop step (lines 13, 39, 97).** The investigator whose run the draft now quotes counted **53** on the conservative reading and said why: L-S5's two unhedged witnesses drive assign and reassign only; "the acknowledge route is driven among the cited witnesses only by the HEDGED loop-ends test" (`inv/JP-4-ledger-audit.md` §0, §3, §8 item 1). I confirmed the row's witnesses (`CAPABILITY_LEDGER.md:126`: the loop-ends test, `test_the_ASSIGN_act_lands_row_seal_and_the_ack_clock`, `test_the_REASSIGN_…`) and that the acknowledgement test sits uncited at `packages/spine/tests/test_console_dispatch.py:422`. COMMON requires the conservative reading, said aloud; the draft took the other one silently while adopting JP-4's other figures. **Correction:** "53 of the 204 rows meet that bar on the conservative reading (the ledger itself counts 54: L-S5's acknowledgement act is witnessed, among the tests the row cites, only by a hedged test)"; line 97: "Manual assignment and reassignment, with the clock the assignment starts".

**B4. "every console route is gated except a named list" as PROVEN (line 96).** Checked `evidence/doors/m4-j1-2026-09-25/DOOR-4550.md:560` (A15): an OPTIONS-only route "served her words with no session … and `test_console_route_guard` stayed `Ran 7 tests … OK`", and `:698` (A21): "A15 is open outside this unit. The shared census cannot see an OPTIONS- or HEAD-only route". That is an open finding against the GREEN row's witness, and the draft's own definition puts "a finding is open" in "built, not proven". **Correction:** "every console route the census can see is gated except a named list (it cannot see an OPTIONS- or HEAD-only route or a mounted sub-app: door 4550 A15/A21, open)", or move R-OP.census out of the proven examples.

**B5. Journey 3 does not walk "the authorization fence (freeze, cap of 150, revocation, expiry)" (line 45).** Checked `packages/spine/tests/test_journey_3_recipient_guided.py:88-91`: "Walkable and not walked here: the high-need page to the on-call … and the send freeze (the fence's other leg; the living loop walks it)"; DOOR-4551 A5 adds that the fence's revocation, cap and release legs are not walked (JP-2 §1a row 3: "PROVEN: the expiry leg in J-3; the freeze, revocation and cap legs in their own modules"). **Correction:** "…the authorization fence's expiry leg (the freeze, the cap of 150 and revocation are proven in their own modules, R-S7.freeze and R-S7.epoch, not in this rehearsal)…".

**B6. Journey 4's cures are described as unreviewed; they are reviewed (lines 15, 53, 109; source 5).** Checked the evidence branch `origin/claude/checkpoint-continuation-20260923` (tip `9e5196af`, 00:11 IST): `exchange/DOCKET-2026-09-25.md` line 335 "(23:35 IST) Door 4564 on G-J4-d (f3051bc2): SAFE" and line 342 "(23:55 IST) Door 4568 on the fixture cure (755d8797): SAFE"; both reports are on that branch at `exchange/session-prepared-2026-09-25/doors/worker-db-restart-DOOR-4564.md` (BLOCKING "None.", last line `SAFE`) and `…/shard3-isolation-DOOR-4568.md` (same). Both verdicts predate the draft's first save (00:06) and its re-edit (00:20). Separately, "the cures for both exist on branches" (line 53) is not so for the records cure: the only pushed journey-4 landing branches are `claude/land-m4-j4-2026-09-25` (`9dbf34ed`) and `…-v2-…` (`5be8218d`); the docket calls the third cut "ready behind #250", not pushed. The RLS probe (line 110, "on a branch, awaiting review") was refused once and its cure passed: "(00:07 IST) Door 4563's re-check of the RLS probe's cure (a40ed397): SAFE" (`exchange/DOCKET-2026-09-26.md` on the same branch). **Correction:** "Both cures are reviewed SAFE (door 4564 on the database-restart cure, 23:35 IST; door 4568 on the Linux fixture cure, 23:55 IST) and neither is on `main` or has run on CI; the corrected records for the third landing are prepared and not yet pushed." Line 110: "…a per-table probe, refused once by its door and passed on re-check (door 4563, 00:07 IST), on a branch, not on `main`."

**B7. "A campus first appears in Phase 3" (line 21).** Checked `GROUNDWORK.md:352-377` (Phase 2): "first CMMS adapter live against a vendor sandbox (pilot-#1's system first…)" and "graph-compilation pipeline v1 run on the pilot's real documents (T2 crossing gates apply)"; `ARCHITECTURE.md:1922-1923` puts "First real institutional config (a real campus's graph)" and "First real person-data" crossings before shadow (`:1924`). The draft's own §4(c) table (lines 190–191) and its Phase-2 row in §5 ("the graph pipeline run on real documents (needs the campus)", line 230) say the same. A co-founder reading line 21 would plan for no campus until Phase 3. **Correction:** "A pilot campus is needed from Phase 2: its documents for the graph pipeline (a real-data crossing) and its work-order system's vendor sandbox. Its real reports first appear in Phase 3, read-only, with zero sends."

**B8. The projection presents an open founder question as settled (line 21; §5 lines 212–234).** The draft's milestone is "Functional completion of Phase 1 (no red row; floors measured; sealed claim)", and it quotes the contract's pre-examination completion claim as its definition (line 176). Checked: the contract's claim covers "the agreed functional buildout", which the same amendment defines as "The functional software capabilities committed in GROUNDWORK §6, Phases 1–5" (`CAMPAIGN_CONTRACT.md:208`, `:210`); and the ledger says outright: "**The scope is an open question, named here.** Is 'the committed scope' Phase 1 alone, or all of §6's functional software (Phases 1–5)? That is the capability map's §5 item 26, and it is his" (`CAPABILITY_LEDGER.md:94`; JP-4 §6 repeats it). On the Phases 1–5 reading, SSO, the live CMMS adapter, SIS, criteria v2 and the graph pipeline are built before the examination, so the draft's order (examined Dec 2026–Apr 2027, then Phase 2 exit Mar–Jun 2027) is one reading of an undecided question, not the record's dependency. **Correction:** name it as the first assumption: "This assumes the completion claim covers Phase 1 only — a question the ledger records as open and mine (map §5 item 26). If it covers Phases 1–5 as software, the examination moves behind Phase 2's software and every later range moves with it."

**B9. The mind's grades (line 17; source 8): "graded on a real provider twice, in August — 28 of 59 golden cases pass, 31 still fail".** Checked the records: `evals/records/the-62-final.json` (`ran_at` 2026-08-26T20:23:54Z, `cases_run` 59, `passed` 12, files `danger_silence.json` … `packet_blanks.json`) and `the-47-split-2026-08-28.json` (`ran_at` 2026-08-29T04:42:04Z, `cases_run` 59, `passed` 28). The 29 August run re-ran only "the 47 cases the-62-final failed" (`the-47-split-2026-08-28.md`, "The artifact"); its door record says "passed 28 = 12+16" (`door-the-47-split-2026-08-29.md:55`), so 28 is 12 passes carried from 26 August plus 16 of 47 re-run. The same record's re-cut calls those failures "WIRE-FAIL 12 · MASKED MIND-FAIL 12 · MIND-FLAKE 4 · MIND-FAIL (stable) 19" and warns "a pass on one re-run exonerates nothing". The cases are "The 62" corpus files, not the golden set (AC-6: "179 of 824 cases authored (13 corpus files and 1 golden)", `:137`). The ledger records the last real-provider record as 26 August, 12 of 59 (I-7 `:240`, L-S2 `:122`, AC-6 `:137`), and source 8 cites AC-6's "no graded run since 2026-08-26" beside the 29 August record without resolving the contradiction. "Twice" counts completed passes only: the tree holds eleven more run records of the corpus from 20–26 August that stopped at 2–20 cases. **Correction:** "…it has been graded on a real provider only in August: a full pass of the 59-case corpus on 26 August passed 12; on 29 August the 47 failures were re-run and 16 passed (the record warns a single re-run pass exonerates nothing), leaving 31 of 59 failing. Our ledger still records 26 August as the last run; that row is out of date."

**B10. "none of the sixty-nine timing and quality floors has been measured" (line 13).** Checked the ledger: 69 is the size of the `ac` class — 16 `AC-` rows, 49 `G-A` gap rows and 4 `G-FM` rows (my parse) — each carrying `UNMEASURED` because "No floor record exists yet" (`:58`). The floors are per acceptance criterion (`AC-n: <value> …`, `:58`), and the founder's own ruling counts "Phase 1's sixteen floors" (`exchange/RULINGS_2026-09-24.md:734-735`). **Correction:** "none of the sixteen acceptance criteria's floors has been measured (all 69 acceptance rows read UNMEASURED)".

**B11. "Every acceptance criterion, refusal and journey we committed to is a row in a capability ledger" (line 11).** The draft itself refutes the universal: the six person-danger classes and HELP-files-a-card are ruled and have "no row" (lines 19, 118), and the Gate-A drain P0 "has no ledger row" (line 104). Checked: `grep -c -i` on the ledger for self-harm/sexual violence/stalking/hazing/mandated/medical amnesty → 0; for `\bHELP\b` → 0; ruling 23 (`RULINGS_2026-09-03.md:41`) and ruling 19 (`RULINGS_2026-09-02.md:34`). **Correction:** "Every acceptance criterion and most committed refusals and journeys are rows…; at least three ruled commitments are not yet: the six person-danger classes, HELP filing a card, and the Gate-A role swap's P0."

**B12. "Since 19 August, the oracle on `main` failed on one day only, the 24th, five times, on flakes the record names" (line 164).** Checked `gh run list --workflow ai-code-gates.yml --branch main --event push --limit 400` (runs 2026-08-06 → 09-25): seven failures on 19 August (08:47–14:57 UTC, all before the first pull request merged at 17:16 UTC), and five on 24 September (`8a6815b9`, `1dbe9ab8`, `f2bdb7b7`, `bd1f50a9`, `2a52b6a9`). Source 35 itself lists "08-19 (7)" and says "the causes of the five were not read"; JP-7 likewise did not open them. Searching the docket, the log and the digests for the five shas finds each only as a landing, never tied to a flake. "On flakes the record names" is a could-not-verify turned into a fact. **Correction:** "Since landings became pull requests (19 August, 17:16 UTC), the oracle on `main` failed on one day only, the 24th, five times; their causes were not read (the record names a shard-6 race and a runner shutdown that day, not which runs they broke)."

**B13. "sixty-odd rulings across three sittings" (line 160, 1–16 September).** No source gives this figure and I cannot reproduce it. The tree holds rulings files for seven dates in that window (`exchange/RULINGS_2026-09-02.md`, `-03`, `-05`, `-08`, `-12`, `-13`, `-15`); the globally numbered rulings 1–52 of 12–15 September alone are fifty-one (JP-6 §5: "no ruling 39 was given"), 2 September's file has twenty-two numbered entries and 3 September's runs to at least entry 30. **Correction:** drop the figure, or "more than a hundred rulings across seven sittings" after the hand re-counts by command.

**B14. "26 closed unmerged, most of the latter re-cuts of records landings that our own reviewers refused for a wrong figure or a stripped hedge" (line 162).** Checked `gh pr list --state all`: the 26 week-39 closures at the draft's time are #173–#248; ten are records landings by title (#178, #181, #216–#219, #227–#229, #248). The rest are the founder's enactment (#203), product and instrument landings (#173, #202, #207–#209, #212, #225, #231, #232) and journey landings (#239, #240, #242, #244, #246, #247), closed for other causes too — two landings opened side by side (#212, errors ledger E-7), a pipe hiding an exit status (#216, E-2), a shard red on Linux (#246, #247). JP-6's sentence was about 25 September's fourteen closures only. **Correction:** "…26 closed unmerged, mostly re-cuts: ten of records landings refused by our reviewers, the rest re-cut for a reviewer's grounds, a conflict or a red check."

**B15. "thirteen items are listed in our research" (line 202; source 41 `RESEARCH.md:647-668`).** Checked `RESEARCH.md:647-678`: the counsel list runs to (15) — (14) "the direct-honor path's FERPA mechanics" (`:669`) and (15) "litigation-readiness of the proof log itself" (`:674`); the text even notes a citation that once pointed "at a list that ended at (13) — repaired here" (`:672-673`). **Correction:** "fifteen items", source `RESEARCH.md:647-678`.

**B16. "A working skeleton of that loop exists and runs end to end on a fictional campus, under independent review at every step" (line 246, in "You can say, and stand behind it").** Not every step: journey 4 is not on `main` (line 53); the understanding step has never run with a real model in a running process (G-I-7g, `:212`); every send is over a fake wire; AC-1 is AMBER — "One scenario runs once today … There is no real understanding pass and no real wire" (`:132`). `exchange/THE_HANDOFF.md` §8 names "The loop runs end to end" as "the error I fear most in this ledger, because it was on its way out of the building". the co-founder will repeat this line to real people without section 1's qualifiers. **Correction:** "A skeleton of that loop runs end to end on a fictional campus, with a stubbed AI and fake text and email wires; four of its five essential journeys have passed independent review, and the fifth is reviewed and waiting to land."

**B17. The demo row of the fifth list (line 140): "The page itself says 'Simulated demo. Not an emergency system.'"** Checked `~/Work/Libration Continuity AI Demo/index.html:8-9`: the sentence is the `<meta name="description">`, which search results show and the page does not render; the `og:` and `twitter:` descriptions (`:19`, `:29`) drop it. JP-5 §6 could not verify that the rendered demo carries a disclaimer on every screen (it found "Demo · simulated" in some components, none in `ColdOpen.tsx`, `App.tsx` or `ContinuityExperience.tsx`). The hedge was dropped. **Correction:** "The page's search description ends 'Simulated demo. Not an emergency system.'; the share cards drop it; whether every rendered screen carries a disclaimer was not checked." The same descriptions also claim "one real record you can re-verify yourself", which the row does not address.

**B18. Could-not-verify hedges dropped into facts (brief item 5), beyond B6, B12 and B17.**
(a) Line 73, "retries every beat, forever, with no page and no seal": JP-2 §6, "Whether a fence refusal leaves any trace in the sealed chain. By reading, it does not … I did not run a beat and read an export." **Correction:** "…and, by reading the code (not driven), no seal".
(b) Lines 45 and 247, "a named human's signature" and "every notice carries a named human's signature", with "Forty of forty sabotages turned the rehearsal red": true of the maker's forty (`DOOR-4551.md:83`), but the door's own forged-approval sabotages D1 and D2 stayed GREEN (`:137-138`), and "I did not establish whether any other test refuses D1" (`:245`; JP-2 §6). **Correction:** add "the reviewer's own two forged-approval sabotages (a constant approver name; the confession route without its session guard) passed unnoticed, and whether any other test refuses them is not established."
(c) Line 110, "A per-table live probe that turns red if any tenant policy is opened": JP-7 §4, "The RLS probe's own claims … I … ran nothing from the branch", and its first door round found a defect (docket 23:44 IST: "The module is GREEN, which is the defect"). **Correction:** as B6.

## Advisory

- **A1. The header's provenance claim is wider than the sources (line 3).** "Every figure was read from the bytes on `main` at commit `96a6c051` … or from the record on that commit": the PR, CI and mirror figures are GitHub's, journey 4's door is on a branch, the fifth list is the website's, and the 2,549-test run is an investigator's. And `96a6c051`'s 18:52 is its author date; it reached `main` at 19:41:18 IST (committer date).
  - Correction: "…or from GitHub, the named branches, the sister repositories and the investigators' runs, as each note says".
- **A2. "Independent reviewers refused each of them" (line 15) and source 4.** Journey 3's reviewer passed it at once (`DOOR-4551.md` has one verdict, `SAFE`, `:312`; `session/HANDOFF_LOG.md:1466` records "door 4551 SAFE on 24b20f02 (EDIT if a cure followed)"). The refusal was the advisory CI records door's, on PR #242's ledger rows ("RECORDS REFUSED", B1–B3, B3 "a false universal about what the rehearsal witnesses"). The sentence survives if "reviewers" includes the CI door; source 4's "Door refusals then SAFE … (journeys 5, 1, 3, 2)" is wrong for journey 3.
- **A3. "The reporter shield's read half" is placed under "Built, not proven" (line 103), but R-ALL.shield is GREEN** (`CAPABILITY_LEDGER.md:307`, one of the 52). This diminishes, and it conflicts with the 54.
- **A4. "every active seat can do every act and every read" (line 41)** is contradicted by GREEN R-S5.other-seat ("Another seat's ack is refused (403)", `:268`).
  - Correction: "…except acknowledging another seat's assignment".
- **A5. The "Not started (91 …)" heading's composition (line 113).** 62 + 12 + 17 = 91 matches JP-4's total, but not its composition. G-A15-b is RED with `—` while U11i is on `main` (JP-4 §8 item 7). G-A2-a is built off `main` with door 4436 SAFE (JP-4 §5(b): IN PROGRESS). I-9 (OIDC) is built and unconfigured (`packages/spine/api/oidc.py`). Three AMBER rows JP-4 counts as not started are left out. "No bytes" is false for the first three. The error is the ledger's stale text copied through.
- **A6. The person-danger classes' names (lines 19, 118).** Ruling 23 names "stalking or dating violence", "overdose with medical amnesty" and "minors with mandated reporting" (`RULINGS_2026-09-03.md:41`). The bare word "overdose" is already in the 64 (`tripwire.py`, `_STEMS`; the draft lists it at line 82), and my run gives `tripwire_hit("someone overdosed") → True`, but `"she took pills and wont wake up" → False`.
  - Correction: use the ruling's names, so the two lines do not contradict.
- **A7. "the tripwire's leading anchor" listed as awaiting the founder's ratification (line 200).** It was ruled on 2 September: "Q11 the tripwire's aggressiveness — RULED B: loosen the leading anchor for `_EXACT`" (`RULINGS_2026-09-02.md:27`). It is unbuilt: `_PATTERN` still builds `\b…\b` for `_EXACT`, `tripwire.py:291-293`. Whether a later door refuted it is not traced (JP-1 §7).
- **A8. "reaching anyone is his" (line 202).** The digest says "reaching anyone is **yours**", addressed to the founder (`exchange/digests/2026-09-25-0900.md:67`). The founder may delegate, but the sentence reads as the record's.
- **A9. Quotation marks around paraphrase (the errors ledger's class).**
  - Line 82, "call 911 or Campus Safety": the bytes are "Call 911 now, or Campus Safety at 555-0199 (demo)" (`web/src/SafetyLine.tsx:11-12`).
  - Line 176 ends a quotation at "No essential in-scope defect is deferred." without an ellipsis; the contract continues "…deferred to the comprehensive examination" (`CAMPAIGN_CONTRACT.md:210`).
  - Line 182 joins two sentences of `crucible/boot.sh:670-672` across a paragraph and lowercases "For".
- **A10. "axe-tested on every route, 281 tests" (line 103).** 281 is the whole web vitest suite: 10 files, at `6f0b39a6` per `DOOR-4480.md:188-189`, and at `main` per JP-4. It is not a count of accessibility tests.
- **A11. "built by hand once, on 1 September" (line 55)** rounds JP-3's "the only recorded build" into a count.
- **A12. GitHub has moved since the draft's figures.** #249 closed unmerged at 23:47 IST; the records landing was re-cut as #250, #251, #252 and (00:20 IST) #253 (docket on the evidence branch). At my read, closed-unmerged is 72, and 29 in week 39. Source 32's "pull request #249 open" and source 34's counts need a read time.
- **A13. The 2 a.m. prose, small errors of wording (lines 19, 82, 84, 86).**
  - "a text goes nowhere": in the hypothetical, the text lands as a card (door 4550, leg ②); only the reply is never sent.
  - The 240-minute page is written only if the campus has named an on-call contact (`paging.py:53-56`).
  - "that is where it stays until morning" is an inference; no code acts at 08:00.
  - "none of the visibility" diminishes: the operator health read shows the beat's age (`console_api.py:437`; the draft's own line 55).
- **A14. Fifth-list omissions (brief item 3).**
  - Omitted first-screen claims, from the website's own link previews and search description (`index.html:16`, the search description, and `:54`, the `twitter:description`): "Routed ownership, targeted guidance, nothing left stale, and proof — from report to resolution" / "Routed ownership. Targeted guidance. Nothing left stale. Proof."
  - Also omitted: the header's call to action "Explore a campus partner pilot" (`src/ui/SiteHeader/index.tsx:28`).
  - Also omitted, deeper: the demo's "Forgery-resistant — A keyed signature (ECDSA P-256) signs the whole record" (JP-5 §1 item 16; the platform signs nothing with ECDSA); "she's told who's coming and when" (`CardWalkthrough.tsx:57`; `ConsolePreview.tsx:60`); the preview's search, queues and "Mark resolved" (JP-5 item 13); "3 signals … Lab Ops → Refrigeration → Vendor" (`CardWalkthrough.tsx:85-93`).
  - Row 1's location: "Report anything wrong. / Or the building finds the fault first. / Routed, fixed…" is the `PromiseBeat`, the second frame. The hero is the wordmark alone (`Hero.tsx:126-128`: "the name owns the first frame alone").
- **A15. Tone.**
  - Line 11, "routes to the named owner": the draft's own glossary says a duty seat, and a named human only after a dispatcher assigns (line 148).
  - Line 246, "we have chosen to prove refusals first": no ruling or decision is cited for a choice.
  - Line 156, "Most of it was closed 'on N doors'": JP-6 says "many", from commit subjects.
  - Line 17, "Nothing is deployed anywhere": the website and demo are deployed. Say "the platform". JP-3 adds that "never deployed" is "the record's claim … not proven absolutely", because no cloud account could be checked, so the founder should confirm it.
- **A16. The projection's other assumptions and marks (brief item 7).**
  - "two rates we have actually measured": the second, "a handful a day", has no figure and no source.
  - "thirty-seven units were made and reviewed" on the 24th counts directories dated the 24th (43, less the enactment and five records directories). One of them, U11i, was refused three times and landed on the 25th (JP-6 §7.1).
  - "my twelve acts within three weeks" includes the Twilio account, which rulings 85 and 111 hold "when the pilot shape needs it".
  - Ruling 81 orders "Phase 1's sixteen floors … first; the inference lane's qualification second" (`RULINGS_2026-09-24.md:734-736`). The critical path lists the mind's qualification before completion; reconcile or say why.
  - Only three items carry ⟨guess⟩. "(a few weeks of work)", "by January" and "within three weeks" are unmarked guesses.
- **A17. Proven-list sentences without their bounds (line 96).**
  - "no statement touches a tenant table without its own tenant predicate": carry the sweep's stated bound here too (`test_tenancy_guard.py:165-168`; the draft states it only at line 104).
  - "an authorization revoked between claim and wire fails closed": no production writer of `revoked_at` exists yet (`notify/dispatch.py:479-481`, per JP-2).
  - "the model refuses to run … under the spend ceiling" reads inverted. It refuses once the ceiling is reached (R-S2.spend, `:256`).
- **A18. JP-4's run is described without its own caveats (line 13; source 2).**
  - It ran one process per module, "where CI runs a shard's modules in one process — cross-module effects inside a shard are not exercised here" (JP-4 §1), and journey 4's red was exactly such an effect on Linux.
  - It ran on macOS, Python 3.14.3 and OpenSSL 3.6.3.
  - JP-4 left 11 more GREEN rows' E\*/carve-out membership unsettled (§9 item 3); source 3 gives only the 15.
  - "because landings are squashed": the record describes landings re-cut by cherry-pick and merged by rebase (e.g. `DOCKET-2026-09-24.md:188`, "#223 … MERGED by rebase"). The non-ancestry holds either way; the stated cause is not the record's.
- **A19. An understatement the draft could fix in its favour (lines 63, 206).** JP-4 §9 item 2 reports that CI run 36145808852 passed all six shards with the five hedged modules present and no skip in them, so the hedged witnesses did run there, though the log prints no OpenSSL version. The hedge still stands by the ledger's law; the account can say this much more.
- **A20. Source citations that are wrong or incomplete** (the full line-by-line list is in "Sources, line by line" below).
  - S3: door 4514 → 4471; add the two August records; "R-S1.\*" includes two AMBER rows.
  - S5: "neither reviewed" (B6).
  - S10: the tripwire run is JP-1's, not the hand's.
  - S32: #249 is closed.
  - S33: the five "Sealed" lines, the uncited `CardWalkthrough.tsx:229` and `partner-interest-core.ts:9`.
  - S40: PR-15's box is not at digest `:60-68`.
  - S41: the counsel list runs to `:678` (B15).

## Could not verify

- **The 2,549-test run and the hand's four journey runs.** I re-ran neither; I read their logs (`inv/JP-4-ledger-audit.md` §1; `hand-runs/journeys.log`). CI run 36145808852 on `96a6c051` is `success` on every job (my `gh run view`). *Owner: the hand, if a door-recorded run is wanted.*
- **The contents of doors 4564, 4568 and 4563 beyond their verdict lines and BLOCKING sections.** *Owner: the hand, before those cures land.*
- **Whether L-S5's uncited acknowledgement test (`test_console_dispatch.py:422`) ran green at door 4522's tree.** I did not run it. JP-4 infers "very likely witnessed". *Owner: a door, or a ledger edit adding the witness.*
- **The live website and demo rendering.** I read source only. The console preview's operator-name lines (`ConsolePreview.tsx:105`, `:126-127`) are person-data by JP-5's account, and I did not open them. *Owner: the hand, with a browser door.*
- **The public mirror's behaviour under journey 5's planted imprint.** By JP-2's reading only; I did not run the mirror. *Owner: the hand, with G-J5-c.*
- **Whether ruling 14 (the leading anchor) was later refuted, and whether the Gate-A drain loss still bites.** Static evidence only. *Owner: the hand.*
- **"with me present" on 24 September, and whether any cloud account exists.** These are the founder's to confirm.
- **The "last 200 push runs" window of source 35.** My 400-run query reproduces the 19 August (7) and 24 September (5) failure counts; it does not reproduce the 14–15 August counts, because the window differs. The sentence at issue (B12) does not depend on them.

## The 2 a.m. walk, sentence by sentence (brief item 4)

DRIVEN = a door's test drove it (door, leg). READ = in the code, not driven by a door (a run by me is marked). NOT SO = the bytes say otherwise.

| draft sentence (lines 19, 80–84) | status | the bytes |
|---|---|---|
| no deployment, no campus number, JSON webhook | READ | `infra/README.md:1-6`; G-I-1g WAITS-FOUNDER `:207`; I-2 `:235` |
| sees the 911 line and "never waits on AI" first | READ; vitest (not a journey door) asserts the line in the banner landmark | `SafetyLine.tsx:10-15`; the quote is not verbatim (A9) |
| lands as one card under one fictional identity | card DRIVEN (4550 leg ①, by route, not the screen); the identity READ | `ReportPage.tsx:15` |
| the 64-term list, EN/ES, before any AI | DRIVEN (4550 legs ③⑥); counts READ | `tripwire.py` `_EXACT` 1 + `_STEMS` 63 |
| "There is smoke in the hallway" fires | run by me (`tripwire_hit` → True) and by JP-1; not a door | — |
| "I want to die" does not fire | run by me (False) and by JP-1; not a door | the 16 group-A cases: 0 fire (my run; every case's own `tripwire` field is `false`) |
| hit → emergency screen, hold until a named handoff | route and hold DRIVEN (4550 leg ⑥); the screen READ | `app.py:378-478`; `ReportPage.tsx:166-190` |
| miss → "A named person owns what happens next" at a moment no one owns it | READ | `ReportPage.tsx:117-120` |
| six ruled classes not built, no row | READ (`grep`: 0 ledger rows, no product file) | ruling 23 names differ (A6) |
| AI parks uncertain / non-facilities cards | DRIVEN on a stub model only (4550 legs ⑤⑥) | `pipeline.py:699-760` |
| provider down → lands with a person in 4.5 s | READ; timed only in isolation (AC-5 AMBER); driven by door 4553 on a branch, not `main` | `pipeline.py:107`, `:1492` |
| the AI's danger flag holds nothing, pages no one | READ | `pipeline.py:836`; paging arms `:205-222` |
| after hours: routed to whoever answers or a rota gap | after-hours routing DRIVEN (4552 leg ①); rota gap READ | `window.py:3-5` |
| parked card waits 240 min, then escalation and a page row | READ, not driven by a journey door; the page needs an on-call contact (A13) | `escalation.py:193-211`; `0115_…sql:152`; `paging.py:205-222` |
| nobody's phone rings | READ | `paging.py:34-40` |
| stays there until morning | inference (A13) | — |
| she hears nothing afterwards | READ (absence); the missing read-back route DRIVEN by 4550 leg ④'s census | J-1.outsider RED, G-LS-1 RED |
| sealed; a stranger can verify | DRIVEN locally (4550 leg ⑧) with the in-tree verifier, on OpenSSL 3.6.3; not the published copy (B1) | — |
| her words open in the queue to anyone | DRIVEN (W1 asserts it; 4550 SAFE) | `app.py:481-506`; `queue.py:152` |
| text reply composed, never sent | READ | `app.py:640` |
| failed web send → "not received" + phone | READ | `ReportPage.tsx:107-113` |
| "a text goes nowhere" | NOT SO in the hypothetical: the report lands; the reply does not (A13) | 4550 leg ② |
| model outage degrades to a person | READ on `main`; driven by 4553 on a branch (red on CI's Linux until door 4568's cure) | — |
| DB restart: worker alive and useless, nothing tells anyone | DRIVEN by 4553 on a branch; READ on `main` (`worker.py:1527`, `:1617`, `:2089`; `:218-220`) | the cure is doored SAFE, not on `main` (B6) |

## Sources, line by line (brief: every reachable citation)

Correct as cited (checked against the bytes): S1 (38,509 lines; 107,340 lines is all 135 `.py` files under `tests/`, 129 of them `test_*.py`; 125 migrations); S2 counts, and the hedge at `:30-37`; S6 (`sms.py:6-8`; `email.py:3-5`; `worker.py:2201-2207`, the print at `:2205-2206`; 0067 cap 150); S7 (`infra/README.md:1-6`; `run_evals.py:175-183`; `deploy-gate-a.yml` 0 runs; variables `DOOR_*`, secrets `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_*`; `CAMPAIGN_CONTRACT.md:36-37`); S9 (`acceptance-2026-09-24.md:98` holds "no anchor of any card outside tests"); S11 (`app.py:640`, `:668-669`; `0115:152`; `paging.py:34-40`, `:136`); S12; S14; S15 (`resolve.py:12`, `:51`; `BEAT_SECONDS = 30` at `worker.py:332`); S16; S18; S19 (`DOOR-4552.md:173`; `session.py:855-859`); S20 (`DOOR-4551.md:312`; ruling 116 at `RULINGS_2026-09-25.md:57-58`); S21 (`0104:60-64` verbatim; `app.py:1188-1189`); S22 (`restore_reach.py:98`, `:731-735`); S23 (job 108168113193 log lines 258–270; the assertion at the branch module `:328-329`, actual first); S24 (`Dockerfile:58`; `ai-code-gates.yml:53`; `app.py:1267`; `console_api.py:437`; `cloudwatch.tf:30-31`, `:59-64`; `rds.tf:46-55`; `DOOR-4447.md:78-82`); S25; S26 (`verifier/README.md:96-103`; `compose.py:556-561`, `:870-876`); S27 (`test_capability_ledger.py:274-281`; mirror `fd8f5900`, 328 vs 539; `console_api.py:1444-1451`; `DOOR-4550.md:157-166`); S28 (`SafetyLine.tsx:12-13`; `pipeline.py:836`, `:107`, `:1492`; `window.py:3-5`; `resolve.py:386-405`; `paging.py:205-222`); S29 (`ARCHITECTURE.md:1962-1966`); S30 (`a11y.test.tsx:400-424`; `DOOR-4480.md:185-191`); S31 (`console_api.py:338-345`; `0116:38`, `:50`; `damper.py:977`, `:1012`; `BOOK_V_THE_GAP_LIST.md:1581`; `test_tenancy_guard.py:165-168`); S36 (`:1473`; `:1495` is the hand's reading, not his words); S37; S38 (`boot.sh:17-21`, `:64-65`, the quote at `:670-672`; digest `:39`; `RULINGS_2026-09-24.md:767-768`, the hand's question text); S39; S42; S43 (ruling 79 at `:675-690`; ruling 81's words at `:734-736`).

Wrong or incomplete, with the correction:
- S3 — "(4522, 4464, 4450, 4455, 4472, 4430, 4514)": no GREEN row cites 4514 (it is AC-7's, AMBER). R-S7b.reopen cites 4471, and three GREEN rows rest on August records: `evals/records/redoor-d122-2026-08-24.md` (R-S7.epoch, and R-S7.token alone) and `door-page-lane-2026-08-28.md` (R-ALL.roles). "R-S1.\*" includes R-S1.handoff-state and R-S1.sms-body, both AMBER (`:252`, `:254`). The id list omits most of the 54; say "among them". The new sentences check out: 34 rows rest on 4522 alone by my parse; all eighteen header trees give `merge-base --is-ancestor` exit 1.
- S4 — "Door refusals then SAFE … (journeys 5, 1, 3, 2)": `HANDOFF_LOG.md:1466` records journey 3's door SAFE with no refusal (A2).
- S5 — "neither reviewed": doors 4564 and 4568 SAFE (B6).
- S8 — the figures are right; the reading in line 17 is not (B9). The records say "The 62" corpus, not golden.
- S10 — "the hand's run of `tripwire_hit`": the cost register lists no tripwire run by the hand; the run is JP-1's (§7). I re-ran it with the same results.
- S13 — correct, but it contradicts line 21 (B7).
- S32 — "#249 open": closed 23:47 IST; now #253.
- S33 — "`Trust.tsx` … `:184-185` (five 'Sealed')": `:184-185` is "It refuses to watch people"; the five "Sealed" are at `:49`, `:81`, `:116`, `:155`, `:189`. "One loop — whether a person reports it or the space does." is `CardWalkthrough.tsx:229`, uncited. `:70` holds only `tto: '4 min'`. The two-business-days promise is `worker/_lib/partner-interest-core.ts:9`; `worker/index.ts:43-51` is the insert that notifies no one. `Hero.tsx:138-141` is the `PromiseBeat`, the second frame (A14).
- S34 — the PR counts were right at the draft's read time and are stale now (A12). The 45 days hold by author date; by commit date I count 44.
- S35 — the text it supports drops its own "causes … not read" (B12).
- S40 — "PR-15's presumed box" is not in digest `:60-68`; it is `exchange/PRESUMED_RULINGS.md:402-406` (and digest `:22`, `:50`).
- S41 — `RESEARCH.md:647-668` stops at item (13); the list runs to `:678` with fifteen items (B15).

## Walls (brief item 6)

The draft names the founder and the co-founder and no other real person. It refers to a real name on the website's preview by class only. It carries no vault path, no hold-close content, no key and no person-data. The data it quotes is fictional (`member-demo@example.edu`). I opened no walled path. One grep of `evals/records/` printed a line of a non-walled door record that quotes a line of a `sheets/` file; I did not open the file and use nothing from it. `infra/README.md:8` cites a vault path; I did not follow it.

## Cost

- **Tokens:** the session counter read 14,987,749 left after my first read (the brief) and 14,555,717 at my last read before this write: about 432,000 used, by that counter.
- **Tool uses:** about 112, counted by hand; not instrumented.
- **Wall time:** 00:06:43 → about 00:32 IST, 2026-09-26, by `date`.
- **Runs:** one pure-function tripwire run (no database or container), plus `gh` reads.
- **Slips, disclosed** (all read-only, none wrote anything; the `cd` class is errors ledger E-3):
  - A `cd /tmp;` began one read command.
  - A `cd <worktree>;` preceded a `gh` call.
  - A subshell `(cd … && xargs cat)` did the line counts.
  - zsh ate one `$B:exchange/…` ref (the `:e` modifier); I caught it by the error and re-ran it quoted.
  - One unquoted `git grep` pathspec glob failed with no match.
- **Cleanup:** the worktree `jp-8` is removed after this write. My scratch files are only under `<scratchpad>/jp-8/`.

REFUSED

---

## Re-check (second draft)

*Door JP-8, re-check. Started 00:50:40 IST 2026-09-26 (`date`); written about 00:57 IST. I made nothing, changed nothing and spawned no agents. I ran no test module, and wrote nothing in any repository.*

**What I judged.** The draft as it now stands: mtime 00:50:09 IST, sha256 `8ba5ec623f0986ee…`, 313 lines. I re-checked it at 00:55:08; it had not moved.

**The `main` move.** `git fetch` gives `origin/main` = `b0a3bc54` (committed 00:32 IST 2026-09-26). `git diff --stat 96a6c051 b0a3bc54` shows 18 files, 9,079 insertions and 0 deletions, and every path is under `exchange/`, `evidence/` or `session/`. `git diff --name-only … | grep -v -E '^(exchange|evidence|session)/'` prints nothing, and `exchange/CAPABILITY_LEDGER.md` is not among the 18. **Confirmed: no product or test byte changed.** Every line citation below that names `96a6c051` still holds at `b0a3bc54`.

### The eighteen blocking findings

| # | status | the second draft's sentence (line) |
|---|---|---|
| B1 | CURED | "a verifier in our repository that checks an export in a separate process" (11). Also "the in-tree verifier" (15), "can verify it with the verifier" (29), "our platform repository is private" (63), "in a form a stranger can verify" (252), and a new should-not-say: "That a stranger can download our verifier and get the one the tests run" (259). |
| B2 | CURED | Line 101 is retitled "Driven and passed by a reviewer, not proven by our bar". The migration runner now carries "a tree with 124 migrations against `main`'s 125, and which no ledger row carries". The failure-path cells now read "built, not proven (driven by door 45xx …)" (72–76), and the rule is restated at 67 and 94. |
| B3 | CURED | "⟨conservative⟩ 53 of the 204 rows meet that bar; the ledger itself counts 54 …" (13). Also 96, 99 and 100. Line 13's new count introduces an error: see B20. |
| B4 | CURED | "serve a console route the route census can see" (13). Line 98 adds "(the census cannot see an OPTIONS- or HEAD-only route or a mounted sub-app, an open finding)". |
| B5 | CURED | "the authorization fence's expiry leg (the freeze, the cap of 150 and revocation are proven in their own modules, not in this rehearsal)" (45). |
| B6 | CURED as to the reviews | "reviewed SAFE late tonight (23:35 and 23:55 IST)" (15, 53, 108, 112; source 5). Line 113 now reads "refused once … and passed on re-check at 00:07 IST", which I checked against `b0a3bc54:exchange/DOCKET-2026-09-25.md:332` and `DOCKET-2026-09-26.md:6`. The rest of the journey-4 status went stale before the rewrite: see B21. |
| B7 | CURED | "A pilot campus is needed from Phase 2 …" (21). Also 195, 201 and 209. |
| B8 | CURED | "on the reading that the completion claim covers Phase 1 alone (a question our ledger records as open and mine)" (21). Also 181, 219 and 245. The label on line 219 is advisory A21. |
| B9 | CURED | "a full pass of the 59-case corpus on the 26th passed 12; on the 29th the 47 failures were re-run and 16 passed, leaving 31 of 59 failing … 'a pass on one re-run exonerates nothing'. Our ledger still records the 26th as the last run; that row is out of date" (17). The quote is a verbatim substring of `the-47-split-2026-08-28.md`. |
| B10 | CURED | "none of their floors has been measured: all 69 acceptance rows read 'unmeasured'" (13). |
| B11 | CURED | "Every acceptance criterion and most of the refusals and journeys … At least three ruled commitments are not yet rows …" (11). |
| B12 | CURED | "Since landings became pull requests on 19 August … their causes were not read …" (169). Source 35 now reproduces exactly: of the last 200 main push runs before 00:00 IST, 174 success and 26 failure, with failures on 08-14 (7), 08-15 (7), 08-19 (7) and 09-24 (5) (my recount from `gh run list`). |
| B13 | CURED | "my rulings across seven sittings" (165). |
| B14 | CURED as to the characterization ("mostly re-cuts — ten of records landings …", 167) | Its new counts are wrong at the read time it states: see B19. |
| B15 | CURED | "fifteen items … Title VI and the litigation-readiness of the proof log" (207); source 41 `RESEARCH.md:647-678`. |
| B16 | CURED | "A skeleton of that loop runs end to end on a fictional campus, with a stubbed AI and fake text and email wires; four of its five essential journeys have passed independent review …" (253). |
| B17 | CURED | Row 12: "The demo's search description ends 'Simulated demo. Not an emergency system.'; the share cards drop that sentence; whether every rendered screen carries a disclaimer was not checked" (145). |
| B18 | CURED | (a) "— by reading the code, not driven — no seal" (75). (b) "Forty of the maker's forty … the reviewer's own two forged-approval sabotages … passed unnoticed, and whether any other test refuses them is not established" (45). (c) The probe is now reviewed: door 4563's re-check is SAFE, copied at line 113 and source 31. |

### The twenty advisories, one line each

| # | status |
|---|---|
| A1 | CURED (3): the platform bytes at `96a6c051`, reached `main` at 19:41 IST; other figures from GitHub, branches, sister repositories and runs. |
| A2 | CURED (15; source 4). |
| A3 | CURED (98 "a shielded reporter is withheld at read"; 77). |
| A4 | CURED (41 "except acknowledging another seat's assignment"). |
| A5 | PARTLY: the heading is honest about the ledger's states (116–118), but see A22. |
| A6 | CURED (19, with the ruling's names; "won't" does not fire in my re-run, `tripwire_hit` → False). |
| A7 | CURED (35, 121, 205; source 10). |
| A8 | CURED (207). |
| A9 | CURED (84 is paraphrase without quotation marks; 181 quotes in full; 187 names the two phrases separately). |
| A10 | CURED (106; source 30). |
| A11 | CURED (55). |
| A12 | The read time is now stated, but the week's counts are wrong at that time (B19). |
| A13 | CURED (19, 84, 86, 88). |
| A14 | CURED (rows 1, 3, 5, 6 and 12; row 2 is "the homepage's second frame"). My own first report quoted "she's told who's coming and when" against `:57`/`:60`; the verbatim string is at `CardWalkthrough.tsx:63`, which source 33 still does not cite. This is my slip, disclosed. |
| A15 | CURED (11 "routes to the seat that owns it"; 161 "Many"; 17 "The platform is not deployed anywhere (the website and the demo are)"; 253 no longer claims a choice). |
| A16 | CURED (217–237: the guesses are marked; Twilio is excepted; ruling 81's order is followed). The replacement rate's "fourteen" is B19's. |
| A17 | CURED (98). |
| A18 | CURED (13; source 2: "one process per module on our own machine", "re-cut and rebased"; 211: eleven rows unsettled). |
| A19 | CURED (63, 211). |
| A20 | CURED except source 10 (A23). S3 now names 4471 and the two August records; S5, S32, S33 and S40 are corrected; S41 cites `:647-678`. |

### New findings the cures introduced

**B19. Week-39 and 25-September counts are wrong at the read time the draft states (line 167; source 34; line 217).** Line 167 reads: "This week's rate, read at 00:34 IST on the 26th: … 50 pull requests merged and 29 closed unmerged in the week, … ten of records landings". The whole count beside it, "179 … merged and 73 closed unmerged at that read" (169), is right. I checked with `gh pr list --state all --limit 1000`, filtered to mergedAt/closedAt ≤ 00:34 IST. It gives 179 merged and 73 closed in all; week 39 is **51 merged and 30 closed unmerged**. The four closures and one merge since the first draft (#249–#252 closed, #253 merged) all fall in week 39 in any time zone. **Fourteen** of the 30 are records landings by title: #178, #181, #216–#219, #227–#229 and #248–#252. Line 217's "the 25th, when twelve landings merged and fourteen were closed unmerged" is also stale by IST day: 12 merged, **15** closed (#249 closed 23:47 IST). This is the errors ledger's counting class: a total re-read, its parts left alone. **Correction:** "51 merged and 30 closed unmerged in the week, mostly re-cuts — fourteen of records landings our reviewers refused …"; line 217: "twelve landings merged and fifteen were closed unmerged"; source 34 to match.

**B20. "One hedge on the 53: … 34 of the rows rest on one reviewer's re-run table" (line 13).** 34 is the count among the ledger's 54. It includes L-S5, whose evidence is door 4522 alone (`CAPABILITY_LEDGER.md:126`) and which the draft no longer counts. Among the 53 the figure is **33**. Source 3's "34 of the 54" is right; the body is not. **Correction:** "33 of the 53 (34 of the ledger's 54) rest on one reviewer's re-run table".

**B21. Journey 4's landing status was stale when the draft was rewritten (lines 15, 53, 112; source 5).** The draft says: "neither is on `main` nor has run on CI" (15); "neither is on `main` or has run on CI, and the corrected records for the third landing are prepared and not yet pushed" (53); "the third cut's records prepared and not yet pushed" (112); "the third cut prepared and not pushed" (source 5).

Checked:
- `origin/claude/land-m4-j4-v3-2026-09-25` = `a7a938a2` (00:34 IST) carries the journey-4 module (`a6059e33`) and the Linux fixture cure (`39741348`) on `b0a3bc54`.
- It was opened as #254 at 00:34:52 IST. Its checks read shard 1–6, the oracle, vitest and the deterministic checker all SUCCESS, and the advisory CI door FAILURE (`gh pr view 254 … statusCheckRollup`). It was closed at 00:48:16 IST and re-cut as #255 (`land-m4-j4-v4`, `f7c9a13c`, open, shards pending at my read).
- So the fixture cure has run green on CI's Linux, shard 3 included. The database-restart cure (`f3051bc2`) is not in that landing, and `gh run list --branch claude/worker-db-restart-4559` returns 0 runs.
- All of this happened before the rewrite's mtime (00:50:09).

The error understates, but a reader would plan on it, as with B6. **Correction:** "The Linux fixture cure rode the third landing (#254), whose shards all went green on CI; the CI records door refused its records and it was re-cut as #255, open. The database-restart cure is reviewed SAFE and has not yet run on CI; neither is on `main`."

- **A21. The projection's first assumption carries the wrong mark (line 219).** "⟨conservative⟩ This assumes the completion claim covers Phase 1 only." On the question that sets every date, the Phase-1-only reading gives the *earlier* dates. The stricter reading is Phases 1–5 (JP-6 §6(a): "I read the stricter"), and the draft itself lists it under "What moves it later" (245). The header defines ⟨conservative⟩ as a conservative reading.
  - Correction: mark it ⟨assumption⟩ and say "the reading that gives the earlier dates".
- **A22. Line 118: "two of its red rows are stale (… one names a binding that is built off `main`)".** G-A2-a's row text is accurate: built off `main`, door 4436 SAFE, "lands after the founder's act 10". It is not stale; JP-4 files it as IN PROGRESS.
  - Operator single sign-on (I-9) is now "built, unconfigured" at line 106 and is still counted among the 17 "not started" at line 116. Say so once.
- **A23. Source 10: "re-run by the hand and by the door with the same results".** The cost register's "hand's own runs" and `hand-runs/` record no tripwire run by the hand. The door's re-run did give the same results.
- **A24. Source 34: "45 distinct days … by author date and by commit date alike".** By commit date I count **44** (own offset and IST alike; `git log --format='%aI %cI' 96a6c051`). The body's "45 … since the lock" holds by author date. My first report said 44 by commit date; the cure turned it into "alike".
- **A25. Line 7: "every load-bearing claim checked by a second hand".** The register records the hand re-reading JP-3's and JP-5's claims, re-summing JP-4 and re-running its ancestry check, and re-verifying this door's blocking findings. JP-1, JP-2, JP-6 and JP-7's other claims were checked by this door, which the same sentence counts separately ("then attacked by an independent reviewer").
  - Correction: "checked by a second hand or by the reviewer".

### Could not verify (re-check)

- Why the advisory CI door failed on #254, and #255's checks, which were pending at my read. *Owner: the hand.*
- The contents of the landing `b0a3bc54` beyond its path list. I confirmed only that no path lies outside `exchange/`, `evidence/` and `session/`, and that nothing was deleted.

### Cost (re-check)

- **Tokens:** the session counter read 14,534,648 left at my first command of the re-check and 14,474,588 at my last read before this append: about 60,000 used, by that counter.
- **Tool uses:** about 17, counted by hand.
- **Wall time:** 00:50:40 → about 00:58 IST (`date`).
- **Runs:** one pure-function tripwire run, from a copy of `tripwire.py` at `96a6c051` in my scratchpad. No worktree, no container.
- **Walls:** no walled path opened. One read of `CardWalkthrough.tsx:86` printed a name-shaped string in the website's walkthrough copy; it is not used here.

REFUSED

---

## Third check

*Door JP-8, third check. Started 00:58:31 IST 2026-09-26 (`date`); written about 01:02 IST. I made nothing, changed nothing and spawned no agents.*

**What I judged.** The draft at mtime **00:58:11 IST**, sha256 `ad6292c783cb2014…`, 313 lines. The coordinator's message says "about 01:03"; the file's own clock says 00:58:11, and it had not moved at my last read. I re-read every line the coordinator named, plus lines 13, 17, 19, 21, 63, 96–125, 167, 169 and 205–264, and sources 5, 10 and 34. `origin/main` is still `b0a3bc54`.

| # | status | the sentence (line), and my check |
|---|---|---|
| B19 | CURED | "51 pull requests merged and 30 closed unmerged in the week … fourteen of records landings" (167). Also "twelve landings merged and fifteen were closed unmerged" (217). Source 34 lists #178, #181, #216–#219, #227–#229 and #248–#252: fourteen, equal to my 00:34 IST cutoff count from `gh pr list`. |
| B20 | CURED | "33 of the 53 (34 of the ledger's 54) rest on one reviewer's re-run table" (13). |
| B21 | CURED | Lines 15, 53, 112 and source 5. My checks: #254 is `land-m4-j4-v3` (`a7a938a2`, the module and the fixture cure on `b0a3bc54`), opened 00:34:52 IST, with shards 1–6, the oracle, vitest and the deterministic checker SUCCESS, the advisory door FAILURE ("RECORDS REFUSED", review 19:16:05Z), and closed 00:48:16 IST. #255 is `land-m4-j4-v4` (`f7c9a13c`), OPEN, and carries the fixture cure (`12c7f971`). `gh run list --branch claude/worker-db-restart-4559` → 0 runs. Neither cure is on `main`. |
| A21 | CURED | "⟨assumption⟩ This assumes the completion claim covers Phase 1 only — the reading that gives the earlier dates. The stricter reading is Phases 1 to 5 …" (219). The header defines the mark (3). |
| A22 | CURED | Line 118 no longer calls G-A2-a stale ("built off `main` and reviewed, awaiting my act") and discloses operator SSO's double placement; line 106 still names it as built. |
| A23 | CURED as recorded | The register now records "23:50 IST: the tripwire … run by the hand … omitted from this list until the door's re-check noticed". No log of that run is in `hand-runs/`, so the run rests on the register's word (below). |
| A24 | CURED | "45 … since the lock (by author date; 44 by commit date)" (169), and source 34 matches my count. |
| A25 | CURED | "every load-bearing claim checked by a second hand or by the reviewer" (7). |

**No new blocking finding.** Every figure in the edited sentences matches my own measurement, and the unedited lines I re-read are unchanged in substance.

- **A26. Source 5: "#255 (`land-m4-j4-v4`, open, shards pending at 01:00 IST)".** The file was saved at 00:58:11 IST, so "01:00" is a time label ahead of the clock that wrote it (the errors ledger's E-11 class: "the label is read from `date` before it is written"). The fact holds: at 00:58:49 IST, shards 1–4 of #255 were still pending (shards 5, 6, vitest and the checker SUCCESS).
  - Correction: "shards pending at 00:58 IST", or the time actually read.

### Could not verify (third check)

- **The hand's tripwire run at 23:50 IST.** It is recorded only in the cost register, with no log file. My own run and JP-1's give the same results the draft states, so no sentence depends on it. *Owner: the hand, if the log is wanted.*
- **#255's final checks.** They were pending at my read, and the draft says "open at this writing". *Owner: the hand.*

### Cost (third check)

- **Tokens:** the session counter read 14,467,329 left at my first read of this check and 14,450,139 at my last read before this append: about 17,000 used.
- **Tool uses:** about 8, counted by hand.
- **Wall time:** 00:58:31 → about 01:02 IST (`date`).
- **Runs:** none; `gh` and `git` reads only. No worktree, no container.

SAFE
