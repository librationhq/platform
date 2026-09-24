# SWEEP 1 — the rulings, the enacting package and the ledgers: every founder-dependency, verified against the bytes

*Worker 4434 (Claude Opus 5.5), report-only. Written 2026-09-24 ~05:50 IST. Nothing was edited in any tree; no applier, oracle, container, `scripts/land.sh` or `crucible/boot.sh` was run. Every count below carries the command that produced it (§4).*

## 0. Frame

| What | Value (as read) |
|---|---|
| `origin/main` | `555d21e45d93a373c92f6ebf99b384982c6759fc` (P0, #177), after `git fetch origin` at 05:17:43 IST; still the tip at 05:45 |
| Orchestrator branch `claude/checkpoint-continuation-20260923` | read at `01240847` (05:17), then `a1fb0811` (05:30:45, act 10 joins the package), then **`7ac47b38`** (05:35:42, campaign-session rulings appended). Local = `origin`; working tree clean at the end |
| Records landing | PR **#179**, `claude/records-2026-09-24-r2` at `b48e38df`, open; required checks green, advisory door RED |
| Enacting package at `7ac47b38` (sha256 prefix) | `README.md` 82e595e5 · `apply_drafts.py` 054b107e · `reseat_pins.py` 3a6e14b6 · `COMMIT-MESSAGE-DRAFT.txt` dfc318c6 · `SES-STEPS.md` 35a2c197 · `VISION-DECLARATION-DRAFT.md` 53f6031c · `ACT-10-SECTION22.md` 9c4c5529 · `apply_section22.py` c8d1720f · `PREPARER-REPORT-4433.md` 7529fc43 |

**The preparer's files, as I found them.** At 05:17 the package held six files (no act 10). At 05:18 `apply_section22.py` appeared untracked and `apply_drafts.py` was being modified (the dirty-tree fix); at 05:26 `ACT-10-SECTION22.md` appeared; at 05:30 all were committed in `a1fb0811` with `PREPARER-REPORT-4433.md` (the report says the orchestrator transcribed it because the harness refused the preparer's write). I re-read and re-hashed everything at `7ac47b38`; every finding below is against those bytes.

**Walls kept.** Not opened: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, the four parked packages. No vault path read. No key or person-data printed (commit-message addresses redacted as `<ADDR>`). **Disclosures:** (1) the brief said to read only the 04:09 entry of `RESUME-2026-09-23.md`; my `sed -n '261,268p'` also printed the later entries (04:12–05:17). I use them only where marked *[over-read]*, and the same facts are now in `RULINGS_2026-09-24.md:1204-1246`. (2) I made read-only GitHub GETs (`gh api` repo settings, branch protection, `gh pr list/view`) and ran the README's act-5 `grep` on a scratch copy of `main`'s `3_Engineering.md`. (3) Two read-only checker scripts of my own are in the scratchpad (`sweep/anchors_4434.py`, `sweep/act10_4434.py`); neither imports or runs a package script.

**Two pointers in the brief do not match `main`'s bytes.** `exchange/THE_HANDOFF.md` §8 on `main` is "THE ERRORS LEDGER"; the founder items are in **§1.5 "What waits on him"** (`:376-405`). §2.2 is the never-open wall; it mentions the seating act at `:523-527`. And `BUILDOUT-RESERVED-ACTS-2026-09-14.md` has **R1–R8** (sections at `:24, :40, :50, :87, :105, :115, :129`), not R1–R11.

---

## 1. Read first: what decides whether today's commit is ready

1. **Acts 1–2 draft the wrong R1/R2 text.** Answer 30 (`public-selections-preview.md:160-170`, "Q1 binds both addenda unchanged", `:21`) approved two files by sha. I verified both: `exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md` = `c5de9fac…` and `standing-addendum.md` = `18f25e79…`. All three repository patches carry those texts verbatim. `apply_drafts.py` does not. It drafts the earlier, preparation-only candidate texts of the campaign packet `BUILDOUT-RESERVED-ACTS-2026-09-14.md:24-48`. Only 2 of 16 drafted R1 sentences and 1 of 7 drafted R2 sentences occur in the bound files. The draft's own provenance note is therefore false: `apply_drafts.py:65-67` says "The one change from the approved text: its title". Root cause: `evidence/maps/authority-inventory-2026-09-24.md:615` cites `BUILDOUT-RESERVED-ACTS…:46` as "the R2 candidate clarification he approved for enactment in answer 30". Ruling 67's question quotes that same packet sentence. The bound sentence reads differently: "…retain the approving independent `libration-door` identity that the maker cannot wear." (F2, F3)
2. **Act 6 (the Vision) re-seats two of the seven live pin sites.** `reseat_pins.py` rewrites `check_pins.py:14` and `tools/session.py:137`. Five other sites still carry `19c6fc0a…` and are not in the package:
   - `3_Engineering.md:2173`, the §18 covenant file pin: "Re-pinned here, dated, at each ratified amendment; any drift without a ratified re-pin is a witness P0".
   - `CAMPAIGN_CONTRACT.md:128`, a START MANIFEST row.
   - `AGENTS.md:117` and `CLAUDE.md:115`, INITIATE step 1: "must begin `19c6fc0a82a088af`. Drift = STOP and report".
   - `exchange/THE_HANDOFF.md:1998`, §9.1.

   After his commit, every agent that boots by INITIATE stops at step 1. The campaign packet had already named three of these sites for this exact act (`BUILDOUT-RESERVED-ACTS…:127`). (F8)
3. **The trailer instruction fails the checker.** `README.md:92` and `COMMIT-MESSAGE-DRAFT.txt:31-32` say to copy the two attribution trailers with `git log -1 --format=%B origin/main | tail -2`. On every ref I measured, that returns one trailer and an empty line:
   - on `main`: only `Co-Authored-By`, so `evals/check_landing.py:702-703` refuses with "no <hand>-Session trailer";
   - on #179 or the hand's tip: only `Claude-Session`, so `:704-705` refuses with "no co-authored-by trailer".

   PR-4 (`PRESUMED_RULINGS.md:129-154`) requires all three trailers on his canon commit. (F10)
4. **The basis is not retrievable on `main` in the planned order.** #179 carries `RULINGS_2026-09-24.md` only to ruling 91 (1130 lines). It lacks 92–93 and the 05:35 appendix. It also lacks act 10's cited evidence (`exchange/wording-enactment-2026-09-14/…`, cited in the §18 row and the seal history that `apply_section22.py:143-145, 160` writes), the answer-30 record, and the bound addenda. It also carries the *old* package (`apply_drafts.py` `ea6adc29…`, no act 10). So `README.md:53-54` ("if the records landing has already merged, the same files are on `main`") is false today. README step 1's fallback, which copies the rulings into his own commit, conflicts with rule 36 (`STANDING_AUTHORITY.md:136-139`): "A landing that records a ruling cites only prior rulings". (F11)
5. **Act 10's mechanics are ready; its record is not.** I independently checked the mechanics: all five hunks occur exactly once at `555d21e4`; stage 1 reproduces `eb1a63a5…`/`83d41091…`; the seal `ae2e290f…` = sha256(proposed manifest) as I computed it; the Card is unchanged. What is missing: E17.1's formal arc review (the preparer says so: `PREPARER-REPORT-4433.md:85`, prep README `:113-116`), and the evidence gaps in item 4. (F9)
6. **Minor text defects.** `README.md:28-29` says "`CANON_SECTION22_SHA256` is NOT re-seated", but act 10 re-seals it in the same commit. `README.md:102` says "the two vault acts (items 5 and 6)" and omits act 10's. `COMMIT-MESSAGE-DRAFT.txt:4` says "rulings 63–90". `apply_drafts.py:101, 170-172` say "63–90" and omit 92–93.
7. **Ready as drafted:** act 2b (§AMENDMENT), act 3 (6.0 s), act 4 (lock 1) and act 5 (four → five). Every anchor is found exactly once at both `50e5fd61` and `555d21e4`, and each drafted claim matches the tree (§4.2).

