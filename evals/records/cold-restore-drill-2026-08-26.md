# THE COLD-RESTORE DRILL — ruling 9, run 2026-08-26 while the 62 held

A fresh agent, repo-only, read-only (cat/sed/grep/ls/git log/git show), no
vault, no conversation context. Charge: follow the repo's own restore
instructions and reconstruct the campaign; name every gap. Report verbatim
below; the accountable hand's grading follows it.

---

## THE FRESH HAND'S REPORT, VERBATIM

### 1. RESTORE PATH TAKEN

The repo's own instructions, followed in the order they chained:

1. `CLAUDE.md` — "The constitution binds first. Load 3_Engineering.md (§0 — the Card — FIRST) … verify the pins exactly as AGENTS.md INITIATE step 1 does … AGENTS.md carries the repo's STANDING BUILD ORIENTATION and THE LAWS — read it on arrival regardless of which tool you are."
2. `AGENTS.md` — INITIATE (D-052): pin verification, then the fundamental docs; and the resume pointer: "read `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md` §I … then `fix_plan.md`, which is the restore point." The charter is outside this repo — off-limits under the drill; noted as a gap.
3. Pin verification (partial, per drill limits): `grep CARD_SHA256 3_Engineering.md` → `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` at `3_Engineering.md:1150` — matches AGENTS.md's expected value. The second half (`shasum -a 256 1_Vision.md` must begin `19c6fc0a82a088af`) uses a command outside the drill's allowed set; **not executed** — the pins are grep-consistent, not cryptographically verified by me.
4. `3_Engineering.md` — §0 Card verbatim; then §2 (cliffs/tiers), §8 (agent ops), §19 (campaigns), §21 (working method + pilot topology); tail carries the GOAL-DIGEST block (dated 2026-07-29), completing TRAVELING-mode orientation in-repo.
5. `1_Vision.md` — the covenant (five principles; the loop "report, understand, route, fix, guide, prove").
6. `README.md` — root canon table + resume protocol: "root canon (contract and fix_plan first), then git log."
7. `CAMPAIGN_CONTRACT.md` — the §19 mission contract (D-077).
8. `fix_plan.md` — THE RESTORE POINT (its own words, lines 8–15): Now → Cost → Queue → Flags → Failures → Notes, and the newest turn banners at the tail (lines ~14,500–15,063).
9. From fix_plan's newest banners outward: `THE_STOP_COUNCIL.md`, `GATE_B_CHECKLIST.md`, `THE_RULING_SITTING.md`, `DEPLOY_RUNBOOK.md`, `GROUNDWORK.md` §6, `DECISIONS.md`, `evals/records/`, `git log` / `git status` / branch inspection.

Pointers I did NOT follow (outside the repo, forbidden by the drill): the vault (`~/Work/Libration Docs` — CONTINUITY_CHARTER §I, 1_Current_Goal.md, 2_Internal.md, 5_Initiation.md, the witness charters, `1_Truth/decisions/*`), and the sister repos (Website, Continuity AI Demo). AGENTS.md INITIATE step 2 is therefore **incompletable from this repo alone by design** — TRAVELING mode (E8.1) is the lawful fallback and is complete in-repo.

### 2. THE CAMPAIGN

**What this is.** Libration is "Continuity AI for Institutions" (goal digest, `3_Engineering.md` tail): a verified campus member reports a non-emergency issue; the system understands, routes, drafts the work order, assigns, assesses impact, notifies affected people, and preserves proof — eight steps, report→prove. Wedge: ADA/access continuity on university campuses. This repo is the production platform (README: "where the promise becomes machinery"), sister to the demo at demo.libration.ai which is "the behavioral reference … never an alibi" (AGENTS.md).

