*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# Libration AI Platform — handoff of the 2026-09-29 continuation: the governed emergency handoff, Cut C

*This note is append-only. Its first section is a CHECKPOINT written while work is in flight, so that an interrupted session loses nothing; the closing state is appended below it when the session ends. Where this note and the repository disagree, the repository is right. Canonical `fix_plan.md` and `session/HANDOFF_LOG.md` were not written by this session (the founder's standing hold on that rejected write); the docket, the presumed rulings and this note, all under `exchange/` in the records checkout, are the restore point.*

## CHECKPOINT — 2026-09-29 23:45 IST

### In one paragraph
The founder's continuation order has seven items. Items 1–4 are done and recorded. Item 5 — Cut C's worker performer — is BUILT and green on its own witnesses, and was then **REFUSED by both of its doors on two different real defects**; one cure unit for both is in flight (maker 4680). Nothing of the performer is in the product checkout. Items 6 and 7 wait on the cure.

### Where everything is
| Label | Path | Branch | HEAD |
| --- | --- | --- | --- |
| W2 — product candidate | `~/.codex/worktrees/platform-landing/Libration AI Platform` | `codex/governed-handoff-root-r3` (no upstream) | `9887e5b5f7db25fbf9efd8c1d5be397813971d72`, tree `128782fa84d5954064c3c7de5c591a089ffdd29e`, clean |
| C — records | `~/Work/.libration-platform-worktrees/claude-continuation-20260923` | `claude/checkpoint-continuation-20260923` | the commit that carries this note; read its log |
| The performer (held) | `~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677` | `claude/gh-cut-c-performer-4677` | `419912b4d656bd05387c81cd1ee55fede789f59e`, four commits off 9887e5b5 |
| The cure (in flight) | `~/Work/.libration-platform-worktrees/gh-cut-c-performer-cure-4680` | `claude/gh-cut-c-performer-cure-4680` | off 419912b4; read its log |

Nothing was pushed, merged, published or deployed by this session. No pull request was opened. W2 has twenty-seven commits since the session's starting tip `fa196756` (`git log --oneline fa196756..9887e5b5`), every one made by a maker, judged by a door that made none of it, and integrated by the hand by cherry-pick.

### The founder's seven items, as measured
1. **The five recorded failures — resolved.** Root causes in 0127's guards and the refusal names; makers 4652, 4653; doors SAFE; integrated (`f1ad1d30`, `d7fba52a`, `7306e28c`).
2. **The Cut B export transport case — ran for the first time and passed** (`GovernedHandoffCutBExportTransport.test_folded_source_bound_variants_survive_real_file_transport … ok`, green again in every whole-module run since). It proves file transport and canonical integrity; it does NOT prove card-free whole-verifier coverage or external anchoring, and the held per-card verifier lane was not reopened. Beside it: a request replay returns the original committed response text (`60cf49f2`), and its witness's bound was corrected (`d5ddb3f4`).
3. **The real thirty-minute page acceptance — PASS** on `fa196756`: `Ran 1 test in 1818.365s`, `OK` (root-owned worker 85). **It is owed again** on the integrated Cut C tip, because Cut C changes `paging.py` (PR-110). Its release file is drafted: `runs/acceptance-page-30min-C-release.DRAFT.json`.
4. **The genuine old-worker RED — established.** On the integrated tip before any performer existed, the whole governed module ran `Ran 82 tests in 337.504s` / `FAILED (failures=1)`: the Walking test alone, `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`.
5. **Cut C's performer — built, refused twice, cure in flight.** Detail below.
6. **Independent checking, full oracle, acceptances — owed** on the integrated tip once both doors say SAFE.
7. **The broader roadmap — not begun.**

### Cut C, precisely
- **The plan** (investigator 4656, v2 after door 4659's refusal of v1) and **the witnesses** (maker 4663, twenty-one C-W witnesses, red-first; door 4672 refused one expectation, cured by maker 4676, re-checked SAFE) are integrated in W2.
- **The 0127 amendments U1–U4** (maker 4664; doors 4669, 4670) are integrated in W2.
- **The performer** (maker 4677): `triage/handoff.py` +592/−2 (`sweep` and eighteen helpers), `paging.py` +91 (`page_emergency_handoffs`), `worker.py` +19/−2 (the organ, first and ungated), the regenerated map, §11-A35's row, and ONE element added to the living loop's stopped-before list (a checker change, PR-115). At its tip the governed module is `Ran 91 tests … OK`, the races module `Ran 32 tests … OK`, and the Walking test is green with `receipt_count: 1, accepted_calls: 1` — measured by the maker and re-measured by door 4678.
- **Bypass door 4679 — REFUSED, B1:** pass 5 (the emergency pages) runs outside the fictional enclosure. On a campus flagged `synthetic=false` it wrote a page and a `page.sent` fact, silently.
- **Ordinary door 4678 — REFUSED, B1:** seam restoration reads an episode's LATEST attempt where the ladder reads its CURRENT one. After a refused contact, an advance and a no-seam manualization, the seam's return parks the episode in `awaiting_human` forever: never contacted again, never exhausted, never manual.
- **PR-125** adjudicates both into ONE cure unit, **maker 4680**, requirements R1–R7, nine witnesses red-first. Brief: `briefs/governed-cut-c-performer-CURE-MAKER-4680.md`. The guard's own restoration branch is NOT changed by the cure; it is residual **E-19** for the amendment queue.
- **What happens after the maker hands back:** (a) the hand saves the hand-back verbatim and reads it as a claim; (b) the SAME two doors judge the cure — 4679 the enclosure, isolation and report (R1–R4), 4678 restoration, the IDLE check, the definitions and conformance (R5–R7); (c) only on both SAFE does the hand integrate the performer's four commits and the cure's into W2 (`runs/integrate-cures.py`; release file `runs/integrate-4677-release.json` is gated and must be re-cut to include the cure's tip); (d) then, root-owned and with W2 never moved under a run: the full oracle, the thirty-minute page acceptance (worker 85), `acceptance_C_W15c` (worker 86), `acceptance_C_W22` (worker 87).
- **Owed before Cut C is called complete:** a second witness unit for the five paths that behaved when door 4678 drove them and have no committed witness (S1 through the beat; `callback_error` before and after a real accept; S5a's close with P true; Decision A5's committed live case; the capability-mismatch refusal) — each with its σ, separately doored, on the cured tip. (The sixth, no-attempt restoration, is in the cure unit as E-W6b.)

### Residuals for the amendment queue (0127), none built
E-16 (the mirror arm on the clock-regression path), E-17 (the binding branch re-pin), E-18 (`verifier/EXPORT_FORMAT.md:203`'s gloss), **E-19** (the `seam_restored` branch reads the latest attempt; TC S2 says current), **E-20** (a persistent refusal after B spends a permit per lease period; unreachable by reading).

### For the founder — his, not the hand's; none blocks the cure
- **FF-1** — whether the Walking test is admitted to E\*.
- **FF-2** — how Cuts A, B and C leave this machine (no push has been made; W2 has no upstream).
- **FF-3** — the living-loop element is a checker change: the register entry is the founder's to admit. The hand wrote nothing into `exchange/CHECKER_CHANGES.md`; a draft entry is prepared in the records checkout, naming the revert as the element WITH or AFTER the performer.
- **FF-4 / FF-4b** — the closed literal table cites contract 4650, which is not in the product tree (land the contract, or re-point to PR-81); whether canon's card-free rule names the tenant-scoped pair.
- **FF-5** — a second fake store initialized under the same `store_uuid` yields a second simulated contact for one attempt id (door 4679 A6); outside the contract's stated model; the fake is frozen.
- Preserved options from PR-121: unfreeze the fake for `backend_conflict`; add a manual reason `artifact_proof_refused`.
- Every presumed ruling of this session (PR-109 through PR-125) is his to reverse; each carries its reversal cost and undo path in `exchange/PRESUMED_RULINGS.md`.

### Specific holds — all preserved, none touched
The held verifier/external-landing sequence; the rejected PR63 and PR76 witness writes; the rejected token and database maintenance; the rejected proof/status/register metadata; authoritative AC3 material (not invented); sealed governance (the fifteen sealed files — byte-identical in every unit, proven per unit); real recipients and providers (none activated); real-use authorization (not assumed); the held private lanes and the vault (not opened; nothing of them is in this repository); canonical `fix_plan.md` and `session/HANDOFF_LOG.md` (not written).

### Disclosures
- **Models and effort.** Orchestrator: Claude Fable 5.1. Every sub-agent: Claude Opus 5.5. The founder asked for HIGH effort for sub-agents; the agent definitions pin extra-high, and the hand cannot change a definition's effort per call — every sub-agent ran at extra-high and said so in its report.
- **The harness refuses a sub-agent's report file.** Every hand-back arrived as message text; the hand saved each verbatim with a first-line disclosure and copied it, redacted, into `exchange/session-prepared-2026-09-25/`.
- **The session's process ended once mid-run** (about 19:50 IST) while maker 4677 verified. State was restored from disk; the interrupted run was declared void and re-run whole.
- **The hand's own errors, in the record:** eight brief errors caught by makers and doors earlier in the day (wrong paths, a mis-attributed guard, two impossible predictions, a mis-stated fixture route, a closure criterion by count); three more caught by the hand's own pre-dispatch check on the cure brief (a line anchor; two paths that do not exist, which would have made a byte-identity check vacuous); one resource-ownership slip (an integration into W2 while a root-owned run was reading it — the files moved were not inputs of that run; the rule is restated: W2 never moves under a root-owned run); and the hand's own read of the performer missed both blocking defects the doors found.

### Resources at this checkpoint
One agent in flight (maker 4680; container `spine-intake-test-pg-4680` is its own). No root-owned run in progress. Two exited containers predate the session (`spine-intake-test-pg-1019`, `-732`) and are not this session's. Sixteen worktrees of this session exist under `~/Work/.libration-platform-worktrees/` (`acceptance-fa196756`, `integrated-ce911f40`, and fourteen `gh-*`); the finished ones are removed at session end, their branches kept.

## CHECKPOINT 2 — 2026-09-30 00:45 IST (appended; the first checkpoint above is not rewritten)

### What changed since the first checkpoint
- **The founder set the session's goal** (2026-09-30): the complete committed platform, inside his holds; functional completion kept distinct from adversarial readiness and from real-use authorization.
- **The cure is committed on its branch and its maker is verifying it.** `claude/gh-cut-c-performer-cure-4680`: `d683da3f` (ten witnesses, nine red on the performer's tip at the assertion each names), `2360c011` (the cure), `276fde73` (the map). `paging.py` is byte-identical to W2's tip again — Cut C no longer changes it. Nothing is judged: both doors re-judge after the maker hands back. Their instructions are written: `…/scratchpad/briefs/governed-cut-c-performer-cure-RECHECK-4678.TEMPLATE.md` and `…-4679.TEMPLATE.md` (fill `<CURE-TIP>` and `<N>`; send to the same two doors by continuation).
- **The ledger was read against the tree** (investigator 4681): of 64 RED rows, 7 are built locally, 10 partial, 47 not at all. Nothing is promoted.
- **PR-126 sets the queue.** Three plans are in flight, report-only, each to be doored before any build: the SMS distress card (4683), send-crash recovery (4684), the ride-back ask (4685).
- **G-J3-f closed as a measurement** by the root: both forged approvals are already refused by tests in the tree; no witness was owed.
- **Fourteen finished worktrees were removed; every branch kept.** The integration tool gained a guarded skip list for derived-map commits (`…/scratchpad/runs/integrate-cures.py`, the earlier version kept beside it as `integrate-cures.v1.py`).
- **Drafted, not yet dispatched:** the second witness unit's brief (`…/scratchpad/briefs/governed-cut-c-paths-WITNESS-MAKER-DRAFT.md`; fill the cured tip).

### The critical path, from here
1. Maker 4680 hands back → the hand saves it verbatim and reads it as a claim.
2. Doors 4678 and 4679 re-judge the cure. **Integration only on both SAFE.**
3. The hand integrates the performer's four commits and the cure's into W2 (re-cut `runs/integrate-4677-release.json` with the cure's tip as the branch tip; base 9887e5b5).
4. Root-owned, W2 never moved under a run, and no more than one other database-running agent beside the oracle: the full oracle; the thirty-minute page acceptance (worker 85); `acceptance_C_W15c` (worker 86); `acceptance_C_W22` (worker 87).
5. The second witness unit (five paths), separately doored.
6. The second 0127 amendment unit: E-16, E-17, E-19 — and with E-19, the cure's R5 restriction is lifted in the same reviewed unit.
7. Then the builds of PR-126, one migration-bearing unit at a time: the SMS distress card first.

### For the founder — added since the first checkpoint
- **FF-6 — the operator console has no screen for governed emergency handoffs.** Six console routes exist and are witnessed; `web/src/console/` has no surface for them; the three event words 0127 minted are `null` in `lexicon.ts` because no sentence is seated for them. Until he draws the words, the operator's read surface is the API and the card ledger renders progress raw. *Recommendation:* seat the words for a minimal list-and-detail screen; *alternative:* rule that the screen may ship rendering raw literals.
- **FF-7 — seven RED rows are built locally, and fifteen disagreements stand between the ledger's prose, the map and the tree** (`investigations/roadmap-after-cut-c-INV-4681/REPORT.md`, Parts 1 and 5). Evidence for his own promotion process; the hand moved no row. G-J3-f's measurement is part of it.
- **FF-8 — how an SMS distress card reaches a lawful terminal.** The minimal unit makes the card seen and paged; it cannot make it closable. That needs a decision about what an SMS deflection seal would claim a person was shown. The plan (4683) will bring the options with a first and second recommendation.
- **FF-2, sharpened by a measurement:** the remote `main` has not moved (`ac26388c`, by `git ls-remote`). W2 is exactly 137 ahead and 0 behind: a landing needs no rebase. **Every one of those commits exists only on this machine.**

### Resources at this checkpoint
Four agents in flight: maker 4680 (its own container `spine-intake-test-pg-4680`) and investigators 4683, 4684, 4685 (no container). One watch on the cure branch (expires by itself). No root-owned run in progress. Worktrees of this session: `gh-cut-c-performer-4677` and `gh-cut-c-performer-cure-4680`, both in use.