---

## 2. The ledger — one row per dependency

Column keys. **Why**: ACT (his hand must perform it), DECISION (only he may decide), GRANT (only he may give), or NOT HIS (and why). **Sitting**: NOW, THIS WEEK, PHASE GATE, or AFTER. Unless a path says otherwise, `R` = `exchange/RULINGS_2026-09-24.md` at `7ac47b38`, `PSP` = `exchange/decision-enactment-2026-09-14/public-selections-preview.md`, `BRA` = `~/Work/libration-campaign/BUILDOUT-RESERVED-ACTS-2026-09-14.md`, and `main:` = `git show origin/main:`.

### 2.1 Today, at the keyboard: the enacting commit and what hangs on it

| # | The item | Source | Why | What it unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| F1 | His one enacting commit (acts 1–6 and 10 together). | R:199-204, 216-224, 229-232; `README.md:9-102` | ACT. Ruling 66 says he authors it. `main:exchange/STANDING_AUTHORITY.md:172-175`: "Only a commit authored by him enacts it". Sealed paths need a `founder <date>` basis (`main:evals/check_landing.py:595-603`). | SR-8 for every later amendment. The R1/R2 execution grant (PSP:317-318). Ruling 92's joint G-1 + D10 landing (needs act 10). AC-2's type check (77). | **NO**: F2, F3, F8, F10 and F11 are not ready. The mechanics of acts 2b, 3, 4, 5 and 10 are ready. | once | NOW |
| F2 | Act 1: CAMPAIGN_CONTRACT Amendment 2, the R1 buildout-sequence addendum. | `apply_drafts.py:49-68`; PSP:160-170; `…/buildout-sequence-preparation-2026-09-14/contract-addendum.md` | ACT. The contract changes only by his written word (`main:CAMPAIGN_CONTRACT.md:3-8, :121-122`). `CONTRACT_SHA256` lives in `check_pins.py`, which ruling 64 keeps his (R:115-117). | Phases 1–5 may be built before the exam. | **NO**. The drafted text is the packet candidate (BRA:24-38), not the bound addendum: 2 of 16 sentences match. Also, the bound text cites a `fix_plan.md` record, "Buildout sequence and execution — selections recorded 2026-09-14", that is on neither `main` nor the hand branch (grep count 0 on both). And it says "Doctrine's §4.8b HOLD remains the founder's alone to lift", which is moot since `50e5fd61`. **Missing:** a re-draft from `c5de9fac…`, with every deviation disclosed to him, and the 09-14 record landed first. | once | NOW |
| F3 | Act 2a: the R2 standing addendum, with ruling 67's substitution. | `apply_drafts.py:104-120`; R:234-263; `…/standing-addendum.md` | ACT (§AMENDMENT). The embedded choices are his DECISION. | The bounded execution grant; closes authority-inventory §4.1. | **NO**. The draft is the packet's *uncorrected* candidate (BRA:40-48; the packet's own correction at `:148-156` is missing): 1 of 7 sentences match. Ruling 67 strikes a sentence the bound file does not contain; the bound sentence is "…retain the approving independent `libration-door` identity that the maker cannot wear." Four bound sentences collide with today's rulings and need disclosure the way 67 was disclosed: "only a commit genuinely authored by the founder enacts" (66); "at least two independent approving checkers" (89); "doctrine's §4.8b HOLD is not lifted" (moot); "rule 33 cannot supply a missing answer" (88, SR-7). **Missing:** a re-draft from `18f25e79…`, plus his word on each disclosed change. | once | NOW |
| F4 | Act 2b: the §AMENDMENT text and the authority-test note. | `apply_drafts.py:72-93`; R:216-224 | ACT (same commit). | After it, his selection in session enacts. | **YES**. Anchors ×1 at `555d21e4`; the wording follows 66's selected text. Cosmetic: "63–90" (`:101`); the "Also RULED" list omits 92–93 (`:170-172`). | once | NOW |
| F5 | Act 3: ARCHITECTURE.md seed 4 s → 6.0 s. | R:447-454; `apply_drafts.py:177-179` | ACT. "ARCHITECTURE.md is edited by no one but him" (R:504). | Nothing on the critical path (canon then agrees with code). | **YES**. Anchor ×1. The drafted "founder-ratified 2026-08-26, D-135" matches `main:packages/spine/understand/pipeline.py:96`. | once | NOW |
| F6 | Act 4: lock 1's words in §5.6. | R:620-630; `apply_drafts.py:181-202` | ACT (ARCHITECTURE.md). | AC-2's type check on the send path, as engineering. | **YES**. Anchors ×1. Every symbol exists on `main`: `claim_for_send` dispatch.py:700, `proceed_to_wire` :734, `ApprovalToken` token.py:62, `load_token` token.py:333. (The untouched AS BUILT note still cites `:682`/`:716`, which are stale.) | once | NOW |
| F7 | Act 5: §22 bootstrap "four" → "five". | R:911-913, 928-931; `apply_drafts.py:205-207`; `FORK_SECTION22_2026-09-05.md:55-69` | ACT. `3_Engineering.md` is in `SEALED` (`main:tools/session.py:108-121`). | Nothing on the critical path. | **YES**. Anchor ×1, and still ×1 after act 10's hunks. The anchored grep prints exactly five paths. `README.md:28-29` must stop saying the seal is not re-seated. | once | NOW |
| F8 | Act 6: the co-keeper's seat in `1_Vision.md`, plus its amendment-log line. | R:917-919; `apply_drafts.py:210-224`; PSP:238-248; BRA:115-127 | ACT. The covenant stays his hand (66; `main:1_Vision.md:108`). | Nothing on the critical path; binds before real data. | **NO**. The re-seat reaches 2 of 7 pin sites; the five listed in §1.2 are left as they are. Also, `1_Vision.md:108` says a change "requires its keeper to say, in writing and in the open, which goal it serves", yet the package places that declaration *after* the merge (`README.md:33-35`). **Missing:** extend `reseat_pins.py` to rewrite the five sites from the final bytes, doing the contract row *before* `CONTRACT_SHA256` is computed; and he decides when the declaration is made. | per amendment | NOW |
| F9 | Act 10: the §22 workflow seal (Node 22 and `npm ci` in the six oracle shards). | R:1168-1200; `apply_section22.py`; `ACT-10-SECTION22.md`; `…/section22-preparation/README.md:104-124` | ACT. The §22 block, `check_pins.py` and the workflow are sealed (ruling 20; ruling 64 at R:115-117). | Ruling 92's joint G-1 + D10 landing, i.e. the approval-integrity cure: D10 goes green in CI. | **Mechanics YES** (§4.3). **Record NO**: (a) the evidence it cites is on neither `main` nor #179; (b) ruling 93 is not in #179's rulings file; (c) E17.1's arc review is not established; (d) CI has never run the new steps. | per amendment | NOW |
| F10 | His commit message and its three trailers. | `README.md:88-93`; `COMMIT-MESSAGE-DRAFT.txt:4, 30-32`; `main:exchange/PRESUMED_RULINGS.md:129-154` (PR-4); `main:evals/check_landing.py:702-705` | ACT (his commit). | The deterministic checker, a required check. | **NO**. `tail -2` yields one trailer (§4.5). `:4` says "63–90". **Missing:** the exact two trailer lines, including *which* session the Session trailer names; or `git log -1 --format=%B origin/main \| git interpret-trailers --parse` filtered to those two keys. | once | NOW |
| F11 | Order and basis: the records landing, extended, lands before he cuts his branch. | `README.md:53-54, 67-71`; `main:…/STANDING_AUTHORITY.md:136-139` (rule 36), `:151-155` (rule 38); `EXECUTION-PLAN-2026-09-24.md:76-77` | **NOT HIS** (a records landing under 89), but it gates F1. | Rule-36/38 validity of acts 1, 2, 6 and 10. | **NO**. #179 must gain `de898e9a`, `01240847`, `a1fb0811`, `7ac47b38` and the 09-14 preparation directories. README step 1's fallback should go. Branch protection is strict (up to date required), so nothing else may merge between his cut and his merge. | once | NOW |
| F12 | Merging his PR (`gh pr merge <N> --rebase --delete-branch`). | `README.md:99-102`; `main:exchange/RULINGS_2026-09-23.md:135-145` (ruling 57) | ACT, on the conservative reading: a sealed set that "stays his" (89 at R:1021-1022). The hand could merge it only on his word. | Lands F1. | **YES**. The flags exist (§4.4). Rebase merges are allowed; linear history is required; 0 approvals are required; required contexts are "success-condition (the oracle)" and "the deterministic checker". Not verified: `--delete-branch` from inside the worktree, while `main` is checked out in his main checkout, may print an error *after* the merge. | once | NOW |
| F13 | The one independent review of his PR. | `README.md:99-100`; R:1012-1019 (89) | **NOT HIS**: the hand dispatches it. | F12. | **NO**. The door's charter must add E17.1's arc items (prep README:113-116) and the bypass question, because the workflow is an instrument under 64/89. | once | NOW |
| F14 | The vault acts right after the merge: act 5's word into the master; act 6's declaration, the master Vision and the master covenant pin; act 10's §18 row and template; `verify-pins.sh`. | `README.md:26-35, 46-48, 102`; `ACT-10-SECTION22.md:124-133`; `VISION-DECLARATION-DRAFT.md`; `main:evals/check_pins.py:12-13`; `main:3_Engineering.md:2173, :2187` | ACT. The vault is his alone: 68 says delegated agents get no vault path. | The vault's pin ceremony agrees with the platform. | **PARTLY**. The declaration draft exists, with placeholders to fill from tool output. Missing: the platform's own words require the master Vision and the covenant pin row to move "in the same act that re-seats the constitution's pin (E4.1)", and no step names that. Step 6 lists two acts, not three. | per amendment | NOW / THIS WEEK |
| F15 | The witness's attestation of today's amendments, entered in the vault's audit record. | `main:1_Vision.md:108` ("every change is attested by a witness … in a record that can never be quietly rewritten"); R:781-785 ("the vault's audit files are his alone to write") | ACT. The witness office is an AI of the checking lineage and receives no vault path (68). | Completes the Vision's own process for act 6. | **NO**. No step exists; the first witness run under 82 has not happened. | per amendment / monthly | AFTER |

### 2.2 This week

| # | The item | Source | Why | What it unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| F16 | Register and verify the SES test-mail domain on his accounts. | R:838-866; `SES-STEPS.md:16-35` | ACT (his accounts; secrets). | AC-1's email channel on a real wire (L4, `EXECUTION-PLAN…:41`). | **PARTLY**. Steps 1–5 and 7 are exact. Step 6's variable names arrive only with the SES adapter's landing (`SES-STEPS.md:27-30`); that adapter is not built. | once | THIS WEEK |
| F17 | His explicit word to connect the real email wire, and who holds the key when the first fictional send runs. | R:417-418 ("no real wire is connected without his word"); `main:…/STANDING_AUTHORITY.md:82-86` (20), `:100-101` (32: the hand never holds a credential); `SES-STEPS.md:31-35` | GRANT. | The first real-wire evidence for AC-1's email channel. | **NO**. Step 7 treats "the SES domain is verified" as the trigger. No closed question exists. The hand-run adapter would read his key from `.env`, which is rule 32 territory. | once | THIS WEEK, after F16 |
| F18 | The weekly sitting (Monday's digest): provisional numbers, drafts to seat, presumed rulings, forks, register entries. | R:981-983 (SR-10), 447-454 (SR-4), 330-335 (SR-5), 976-981 (SR-7) | DECISION. | Ratifies or replaces provisional values; seats drafts. Nothing blocks on it by design. | **NO** for the first batch. `exchange/PROVISIONAL_SETTINGS.md` and `exchange/CHECKER_CHANGES.md` exist on neither tree yet. | weekly | THIS WEEK |
| F19 | Seat the D-02 tripwire stems. | R:1057-1058; `RULINGS_2026-09-02.md` ruling 9; `main:session/STATE.toml:160-164` | DECISION: words a frightened person reads (brief §5.5 #5). | Real use of the six-class release; builds run on "DRAFT — not seated" until then. | **YES**. The drafts exist (`SEATING_DRAFTS_2026-09-02.md` §5); they go into the weekly batch. | once | THIS WEEK |
| F20 | Say which ride-back leaves his own lane (`sheets/`) already holds a question for. Ruling 90: "his stands". | R:1056-1057; `exchange/SEATED_SENTENCES_2026-09-24.md:3`; `main:exchange/THE_HANDOFF.md:511-527` | DECISION. Only he may read `sheets/`. | Wiring the seated `access.entrance` question, the skeleton's report (76), into AC-1's ride-back (L8). | **NO**. No closed question has been drafted. | once | THIS WEEK |
| F21 | The Q5 enactment into ARCHITECTURE.md (answer 34's "reserved enactment"). | PSP:209-220; `EXECUTION-PLAN…:43` (L6 waits on "the Q5 enactment"); R:504, 636-637 | ACT (ARCHITECTURE.md), or a DECISION that SR-8 covers it. | L6, the inference lane, and on to the AC-5 campaign (critical path). | **NO**. The ratified text exists (`AMENDMENT-CANDIDATE.md`, 9968ea75…). No ARCHITECTURE.md hunk has been drafted or dry-checked, and it is not in today's package, so a second founder commit would follow. | once | NOW (the choice) / THIS WEEK |
| F22 | Q6: the locked design act (untimed confirmation, answer 35). | PSP:222-236; BRA:105-113 | DECISION: is it his act, or delegated by 64/70/89? | The console's confirmation (U5), on the console-composition leg of the critical path. | **NO**. Classification unresolved; no hunk drafted. | once | THIS WEEK |
| F23 | E-1: the proof/checkpoint schema and verifier, called a "reserved safeguard enactment". | `exchange/DECISION-BRIEF-2026-09-24.md:520` ("the E-1 schema is your enactment") | DECISION: after 64 narrowed answer 29, is it still his? | L7, the proof chain (critical path). | **NO**. No fork has been filed. | once | THIS WEEK |
| F24 | The Q9 half of docket item 8: CI Python 3.14 and the fail-closed house rule. Act 10 spends only the Node half. | `main:session/STATE.toml:173-178` (key `sealed-workflow`, status "ready"); `RULINGS_2026-09-02.md` rulings 10, 15; brief:459 | DECISION: fold it into act 10 today, or accept a second re-seal later. Ruling 20 (09-13) bars the hand from the sealed workflow, which ruling 6 of 09-03 had delegated. | Nothing on the critical path; closes the local-3.14 vs CI-3.12 gap. | **NO** to folding today. The bytes are not prepared; a folded seal would differ from `derivation.json`, and `apply_section22.py` would refuse. | once | NOW (the choice) |
| F25 | Un-park, or retire, the parked landings: the ceremony amendment (04:09, Q1); the stamp, evidence landing, thirteen-file cure and handoff note (03:40). | `RESUME-2026-09-23.md:261`; R:1213-1217, 1222-1224, 1235-1241 | DECISION ("their status is his", R:1239). | Nothing on the critical path. | **YES**: the status question is his and the packages are preserved. | once | AFTER |
| F26 | Rule on the consolidation target tree. | R:884-901 (86) | DECISION at a sitting. | Workspace leanness. | **NO**. The checking lineage's inventory is not produced. His 05:17 campaign-session selections already deleted 2,482 files (R:1228-1231). | once | THIS WEEK |
| F27 | Read the daily 09:00 digest; the "after-the-fact digest" of 64(d) and 89. | R:981-983, 109-110, 1019-1020 | **NOT HIS** to produce (the hand writes it). His to read; he may withdraw 64. | — | The first digest is due 09:00 IST. | daily | — |
| F54 | Optional strikes: the records door's four readings (78, 79, 80, 87) and the hand's reading of 65. | R:1120-1130, 156-161, 185-188 | DECISION, optional. | Record fidelity only. | **YES**: the texts are named. | once | THIS WEEK |

### 2.3 Phase gate

| # | The item | Source | Why | What it unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| F28 | Phase-gate acceptance, the wedge-proof judgment, the fictional Gate A go. | brief:482; PSP:148-150; R:485-491 | DECISION | Phase 1's exit | n/a until the gate | per phase | PHASE GATE |
| F29 | Seat an outside governance reader before fictional Gate A. | PSP:140-142; `LETTER_FORKS_2026-09-03.md:11` (13); `main:session/STATE.toml:320-323` (key `d1-forks`) | GRANT (an appointment) | Gate A | **NO**: a person, willing, with bounded access (the addendum text is at BRA:133) | once | PHASE GATE |
| F30 | Q11 (custody of the hidden evaluation) and Q12 (people, access, review windows, procurement). These include the held-out twin set's keeping place, native-speaker review and the professional accessibility audit. | R:815-836; PSP:106-108, 320-324; `main:session/STATE.toml:212-214, 328-331`; `EXECUTION-PLAN…:46`; `main:FORKS.md:77` | DECISION, plus GRANT (money, people) | Qualification acceptance; human language review | **NO**: deferred to the phase-gate digest (84) | per phase | PHASE GATE |
| F31 | The AC-6 grading and floors amendment, and the `FLOORS_SHA256` re-pin (answers 13, 32). | PSP:90-92, 185-196; BRA:87-104; `main:evals/check_pins.py:24-28` | ACT (the pin is in `check_pins.py`, his per 64) | AC-6's grading law | **NO**: "exact grading specification still needed" (BRA R5) | once | PHASE GATE |
| F32 | The sealed-source enactment of the ratified minimization fragment (answers 9, 33): `prompts.py` and `PROMPTS_RATIFICATION.md`. | PSP:74-76, 198-207; BRA:50-86 | ACT (both files are in `SEALED`) | Inference-lane qualification | **NO**: the words are ratified (66e8a974…); the prompt block, its digests and the code strings are not prepared | once | PHASE GATE |
| F34 | Ratify final thresholds and bounds: answer 11 after calibration, F-006, D-15/D-16. | PSP:82-84; `main:FORKS.md:267`; `main:session/STATE.toml:336-339` (key `d15-d16-numbers`) | DECISION. Not a blocker: SR-4 lets the hand set them PROVISIONAL. | Numbers go from provisional to ratified | Depends on the measurements | weekly / per phase | PHASE GATE |
| F35 | Paid fires beyond the $100/month cap for the AC-5 campaign (200 runs, both modes). | `main:session/STATE.toml:294-299, 309, 313`; `EXECUTION-PLAN…:43` | GRANT (money) | The AC-5 campaign (critical path) | **NO**: no cost estimate in the record | once | PHASE GATE |

### 2.4 After: real use, a pilot, or his own timing

| # | The item | Source | Why | What it unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| F33 | The reserved enactment of answer 37's clause 10a, and answer 7's urgent-support-route amendment. | PSP:66-68, 250-263; BRA:58-62 | ACT / DECISION | Legacy-hold release; the urgent-support route | **NO** | once | AFTER |
| F36 | The pilot's CMMS system, which sets the order of the Phase-2 items. | R:665-671, 1125-1126; PSP:272-279 | DECISION (a fact only he holds) | Phase-2 items behind the skeleton | **NO**: no closed question | once | AFTER |
| F37 | Adopt or decline the Phase-2 redaction-fidelity eval (F-004). | `main:FORKS.md:165` | DECISION | Phase 2 | **NO** | once | AFTER |
| F38 | A Twilio account and toll-free verification. | R:401-402, 417-418, 850, 862 | ACT | Real SMS reach | **NO**: no steps; waits for the pilot shape | once | AFTER |
| F39 | AWS/ECS, the Anthropic account (week 5), the key ceremony (week 12), the production TSA authority, funded provider keys, immutable-retention acceptance. | PSP:148-150, 281-297; brief:388-390, 520 | ACT / GRANT | Phase 2; real anchoring | **NO** | once each | AFTER |
| F40 | Appoint the co-keeper. | PSP:144-146, 238-248; brief:478 | GRANT | Plural hands (the act 6 trigger) | **NO** (a person) | once | AFTER |
| F41 | The external-witness seat, which vests at shadow ("the witness search begins now"). | `main:FORKS.md:115` (F-003) | GRANT | Shadow | **NO** | once | AFTER |
| F42 | Counsel: F-005 items 14/15; answer 15's legal review; the keeper review. | `main:FORKS.md:210`; PSP:100 | ACT (engage counsel) + DECISION | The direct-honor clause; the intake disclosure | **NO** | once | AFTER |
| F43 | Joint shadow acceptance and the length of the shadow period. | PSP:152-154; `LETTER_FORKS…:7` | DECISION (with the campus) | Shadow | **NO** (no counterpart yet) | once | AFTER |
| F44 | Anything that reaches a real person or real data; activation. | `main:…/STANDING_AUTHORITY.md:82-86`; brief:477 | GRANT | Real use | n/a | per act | AFTER |
| F45 | "His facts": the RIDER's tenant id and on-call name, Sitting ③'s date, the vault amendment (Law 1's "ever"), the master-mirror re-mirror, Book IV's ⌁ marks, "the D-078 row". | `main:session/STATE.toml:340-343` (key `his-facts`); `QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:26-40` | ACT / DECISION | Nothing (released from the critical path) | **NO**. "The D-078 row" is not defined; today's D-078 append in `DECISIONS.md` does not obviously discharge it. | once each | AFTER |
| F46 | The vault's owed rows: the master §18 seal row, E4.1's MX-03, E4.4's traveler budget. | R:920-922, 932; brief:401 | ACT (vault) | Vault consistency | "Not today", by his choice. Overlaps F14 (C7). | once | AFTER |
| F47 | Re-freeze the stamp. | `main:exchange/RULINGS_2026-09-23.md:216-230` (62); `main:…/STANDING_AUTHORITY.md:95-98` (31) | ACT | The crucible pass | **YES**: the command is known; timing is his | when he chooses | AFTER |
| F48 | Whether to widen Q14's `degraded` grading (contingent). | `main:session/STATE.toml:348-351` (key `q14-widening`) | DECISION | Nothing until the pin is re-authored | **NO** (contingent) | once | AFTER |
| F49 | The letter-fork residue, each at its arc: F-H2…F-H5, F-H7…F-H10, F-C4-2…F-C4-8. | `LETTER_FORKS…:13-15`; PSP:110-112, 120-122 | DECISION | Their arcs | Drafts come at each arc | per arc | AFTER |
| F50 | Ruling 75: the shield-officer seat, and the work-order cadence value. | R:566-569 | GRANT (the seat). The cadence is a number, which SR-4 lets the hand set PROVISIONAL; that collision should be filed. | Drafting for elevated cards (withheld and counted meanwhile) | **NO** | once | AFTER |
| F51 | Ruling 74: the sealed-vs-typed `ack_deadline` mark on his sheet. | R:523-524, 540-541 | DECISION (his sheet) | Nothing on the critical path | n/a | once | AFTER |
| F52 | Ruling 80: filling the contract's token-budget field. 80 gives it to the hand under 66's second step, but any contract byte moves `CONTRACT_SHA256` in `check_pins.py`, which 64 keeps his (R:115-117). | R:715-721; `main:CAMPAIGN_CONTRACT.md:3-8` | DECISION or ACT (a collision) | The contract's ⚠ OPEN field | **NO**: file the collision now | once | AFTER (the day a second seat exists) |
| F53 | Ruling 91: a harness fallback setting he may have to make himself. | R:1113-1116 | ACT (his harness config) | Nothing on the critical path | **NO**: the lookup result is not in the record | once | AFTER |
| F55 | THE MIRROR: a GitHub issue under his account, which would be an admissible rule-36 source. | `main:…/STANDING_AUTHORITY.md:182-185` | ACT | Nothing on the critical path | **NO** | once | AFTER |
| F56 | Overturn any presumed ruling, PR-1…PR-9. | `main:exchange/PRESUMED_RULINGS.md:11-304` | DECISION (optional) | None blocks. PR-4 binds today's commit (F10). PR-1, PR-3, PR-5 and PR-9 are moot on their own terms or since P0 and doctrine-min landed. PR-6, PR-7 and PR-8 are largely superseded by 88/89. | **YES** | weekly | — |
| F57 | Branch protection and repository settings. | `main:…/STANDING_AUTHORITY.md:82-86`; `main:exchange/RULINGS_2026-09-23.md` (55) | ACT | None needed today. Act 10 keeps the two required contexts. | n/a | when needed | — |

**`session/STATE.toml` founder-wait rows on `main`, each quoted with its key and status.** Each is mapped to a row above.
- `[[docket]] id = "seating-v0"`: `status = "waiting-on-founder"`, `waits_on = "his seating act on the sentences sheet…"` (`:226-230`). **Discharged by 90**; F19 and F20 remain.
- `[[docket]] id = "console-lane"`: `status = "blocked"`, `waits_on = "docket item 3 (front door) and 4b within docket item 14 (seating v0)"` (`:258-262`). The seating half is discharged by 90; the front door is engineering.
- `[[docket]] id = "crucible-acts-3-5"`: `status = "blocked"`, waiting on code arcs (`:266-270`). Not his.
- `[[docket]] id = "sealed-workflow"`: `status = "ready"` (`:174-178`). F9 and F24.
- The `[[founder_open]]` rows carry no `status` key:

  | Key | Lines | Row |
  |---|---|---|
  | `d1-forks` | `:320-323` | F8, F29, F40 |
  | `architecture-amendment` | `:324-327` | F5 |
  | `letter-forks` | `:328-331` | mostly settled (A11); F49 |
  | `seating-act` | `:332-335` | discharged (A7) |
  | `d15-d16-numbers` | `:336-339` | F34 |
  | `his-facts` | `:340-343` | F45 |
  | `no-pilot` | `:344-347` | narrowed by 78 |
  | `q14-widening` | `:348-351` | F48 |
  | `section22-count` | `:364-366` | F7 |
  | `pii-report-gap` | `:368-370` | discharged by 87 |

  After his commit these rows are stale; updating them is the hand's work.

**`FORKS.md` on `main`:** all 14 entries carry a ruling paragraph (`:11` "Open forks: 0"). The only provisional one is F-005, which is pending counsel (F42). The FORK files: `FORK_SECTION22` is settled by 87 (F7) and `FORK_Q13` by 63.

---

## 3. The three lists

### (A) Claimed as his, but not his: the ruling that took it off his desk

1. **The D10 v3 guard change, "your enactment and merge"** (answer 31, PSP:179-181). Ruling 70, and ruling 92 for the joint landing, give it to the hand under 64/89.
2. **Every checker or instrument merge.** Sources: ruling 27's EXCEPT (`STANDING_AUTHORITY.md:57`); answer 29; ruling 54's "Every other checker change is still his to merge" (`RULINGS_2026-09-23.md:62, 242`); PR-1(b); PR-7's "merged by him under ruling 27"; `FORK_Q13…:41`. **Rulings 64 and 89** hand them over with a bypass door, a register, a revert path and his digest. Still his: the five §22 blocks, the Card, the Vision, the contract manifest, `check_pins.py`, branch protection, and every sealed file.
3. **Q13** (`FORK_Q13_2026-09-24.md:54-56`). Settled by ruling 63.
4. **The scanner cure**, SR-2(ii), described as "his merge". Rulings 88 and 89 make it a checker change the hand lands with a bypass door.
5. **Migration numbers.** SR-3 (88) says "never a founder act". P0 has landed, holding 0124.
6. **Every unratified number that would block a build**: D-15/D-16, answer 11, F-006, 74's clock. SR-4 (72) lets the hand set them PROVISIONAL. Only the weekly ratification stays his (F34).
7. **The seating act.** Sources: STATE `seating-v0`/`seating-act`; THE_HANDOFF §1.5 and §2.2. Discharged by ruling 90; the register is `exchange/SEATED_SENTENCES_2026-09-24.md`. What remains is F19 and F20.
8. **`pii-report-gap`**. Ruling 87 made it standing; no act is needed.
9. **Routine console and operator copy in W1–W6.** 70 (R:380-382) and 89.
10. **Whether 09-23's rulings 54, 57 and 58 are amendments "his to rule"** (`RULINGS_2026-09-23.md:236-238`). Answered by 66: after his commit, his selection plus the hand's commit enacts them (SR-8). The hand should then enact 57, because `STANDING_AUTHORITY` rule 27, `THE_HANDOFF.md:1129` and `scripts/land.sh:612` still teach `--squash` (R:1243-1246).
11. **Most of the letter forks.** STATE `letter-forks`, THE_HANDOFF:388-391 and brief:402 still list them as open, but:
    - C1 (1)–(4) are settled by answers 21–22.
    - C3 (5)–(10) are settled by answer 4, item for item.
    - D3 (11) is settled by answer 28.
    - D1 (12) is settled by answers 26/36 plus act 6; (13) by answer 25; (14) by ruling 72.
    - The 14 held-out `needs_his_ruling` cases are settled by answers 5–8 and 19 (BRA:98-100).
    - F-H6 and F-H11 are settled by answer 18; F-C4-9…12 by answer 20.

    Only F49 remains.
12. **"Doctrine's §4.8b HOLD remains the founder's alone to lift"** (PSP:332, and inside both bound addenda). Moot: doctrine-min landed as `50e5fd61` (#176), and 89 retired the banner-door HOLD.
13. **A disposition from him for each earlier ratification.** Ruling 83 replaced that with bounded current replacement.
14. **Running the witness offices.** The checking lineage runs them (82). Only the vault's audit files are his (F15).
15. **Paging the founder** on a second killed gate (`STATE.toml:276`) or on two banner refusals (`THE_HANDOFF.md:1220-1222`). SR-10 (88): he is paged only for a P0 or a never-line collision.
16. **The `libration-door` approving review as a substitute for his presence** (`STATE.toml:68-80`). Retired by rulings 12 and 13 of 09-12, 61 of 09-23, and 67 today.
17. **Item 1.** Handed to the build hand at 04:09 (Q3); it is on `claude/item1-on-main-4427`.
18. **The thirteen-file cure.** Ruling 60 gave the work to the hand ("merged by me"). Only whether to un-park it is his (F25).
19. **Collisions whose reversal is cheap.** SR-7 (88) lets the hand proceed after 72 hours.
20. **AC-2's type check on the send path.** Engineering once act 4 lands (77).
21. **Per-record evidence exemptions.** SR-2(iii) (88): none is ever asked.
22. **Answer 32's "safeguard merge"** goes to the hand under 64/89. The "grading/pin amendment" half stays his (F31).
23. **E-1's "reserved safeguard enactment"** (brief:520). *Possibly* taken off his desk by 64; this is open (F23).

### (B) Marked his, not ready: the one thing that makes each ready, and who does it

| Row | The one thing | Who |
|---|---|---|
| F2 | Re-draft R1 from `contract-addendum.md` (`c5de9fac…`). Disclose each deviation: the title, the unlanded `fix_plan.md` citation, the moot §4.8b sentence. Land the 09-14 selections record first. | A preparer drafts; the hand lands the record. |
| F3 | Re-draft R2 from `standing-addendum.md` (`18f25e79…`). Apply 67 to the sentence the file actually contains. Disclose the four collisions with 66, 88 and 89 for his word. | A preparer. He decides each disclosed change. |
| F8 | Extend `reseat_pins.py` to rewrite `3_Engineering.md:2173` (dated), `CAMPAIGN_CONTRACT.md:128` (before `CONTRACT_SHA256` is computed), `AGENTS.md:117`, `CLAUDE.md:115` and `THE_HANDOFF.md:1998`, all from the final bytes. State whether the vault declaration precedes the commit. | A preparer. He decides the timing. |
| F10 | Replace `tail -2` with the exact two trailer lines, naming the session, and fix "63–90". | The hand, one line. |
| F11 | Extend or re-cut #179 with `de898e9a`, `01240847`, `a1fb0811`, `7ac47b38` and the 09-14 preparation directories. Land it first. Delete README step 1's fallback. | The hand. |
| F9 | Land act 10's cited evidence. | The hand. |
| F13 | Charter his PR's door with E17.1's arc items plus the bypass question. | The hand. |
| F14 | Add to README step 6 the master Vision, the master covenant pin row, and act 10's §18 row and template. | The hand writes the text; the acts are his hand. |
| F15 | Propose how the witness's attestation reaches the vault's audit record. | The hand proposes; he decides. |
| F16 | Supply step 6's variable names by landing the SES adapter. | The hand. |
| F17 | Draft one closed question: may the hand connect the wire, and who runs the first real send with the `.env` key? | The hand. |
| F18 | Create `PROVISIONAL_SETTINGS.md` and `CHECKER_CHANGES.md` at first use; assemble Monday's batch. | The hand. |
| F20 | Draft one closed question: do your sheets hold any ride-back leaf question? | The hand. |
| F21 | Draft the Q5 ARCHITECTURE.md hunk from `AMENDMENT-CANDIDATE.md` and dry-check its anchors on `555d21e4`, *or* he rules that SR-8 covers ARCHITECTURE.md. | A preparer, or his word. |
| F22, F23 | File a fork for each (first and second recommendation, reversal cost) under SR-7. | The hand. |
| F24 | If he folds Q9 in: re-derive act 10 with the `python-version` line and a new seal. Otherwise docket a second re-seal. | A preparer, on his word. |
| F26 | Produce the inventory. | The checking lineage. |
| F29, F40, F41 | The people: names, willingness, access. | Only he. |
| F31 | Write the grading specification (BRA R5). | The hand. |
| F32 | Prepare the prompt block, its digests and the code strings. | A preparer. |
| F35 | Estimate the cost of the AC-5 campaign. | The hand. |
| F36 | Put one closed question at the next sitting. | The hand. |
| F38, F39 | Write the step lists when the pilot shape or Phase 2 arrives. | The hand. |
| F52 | File the collision with 64 now. | The hand. |
| F53 | Record the harness lookup's result. | The hand. |
| Text | `README.md:28-29`, `:53-54`, `:102`; `apply_drafts.py:101, 170-172`; `COMMIT-MESSAGE-DRAFT.txt:4`. | The hand. |

### (C) Items that look like two but are one

- **C1. The 4 s → 6.0 s line.** Same act across `STATE.toml:324-327`, `THE_HANDOFF.md:398-401`, `LETTER_FORKS:11` (14), ruling 26 item 4 (09-03), BRA:138, ruling 72 and package act 3. **→ F5.**
- **C2. The co-keeper's text.** Same act across `STATE d1-forks` (first half), `LETTER_FORKS` (12), `THE_HANDOFF.md:384-387`, answers 26 and 36, BRA R7, brief D-15 (`:398`), ruling 87, act 6 and `VISION-DECLARATION-DRAFT.md`. **→ F8** (the text today); the appointment later is **F40**.
- **C3. The outside governance reader.** Same appointment across `STATE d1-forks` (second half), `LETTER_FORKS` (13), `THE_HANDOFF.md:386-387`, answer 25, BRA:133 and brief §5.5 #2. **→ F29.**
- **C4. The §22 count.** Same act across `STATE section22-count`, `FORK_SECTION22`, brief D-15 (`:399`), ruling 87 and act 5. **→ F7.**
- **C5. The seating act.** Same act across STATE docket 14 + `seating-act`, THE_HANDOFF §1.4/§1.5/§2.2, rulings 8 (09-02), 5 (09-03), 10 (09-12), 69 and 90. **Discharged**; the residue is F19 + F20.
- **C6. The §22 Node step.** Same change across STATE docket 8 `sealed-workflow` (its Q12 half), 09-02 rulings 10/15, 09-03 ruling 6, brief §5.3 row (`:459`), ruling 93 / act 10, and the D10 evidence-candidate's workflow hunk. **→ F9.** Its Q9 half is **F24**.
- **C7. The vault master's §18 row.** 87's owed "master §18 seal row one hop behind" (brief:401) and act 10's "mirror the vault master's §18 row" (`ACT-10-SECTION22.md:126`) are one vault act, if he mirrors to the new row; `verify-pins.sh` confirms it.
- **C8. One vault sitting after the merge.** Act 5's mirror, act 6's declaration with the master Vision and covenant pin, act 10's §18 row and template, EXECUTION-PLAN L9's "(mirror, declaration, pin ceremony)", and possibly the his-facts "master-mirror re-mirror". **→ F14.**
- **C9. SES.** Same act across 71, 85, brief D-7/D-13, `SES-STEPS.md`, EXECUTION-PLAN L4/L9 and brief §5.5 #2. **→ F16**, plus the grant **F17**.
- **C10. The enacting commit.** Ruling 66 is answer 30's outstanding "genuine founder-authored standing amendment" (PSP:164-166), brief D-4, and EXECUTION-PLAN:77. **→ F1.**
- **C11. Q11/Q12 and human review.** The same deferral across ruling 84, PSP:320-324, BRA:3, STATE `letter-forks` ("where the held-out twin corpus is kept"), docket 12 ("the held-out twin set is founder-held"), answer 17, F-002, and L9's "professional accessibility audit · native-speaker review". **→ F30.**
- **C12. Numbers.** D-15/D-16, answer 11, F-006, 74's clock and presence's 10/15 min all go to the SR-4 weekly ratification. **→ F34.**
- **C13. Account acts.** Answer 40, D-13's calendared acts, answer 27 and brief §5.5 #2. **→ F39.**
- **C14. The letter-fork residue.** STATE `letter-forks`, THE_HANDOFF §1.5, `LETTER_FORKS`, brief D-15's fifth item and 87's "as ruled" all reduce to **F49**.
- **C15. The freeze and stamp.** Ruling 20, rule 31, ruling 62, STATE docket `stamp` (done 09-12) and the parked stamp landing. **→ F47**, with the un-park in **F25**.

---

## 4. Verification I did myself

### 4.1 Parse (the brief's command, and its siblings), all at `7ac47b38`

    python3 -c "import ast; ast.parse(open('exchange/enacting-2026-09-24/apply_drafts.py').read())"     → exit 0 (054b107e…)
    (same for reseat_pins.py → exit 0, 3a6e14b6…; apply_section22.py → exit 0, c8d1720f…)

### 4.2 `apply_drafts.py`: every anchor's count on `origin/main`

The command was `python3 scratchpad/sweep/anchors_4434.py origin/main`. It parses the applier by AST and counts each anchor in memory on `git show origin/main:<path>`, both against the original text and sequentially. It writes nothing.

| Applier line | File | Count at `555d21e4` | Sequential | At `50e5fd61` |
|---|---|---|---|---|
| L72 | exchange/STANDING_AUTHORITY.md (§AMENDMENT) | 1 | 1 | 1 |
| L84 | exchange/STANDING_AUTHORITY.md (authority test) | 1 | 1 | 1 |
| L177 | ARCHITECTURE.md ("Registry seed: 4s") | 1 | 1 | 1 |
| L181 | ARCHITECTURE.md (lock 1) | 1 | 1 | 1 |
| L192 | ARCHITECTURE.md (AS BUILT tail) | 1 | 1 | 1 |
| L205 | 3_Engineering.md ("four files") | 1 | 1 | 1; also 1 after act 10's hunks |
| L210 | 1_Vision.md (the binding paragraph) | 1 | 1 | 1 |
| L218 | 1_Vision.md (amendment-3 declarations line) | 1 | 1 | 1 |
| L69, L174 | Appends to CAMPAIGN_CONTRACT.md and STANDING_AUTHORITY.md | no anchor; text not already present | | |

**No anchor has a count other than 1.** The same edit list was checked in both the committed `ea6adc29…` and the current `054b107e…`. The dirty-tree gate is the only change: the committed version refused after step 1; the current one allows exactly the five `MAY_DIFFER` paths.

`reseat_pins.py`'s targets on `main`:
- `^VISION_SHA256 = "…"$`: 1 match. `^CONTRACT_SHA256 = "…"$`: 1. `^VISION_SHA_PREFIX = "…"$`: 1.
- Each value equals sha256 of `main`'s `1_Vision.md` or `CAMPAIGN_CONTRACT.md` (prefix = the first 16 hex characters).
- `\n---\n\n## D-079 ` occurs once in `DECISIONS.md`; the post-act marker is absent.

### 4.3 Act 10, re-derived independently

The command was `python3 scratchpad/sweep/act10_4434.py origin/main`. It is my own hunk parser and my own implementation of the manifest rule; it does not import `check_pins.py` or the applier.

- The supplement's sha equals `candidate_patch_sha256` (`379bd191…`). The evidence patch equals `guard_candidate_sha256` (`3aa43154…`).
- `main`'s `3_Engineering.md` (`b7fdd1ac…`) and `check_pins.py` (`9d6764ac…`) equal `derivation.json`'s inputs, so `main` sits on the 2026-09-14 baseline.
- Hunk anchor counts: `3_Engineering.md` 1 and 1; `check_pins.py` 1 and 1; workflow 1. All are also 1 sequentially.
- The post-hunk shas equal `derivation.json`'s outputs: `eb1a63a5…` and `83d41091…`.
- `main`'s `CANON_SECTION22_MANIFEST` and `CANON_SECTION22_SHA256` equal `old_manifest` and `old_seal` (`631793ab…`).
- My manifest of the post-hunk canon equals `proposed_manifest`, and `sha256(proposed_manifest)` = `proposed_seal` = `ae2e290f…`. Only `.github/workflows/ai-code-gates.yml` moves.
- The materialized workflow equals its canon block, both on `main` and after the hunks.
- The Card is unchanged and equals `e6859954…`.
- The supplement's two prefix lines, the history start line and the LAW line each occur exactly once, in the right order.

### 4.4 Commands and flags in the README sequence, from help output (none run)

- `git worktree -h` → `git worktree add [...] [(-b | -B) <new-branch>] <path> [<commit-ish>]` ✓.
- `git commit -h` → `-F, --[no-]file <file>` and `-e, --[no-]edit`. `git help -m commit` says `--edit` lets you "further edit the message taken from <file> with -F" ✓. The `#` lines in the draft are stripped because editing implies cleanup=strip.
- `gh pr merge --help` (gh 2.100.0) → `-r, --rebase`, `-d, --delete-branch` ✓.
- `gh pr create --help` → `-f, --fill`; "if the `--title` and/or `--body` are also provided alongside `--fill`, the values specified by `--title` … take precedence" ✓.
- `git checkout <tree-ish> -- <file>…` and `git ls-tree <tree-ish> [<path>…]` are in the synopsis ✓.
- `git stash list >/dev/null` is a read-only no-op.
- Read-only facts behind the flags: `gh api repos/librationhq/platform` → `allow_rebase_merge: true`. Branch protection on `main`: `required_approving_review_count: 0`, `required_linear_history: true`, `strict: true`, contexts `["success-condition (the oracle)","the deterministic checker"]`, `enforce_admins: true`.
- His checkout `~/Work/Libration AI Platform` is clean on `main` at `555d21e4`. The target path `…/founder-enactment-2026-09-24` and a `founder/*` branch exist neither locally nor on the remote.
- The `gh` token has the `workflow` scope, which pushing a `.github/workflows` change needs. Git pushes through `osxkeychain`. #174 changed `.github/workflows/door.yml` and was pushed from this machine, which suggests the keychain credential carries the scope; I infer this and did not verify it.

### 4.5 The trailer instruction, measured

    git log -1 --format=%B <ref> | tail -2      (addresses redacted)
    origin/main                           → [Co-Authored-By: Claude Opus 5.5 (1M context) <ADDR>] []
    origin/claude/records-2026-09-24-r2   → [Claude-Session: https://claude.ai/code/session_01Az16Bv…] []
    HEAD (7ac47b38)                       → [Claude-Session: https://claude.ai/code/session_01Az16Bv…] []

The checker needs both a `*-session` key and `co-authored-by` (`main:evals/check_landing.py:702-705`). `tail -2` supplies one of them.

### 4.6 Is each hash derived by a tool, or typed?

`grep -oE '\b[0-9a-f]{8,64}\b'` per file, keeping only strings that mix letters and digits:

- **`apply_drafts.py`, `reseat_pins.py`, `apply_section22.py`, `COMMIT-MESSAGE-DRAFT.txt`, `SES-STEPS.md`, `VISION-DECLARATION-DRAFT.md`: none typed.**
  - `reseat_pins.py` computes every pin at run time, from the final bytes.
  - `apply_section22.py` computes the manifest, seal and Card at run time and compares them with `derivation.json`, whose values I re-derived (§4.3).
  - The declaration's `<commit sha>`, `<value>` and `<verify-pins.sh output line>` are to be filled from tool output.
- **`README.md`:** `50e5fd61`, `555d21e4` and `ae2e290f` are typed, and each matches a tool-derived value.
- **`ACT-10-SECTION22.md`:** 18 typed values. Every one equals a tool-derived value: the full typed manifest equals `derivation.json`'s `proposed_manifest` exactly; the seal and Card match; `main`'s workflow file hashes to `8212386c`.
- **Hand-written labels that are not hashes:**
  - `reseat_pins.py:34`, "v1.21 above" (`DECISIONS.md` has one "v1.21").
  - `reseat_pins.py:27` uses `datetime.date.today()`. Run after midnight, the D-078 block would say 2026-09-25 for "the 2026-09-24 enactment".
  - If he re-runs `reseat_pins.py` after a later edit, it rewrites the pins and then refuses at `DECISIONS.md` (`:40`). The D-078 block would then be hand-edited, the one path where a hash would not be tool-derived.
- **`PREPARER-REPORT-4433.md`:** names `README.md` as `a1fff92f…`; the README is now `82e595e5…`. The report itself discloses that the orchestrator corrected the README afterwards.

### 4.7 Other checks behind the rows

- **Answer 30's bound files** hash to `c5de9fac…` and `18f25e79…`, exactly as PSP:169-170 says. All three patches in the repository contain them verbatim: `02-approved-sequence-authority{,-v2}.patch` and `02-sequence-and-authority.patch`. `decision-request.json` says the question asked him to approve "README.md and its linked 01-record-selections.patch / 02-sequence-and-authority.patch".
- **Nothing records answer 30 on `main`.** `git grep 'Consolidated Q1|exact R1/R2 addenda|contract-addendum\.md'` on `main` returns nothing. On #179 it hits only three maps.
- **#179 is behind the hand branch.** Its `RULINGS_2026-09-24.md` is 1130 lines and ends at ruling 91. Its package files hash to the older `ea6adc29…`/`7389eac5…` versions. `exchange/wording-enactment-2026-09-14/` is absent from both `main` and #179.
- **Live Vision-pin sites on `main`:** `git grep -n -F '19c6fc0a' origin/main -- ':!evidence/*'`. Seven live sites, listed in §1.2. The other hits are history in `DECISIONS.md` and the freeze snapshot `crucible/BOOK_0_MANIFEST.md:205`. That snapshot is regenerated only by his freeze (F47).
- **No instrument on `main` asserts the texts the drafts change.** I grepped tests and tools for "Registry seed", "Type lock", the §AMENDMENT sentence and the "four files" sentence. Only docstrings quote the old text: `token.py:3`, `test_notify_token.py:3`, `pipeline.py:21`. The full oracle has not been run on the drafted bytes by anyone (the preparer says so too).

---

## 5. Every "Executed" line of rulings 63–93, today

| Ruling | Line in R | What it said | Now |
|---|---|---|---|
| 63 | 75 | nothing yet (first local complete-oracle run) | not his |
| 64 | 122 | nothing yet (the register at the first use) | `exchange/CHECKER_CHANGES.md` is absent on both trees |
| 65 | 165 | relayed | done |
| 66 | 229 | nothing yet (the package) | the package is prepared (`7ac47b38`); **his commit is pending** (F1) |
| 69 | 340 | nothing yet (the sitting) | done by 90 |
| 70 | 387 | nothing yet (D10 first, then G-1) | superseded by 92 (joint); branch `claude/g1-d10-on-main-4432` exists |
| 72 | 459 | nothing yet (`PROVISIONAL_SETTINGS.md`; the 6 s line) | the line is in the package; the file is absent |
| 73 | 496 | nothing yet (the acceptance map) | `evidence/maps/acceptance-2026-09-24.md` is on the hand branch and in #179 |
| 77 | 630 | nothing yet (the line into the package) | in the package |
| 87 | 936 | nothing yet (the final words) | in the package |
| 88 | 987 | nothing yet (first digest due 09:00) | pending |
| 90 | 1063 | the register created | done |
| 91 | 1113 | partly | the harness keys are pending (F53) |
| 93 | 1200 | nothing yet (act 10 prepared) | in the package (`a1fb0811`) |

The other rulings (67, 68, 71, 74–76, 78–86, 89, 92) carry no "Executed" line.

## 6. The four parked packages (status only; contents not opened)

The status comes from the rulings, STATE and the 04:09 entry.

- **P0** landed as `555d21e4` (#177; `origin/main` tip, verified).
- **Item 1** was handed to the build hand at 04:09 (Q3). It is on `claude/item1-on-main-4427` (worktree `item1-4427` at `ec9fb011`) and not landed.
- **Restraint** landed as `187deac9` (#174).
- **Doctrine-min** landed as `50e5fd61` (#176).
- **Parked by his selections:**
  - The ceremony amendment, parked at 04:09 (Q1, `RESUME-2026-09-23.md:261`).
  - The stamp, the evidence landing, the thirteen-file cure and the handoff note, parked at 03:40 (R:1213-1217, recorded by the hand at 05:35). *[over-read]* The 04:52 entry lists the same set.
  - Un-parking is his (F25). The work inside, if revived, is the hand's under 60, 64 and 89.

## 7. Noticed in passing: record defects for the hand, none of them his

- **Time labels ran ahead of the commits again.**
  - Ruling 91 says "~04:45"; `772fbb78` was committed at 04:36:44.
  - The door note says "~05:05"; `99b5c663` added it at 04:55:29.
  - Batch 10 says "answered ~05:25"; `de898e9a` was committed at 05:02:41.
  - The appendix says "appended 05:50"; `7ac47b38` was committed at 05:35:42.
  - The dated correction at R:1068-1074 covers batches 2–9 only.
- **THE_HANDOFF.md is stale in four places:** §1.5 (seating, the 6 s line, the letter forks), §2.2 (`:523-527`, "his seating act is still owed"), §4.8b (the HOLD-and-page rule), and §9.1 once F8 lands.
- **STATE.toml:** the rows in §2.4 are stale, and so is the `[authority]` comment on the `libration-door` substitute.
- **Maps:** `evidence/maps/authority-inventory-2026-09-24.md:542, :615` attributes answer 30's text to the campaign packet. This is the root of findings F2 and F3.