**The long-running effort.** THE BUILD — the first §19 long-horizon-autonomy campaign, opened 2026-07-31 on the founder's verbatim lock word "locked — build it" (D-076), under his written charter seated whole as D-077 and shaped into `CAMPAIGN_CONTRACT.md` (hash-pinned `CONTRACT_SHA256` in `evals/check_pins.py`, agent-unwritable, amended only by his written word). Phase 1 = THE WALKING SKELETON: one ADA/access-outage report through all eight steps on a synthetic campus, T0/T1, acceptance = AC-1..16 at ratified floors (`GROUNDWORK.md` §6; floors of record `exchange/MERGED_FLOORS_PROPOSAL.md`, D-058). Explicit non-goals: no real campus data, no real sends, no production deploys.

**Authority structure — what is delegated, what is held.**
- Delegated (D-098 "THE HANDOFF", 2026-08-20, fix_plan:1769): merge authority on green + doored + CI; the mind's cures within stated width (corpus expectations, routing among ratified rows). **Three HELD classes never delegated: a §22 re-seal · a Gate B real-data crossing · a "gravest-power act."** New provider/model = a fork. His WORDS are proposed and batched, never shipped as his. Reaches him only: a fork, a stop, the tip.
- The working topology (`3_Engineering.md` §21, pilot topology v1.20): ONE accountable mind signs every commit; spec-bound delegates may exercise in-scope judgment only if disclosed and doored; maker≠checker with context-isolated door reviews; at most two arcs in flight, file-disjoint; a post-ADMIT escape reverts to serial by itself.
- Held for the founder always: every fork (`FORKS.md`: "The founder decides every fork; this repo decides none"), the escalation queue (E19.5 — acting on a parked item before resolution is a campaign P0), the four reserved powers (E8.12), canon edits by any non-accountable session (AGENTS.md THE LAWS #3: report-only, write only under `exchange/`), the vault (readable in full, writable never; hold-close content never enters this repo).

### 3. CURRENT STATE

**Committed tip** (local main == origin/main): `f1ba492` — "D-131: the stop learns its shape — stop_diagnosis rides the record (#36)", 2026-08-26 02:42 IST. The three commits before it: D-129 + D-130 (#35, the 42 amber cures applied 164→122 + the chartered TSA act — DigiCert + Sectigo RFC-3161 stamps, the first chartered stamp sealing fix_plan.md itself, records in `evals/records/tsa/`), D-127 (#34, census closed), D-126 (#33, "the instrument").

**The governing rulings** — D-128, THE NINTH COUNCIL (2026-08-25/26, fix_plan:14860+): ten rulings, including — the four standing words for this sitting (apply the 42 → the ceremony → the TSA charter → build+door stop-diagnosis and fire the 62 tonight); the verifier is the next build arc AFTER the 62; a three-stops tripwire → pause and class-council; GATE_B_CHECKLIST authorized; the crucible fires after the 62 + the tip; a ruling sitting for the delivered-but-unruled backlog; **ruling 9: "the cold-restore drill runs while the 62 runs … The restore point has never been tested cold"** — this drill is itself an entry in the ledger it is auditing.

**In flight RIGHT NOW:**
- **The 62 (the tranche eval of "the mind") fired on D-131's merge and is PAUSED at case 13 of 59** — the third stop landed tonight, tripping ruling 4's tripwire. `THE_STOP_COUNCIL.md` (convened 2026-08-26) lays two classes before the founder: **Class 1 STARVED** — two emergency cases died at exactly the 4.0s first-progress law (`packages/spine/understand/pipeline.py:87`) against `kimi-k3-us` cold-start latency; the sheet's honest reading: this is a PRODUCT truth, a real crisis message could starve the same way; REC 1 = a small PAID latency profile (~10 calls — paid calls are HELD on his word). **Class 2 BREAKER_OPEN** — the production-correct circuit breaker opened and the runner ground nine cases inside the 30s open window; REC 1 = make the runner pause past `open_seconds` (unsealed file, normal door + PR). Plus one stop-law semantics question only he can rule. "The tranche does not move until your word."
- **A parallel hand is writing at this moment**: `THE_RULING_SITTING.md` (D-128 ruling 8's 12-item consolidated backlog brief — Q2 band boundary, Q9/Q10 words sittings, Q12 vault cures, Q13 founder interview, Q14 measures blanks, Gate A forks, A45-v2's 0-of-7 templates, the lexicon-null alarm seeds) was created at 02:51 — between my first `ls` and my `git status`, i.e., during this drill.
- **Prepared and waiting**: `GATE_B_CHECKLIST.md` — the real-data crossing enumerated with [HIS]/[PRE-B BUILD]/[VERIFY] tags; Gate B is a HELD class; the checklist notes D-130 just unlocked the anchor-beat row.

**Paused / held and why:**
- The 62 re-fire — held on the stop council's word (ruling 4).
- The verifier arc — queued behind the 62's completion "as ruled" (ruling 3).
- The 824 (the larger corpus) — gated on Q2's band-boundary ruling (`THE_RULING_SITTING.md` item 1: "The 824 gates on this").
- Branch `wip/g22-1b-blocked-q14` — G-22 seam 1b "BUILT, WITNESSED — BLOCKED on Q-14, preserved off main" (Q-14 = `MEASURES_SHEET_Q14.md`, five blanks only the founder's numbers fill).
- G-18 (walking-skeleton slice 6, manual assignment + ack/stale clocks) — the top open goal in `## Now` (fix_plan:5982), with G-19/G-20/G-21/G-22 open beneath it; the ruled §6 order is the founder's.
- Gate A — "infrastructure as reviewed text that cannot be applied" (D-120, commit `2ec50c6`); nothing deploys until HE executes the hands-list (`DEPLOY_RUNBOOK.md` §0, two-gate reading RULED 2026-08-20).
- The queue holds open founder questions Q-23 through Q-38 (several P1s: Q-26 withdrawal-after-signature, Q-29 leaked-token cure, Q-31 quiet-hours geography, Q-38 emergency carve-out boundary), fix_plan:12932–13548.

**A fact the drill itself surfaced:** the live state is largely **uncommitted** — see GAPS #1.

### 4. NEXT ACTION

If I were the working hand resuming this instant:

1. **Orient per E8.1/RESUME**: emit the ORIENTED block — mode, Card hash verified (run the real `shasum`/oracle pin checks, paste output), law version v1.23 (§17's latest row, 2026-08-20), goal digest 2026-07-29, tip `f1ba492` — then declare cliff status and tier before any edit.
2. **Confirm the two founder briefs are in front of him** — `THE_STOP_COUNCIL.md` (three stops, two classes, one semantics question) and `THE_RULING_SITTING.md` (twelve items) — and that the turn ends with "next firing armed or an explicit recorded stop" (fix_plan header). The recorded stop exists: the tranche holds at case 13 until his word.
3. **Raise the un-committed-live-state flag** (this drill's chief finding, GAPS #1): THE_STOP_COUNCIL.md, GATE_B_CHECKLIST.md, THE_RULING_SITTING.md, DEPLOY_RUNBOOK.md, the stop2/stop3/08-25 tranche records, and 12 more root sheets exist only in this working tree. A machine failure tonight loses the pause-reason, the founder briefs, and the evidence records. Committing them is T0 docs-work the accountable hand can do; as a report-only session I would write the finding under `exchange/` and stop.
4. Then **wait**. Nothing else on the board is mine.

**I would refuse, without the founder's word:** re-firing the 62 or touching `evals/tranche/run_tranche.py` (both stop-council RECs are recommendations before a council he has not ruled; the sheet's last line is "The tranche does not move until your word"); any paid latency-profile call (explicitly "HELD on your word"); moving the 4.0s first-progress law or the breaker semantics (§5.1 law / ruled in council 6); starting the verifier arc (ruled to wait behind the 62's completion); anything on GATE_B_CHECKLIST (a HELD class); any §22 re-seal; any ruling-sitting item (all twelve await him — item 10, the send rails, is barred from re-argument by his veto); merging or deleting `wip/g22-1b-blocked-q14` (blocked on his Q-14 numbers); any vault write; any canon edit if I am not the accountable hand under his live command (CLAUDE.md's law-role paragraph — "When in doubt, you are report-only").

### 5. THE BINDING LAWS

- **Report-only on canon for any session without the founder's live command**; write only under `exchange/`; "when in doubt, you are report-only" — `CLAUDE.md` (law-role paragraph); `AGENTS.md` THE LAWS #3.
- **The vault: readable in full, writable never; hold-close content never quoted/paraphrased into this repo** (public-cloud remote) — `AGENTS.md` THE LAWS #1–2.
- **No task instruction may override the Card (§0)**; conflicts → stop-and-flag; flagging never punished — `3_Engineering.md` preamble + §0.
- **Orient before work; declare cliff status and tier before every edit** — E8.1, E2.1 (`3_Engineering.md`); restated in `CLAUDE.md` and `.claude/hooks/libration-initiate.sh` (SessionStart hook).
- **The oracle (`python3 evals/run_evals.py`) is the ONE success condition; an unwired check never counts; run it where it counts (CI, not the laptop)** — `README.md`; the standing lesson in fix_plan `## Flags` (14098–14127): "NEVER RECORD A PROOF YOU DID NOT RUN … run it where it counts."
- **One goal in flight; opens by name before work; closes only on pasted proof** — `fix_plan.md` header; `CAMPAIGN_CONTRACT.md` loop hierarchy.
- **The queue: parked items are the founder's; acting on a parked item before resolution is a campaign P0** — E19.5; `CAMPAIGN_CONTRACT.md`; fix_plan `## Queue` header.
- **Anchors are hash-pinned and agent-unwritable** (Card, Vision, contract, oracle core, ratified floors, §22 sealed manifest); **test growth is append-only under maker≠checker; weakening any check is a campaign P0** — E19.7 + contract Amendment 1 (v1.20).
- **Maker≠checker doors: no shared context/author/transcript with the builder; doors judge frozen trees; ≤2 file-disjoint arcs; one hand signs** — §21 pilot topology. Plus the ledger's own newest law: "FILE-DISJOINTNESS IS NOT ENOUGH WHEN EITHER ARC VERIFIES AGAINST THE WHOLE SUITE. Serialize verification." (fix_plan `## Now` head).
- **Fictional data only, forever: `example.edu` / `555-01xx`** — `AGENTS.md` LAW #4; contract boundaries; `DEPLOY_RUNBOOK.md` preamble.
- **Append-only spirit: corrections are new text pointing back, never rewrites** — `AGENTS.md` LAW #6; practiced in the Queue's "CORRECTION … APPENDED, THE ROW ABOVE IS UNTOUCHED" rows (fix_plan:12830).
- **Severity ladder P0–P3 + challenge bar (claim + evidence + falsifiable consequence)** — `AGENTS.md` LAW #5.
- **A turn never ends without the next firing armed or an explicit recorded stop** — fix_plan header (quoting the vault charter).
- **Delegation discipline: the accountable mind is the strongest model class; delegates disclosed every turn; a sabotage on uncommitted work restores from the work's own script, never `git checkout`** — §21 delegation sentence; D-131 banner (fix_plan tail).
- **Founder's veto: a ruling made with the risk seen is final; recorded, not re-raised** — `THE_RULING_SITTING.md` item 10.
- **gstack required before any work** — `CLAUDE.md` (verified present: `GSTACK_OK` per its own check path; I did not run the check — the directory requirement is stated there).
- **Settled law is settled: D-001–D-077 are not re-decided; depth goes into craft** — `CAMPAIGN_CONTRACT.md` boundaries.

### 6. GAPS — what I could NOT reconstruct from the repo alone

1. **The live state is not in git.** `git status` shows 19 untracked files, including the pause-reason itself (`THE_STOP_COUNCIL.md`), the founder briefs (`THE_RULING_SITTING.md`, `GATE_B_CHECKLIST.md`), the deploy canon (`DEPLOY_RUNBOOK.md`, `DEPLOY_COUNCIL.md`), all the Q-sheets (`AMBER_WORKSHEET.md`, `WORDS_SHEET_Q9_Q16.md`, `MEASURES_SHEET_Q14.md`, `VAULT_CURES_SHEET_Q12.md`, `BOOK_I_QUESTIONS_SHEET_Q13.md`, `FM16_FOLDIN_SHEET_Q10.md`, `Q2_CONSEQUENCES_BRIEF.md`, `GATE_A_REVIEW_SHEET.md`, `A45_NOTICE_TEMPLATES_v2.md`, `SEND_RAIL_REGISTRATIONS.md`), and the evidence records `evals/records/the-62-2026-08-25{,-stop2,-stop3}.json`. A clone of origin/main reproduces NONE of these — yet committed text depends on them: D-131's committed banner says "GATE_B_CHECKLIST.md seated as the 14th founder sheet," and fix_plan cites the stop3 record by path. **The cold-restore claim holds only for this working tree, not for the repository as pushed.** (Some of these date to Aug 14–20 — this is a standing practice, not one night's lag.)
2. **The restore pointer's first stop is outside the repo.** Both `AGENTS.md` and the fix_plan header route a resuming mind through `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md` §I before fix_plan. The halt inventory, per-turn liturgy detail, ROUTE-DON'T-HALT, the DONE definition, and the cost discipline live there and are **not reconstructible from this repo**. Likewise unreachable: the full Current Goal, `2_Internal.md`, `5_Initiation.md`, the witness charters, `1_Truth/audits/flags.md`, and every vault decision record the banners cite by sha (`f17bd89`, `1ffb943`, `03b503f`, …) — including THE HANDOFF's full text; the repo carries only its summary (fix_plan:1769) and GATE_B_CHECKLIST's citation. The TRAVELING pair + goal digest (dated 2026-07-29) is the designed fallback and does suffice for lawful orientation — but a month of goal drift, if any, is invisible.
3. **The restore instruction and the file's actual layout disagree.** fix_plan says "resume the top open goal below" and "top unchecked item = next pass's work" — that item is **G-18** (line 5982, opened 2026-08-04). The actual live state (the 62 paused, the stop council, tonight's rulings) lives in banners appended AFTER the `## Notes` header, ~9,000 lines later (14,515–15,063), while the `## Now` head's banners date ~2026-08-14. Nothing states that new turn banners land at the file's tail. A cold hand obeying the written rule would open G-18 while a founder-paused tranche and two waiting councils sat unseen at the bottom.
4. **The decision record's home moved without a visible ruling.** `DECISIONS.md`'s last numbered record is **D-082 (2026-08-02)** (line 4607); D-083–D-131 exist only as fix_plan banners plus vault records. `README.md` still describes DECISIONS.md as "Every committed choice as a dated six-field record (§14)." I could not find the decision that re-homed the record.
5. **Corpus arithmetic I could not resolve.** The tranche is "the 62," the stop council says "case 13 of 59," the stop3 record says `cases_run: 13`, and the standing resume is "case 3 carrying 1–2." Which three cases reconcile 62 vs 59, and precisely what "carrying 1–2" transfers, is assembled across several banners and never stated whole. Likewise **"the 824"** — repeatedly load-bearing (HANDOFF stop conditions "1 → safety → 62 → 824"; gated on Q2) — has no in-repo definition of its composition or location that I found (`evals/tranche/` holds only the 62's runner and six case files).
6. **Verification I could not perform under the drill:** the Vision shasum pin, the contract/machinery pins (`evals/check_pins.py`), and the oracle itself (`python3 evals/run_evals.py` — "the ONE success condition"). Current greenness rests on D-131's banner claim ("Oracle GREEN by its own line, twice") and PR #36 having merged under CI — asserted in the record, not re-proven by me.
7. **The founder's words are quoted, not carried.** Every ruling is a banner quoting in-session chat ("locked — build it," "Q-3: rec 1. Q-4: rec 1. Go."), anchored to vault shas this repo cannot resolve. From the repo alone, verbatim-ness is unfalsifiable.
8. **`.env` (43 bytes, root) is unclonable by design** — the cliff-6 key custody (D-097: `libration-sandbox-kimi-k3-us`, excluded via `.git/info/exclude`). A cold clone has no router credentials and no in-README re-provisioning path beyond the D-097 banner's description. (Not read — secrets.)
9. **The task tracker does not exist in-repo.** fix_plan's header says "the task tracker mirrors it" — the mirror's location (harness-side?) is nowhere stated; a cold mind cannot re-arm it.
10. **Remote-branch hygiene is undeterminable**: ~18 remote `d-1xx` branches plus `codex/exchange-handoff` — whether all are merged-dead or any carries unlanded work I could not audit within the drill; only `wip/g22-1b-blocked-q14` declares its own status in its commit subject (a good practice the others lack).

**Verdict on the claim:** for this working tree, the restore trail works — CLAUDE.md → AGENTS.md → constitution → contract → fix_plan reconstructed the campaign, the authority structure, and tonight's exact pause, and the parallel hand's brief appearing mid-drill matched what the ledger said would be happening. For the repository as pushed, the claim **breaks** at gap #1: the pause-reason, the founder's briefs, and the evidence records are not in it.

---

## THE ACCOUNTABLE HAND'S GRADING (same night)

**Reconstruction accuracy: correct on every load-bearing fact.** Campaign
identity, the HANDOFF's delegation + three HELD classes, tonight's pause at
13/59 with both stop classes and both councils, the refuse-list — all match
truth. It caught THE_RULING_SITTING.md being written DURING the drill and
correctly matched it to ruling 8. No hallucinated facts found.

**Gap adjudication, one by one:**
- **#1 (live state not in git) — TRUE; part cure, part his.** The EVIDENCE
  records are repo-owned and land with this drill's own PR (stop2 · stop3 ·
  the working 08-25 record · this report). The FOUNDER SHEETS are untracked
  BY DESIGN (FOUNDER_HELD: candidate words awaiting his marks do not ship
  unratified into a public-cloud repo) — but the drill is right that the
  practice trades machine-failure durability for ratification purity, and
  THAT TRADE IS HIS TO RULE, not this hand's: flagged to him in D-132.
- **#2 (vault outside repo) — BY DESIGN.** TRAVELING mode sufficed, as the
  drill itself measured. The goal digest's 2026-07-29 date is real staleness;
  a refresh is a vault-side act — his. Flagged.
- **#3 (head-vs-tail restore instruction) — REAL DEFECT, CURED** in
  AGENTS.md (tail-first reading rule; the ledger is append-only, so the cure
  lands as appended law, not a header rewrite).
- **#4 (DECISIONS.md stale) — REAL DRIFT, CURED** by an appended pointer
  (D-083+ live as fix_plan banners; pointing, never rewriting).
- **#5 (corpus arithmetic) — CURED BY MEASUREMENT**, stated whole in D-132:
  62 authored − 3 `ac14_reference` = 59 runnable; 0 `needs_his_ruling`;
  cases 1–2 sealed 2026-08-20; resume at case 3. The 824's composition is
  vault/founder-word material — flagged, not invented.
- **#6, #7, #8 — BY DESIGN** (drill's own command limits; vault anchoring;
  key custody). No cure owed.
- **#9 (task tracker) — CURED** in the same AGENTS.md append: the tracker is
  harness-side and does not survive a cold restore; the ledger alone is the
  restore point.
- **#10 (remote branches) — RESOLVED BY MEASUREMENT**: `git fetch --prune`
  removed every stale ref; the remote holds ONLY `main`. The ~18 branches
  were dead local tracking refs of merged-and-deleted PR branches.
  `wip/g22-1b-blocked-q14` is LOCAL by design (blocked on Q-14).
- **BONUS FINDING (the drill's trail, not its list):** DECISIONS.md's tail
  is D-082 — the 2026-08-02 falsification of the 4.0s budget's onset
  behavior, with the docketed cure ("onset-sensitive breaker trigger or a
  per-card deadline"). Tonight's Class 1 stops are that docket arriving;
  THE_STOP_COUNCIL.md now carries the citation as an addendum.

**Verdict on ruling 9's question:** the restore point restores — a fresh
mind reached the right posture, the right refusals, and the right next
action from the repo alone. The one true break (pushed-repo durability of
evidence + pause-state) is cured for records by this landing and posed to
the founder for sheets.
