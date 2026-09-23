# Authority inventory — 2026-09-24

*An inventory and measurement of the founder's reserved decisions on this campaign's record. Measurement only; no policy is proposed here.*

## Header

- **Who wrote this:** an independent INVESTIGATOR (model Claude Fable 5.1, worker id 4415), report-only, spawned by the accountable hand's session on 2026-09-24. This is the one file this worker writes; nothing else in the tree is changed by it.
- **Tip gate (pasted from tool output, 2026-09-23T21:00:52Z UTC, which is 2026-09-24 02:30 IST):**
  ```
  $ git rev-parse --short HEAD
  d4cc1e36
  $ git rev-parse --short origin/main
  187deac9
  $ git log --oneline -1
  d4cc1e36 exchange: the enabling-only successor of the source12 worker adapter, bound to the audited dispatch11 PASS, with a recorded latency-state launch control
  ```
  Both match the expected values named in the brief. Any later movement of HEAD under `exchange/` or `evidence/` is disclosed in §7.
- **Walls held:** never opened, listed or hashed — `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, anything named `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs` (the vault), `~/Work/libration-campaign/build/`, `~/.codex`. No key and no person-data is printed. Where a document cites a walled sheet, only what the citing text says is reported.
- **Method:** static reading of the record in this worktree and on `origin/main` (`git show origin/main:<path>`); git read commands (`git log`, `git show`, `git ls-tree`, `git grep`); stdlib Python for tallies. Nothing executed beyond that, no network.
- **Definitions used throughout:**
  - *Founder ruling* — a numbered or lettered decision the record attributes to the founder in his own words or by a hand transcribing his live command, with a date. Includes the D-decisions that `DECISIONS.md` marks as his.
  - *Hand decision* — a decision `DECISIONS.md` or a ledger attributes to the accountable hand or a maker, not to him.
  - *Reserves* — text that names an act as his alone ("his word", "the founder's", "reserved", "waits on him", "never without").
  - *Grants* — text that names an act a hand may do without him.
  - *Forbids* — text that names an act nobody may do.
  - *Asked* — the earliest dated text on the record that puts a specific question or fork to him (a `FORK_*.md`, a "waits on the founder" line, an AskUser prompt recorded in a ledger, a numbered question Q-n).
  - *Ruled* — the earliest dated text recording his answer in his words or as a numbered ruling.
  - *Days between* — calendar days from the "asked" date to the "ruled" date, both taken from the record's own dates (not commit timestamps unless the text carries no date). Pending items are measured to 2026-09-24.
  - *Inference* — anything not quoted from the record is marked `[inference]`.

## 0. What this file inventories, and two disclosures that govern every section

- **Two trees, one record.** This worktree is branch `claude/checkpoint-continuation-20260923` at `d4cc1e36`; `origin/main` is `187deac9`. They diverge at `eb18e296` (2026-09-13): `main` carries two commits this branch lacks — `92c19335` (2026-09-16, "record: the founder's rulings of 2026-09-15, and the presumed-rulings ledger (#171)") and `187deac9` (2026-09-23, "a landing's authority becomes a declared basis, and a deterministic checker enforces it") — and this branch carries 14 commits `main` lacks (all under `exchange/`, `evidence/`, `db/migrations/0125…`, `session/HANDOFF_LOG.md`, `fix_plan.md`). Consequences measured with `git cat-file -e`: `exchange/RULINGS_2026-09-13.md`, `exchange/RULINGS_2026-09-15.md`, `exchange/PRESUMED_RULINGS.md` and `evals/check_landing.py` exist **only on `origin/main`**; `exchange/FOUNDER-DECISIONS-2026-09-24.md`, `exchange/FORK_Q13_2026-09-24.md`, `exchange/INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md`, `exchange/BUILDOUT-CONTINUATION-2026-09-15.md` and `exchange/checkpoint-2026-09-23/` exist **only in this tree**. The root canon (`DECISIONS.md`, `FORKS.md`, `3_Engineering.md`, `CLAUDE.md`, `AGENTS.md`, `CAMPAIGN_CONTRACT.md`, `GROUNDWORK.md`, `1_Vision.md`, `exchange/STANDING_AUTHORITY.md`, `exchange/RULINGS_2026-09-{02,03,05,08,12}.md`) is byte-identical in both (`git diff --stat HEAD origin/main -- <those>` printed nothing). `START_HERE.md` and `exchange/THE_HANDOFF.md` differ (`+111 −14` on `main`'s side; §4 below).
- **Rulings 53–62 of 2026-09-23 have no in-repository artifact on either tree.** They are recorded in `~/Work/libration-campaign/RESUME-2026-09-23.md:155-167` and in the walled `build/rulings-0923/` package. Their records landing's gate went RED at 2026-09-24 01:15 IST (`RESUME-2026-09-23.md:234`), for a reason disclosed in §7 (it is this worktree).
- **The instrument.** `python3 tools/session.py docket` was run (read-only; output in §3). `python3 tools/session.py status` was **not** run: `tools/session.py:844-862` calls `gh auth status` and `gh pr list`, which reach GitHub, and the brief forbids network. Its `WAITS ON THE FOUNDER` block is read from `session/STATE.toml:320-371` directly instead.

---

## 1. RULINGS TABLE — every numbered founder ruling and lettered/numbered answer on record

*Read down the tables in the order the rulings were given. "Reserves" = keeps an act his; "Grants" = lets a hand act; "Forbids" = bars everyone. "Where" is the path and, where it helps, the line. Status is as of 2026-09-24 against BOTH trees. Quotations are the record's operative words; the option texts he selected are the hand's, marked "(sel.)".*

### 1.1 The D-decisions that are founder rulings (`DECISIONS.md`, D-001–D-082; D-083 onward live as `fix_plan.md` banners — `DECISIONS.md:4679-4687`)

| id · date | substance (operative words) | reserves / grants / forbids | where | status |
|---|---|---|---|---|
| **D-046** · 2026-07-20 (the lock session, 15 rulings) | "the founder rules the docket"; GOV-A private org + 2FA, "the vault NEVER gets a remote"; GOV-2 "any future P0 fires an immediate push notification; the cure never waits on his availability"; item 7 "the unruled-forks rule = split-by-class (covenant/canon/safety forks BLOCK at their decide-by gate; taste-class auto-proceeds on the first recommendation with a mandatory review flag)"; item 17 "the field-list descent happens AT SEATING, BY HIS HAND"; F-001…F-006 ruled (F-005 provisional) | RESERVES: covenant/canon/safety forks; the seating acts (i)–(vi) "by his hand"; the human-capacity model's authorship. GRANTS: taste-class forks auto-proceed on the first recommendation; P0 cures never wait on him | `DECISIONS.md:2139-2226`; `FORKS.md:44,77,115,165,210,267` | in force; F-005 "RULED-PROVISIONAL … pending counsel" (`FORKS.md:169`), still provisional |
| **D-048** · 2026-07-28 | "The founder ruled the four remaining forks in one sitting"; 35 h build-weeks; Registry seed table "RATIFIED WHOLESALE" | reserves nothing new | `DECISIONS.md:2281-2348`; `GROUNDWORK.md:768` | in force |
| **D-051** · 2026-07-28 | AGENTS.md born; "Platform from the get-go; the vault option REFUSED" | FORBIDS: the vault in any foreign reading list (later relaxed by D-053) | `DECISIONS.md:2437-2471` | superseded in part by D-052/D-053; LAW 3's report-only clause generalised by ruling 5 of 2026-09-05 |
| **D-052** · 2026-07-28 | "include it, as a recorded amendment" (the "it" is the second of the vault's hold-close files, which D-052 names); "hold-close is never quoted, paraphrased, or reproduced into this repo or any report" | GRANTS: five-file vault read. FORBIDS: reproduction of hold-close | `DECISIONS.md:2475-2505` | superseded by D-053 on reading; the reproduction wall survives (CLAUDE.md LAW 2, `:151`) |
| **D-053** · 2026-07-28 | "The ENTIRE vault is readable … Two walls remain … (1) vault writes never; (2) the reproduction wall" | GRANTS: maximal vault reading. FORBIDS: vault writes; reproduction | `DECISIONS.md:2509-2532`; `CLAUDE.md:146-157` (LAW 1, LAW 2) | in force — **and contradicted in wording by ruling 20 of 2026-09-13** (§4.3) |
| **D-058** · 2026-07-28 (18a, 18b, 18c, 19, 20 + process) | 18a his words: "I don't want any seven day locks … Every change/amendment goes in effect immediately"; 18b "Actuation: RESERVED CLASS, GATED … Activation = founder gate + independently ratified safety case + counsel + seated external witness + the campus's own named authority"; 19 AC floors RATIFIED ("lowering one requires a founder-recorded amendment with evidence") | RESERVES: actuation activation; lowering any AC floor | `DECISIONS.md:2966-3072`; `GROUNDWORK.md:578-602` | in force |
| **D-061** · 2026-07-29 (7 rulings) | capacity model "his real numbers"; "founder ops band = 5–8 h/week ALLOWED"; "no gate ever stalls on a purchase"; "every value re-tunes at founder word; the tripwire threshold is his to move" | RESERVES: the numbers | `DECISIONS.md:3169-3215`; `GROUNDWORK.md:805-888` | in force |
| **D-063** · 2026-07-29 | "the 24-hour T3 self-approval cooling-off is REPEALED"; the P0 "invokes the stop rule — no agent T3 self-approvals occur until the founder's written resolution" | RESERVES: written resolution of a review P0 | `DECISIONS.md:3282-3332`; `3_Engineering.md:557` (E16.2) | in force (v1.12–v1.16 seated) |
| **D-072** · 2026-07-30 (4 rulings) | sweep Codex tool-state; keep the .bak; the archive row; "AGENTS.md evolution: NOW" | — | `DECISIONS.md:3768-3803` | in force |
| **D-074** · 2026-07-30 (7 rulings + 3 acts) | "35h build-weeks stand as ratified"; the hybrid witness ("an AI can be the EYES, never the SEAT"); counsel as ceremony human; ntfy pager; the org repo-creation restriction "RULED CLOSED"; and the sentence CLAUDE.md later carried: any foreign-lineage tool is report-only, "when in doubt, you are report-only — stop and ask" | RESERVES: canon edits to the accountable hand under his live command | `DECISIONS.md:3949-4061`; `CLAUDE.md:75-92` | the lineage test is superseded by ruling 5 of 2026-09-05; the closing sentence survives unchanged in every later restatement |
| **D-076** · 2026-07-31 | "**locked — build it**" — "the founder's direct exercise of §8b's reserved power, the one box only he can tick" | RESERVES: the phase-gate word (charter §V "Phase gates are sovereign") | `DECISIONS.md:4125-4167`; `GROUNDWORK.md:897` | in force |
| **D-077** · 2026-07-31 | the charter seated whole: "It is amended or revoked only by my written word"; §V "Do stop, immediately, for: a cliff · a P0 · an evidence-vs-canon collision or genuine fork · any taste call … cannot settle on evidence"; "Don't stop for permission mid-phase" | RESERVES: contract amendment; forks; P0s; taste calls; phase gates. GRANTS: "You have my blessing to run for hours, days, weeks" | `CAMPAIGN_CONTRACT.md:144-194` (§C), `:3-8`, `:65-73`, `:90-94` | in force; hash-pinned (`CONTRACT_SHA256`) |
| **D-078** · 2026-07-31 (+ 2026-08-19 append) | "Q-3: rec 1. Q-4: rec 1. Go." → THE START MANIFEST "changed ONLY by the founder's written amendment, with the affected pins re-seated in the same act"; governed test growth: "weakening, deleting, skipping, or bypassing any existing check … is a campaign P0" | RESERVES: every anchor (Card, Vision pin, contract, §22 manifest, floors, check_pins). FORBIDS: weakening any check | `DECISIONS.md:4295-4389`; `CAMPAIGN_CONTRACT.md:112-142`; `3_Engineering.md:611` (E19.7) | in force |
| **D-135** · 2026-08-26 | the per-card deadline `4.5` s ruled; "The onset-sensitive-breaker branch … remains open by the founder's same-night ruling ('stays docketed')" | — | `DECISIONS.md:4691-4709`; `packages/spine/understand/pipeline.py:96` | in force; the 4 s→6.0 s ARCHITECTURE amendment it implies is still owed (§3) |

### 1.2 The August councils (recorded as `fix_plan.md` banners; counts are the headers' own)

| sitting · date | rulings (header's count) | where (`fix_plan.md` line) |
|---|---|---|
| Q-19 ruled | 2026-08-05 · 1 ("it depends on what changed") | `:17995` |
| the Pace Council | 2026-08-11 · 4 | `:8284` |
| the Strategic Council | 2026-08-12 · 4 | `:7907` |
| the Frontier Council | 2026-08-12 · 8 | `:7751` |
| the Second Council | 2026-08-13 · 4 | `:7632` |
| the Third Council | 2026-08-13 · (count not in header; "every recommendation taken + THE FIRST REALNESS CROSSING AUTHORIZED") | `:7547` |
| the Fourth Council | 2026-08-14 · 4 | `:7347` |
| the Fifth Council + the ratification sitting | 2026-08-14 · "HIS WHOLE QUEUE DRAINED IN ONE SITTING … AskUserQuestion ×5 rounds" | `:7125` |
| the Sixth Council | 2026-08-14 · (course ruled; count not stated) | `:7032` |
| FO-1 four rulings + amendment 2 (§22 seal) | 2026-08-19 · 4 + 1 | `3_Engineering.md:2175`; `DECISIONS.md:4356-4382` |
| A45 sitting ("READS ARE HIS") + the third council of the day | 2026-08-20 · 10 + 4 | `:6293-6320` |
| the outside human witness removed (v1.22) | 2026-08-20 · 1 | `3_Engineering.md:378` (E9.3) |
| D-116 the Seventh Council | 2026-08-22 · 18 | `:5169` |
| D-123 the Eighth Council | 2026-08-25 · 12 | `:18987` |
| D-128 the Ninth Council | 2026-08-25/26 · 10 | `:19333` |
| D-134 the Stop Council | 2026-08-26 · 4 | `:19659` |
| D-136 the Tenth Council | 2026-08-26 · 12 | `:19801` |
| D-137 the Eleventh Council | 2026-08-26 · 3 | `:19855` |
| D-138 the Twelfth Council | 2026-08-27 · 4 | `:19925` |
| the Thirteenth Council | 2026-08-27 · 4 | `:20127` |
| three decisions in council + the office-hours question | 2026-08-28 · 3 + 1 | `:20497`, `:20588` |
| the Fourteenth Council | 2026-08-28 · (course ruled) | `:20666` |
| the Axis ruled; the recovery-prompt council | 2026-08-29 · 1 + 4 | `:20819`, `:21147` |
| the §22 re-seal ("Yes — seat it, then cure") | 2026-08-29 · 1 | `3_Engineering.md:2175` |

*Sum of the stated counts, 2026-08-05 → 2026-08-29: 4+4+8+4+4+4+1+10+4+1+18+12+10+4+12+3+4+4+3+1+1+4+1 = **121** numbered rulings, plus four sittings whose headers give no count (Third, Fifth, Sixth, Fourteenth). The definition: one count per sitting as its own header states it; no ruling was counted twice across sittings.*

### 1.3 `exchange/RULINGS_2026-09-02.md` (22 rulings, "recorded the minute they were made"; both trees)

| # | substance | reserves / grants / forbids | status |
|---|---|---|---|
| 1 F-009 | "RULED (A), the token link"; "The per-leaf ride-back questions are a governed send class: HIS seating act, still owed" | RESERVES: the seating act | in force; seating act still owed (§3) |
| 2 F-010 | "RULED (A), routing seals the leaf" | — | in force; docket item 1, unstarted |
| 3 | "THE FRONT DOOR, one doored arc at a time … D-02 … stays his" | RESERVES: D-02 (until ruling 9) | in force |
| 4 | "REHEARSE PRE-PROVIDER … set the two numbers he owns … once a provider's timeouts are known" | RESERVES: D-15/D-16 numbers | in force; provisional (`STATE.toml:337-339`) |
| 5 F-007 | "RULED (A)" proxy ack opens the resolve track | — | in force |
| 6 F-008 | "RULED (A)" own close finishes the work with a typed cause | — | in force |
| 7 F-011 | "RULED (A)" the roster's word wins at the drive | — | in force |
| 8 | "THE SEATING ACT — I DRAFT, HE RATIFIES … nothing sends until he ratifies" | RESERVES: ratification of sentences | in force; see 2026-09-03 ruling 5 and 2026-09-12 ruling 10 |
| 9 D-02 | "ADD BOTH CATEGORIES … intent stems HE ratifies (I draft)" | RESERVES: stem ratification | in force (superseded in shape by 2026-09-03 ruling 23: six classes) |
| 10 Q9 | "ALIGN CI TO 3.14. He changes python-version in the sealed workflow by his own hand" | RESERVES: the sealed-workflow edit | delegated by 2026-09-03 ruling 6; **unspent** (`origin/main:.github/workflows/ai-code-gates.yml:53` still `"3.12"`) |
| 11 E10.6 | "FUTURE DOOR UNTIL THE WIRE" | — | in force |
| 12 | "The console lane — AFTER THE FRONT DOOR AND 4b" | — | in force; docket item 16 blocked |
| 13 Q10 | "(d-print)" redact note/what wherever printed | — | in force |
| 14 Q11 | "RULED B" loosen the leading anchor | — | in force |
| 15 Q12 | "(ii)+(i): node goes into the Python CI shard by HIS hand on the sealed workflow" | RESERVES: sealed-workflow edit | delegated by 2026-09-03 ruling 6; unspent |
| 16 Q13 (of 2026-08-30) | "RULED A" proof-anchor pattern | — | in force; docket item 9 — **not the Q13 of 2026-09-14** (§4.7) |
| 17 Q14 | "DO NOT WIDEN; FIX THE COMPARATOR" | — | in force; widening residue returns to him with a count (`STATE.toml:349-351`) |
| 18 | "Ruling ② freeze — I STAMP AFTER A DOOR CONFIRMS … he re-opens only by ruling" | RESERVES: the stamp | executed 2026-09-12 (ruling 1 of that day) |
| 19 | "HELP-records-a-card — REPLY AND FILE A CARD" | — | in force |
| 20 | "His facts … LATER; HE WILL SUPPLY" | RESERVES: the rider's tenant id, on-call name, Sitting ③'s date, the vault amendment, the master-mirror re-mirror, Book IV's ⌁ marks | still his (`STATE.toml:341-343`) |
| 21 | Q10's sharper fork: "NO, DERIVE EVERYTHING" | — | in force |
| 22 | F-010 backfill residue: "NEITHER NOW; MAKE IT PROVABLE"; the third residue (Q14 widening) "returns to him with the count" | RESERVES: the Q14 widening | in force |

### 1.4 `exchange/RULINGS_2026-09-03.md` (30 rulings; both trees)

| # | substance | reserves / grants / forbids | status |
|---|---|---|---|
| 1 | "STAMP NOW AS A REHEARSAL; RE-FREEZE BEFORE THE PASS OPENS" | RESERVES: the re-freeze | stamp done 2026-09-12; re-freeze "Not now" (ruling 62 of 2026-09-23) |
| 2 | "ON HIS WORD, THE LOOP RUNS IT AND LANDS IT" | GRANTS: the hand runs the freeze on his word | spent 2026-09-12 |
| 3 | Book V deviation "ACCEPTED" | — | in force |
| 4 | "HASH EVERY TRACKED FILE AT THE TIP" | — | landed (#114) |
| 5 | seating drafts + D-02 stems "RATIFIED AS v0 NOW; HE EDITS LATER BY STRIKE-AND-AMEND" | GRANTS: the lane seats v0 | in force; but 2026-09-12 ruling 10 says item 14 "waits on my seating act" (§4.8) |
| 6 | the sealed-workflow change: "THE LOOP LANDS IT, RATIFIED IN THE COMMIT … The seal is, for this change, a delegation" | GRANTS: one sealed edit | **unspent, 21 days** (§2.1) |
| 7 | D-15/D-16 "PROVISIONAL SETTINGS, MARKED" | — | in force |
| 8 | the letter "BY INTERVIEW IN THIS CHAT" | — | done (rulings 13, 29) |
| 9 | "NO PROVIDER YET; THE PRE-PROVIDER REHEARSAL HARNESS MOVES TO RIGHT AFTER F-010 (A)" | — | in force; docket item 2 |
| 10 | "THE PILOT — NO CAMPUS OR DATE YET; BUILD TO THE PROGRAM" | RESERVES: the pilot | in force (`STATE.toml:345-347`) |
| 11 | crucible acts 3–5 "AFTER THE CODE ARCS AND THE LETTER, BEFORE THE RE-FREEZE" | — | in force; docket item 17 |
| 12 | his desk items "RELEASED FROM THE CRITICAL PATH … he supplies each when it is real" | RESERVES: his facts | in force |
| 13 | letter interview "START NOW" | — | done |
| 14 | "NOTHING MORE; PROCEED AUTONOMOUSLY ON THESE RULINGS" | GRANTS: autonomy on the rulings | in force |
| 15 | autonomy by presence: "Yes, the first recommendation is the direction"; "Its six forks … return to him at their arcs with drafts; nothing lands before they are ruled" | RESERVES: the six presence forks | forks 5–10 substantially answered by answers 3–4 of 2026-09-14 (§3) |
| 16 | C1 adopted; four forks docketed | RESERVES: the learning-lane forks | partially answered by answers 21–22 |
| 17 | D3 adopted; the shadow period "its length, and who lifts it" docketed | RESERVES: the shadow period | partially answered by answer 28 |
| 18 | honesty: "the first recommendation is the direction"; F-H1–F-H11 return to him | RESERVES: F-H2…F-H11 | F-H6/F-H11 answered by answer 18 |
| 19 | F-H1: "one battery fire plus the weekly replay, capped at 100 dollars a month" | RESERVES: any fire beyond the cap | in force; `paid_fires_spent = 0` (`STATE.toml:313`) |
| 20 | C2 adopted | — | done |
| 21 | worst-case corpus "adopt as v0; hold out the 14 and the 11" | RESERVES: the 14 held-out cases | 4 of the held-out class admitted by answer 8 [inference: the four CRITICAL ids]; the rest still his |
| 22 | scenario harness direction | — | docket item 11 |
| 23 F-C4-1 | "One release for all six; the hand drafts the stems and seats as v0" | RESERVES: strike-and-amend | docket item 6 |
| 24 | pass criterion: "Yes, adopt the ten points as the definition"; "The held-out twin is a founder-held set (where he holds it is his to choose)" | RESERVES: custody of the held-out twin (= Q11 of 2026-09-14) | Q11 deferred by him 2026-09-14 |
| 25 | D1 adopted | — | done |
| 26 | six actions: (1) FORK co-keeper now or snap-back trigger to a seat; (2) FORK outside human before Gate A; (3) morning review in the matrix arc; (4) "HIS WRITTEN AMENDMENT: ARCHITECTURE.md's 4s to the ratified 6.0 s"; (5) maker arc; (6) standing rule | RESERVES: (1), (2), (4) | (1) answered in direction by answers 26/36; (2) by answer 25; **(4) still owed** (`ARCHITECTURE.md:246` reads "Registry seed: 4s"; `pipeline.py:96` reads `6.0`) |
| 27, 28 | C3, C4 adopted | — | done |
| 29 | the letter "enter it as assembled" | — | done (#115) |
| 30 | freeze remainder "Land it now, before the stamp" | — | done (#114) |

### 1.5 `exchange/RULINGS_2026-09-05.md` (6 rulings; both trees)

| # | substance | reserves / grants / forbids | status |
|---|---|---|---|
| 1 | a Codex session is "THE ACCOUNTABLE HAND, BY HIS CHARTER IN THE BOOT COMMAND" | GRANTS | "Superseded in scope by ruling 5" (`:17`) |
| 2 | sandbox posture: "FULL AUTONOMY, NO SANDBOX, NO APPROVALS" (`-s danger-full-access -a never`) | GRANTS | in force (the hand's label for his selection; `THE_HANDOFF.md:1577-1586`) |
| 3 | "MOVE ALL OF IT INTO THE REPOSITORY, UNDER `evidence/`" | GRANTS | in force; reach narrowed by ruling 18 of 2026-09-12 |
| 4 | CLAUDE/AGENTS "MIRRORED, AND HE GRANTS PERMISSION TO EDIT THE SEALED FILE" — his words "I allow you to edit AGENTS.md (you have my permission)" | GRANTS: one sealed edit | spent (`3bf4f8ab`, 2026-09-07) |
| 5 | "A SESSION UNDER HIS DIRECT COMMAND IS THE ACCOUNTABLE HAND, WHATEVER THE TOOL … anything delegated, scheduled, or unattended stays report-only … when in doubt, you are report-only — stop and ask" | GRANTS the role by presence; RESERVES canon from unattended sessions | in force; amended 2026-09-08 (ruling 4); the amendment's mechanism retired 2026-09-12 (rulings 12–13) — §4.1 |
| 6 | pii-lint: "exempt that one address, under that one directory"; "a document about a person-data violation names the class and the cure, never the value" | FORBIDS: any other address anywhere | in force |

### 1.6 `exchange/RULINGS_2026-09-08.md` (11 rulings + 1 record; made 09-08/09-09/09-10, ratified in text 09-09/09-10; both trees)

| # | substance | reserves / grants / forbids | status |
|---|---|---|---|
| (instruction of 2026-09-09, `:26-32`) | "Don't ask me for permission every time. I'm granting you permission to use your highest discretion and go with the recommended route. Stop only when the entire architecture is built and ready" — "a grant of discretion inside the way the campaign already works. It is not a grant to edit a sealed file" | GRANTS discretion; does not reach sealed files | in force |
| 1 | "Strip to substance, same door"; the four-phase order | — | executed |
| 2 | "GitHub App, judgement in CI" — no machine-user, no seat; RUNBOOK steps 1–7 "his hand alone" | RESERVES: App creation, key custody, secrets | executed 2026-09-09/10 |
| 3 | vault Tier 0 "Accept as-is, written risk acceptance"; reopens on "a second human collaborator; a cloud agent with a persistent clone …; or his own judgement" | — | in force |
| 4 | ruling 5 amended by substitution: an unattended session is the accountable hand "only when its landing carries an approving review posted by the door identity" | GRANTS (a substitute for presence) | **mechanism retired** by rulings 12–13 of 2026-09-12; principle kept; text still taught by `CLAUDE.md:96-98`, `AGENTS.md`, this tree's `START_HERE.md:105-107`, `THE_HANDOFF.md:53-56`, `STATE.toml:68-80` (§4.1) |
| 5 | "PERMISSION GRANTED" — "the hand may edit the ruling-5 paragraph of AGENTS.md and its mirror in CLAUDE.md, once, in the landing that carries this record" | GRANTS: one sealed edit | spent (`2961a1fc`, 2026-09-10) |
| 6 | `exchange/sealed-lane/` "HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT" | FORBIDS: opening it | in force (`tools/session.py:129`) |
| 7 | the door's model: "the most capable model available for the harness … highest or the second to highest reasoning effort … we cannot have a hard-coded model" | FORBIDS: pinning the door's model | in force |
| 8 | the proof run by the hand: "go ahead and do this task because I tried and I couldn't do it … Do the rest" | GRANTS: one key-touching act | spent 2026-09-10 |
| 9 | "Grant the App Contents write; re-prove" | — | executed; "the cure is known and not taken in this campaign … the founder decides when the experiment runs" (`:365-374`) — open |
| 10 | "Step 2 is denied, and the denial is a ruling … I am not providing an Anthropic key or an OpenAI key … The door must judge through one of those harnesses, on the subscription I already pay for, with no per-token billing" | FORBIDS: any API key on `platform`; RESERVES: spend | in force |
| 11 | "I rotated the App's key just now … I give you my blessing and my permission to use the new key for every use you need it for … find it by name, pass it by path, never open it, never print it" | GRANTS: use of the key by path | in force |
| 12 | "RECORDED, NOT RULED" — the mechanism's first day; eight open items the buildout inherits | — | record only |

### 1.7 `exchange/RULINGS_2026-09-12.md` (18 rulings; both trees)

| # | substance | reserves / grants / forbids | status |
|---|---|---|---|
| 1 | THE STAMP: "Yes, that is my word" (twice, for the moved tip) | RESERVES: the freeze word | executed (`5cfa88f8`) |
| 2 | "START_HERE first" — "This is his word for the edit to the sealed AGENTS.md" | GRANTS: one sealed edit | spent (`6bcfb751`; `check_landing.py` `SEALED_BY_HIS_WORD`) |
| 3 | gstack, his words: "Currently I am the only person. There is no team … the architecture remains Harness and IDE agnostic" | — | executed (#156) |
| 4 | report-only: "Make the claim checkable" — "Every landing declares its basis, your word by date or unattended under the door; land.sh refuses a gate without one; §4.7 gains an eighth fact" | — | landed on `main` 2026-09-23 (`187deac9`; `evals/check_landing.py`; `THE_HANDOFF.md` §4.7 fact 8 on main) |
| 5 | door's self-source hole: "Two layers, layer one now" | — | largely dissolved by ruling 12; owners file killed by ruling 24 of 2026-09-13 |
| 6 | "Pause travels on its own ref" | — | landed (#162) |
| 7 | "Cursor + one cloud session" | — | amended by ruling 8 (six adapters pruned); verification not recorded as done [inference] |
| 8 | leanness, his words: "deep consolidation … the entire architecture to be extremely minimal" | — | "the consolidation begins with a read-only inventory for his rulings … no deletion precedes a ruling" (`:183-186`) — inventory not found in either tree; could-not-determine |
| 9 | order of the first acts: "Bind the judge, then consolidate" | — | in force |
| 10 | docket A1: item 14 "Waits on my seating act" | RESERVES: the seating act | in force (`STATE.toml:240-241`) |
| 11 | docket A2: item 15 "Before 16, as section 1.4" | — | in force |
| 12 | "Retire the veto, keep the reader" — `required_approving_review_count` 1→0, "Executed 2026-09-12"; "If the door refused or could not judge, I merge and disclose it" | RESERVES: merging over a door's refusal | in force; a repository-settings change made the day before ruling 20 reserved such changes |
| 13 | "Declared basis plus a checker … You review merged landings after the fact rather than before" | GRANTS: post-hoc review replaces pre-merge veto | in force |
| 14 | banner: "Trim to what changed, plus pointers" | — | in force |
| 15 | "Merge it once the rule changes" (#162) — "Executed 2026-09-12: merged as 08dd625" | — | executed |
| 16 | "Add a deterministic checker, keep the AI read advisory" | — | landed 2026-09-23 (`evals/check_landing.py`) |
| 17 | orphan commits: "Push both as archive branches" | — | executed |
| 18 | evidence: "Land only what adjudicates something" | — | in force; ruling 56 of 2026-09-23 has the evidence landing carry "all 117, abbreviated" |

### 1.8 `exchange/RULINGS_2026-09-13.md` (rulings 19–26; **`origin/main` only**) and `exchange/STANDING_AUTHORITY.md` (19–38; both trees; "committed by his own hand" — measured: author `Deepanker Seth` on `eb18e296`, committer `GitHub`)

| # · provenance | substance | reserves / grants / forbids | status |
|---|---|---|---|
| **19** · RULED | "I land without asking when all three hold: the oracle is green, a checker that did not build it signed, and the landing declares its basis … corrections, cures, and small mechanical fixes. It does not cover anything in the never-ask list" | GRANTS | in force; the checker enforcing the declaration landed 2026-09-23 |
| **20** · RULED, PERMANENT | "The hand never: runs the freeze or the stamp; edits a sealed file; changes branch protection or repository settings; opens the never-open set or the vault; rules a fork, or acts where a finding collides with a ruling; touches anything reaching a real person or real data; deletes or rewrites history or evidence; pushes to main, force-pushes, or merges with --admin or --auto" | FORBIDS (nine classes); "If it differs from what he said, his memory governs and this text is wrong" (`STANDING_AUTHORITY.md:88-93`) | in force; **exercised by exception twice** (2026-09-15 supervised grant; 2026-09-23 18:30 one-time branch-protection permission — §2.3); "or the vault" collides with D-053 (§4.3) |
| 21 · session | "One landing, all fourteen, on your word for the sealed pair" — "this ruling is his word for that edit" | GRANTS: the sealed pair edit | narrowed by ruling 43 (2026-09-15) to the pair; **unspent** (`origin/main:CLAUDE.md:97`, `AGENTS.md:99` still carry the retired rule) |
| 22 · session | "No, and say so plainly in the pause" — a dirty tree and an unpushed branch do not travel | — | in force (cured into `tools/session.py` by restraint) |
| 23 · session | `RULINGS_2026-09-13.md:71-76`: "The restraint, then the doctrine, then item 1"; `STANDING_AUTHORITY.md:167`: "§4.6 and the stale ceremony, cured in the doctrine landing" | — | **two subjects under one number** (ruling 49 of 2026-09-15 names the conflict "not resolved here"; §4.2) |
| 24 · session | "Kill all six" (token canary, owners file, self-source landing, `no-pilot` row, matrix FAIL rows, the cure branch) | — | executed [inference from restraint's landing] |
| 25 · session | "the P0 lands before item 1" | — | in force; P0 unlanded |
| 26 · session | "Correct its words, keep it advisory" (`tools/door.py`) | — | landed with restraint |
| 27 · RULED | "I merge, except checker changes" (sel.) — the hand merges when "the oracle is green, the basis is declared and retrievable, no checker that actually judged has refused, and at least two checkers that built none of it have signed … Never --admin, never --auto, never a force-push, never a direct push to main. EXCEPT: any landing that adds or changes a checker is merged by him" | GRANTS ordinary merges; RESERVES checker-change merges | in force; method amended by ruling 57 (`--rebase`, single-commit) and merges of three named checker landings delegated by ruling 54 (2026-09-23) |
| 28 · RULED | "Record it, don't block" — a could-not-judge does not block; "A checker that does judge and refuses always blocks, with no override below him" | RESERVES: overriding a refusal | in force |
| 29 · SILENT | deletion needs four instruments; "anything whose stated purpose is preserving evidence that an agent was wrong stays regardless of readers" | FORBIDS | operational force, "no moral authority" |
| 30 · HAND | `git gc`-class maintenance is the hand's | GRANTS | same |
| 31 · SILENT | "Re-freezing remains his alone. A stale stamp is a reported state, not a blocker" | RESERVES: re-freeze | same |
| 32 · SILENT | "CREDENTIALS — The hand never holds one" | FORBIDS | same |
| 33 · RULED | "Act, log a presumed ruling" (sel.) — "The hand never blocks on him. If the reversal cost would cross the Set Two line, it is not a presumed ruling — it is his, and the hand dockets it and proceeds with everything else" | GRANTS | in force; exercised nine times (PR-1…PR-9; §2.12) |
| 34 · SILENT | "NO RULE IS ITS OWN PRECONDITION" | GRANTS an exemption for cures of R | in force (invoked by PR-5, ruling 45, ruling 52) |
| 35 · SILENT | "NO STALE COUNTS IN LAW" | — | in force |
| 36 · RULED | "No — must predate" (sel.) — a ruling is citable only from an artifact that predates the landing citing it, or "a GitHub issue or comment authored by his account" | FORBIDS citing session rulings unrecorded | in force; the reason the 09-23 records landing must precede the amendment |
| 37 · HAND | "NO MAKER MAY BOUND A CHECKER" | FORBIDS | in force |
| 38 · HAND | "EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE" | FORBIDS | in force |
| AMENDMENT (`:173-175`) | "A hand may draft an amendment. Only a commit authored by him enacts it" | RESERVES | in force; R2's standing-addendum (answer 30) waits on exactly this |
| THE MIRROR (`:183-185`) | "A GitHub issue mirroring this file has not yet been created" | — | not created as of either tree (could-not-determine on GitHub without network) |

### 1.9 `exchange/RULINGS_2026-09-15.md` (rulings 40–52; **`origin/main` only**, landed 2026-09-16 as #171) and `exchange/PRESUMED_RULINGS.md` (PR-1…PR-8; `origin/main` only)

| # | asked → selected | reserves / grants / forbids | status |
|---|---|---|---|
| 40 | required check? → "Required, after CannotRun→0" — "which he adds to branch protection himself (ruling 20 keeps that his)" | RESERVES: the PATCH | executed 2026-09-23 18:30 by the hand under a one-time exception (§2.3) |
| 41 | trailers → "All three, as built" | — | in force; enforced by `check_landing.py` on main |
| 42 | → "Before — as soon as green" (restraint before Codex's first merge) | — | met 2026-09-24 (`187deac9` on main) |
| 43 | doctrine's scope → "Sealed pair only, under ruling 21" — "The other thirteen keep it for now" | narrows ruling 21 | in force; the pair edit unlanded; the thirteen: ruling 60 (2026-09-23) "Cure all 13" |
| 44 | → "P0 keeps 0124; Codex renames to 0125" | RESERVES nothing; orders numbering | in force; 0124 not on main (`git ls-tree origin/main db/migrations/` ends `0123`); this tree carries `0125` |
| 45 | the stamp → "Both edits" (§4.2 stamp clause; the live record leaves the bind) — "a rule-34 landing" | — | not on main (`origin/main:THE_HANDOFF.md` has no "stamp commit carries" clause) |
| 46 | → "Codex merges its own, under ruling 27's conditions" — "Checker-changing landings stay his regardless of hand" | GRANTS | in force |
| 47 | → "Autonomous on detection" — "Ruling 33: never block on him" | GRANTS | in force |
| 48 | → "Slice-scoped as built" | — | in force |
| 49 | → "Yes, disjoint + local checker" (the order decoupled from his merge) | GRANTS | in force; superseded in practice by ruling 54's delegation |
| 50 | → "Yes, method change replaces the page" — "A page is owed only when a refusal collides with a ruling"; amends §4.8b's "Stop, and page the founder" | GRANTS (removes a page) | amendment text not on main (`origin/main:THE_HANDOFF.md:1220` still "Stop, and page the founder"); ruling 59 of 2026-09-23 extends it ("park behind nothing") |
| 51 | → "Yes, canon shape" — his-account commits within `exchange/RULINGS_*.md`, `PRESUMED_RULINGS.md`, `STANDING_AUTHORITY.md`, the two stamp files judged on authorship + file set + verification command; "This is a checker change … merged by him under ruling 27" | — | not on main (the amendment landing); PR-2 records that no instrument can verify authorship |
| 52 | → "Yes, before item 1" (the generator; banner numerals refused unless derived); "merged by him under ruling 27" | — | not on main (the amendment); item 1 waits on it |
| PR-1…PR-8 | eight presumed rulings of 2026-09-15 (the records door's mandate and the stamp clause; the rulings record lands by the hand's ceremony; a signature closes the refusal count; ruling 41 reaches canon commits; a park that would seal a landing does not apply; a report lands in the landing after the freeze it judged; the numeral rule's exemption classes; a banner's provenance paragraph) | each "has force until he overturns it" | on main; none overturned |

### 1.10 The public selections of 2026-09-14 (answers 1–40; `exchange/decision-enactment-2026-09-14/public-selections-preview.md:32-303`, this tree; `~/Work/libration-campaign/BUILDOUT-CHOICES-2026-09-14.md` as given)

*39 answer blocks (1–37, 39, 40); answer 38 is a research directive, not a selection. Every selected option was the hand's recommended one except 26 ("Prepare the named-seat trigger amendment; no co-keeper yet") and 39 (which refused the proposed exception). The record's own rule: "Only the proposition selected in its question/answer is approved" (`:16`).*

| answer | reserves / grants / forbids (operative words) | status |
|---|---|---|
| 1 D1 | "complete the agreed functional platform … before the comprehensive adversarial pass … The current phase sequence needs the explicit corresponding amendment" | direction ruled; amendment (R1) unenacted |
| 2 D2 | GRANTS "bounded autonomous execution": "sustained implementation and ordinary feature/cure merges … full oracle, declared basis, at least two independent approving checkers, no actual refusal, and the required independent door identity for unattended landings. Reserved: sealed amendments, checker-change merges, consequential policy conflicts, real-person/data crossings, activation, freeze/stamp, repository settings, and all four parked packages" | takes effect "after the decision session" and, per answer 30 and the checkpoint, through R1/R2 enactment — **unenacted** (§3) |
| 3, 4 D3 | presence: "no new autonomous 911/outward-call capability; … acknowledgment 10 minutes and paging 15 minutes only as fictional rehearsal placeholders; campuses may set permitted defaults within Libration's floors; REACHABLE remains distinct from ATTENDED; campus reviews provisional acts first" | rules the six presence forks of ruling 15 in direction [inference: 5–10 of `LETTER_FORKS.md`] |
| 5–8 D4 | protected downstream; child safeguarding emergency-classified; distinct urgent-support route ("It explicitly amends the existing category-to-emergency-overlay rule"); four CRITICAL admissions | exact amendments (R3) unenacted |
| 9 | "a founder-ratified amendment to the sealed source contract" (R4) | unenacted (answer 33 ratifies the text) |
| 10–18 D5 | second family fictional only; "Calibrate first; ratify measured operating point … No final numeric threshold is ratified" (11); served model qualified (12); three-way grading (13); uncertainty (14); the disclosure sentence (15); shadow evaluation purpose (16); language workflow (17); minimal mechanisms (18) | 11's thresholds still his (§3) |
| 19–20 D6 | growth above floors, 96 template scenarios, six count-only IDs; four dispositions — "Required sealed/pin amendments remain reserved acts" | R5 unenacted |
| 21–22 D7 | "A named keeper may ratify non-authoritative annotations … The founder retains covenant, safety authority, sealed prompts, thresholds and new data purposes … Naming/staffing the keeper remains a separate dependency"; consent-based sharing | GRANTS a future keeper; keeper unnamed |
| 23–24 D8 | untimed confirmation; recipient access | R6 unenacted |
| 25 D9 | "Seat the outside reader before Gate A … The person's identity/availability is not supplied" | RESERVES: the person |
| 26 D9 | "Prepare the named-seat trigger amendment; no co-keeper yet" | RESERVES: appointment and the Vision amendment |
| 27 D9 | "The founder retains account/billing, privileged setup, secret seating, immutable-retention acceptance and Gate A go" | RESERVES |
| 28 D9 | "Founder and campus jointly accept shadow … zero sends … neither a campus nor a date" | RESERVES |
| 29 D2 | "The founder-reserved checker-change landing covers gate/reviewer machinery, acceptance rules or thresholds, required-check selection, and anything weakening or replacing a safeguard. Ordinary product regression tests that preserve those rules may travel with an independently reviewed feature/cure … Sealed files remain reserved regardless" | GRANTS ordinary regression tests; RESERVES the four named classes |
| 30 Q1 | "Approve both exact addenda for enactment" (R1/R2) — "The prior authority record, genuine founder-authored standing amendment, applicable independent reviews, full oracle, reserved merge and explicit session close/start remain outstanding acts" | **unenacted, 10 days** (`AUTHORITY-AND-STATE-REVIEW.md:9`: contract sha `da40bbda…` unchanged) |
| 31 Q2 | D10: "Approve bounded delegation and W1–W6 … The initial authority/guard change remains a founder-reserved enactment and merge" | unenacted; G-1's oracle RED on it (`FOUNDER-DECISIONS-2026-09-24.md:39-46`) |
| 32 Q3 | D11 paired gates; "Final confidence thresholds and individual labels are not ratified here. The grading/pin amendment and safeguard merge remain reserved" | unenacted |
| 33 Q4 | source-minimization fragment ratified; "The sealed-source enactment, implementation and qualification remain owed" | unenacted |
| 34 Q5 | twelve-clause amendment ratified; "reserved enactment and provider qualification remain owed" | unenacted |
| 35 Q6 | untimed design + 15 label pairs ratified; "The coupled reserved design/wording/safeguard enactment and verified implementation remain owed" | unenacted |
| 36 Q7 | "Use proposed seat; trigger at acceptance or real-data authorization … No person is appointed … the reserved Vision amendment remains to be prepared, reviewed and enacted" | unenacted |
| 37 Q8 | clause 10a adopted; "Its exact schema/authority implementation and reserved enactment remain owed" | unenacted |
| 38 Q9 | research directive ("explicitly requested a highly capable research sub-agent") | superseded by 40 |
| 39 Q10 | "Retain pilot-first qualification and its completion dependency" — refused the reference-before-pilot exception | in force |
| 40 Q9 | "Local now; prepare future AWS/ECS, no purchase now … All account setup, applications, spending, retention and activation remain separate founder acts" | in force |
| Q11, Q12 | his words: "I have not responded to Q11 and Q12. That will come in later. I hope that does not become a blocker or a fork in the road … You have my blessings." | deferred by him |

### 1.11 Rulings 53–62 of 2026-09-23 (`~/Work/libration-campaign/RESUME-2026-09-23.md:155-169`; "RULING NUMBERS ASSIGNED: 53 (Q1) … 62 (Q10)"; **no artifact in either tree**)

| # (Q) | selected | reserves / grants / forbids | status |
|---|---|---|---|
| 53 (Q1) | "I run them now" — the hand runs restraint's window and gate | GRANTS | exercised 2026-09-23 18:21 and 23:28 |
| 54 (Q2) | "Delegate all three" — the hand merges restraint, the amendment and the stamp "ONLY when CI is fully green …, the CI door RECORDS SAFE with no blocking ground, at least two local doors that built none of it signed that exact head, and the hand verifies on main afterwards; a failed verification comes to him; no revert without his word" | GRANTS three checker-landing merges reserved by ruling 27 | restraint merged under it 2026-09-24 00:59 (`187deac9`); amendment and stamp pending |
| 55 (Q3) | "Require it now" — "HE runs the required-status-check PATCH now (ruling 20 keeps branch protection his)"; then his 18:30 word: "I give you special permission and my blessing to run the command under my watch this one time. This is authored under my name" | RESERVES branch protection; one-time exception | executed by the hand 18:30:45 under his watch; "The exception is spent; ruling 20 stands for everything else" |
| 56 (Q4) | "All 117, abbreviated" — refused digests cut to 16 hex under a header ("a rewrite of evidence he authorised") | GRANTS an evidence rewrite | pending (the evidence landing) |
| 57 (Q5) | "--rebase" — "single-commit landings merge with gh pr merge --rebase --delete-branch (ruling 27's method amended)" | amends ruling 27 | in force; measured on `187deac9` (trailers survive on main) |
| 58 (Q6) | "Keep refusing" — environment failures are charged to the pull request | — | in force; it is why the 2026-09-24 01:15 RED blocks (§7) |
| 59 (Q7) | "Park behind nothing" — after the amendment a third refusal "comes to him only if it collides with a ruling" | extends ruling 50 | in force |
| 60 (Q8) | "Cure all 13" — the thirteen files still teaching the retired rule (ruling 43's "for now" ends) | GRANTS | pending |
| 61 (Q9) | "No change" — rulings 27/28 govern merges, 13/19 state the basis; "the stricter (two) is applied" | — | in force |
| 62 (Q10) | "Not now" — no re-freeze; drift measured after the stamp lands | RESERVES: the re-freeze | in force |
| usage | "Plenty left" | — | information |

### 1.12 `FORKS.md` (14 ruled, 0 open per its own header `:11`)

F-001…F-006 ruled 2026-07-20 (F-005 provisional); F-007…F-011 ruled 2026-09-02, each "Chosen as the first recommendation"; F-012…F-014 ruled 2026-09-12 (F-013 in his own words). No fork in `FORKS.md` is open; the open forks live elsewhere (§3), which the ledger's "Open forks: 0" therefore under-reports — see §4.9.


---

## 2. RESERVED-ACT CLASSES — the exact reserving words, and the measured exercise history since 2026-07-31

*Definitions for this section. An **exercise** is a dated occasion on which the record shows him performing, ruling on, delegating or refusing an act of the class. **Asked** is the earliest dated text putting that specific question to him; **ruled** is the earliest dated text recording his answer; **days** is calendar days between them from the record's own dates (0 = same day). **Spent** means a granted act was performed; **unspent** means the grant stands with no landing on either tree that used it. **Pending** counts founder acts of the class that the record still names as owed on 2026-09-24. Where the record gives no date for the ask, the earliest file carrying the question is used and marked `[earliest record]`.*

### 2.1 Editing a sealed file (the §22 set, `AGENTS.md`, `3_Engineering.md`, the workflow, the contract, the Vision)

**Reserving words.** `exchange/STANDING_AUTHORITY.md:82-83` — "The hand never: … edits a sealed file"; `exchange/THE_HANDOFF.md:413` — "The sealed set (`3_Engineering.md` §22) — the founder's hand only"; `3_Engineering.md:88` (E1.4) — "A traveling copy's §22 is the one lawful place a repo's executable text evolves, and that evolution is a founder act, never a self-update"; `3_Engineering.md:611` (E19.7) — anchors "change ONLY by the founder's written amendment"; `CAMPAIGN_CONTRACT.md:5-6` — "amended or revoked ONLY by the founder's written word"; public selections answer 29 — "Sealed files remain reserved regardless". The set is `tools/session.py:108-121` (twelve paths); `evals/check_landing.py` on `main` refuses any of them under `unattended` and admits them under `founder <date>` (`:504-516`), with one sha exempted (`6bcfb751`).

| exercise | asked → ruled (days) | spent? |
|---|---|---|
| FO-1 four rulings + amendment 2 (§22 seal/re-seal; the workflow matrix) | 2026-08-19 → 2026-08-19 (0) | spent same day (`db28a9c1`, `cfaf88cf`) |
| MX-04 the reachability line (E9.3) | 2026-08-19 → 2026-08-19 (0) | seated v1.21/v1.22 |
| the outside witness removed (v1.22) | 2026-08-20 → 2026-08-20 (0) | seated |
| the §22 re-seal: D-123 ruling 6 + Ninth Council ruling 2; "Yes — seat it, then cure" | 2026-08-25/26 → 2026-08-26 (0–1); seated 2026-08-29 | spent (`05002713`) |
| Q9 (CI to 3.14) + Q12 (node into the shard) — "by HIS hand on the sealed workflow" | 2026-08-30/31 → 2026-09-02 (3 / 2) | delegated 2026-09-03 (ruling 6: "THE LOOP LANDS IT, RATIFIED IN THE COMMIT"); **unspent 21 days** — `origin/main:.github/workflows/ai-code-gates.yml:53` reads `python-version: "3.12"`; docket item 8 `status = "ready"` |
| ruling 4 of 2026-09-05 — "I allow you to edit AGENTS.md (you have my permission)" | 2026-09-05 → 2026-09-05 (0) | spent 2026-09-07 (`3bf4f8ab`) |
| FORK_SECTION22 — "the four files" vs five sealed blocks; "correcting the sentence means a re-seal, which is the founder's hand" | 2026-09-05 → **pending (19 days)** | — |
| ruling 5 of 2026-09-08 — "the hand may edit the ruling-5 paragraph of AGENTS.md and its mirror in CLAUDE.md, once" | 2026-09-08 → 2026-09-09 (1) | spent 2026-09-10 (`2961a1fc`) |
| ruling 2 of 2026-09-12 — "his word for the edit to the sealed AGENTS.md" (F-012) | 2026-09-10 → 2026-09-12 (2) | spent 2026-09-12 (`6bcfb751`, the one sha `check_landing.py` exempts) |
| ruling 21 of 2026-09-13 — "on your word for the sealed pair" (all fourteen) | 2026-09-13 → 2026-09-13 (0); narrowed by ruling 43, 2026-09-15 | **unspent 11 days** — `origin/main:CLAUDE.md:97` and `AGENTS.md:99` still carry the door-identity rule; doctrine-min "fully doored, window frozen" (`RESUME-2026-09-23.md:34`), #172 CLOSED 2026-09-19 |
| ruling 60 of 2026-09-23 — "Cure all 13" (the remaining files teaching the retired rule; none sealed) | 2026-09-15 (ruling 43's "for now") → 2026-09-23 (8) | pending execution |

*Measured beside the rulings: commits on `origin/main` since 2026-07-31 touching each sealed path — `3_Engineering.md` 17 (last 2026-08-29), `AGENTS.md` 6 (three of them after `SEALED` was declared on 2026-09-05, each under a recorded founder word above), `evals/run_evals.py` 6, `evals/statespec_shards.py` 6, `evals/check_pins.py` 6, `packages/spine/understand/prompts.py` 6, `.github/workflows/ai-code-gates.yml` 4, `PROMPTS_RATIFICATION.md` 3, `Dockerfile` 2, `.gitignore` 1, `loop.sh` 1, `packages/spine/pyproject.toml` 1; `CAMPAIGN_CONTRACT.md` 3 (last 2026-08-19); `1_Vision.md` 0. The content seal dates from 2026-08-19; edits before it were drift-guarded, not sealed by digest.* **Exercised: 10 rulings (7 spent, 2 unspent grants, 1 pending fork). Pending founder acts: 3** (spend or re-rule Q9/Q12; the pair edit lands under ruling 21/43 — a hand's act now; the §22 sentence re-seal).

### 2.2 Adding or changing a checker, safeguard, gate, acceptance rule or threshold — and merging such a landing

**Reserving words.** `exchange/STANDING_AUTHORITY.md:57` — "EXCEPT: any landing that adds or changes a checker is merged by him"; answer 29 — "The founder-reserved checker-change landing covers gate/reviewer machinery, acceptance rules or thresholds, required-check selection, and anything weakening or replacing a safeguard"; `RULINGS_2026-09-15.md:145` (ruling 46) — "Checker-changing landings stay his regardless of hand"; rulings 51 and 52 — "merged by him under ruling 27"; answer 31 — "The initial authority/guard change remains a founder-reserved enactment and merge"; `3_Engineering.md:611` — "weakening, deleting, skipping, or bypassing ANY existing check … is a campaign P0"; `CAMPAIGN_CONTRACT.md:133-136`.

| exercise | asked → ruled (days) | outcome |
|---|---|---|
| #166 `STANDING_AUTHORITY.md` "committed by his own hand" | 2026-09-13 → 2026-09-13 (0) | merged 2026-09-13 (`eb18e296`; author Deepanker Seth, committer GitHub) |
| the restraint landing (checker + declared basis) — "Merge restraint when it gates — ruling 27, checker change. The only reserved action" (`RESUME-2026-09-13.md:273`) | 2026-09-13 → HOLD 2026-09-15 05:10, "lift" 06:42 → queued to him 2026-09-19 (`RESUME-2026-09-19.md:217`) → delegated 2026-09-23 (ruling 54) (10) | merged by the hand 2026-09-24 00:59 under ruling 54 (`187deac9`), 11 days after first put to him |
| the required-check PATCH (ruling 40) | 2026-09-15 → 2026-09-15 (0); execution 2026-09-23 (8) | see 2.3 |
| the amendment landing (rulings 50/51/52; `check_landing.py`, `door.yml`, §4.7/§4.8b) — "merged by him under ruling 27" | 2026-09-15 → delegated 2026-09-23 (8) | **pending**: R17f doored ("both local non-builder signatures", `RESUME-2026-09-23.md:242`); cannot gate (§7) |
| the stamp landing (ruling 45; edits `crucible/boot.sh`, a rule-34 landing) | 2026-09-13 → 2026-09-15 (2); merge delegated 2026-09-23 | **pending** (R13 in preparation) |
| D10 wording authority/guard (answer 31) | 2026-09-14 → 2026-09-14 (0) | **enactment pending 10 days**; G-1's oracle RED on the guard; the a/b question put 2026-09-24 (`FOUNDER-DECISIONS-2026-09-24.md:39-46`) |
| R2 standing-authority addendum (answer 30) — needs "genuine founder-authored standing amendment" | 2026-09-14 → 2026-09-14 (0) | **enactment pending 10 days** |
| Q13 — the scanner's read of never-open files; "Changing the scanner stays a checker change" | 2026-09-14 → **pending (10 days)** | — |
| `rubric()` reading §4.2 (PR-1 (b)) — "a `tools/door.py` change … merged by the founder under ruling 27" | 2026-09-15 → docketed | pending; superseded in part by ruling 51's canon shape |
| the tree-walking person-data suites honouring `.git/info/exclude` — "a landing, after the blocker clears" | 2026-09-24 01:15 | docketed |
| check 3's trailer split on U+2028/CR — "DOCKET for the next checker landing" | 2026-09-24 02:05 | docketed |
| run records vs `pii.py` `PHONE` (b) or (c) would be "a checker change, your merge" | 2026-09-24 → pending | — |

**Exercised: 5 (one his own commit; one delegated and merged; three delegated/pending). Pending founder acts: 7** (D10 enactment; R2 authorship; Q13; the `rubric()` landing's merge; the exclude-honouring landing's merge; the trailer-split landing's merge; the run-records option). *Delegated-but-not-yet-met conditions: 2 (amendment, stamp).*

### 2.3 Branch protection, repository settings and variables

**Reserving words.** `exchange/STANDING_AUTHORITY.md:83` — "changes branch protection or repository settings"; ruling 40 — "which he adds to branch protection himself (ruling 20 keeps that his)"; ruling 55 — "HE runs the required-status-check PATCH now (ruling 20 keeps branch protection his)". Variables are the hand's under ruling 7 of 2026-09-08 ("a repository variable … re-pointed by the hand").

| exercise | asked → ruled/executed (days) | by whom |
|---|---|---|
| `required_approving_review_count` 0→1 (RUNBOOK step 9) | 2026-09-08 (phase order) → executed 2026-09-10 (2) | the hand, before ruling 20 existed (`RULINGS_2026-09-08.md:529-535`) |
| `required_approving_review_count` 1→0 (ruling 12) | 2026-09-12 → "Executed 2026-09-12" (0) | not stated [inference: the hand under his live command, the day before ruling 20] |
| `DOOR_HARD_TIMEOUT`, `DOOR_EFFORT`, `DOOR_MODEL` | 2026-09-10 | the hand (variables, ruling 7) |
| `the deterministic checker` made required (ruling 40 → 55) | 2026-09-15 → 2026-09-23 (8); executed 2026-09-23 18:30:45 | the hand, under his words "I give you special permission and my blessing to run the command under my watch this one time. This is authored under my name" — "The exception is spent; ruling 20 stands for everything else" (`RESUME-2026-09-23.md:170`) |
| raising `DOOR_HARD_TIMEOUT` — "a repository setting and stays his" | 2026-09-24 00:28 → not needed (attempt 2 judged) | — |

**Exercised: 4. Pending founder acts: 0** (the settings-class question of whether the GitHub issue mirroring `STANDING_AUTHORITY.md` is his to create is could-not-determine, §7).

### 2.4 The freeze, the stamp, the re-freeze

**Reserving words.** `exchange/STANDING_AUTHORITY.md:82` — "runs the freeze or the stamp"; `:95` — "Re-freezing remains his alone"; `exchange/THE_HANDOFF.md:320-322` — "Never run `crucible/boot.sh --freeze` on the real repository except on the founder's word"; `:571-572`; `session/STATE.toml:111` — "DO NOT RUN --freeze WITHOUT HIS WORD".

| exercise | asked → ruled (days) | outcome |
|---|---|---|
| ruling 18 of 2026-09-02 — "I STAMP AFTER A DOOR CONFIRMS" | 2026-09-02 → 2026-09-02 (0) | superseded in mechanics by 2026-09-03 rulings 1–2 |
| rulings 1–2 of 2026-09-03 — rehearsal stamp; "ON HIS WORD, THE LOOP RUNS IT" | 2026-09-03 → 2026-09-03 (0) | — |
| ruling 30 of 2026-09-03 — the remainder before the stamp | 2026-09-03 → 2026-09-03 (0) | landed #114 |
| the stamp word — "Yes, that is my word" (twice) | 2026-09-02 [earliest ask] → 2026-09-12 (10) | executed 2026-09-12 (`5cfa88f8`) |
| ruling 45 of 2026-09-15 — the stamp landing's two edits | 2026-09-13 → 2026-09-15 (2) | landing pending (2.2) |
| ruling 62 of 2026-09-23 — "Not now": no re-freeze | 2026-09-19 (queue item 4) → 2026-09-23 (4) | in force |

**Exercised: 6. Pending: 1 not yet due** — the re-freeze before the crucible pass opens (his word, when the stamp's drift report calls for it).

### 2.5 The never-open set and the vault

**Reserving words.** `exchange/STANDING_AUTHORITY.md:84` — "opens the never-open set or the vault"; `exchange/THE_HANDOFF.md:509-538` (§2.2 "do not even read"); `tools/session.py:129-130`; `CLAUDE.md:151-157` (LAW 2, the reproduction wall). *The "or the vault" clause collides with D-053 — §4.3.*

| exercise | asked → ruled (days) | outcome |
|---|---|---|
| ruling 3 of 2026-09-08 — Tier 0 "Accept as-is, written risk acceptance" | 2026-09-08 → 2026-09-09 (1) | in force |
| ruling 6 of 2026-09-08 — `exchange/sealed-lane/` never-open | 2026-09-09 → 2026-09-09 (0) | in force |
| Q13 — may the oracle's scanner read the 43 never-open files? | 2026-09-14 → **pending (10 days)** | every landing held under the conservative reading (`FORK_Q13_2026-09-24.md:21`) |
| two never-open breaches disclosed 2026-09-23 (a printed manifest line; nine blobs hashed) "for the founder's accounting" (`RESUME-2026-09-23.md:48,98`) | 2026-09-23 → no ruling asked | accounting owed |

**Exercised: 2. Pending founder acts: 1 (Q13) + 1 accounting.**

### 2.6 Ruling a fork, or acting where a finding collides with a ruling

**Reserving words.** `exchange/STANDING_AUTHORITY.md:84-85` — "rules a fork, or acts where a finding collides with a ruling"; `START_HERE.md:92-96` — "A finding that collides with a founder ruling is a fork for him, never a fix by you"; `exchange/THE_HANDOFF.md:115-116`, `:899-901`; `CAMPAIGN_CONTRACT.md:185` — "Do stop, immediately, for: a cliff · a P0 (page me) · an evidence-vs-canon collision or genuine fork (laid before me untouched) · any taste call …"; `FORKS.md:7-8` — "The founder decides every fork; this pass decides none"; `3_Engineering.md:603` (E19.5) — "Acting on a parked item before resolution is a campaign P0". *Grant beside it:* D-046 item 7 — "taste-class auto-proceeds on the first recommendation with a mandatory review flag".

| fork | opened → ruled (days) |
|---|---|
| F-007 (proxy ack) | 2026-09-01 → 2026-09-02 (1) |
| F-008, F-009, F-010, F-011 | 2026-09-02 → 2026-09-02 (0) |
| the Codex role collision (ruling 1 of 2026-09-05) | 2026-09-05 → 2026-09-05 (0) |
| the sealed restatement (ruling 5 of 2026-09-08) | 2026-09-08 → 2026-09-09 (1) |
| docket ambiguities A1, A2 (`STATE.toml:233-256`) | 2026-09-05 → 2026-09-12 (7) |
| F-012, F-013, F-014 | 2026-09-10 → 2026-09-12 (2) |
| the stamp clause; the shred default (`RESUME-2026-09-13.md:274-276`) | 2026-09-13 → 2026-09-15 (2) |
| the migration collision (ruling 44); who merges Codex (46); gating (47) | 2026-09-15 → 2026-09-15 (0) |
| the `rubric()` fork | 2026-09-15 → PR-1 the same day under his supervised grant (0) |
| the keeper trigger (answer 36); D10 (answer 31) | 2026-09-14 → 2026-09-14 (0) |
| the D1 forks (co-keeper; outside reader) | 2026-09-03 → 2026-09-14 in direction (11) |
| the letter forks (`LETTER_FORKS_2026-09-03.md`) | 2026-09-03 → partially 2026-09-14 (11) |
| ruling 23's two subjects (`RULINGS_2026-09-15.md:178-181`, "not resolved here") | 2026-09-15 → **pending (9)** |
| FORK_SECTION22 | 2026-09-05 → **pending (19)** |
| Q13 | 2026-09-14 → **pending (10)** |
| the ratification-recovery question | 2026-09-19 → **pending (5)** |
| Q14's widening (contingent, "deliberately NOT asked") | — |
| the 2026-09-24 items: D10 (a)/(b); run records (a)/(b)/(c); "have P0's owner land it, or say when" | 2026-09-24 → **pending (0)** |

**Exercised: 20 forks ruled (17 at 0–2 days; A1/A2 at 7; the D1 and letter forks at 11, partially). Pending: 7** (ruling-23 conflict; SECTION22; Q13; ratification recovery; D10 a/b; run-records option; P0's timing) plus the contingent Q14 widening.

### 2.7 Anything reaching a real person or real data; activation; sends

**Reserving words.** `exchange/STANDING_AUTHORITY.md:85` — "touches anything reaching a real person or real data"; `GROUNDWORK.md:590-593` (18b) — "Activation = founder gate + independent safety case + counsel + seated external witness + the campus's own named authority"; `CAMPAIGN_CONTRACT.md:37` — "No real sends, no real campus data, no live CMMS, no production deploys in Phase 1"; answer 2 — "Reserved: … real-person/data crossings, activation"; answer 27 — "Gate A go"; answer 28 — shadow "zero sends … joint founder/campus"; `3_Engineering.md:378` (E9.3) — the reachability line; `3_Engineering.md:557` (E16.2) — four irreversible classes "the clean verdict or the founder's own ratification is the only door"; `exchange/checkpoint-2026-09-23/HANDOFF.md:46` — "No real data, outward messages, purchases, accounts, secret seating, activation, repository settings, appointments, freeze/stamp or reserved amendments are authorized by this checkpoint."

**Exercised since 2026-07-31: 0 activations.** The rulings that define the gates were given 2026-07-28 (18b), 2026-09-03 (ruling 10: "NO CAMPUS OR DATE YET") and 2026-09-14 (answers 16, 27, 28, 39, 40), each the same day it was asked. **Pending: every activation act, none yet askable** — pilot campus, shadow acceptance, Gate A go, real-data authorization, the Perception gate.

### 2.8 Accounts, secrets, credentials, money

**Reserving words.** `exchange/STANDING_AUTHORITY.md:100-101` — "CREDENTIALS — The hand never holds one"; answer 27 — "The founder retains account/billing, privileged setup, secret seating, immutable-retention acceptance and Gate A go"; `RULINGS_2026-09-08.md:385-399` (ruling 10) — "I am not providing an Anthropic key or an OpenAI key … with no per-token billing"; `RULINGS_2026-09-03.md:33` (ruling 19) — "capped at 100 dollars a month; any fire beyond the cap returns to him"; `CAMPAIGN_CONTRACT.md:47-52` — the spend envelope, "no gate ever stalls on a purchase"; `RULINGS_2026-09-08.md:86-90` — the App's key "his hand alone".

| exercise | asked → ruled (days) |
|---|---|
| ruling 19 of 2026-09-03 — the paid-fire cap | 2026-09-03 → 2026-09-03 (0); `paid_fires_spent = 0` |
| the App created, installed, its three secrets set from his shell (RUNBOOK 1–7) | 2026-09-08 → 2026-09-09/10 (1–2) |
| ruling 8 — the proof run delegated to the hand ("I tried and I couldn't do it") | 2026-09-10 → 2026-09-10 (0) |
| ruling 9 — "Grant the App Contents write; re-prove" | 2026-09-10 → 2026-09-10 (0) |
| ruling 10 — the model key DENIED | 2026-09-10 → 2026-09-10 (0) |
| ruling 11 — the App's key rotated by his hand; its use granted by path | 2026-09-10 → 2026-09-10 (0) |
| answer 27 — privileged setup his | 2026-09-14 → 2026-09-14 (0) |
| answer 38 → 40 — research, then "no purchase now" | 2026-09-14 → 2026-09-14 (0) |

**Exercised: 8, all same-day. Pending: 0 asked** (Gate A accounts, credits and secret seating are future acts answer 27 keeps his).

### 2.9 Appointments and named humans

**Reserving words.** `3_Engineering.md:553` (E16.1) — approvals "may never be self-assigned by the agent"; `:577` (E16.7) — the outside hand, the executor; answer 25 — "The person's identity/availability is not supplied"; answer 26 — "No co-keeper appointment is made or presumed"; answer 21 — "Naming/staffing the keeper remains a separate dependency"; `checkpoint-2026-09-23/HANDOFF.md:46` — "appointments … not authorized".

| exercise | asked → ruled (days) | what remains his |
|---|---|---|
| the witness seat (D-046 item 14 → D-074 hybrid → v1.22 retired for the solo phase) | 2026-07-20 → 2026-07-30 (10) → 2026-08-20 | vests at first production deployment |
| the co-keeper (ruling 26 item 1) | 2026-09-03 → 2026-09-14 answer 26 (11); seat/trigger answer 36 (0) | the appointment; the Vision amendment |
| the outside governance reader (ruling 26 item 2) | 2026-09-03 → 2026-09-14 answer 25 (11) | the person, before Gate A |
| the learning keeper (answer 21) | 2026-09-14 → 2026-09-14 (0) | naming |
| Q11 custodian; Q12 people/access/windows | 2026-09-14 → deferred by him 2026-09-14 (0) | both |

**Exercised: 5. Pending appointments: 5** (co-keeper, outside reader, learning keeper, Q11 custodian, Q12 people) — none is asked as a question today; each waits on a real person.

### 2.10 Amendments to the constitution, the Vision, the contract, the floors and canon prose

**Reserving words.** `3_Engineering.md:611` (E19.7); `CAMPAIGN_CONTRACT.md:121-122` — "THE START MANIFEST — immutable; changed ONLY by the founder's written amendment"; `3_Engineering.md:515` (E14.1) — "no founder quotation enters law text unless he directs it"; `CLAUDE.md:158-163` (LAW 3, report-only on canon for anyone not the accountable hand); `exchange/STANDING_AUTHORITY.md:173-175` — "Only a commit authored by him enacts it"; answer 30 — "genuine founder-authored standing amendment".

| exercise | asked → ruled (days) | status |
|---|---|---|
| Vision Amendment 2 (18a) | 2026-07-28 → 2026-07-29 (1) | seated |
| v1.20 START MANIFEST ("Q-3: rec 1. Q-4: rec 1. Go.") | 2026-07-31 → 2026-07-31 (0) | seated |
| v1.21 FO-1; amendment 2; v1.22; v1.23; the 2026-08-29 re-seal | 2026-08-19/20/21/29, each 0 | seated |
| the ARCHITECTURE 4 s → 6.0 s written amendment (ruling 26 item 4) | 2026-09-03 → **pending (21)** | `ARCHITECTURE.md:246` unchanged |
| FORK_SECTION22 (a §22 sentence re-seal) | 2026-09-05 → **pending (19)** | — |
| R1 contract addendum; R2 standing addendum (answer 30) | 2026-09-14 → approved 2026-09-14; **enactment pending (10)** | contract sha unchanged (`AUTHORITY-AND-STATE-REVIEW.md:9`) |
| R3–R6 exact amendments (answers 5–9, 20, 23–24, 33–35, 37) | 2026-09-14 → **pending (10)** | — |
| R7 Vision amendment (answer 36) | 2026-09-14 → **pending (10)** | "remains to be prepared, reviewed and enacted" |
| whether rulings 43/46/49 of 2026-09-15 amend `STANDING_AUTHORITY.md` under §AMENDMENT — "his to rule" (`RULINGS_2026-09-15.md:6-8`) | 2026-09-15 → **pending (9)** | — |

**Exercised: 8 (all 0–1 days). Pending founder acts: 7.**

### 2.11 The order of work

**Reserving words.** `exchange/THE_HANDOFF.md:335-340` — "Do not re-derive the order. It is his … improving on a ruling is a disclosure, not a decision"; `session/STATE.toml:100-104`. **Exercised** (each same-day): 2026-09-02 (the program), 2026-09-03 (rulings 9, 11, 15, 18, 21, 22, 23, 26), 2026-09-08 (ruling 1), 2026-09-12 (rulings 9, 10, 11), 2026-09-13 (23, 25), 2026-09-15 (42, 49), 2026-09-23 ("ORDER NOW: restraint → records (09-23) → doctrine-min → amendment → P0 → stamp → item 1 → evidence → the thirteen-file cure"). **Pending: 1** — "have P0's owner land it, or say when" (`FOUNDER-DECISIONS-2026-09-24.md:38`).

### 2.12 The presumed-ruling door (ruling 33) — the record of the hand acting instead of asking

Nine entries: PR-1…PR-8 dated 2026-09-15 (on `main`, `exchange/PRESUMED_RULINGS.md`), PR-9 dated 2026-09-23 (off-tree, `RESUME-2026-09-23.md:169,176`: the records maker "declined a page ruling 50 owes when a refusal collides with a ruling"). **Overturned by him: 0.** One entry (PR-1) was "stronger than a presumed ruling": decided under his supervised one-time permission.

### 2.13 The page and the HOLD (§4.8b; charter §V "a P0 (page me)")

| exercise | asked → ruled (days) |
|---|---|
| the doctrine HOLD (both doors refused the fifteen-file landing) | 2026-09-13 → ruling 43, 2026-09-15 (2) → ruling 60, 2026-09-23 |
| the restraint HOLD (second refusal by the same door) | 2026-09-15 05:10 → "lift" ≈06:42 (0) |
| restraint's third banner refusal → "(a): one surgical repair" | 2026-09-15 → 2026-09-15 (0) |
| the page rule itself: ruling 50 ("method change replaces the page"), ruling 59 ("Park behind nothing") | 2026-09-15 (0); 2026-09-23 (0) |

*The record's own count, measured from a transcript outside the repository (`RULINGS_2026-09-15.md:201-203`): "of the nine times he was paged in this campaign, six were second refusals of a hand-maintained banner."* **Pending pages: 0.**

### 2.14 The seating act — the words a frightened person reads

**Reserving words.** `exchange/THE_HANDOFF.md:511-514` — "The words a frightened person will read are seated there by his hand"; `:523-527` — "If you need a sentence that does not exist, that is a fork for him, not a draft you may seat"; ruling 8 of 2026-09-02 — "I DRAFT, HE RATIFIES … nothing sends until he ratifies"; ruling 10 of 2026-09-12 — "Waits on my seating act". **Exercised:** the A45 sitting, 2026-08-20 ("READS ARE HIS", ten rulings); the sentences sheet staged 2026-08-29; the seating drafts and D-02 stems "RATIFIED AS v0 NOW" 2026-09-03 (ruling 5); item 14 "Waits on my seating act" 2026-09-12. **Pending: 1 — the seating act on the sentences sheet, asked 2026-09-02, open 22 days** (docket item 14 `waiting-on-founder`; item 16 blocked behind it).

### 2.15 Continuation, pause and park — his live command as the switch

**Reserving words.** ruling 5 of 2026-09-05; `exchange/checkpoint-2026-09-23/HANDOFF.md:5` — "Resume only on the founder's continuation instruction"; `fix_plan.md` tail — "Resume only on a new founder continuation instruction". **Exercised:** 2026-09-15 "Do not gate, merge, or touch the platform tree until I say go" → "based on these choices, we take the best course of action(s)" (same day; the hand's ruling-33 assumption at `RESUME-2026-09-15.md:387-392`); 2026-09-16 01:31 "PAUSED HERE at the founder's word"; 2026-09-23 the park request (Codex) and "LIMITS ARE BACK. NOW CONTINUE FROM THE LAST POINT AND LOOP TILL THE ENTIRITY OF TASK IS COMPLETED, THEN STOP" (the Claude Code hand); 2026-09-24 "his live instruction in this session to continue the build from c484288" (this branch's `Landing-Basis` trailers). **All ≤ 1 day. Pending: 0.**

### 2.16 Summary of the classes (counts, with their definitions above)

| class | exercises since 2026-07-31 | asked→ruled, typical | pending founder acts |
|---|---|---|---|
| 2.1 sealed edits | 10 | 0–3 days; grants left unspent 11 and 21 days | 3 |
| 2.2 checker changes / their merge | 5 | 0–10 days | 7 (+2 delegated, conditions unmet) |
| 2.3 branch protection / settings | 4 | 0–8 days | 0 |
| 2.4 freeze / stamp | 6 | 0–10 days | 1 (not due) |
| 2.5 never-open / vault | 2 | 0–1 day | 1 + accounting |
| 2.6 forks | 20 ruled | 0–2 days (11 for the letter/D1 forks) | 7 (+1 contingent) |
| 2.7 real persons / activation | 0 | — | all, none askable |
| 2.8 accounts / secrets / money | 8 | 0 days | 0 |
| 2.9 appointments | 5 | 0–11 days | 5 (wait on people) |
| 2.10 canon amendments | 8 | 0–1 day | 7 |
| 2.11 order of work | 7 sittings | 0 days | 1 |
| 2.12 presumed rulings | 9 | — | 0 overturned |
| 2.13 pages / HOLDs | 4 | 0–2 days | 0 |
| 2.14 seating act | 4 | open 22 days | 1 |
| 2.15 continuation | 5 | ≤1 day | 0 |

*Two patterns the numbers show, stated as measurement: (i) when a question is put to him in session it is ruled the same day in 71 of the 92 dated asks above (the rest within 11 days; the longest unanswered asks are those never put as a closed question — the seating act, the 4 s amendment, SECTION22); (ii) grants he gives are the slowest part of the cycle to be used — two sealed-edit grants are unspent 21 and 11 days, and the R1/R2 enactment he approved 2026-09-14 waits on his own authorship.*


---

## 3. OPEN FORKS AND UNANSWERED QUESTIONS — as of 2026-09-24

*"Days open" = calendar days from the date first asked to 2026-09-24. "Blocks" names the work the record itself says waits (family/workstream ids are `evidence/maps/workstreams-2026-09-24.md`'s). A "partial" answer is later founder text that settles some of the question; the residue is stated.*

### 3.1 The consolidated open list

| # | question / fork | first asked (where) | what it decides | what it blocks | days | later text |
|---|---|---|---|---|---|---|
| 1 | **Q13** — may the oracle's person-data scanner read the 43 never-open files (A narrow automated exception / B CI as oracle of record / C human-run oracle)? | 2026-09-14, "Q13 was submitted through AskUserTool … No answer has been received or assumed" (`exchange/decision-enactment-2026-09-14/README.md:357-362`); written up `exchange/FORK_Q13_2026-09-24.md` | whether any hand may run the complete oracle locally | "under the conservative reading, no hand can land anything until he rules" (`FORK_Q13:21`); every complete-oracle claim; `FOUNDER-DECISIONS-2026-09-24.md:107` "no landing, no pull request and no scan of the full tree until item 1 is ruled" | 10 | none. `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md:81` had lost its subject ("Recover its original question"); `workstreams` §(c) 2–3 and the fork's own correction re-establish it. *Note: the other hand's lineage has run the full scan on every gate since 2026-09-13 (`FORK_Q13:28-30` and §7 below), and its `check_landing.py` on `main` excludes the never-open paths by name unread (`RESUME-2026-09-23.md:238`).* |
| 2 | **P0's migration 0124 — when it lands** ("have P0's owner land it, or say when") | ordered 2026-09-13 (ruling 25) and 2026-09-15 (ruling 44); the timing put to him 2026-09-24 (`FOUNDER-DECISIONS-2026-09-24.md:31-38`) | the migration chain past 0123 | G-1's `0125`, the retention work's `0128`, "every migration after 0123" (F-3, G-1) | 11 since ruled; 0 as a question | the other hand's board: P0 R28 "→ a NEW maker" in preparation 2026-09-24 02:28 (`RESUME-2026-09-23.md:243`); its position in the order is stated two ways (§4.10) |
| 3 | **D10** — (a) enact the wording authority/guard v3 or (b) reword one refused sentence | answer 31, 2026-09-14 (approved; "The initial authority/guard change remains a founder-reserved enactment and merge"); the a/b question 2026-09-24 (`FOUNDER-DECISIONS:39-46`) | the console-sentence guard's authority | G-1's RED oracle; "six other packets' new console copy" (X-2, G-1, C-2, G-2, G-4, F-6) | 10 | none since 31 |
| 4 | **Run records vs the person-data guard** — (a) raw records stay on evidence branches / (b) digest-pinned exemption table (a checker change, his merge) / (c) structural exemption | 2026-09-24 (`FOUNDER-DECISIONS:48-60`; the values are in "95 of the 112 run records committed on the work branches") | whether rehearsal evidence can enter `main` unedited | landing any of the 95 records; "It matters as soon as item 1 is answered" | 0 | none |
| 5 | **The ratification-recovery question** — "approve bounded current replacement or retain individual founder dispositions" | 2026-09-19 (`exchange/BUILDOUT-CONTINUATION-2026-09-15.md:2577-2579`: "No answer has arrived at this record"); proposal `…/RATIFICATION-RECOVERY-DECISION.md` | how a quarantined human ratification is recovered | "recovery discharge in the ratification and retention work (M-6/M-7). Nothing on today's critical path depends on it" (`FOUNDER-DECISIONS:63-68`) | 5 | none (`BUILDOUT-CONTINUATION:2632`, `:2700`, `:2930`, `:3582` repeat "unanswered") |
| 6 | **R1/R2 enactment** — the contract addendum and standing-authority addendum approved "for enactment" | 2026-09-14 answer 30; packet `~/Work/libration-campaign/BUILDOUT-RESERVED-ACTS-2026-09-14.md:13-15`; patches in `exchange/decision-enactment-2026-09-14/` | whether answer 2's "bounded autonomous execution" is in force | "The broader execution grant still takes effect through the approved R1/R2 enactment" (`public-selections-preview.md:317-318`); X-1 | 10 | none; what is owed is his: "genuine founder-authored standing amendment" (+ pin re-seat under D-078) |
| 7 | **Q3/D11** grading/pin amendment and safeguard merge | 2026-09-14 answer 32 | the model-quality gates' enactment | M-8, model-quality qualification | 10 | none |
| 8 | **Q4** sealed-source enactment | 2026-09-14 answer 33 | the ratified minimization fragment entering the sealed prompt | M-series prompt/output recording; "No action on P0" | 10 | none |
| 9 | **Q5** twelve-clause qualification/attempt amendment's enactment | 2026-09-14 answer 34 | the served-model qualification law's enactment | M-2…M-5 beyond fictional scope; the Q5 safety consumer | 10 | none |
| 10 | **Q6** untimed design and control labels' enactment | 2026-09-14 answer 35 | the console design law | C-2, G-2, G-4 consumers | 10 | none |
| 11 | **Q7** the co-keeper seat/trigger Vision amendment — and the appointment | fork 2026-09-03 (ruling 26 item 1); direction 2026-09-14 (answers 26, 36) | the covenant's plural-hand trigger; a person | governance plurality; "Human redundancy remains unfilled" | 21 / 10 | answered in direction (seat "Libration Covenant Co-keeper"; trigger "the earlier of an additional keeper accepting the seat or authorization of non-fictional campus reports/member datasets"); the amendment and the appointment remain |
| 12 | **Q8** clause 10a reclassification's enactment | 2026-09-14 answer 37 | schema/authority for legacy holds | C-5 | 10 | none |
| 13 | **Answer 11's thresholds** — "present final confidence, candidate-gap and lone-candidate thresholds for founder ratification" | 2026-09-14 | the operating point | model gating | 10 | not yet askable: calibration first |
| 14 | **Q9 / answer 27 infrastructure** — accounts, billing, privileged setup, secret seating, immutable-retention acceptance, Gate A go | 2026-09-14 answers 27, 40 | when hosted resources exist | F-7, hosted release, real TSA | 10 | direction ruled (AWS ECS/Fargate later; "no purchase now"); the acts are future |
| 15 | **Answer 25's outside governance reader** — the person | 2026-09-03 (ruling 26 item 2); timing 2026-09-14 | who reads the audit trail before Gate A | Gate A | 21 | timing ruled; "The person's identity/availability is not supplied" |
| 16 | **Q10 pilot access** — a campus, CMMS (AiM/Brightly) and SSO access | 2026-09-03 ruling 10 ("NO CAMPUS OR DATE YET"); 2026-09-14 answer 39 | when integration qualification can be earned | C-6, real SSO, "the complete-integration claim"; the walking skeleton's AC-1..16 acceptance at field level | 21 | "simulations do not earn integration acceptance"; no campus selected |
| 17 | **Q11** independent hidden-evaluation custody (also ruling 24 of 2026-09-03: "where he holds it is his to choose") | 2026-09-14 (and 2026-09-03) | who holds the held-out twin corpus | qualification acceptance; "the fourteen known draft dispositions" are not blocked | 10 / 21 | deferred by him: "That will come in later" |
| 18 | **Q12** people, access, review windows, procurement | 2026-09-14 | staffing and access | human language review (answer 17), staffing, campus/vendor access | 10 | deferred by him |
| 19 | **The doctrine §4.8b HOLD** and its thirteen files | HOLD 2026-09-13 (`RESUME-2026-09-13.md:109-171`) | whether the retired door-identity rule leaves the loaders and adapters | the pair edit (doctrine-min); the 13 other files | answered | ruling 43 (2026-09-15: pair only, "The other thirteen keep it for now"); ruling 60 (2026-09-23: "Cure all 13") — **answered; execution pending** (neither landed) |
| 20 | **The seating act** on the sentences sheet (the ride-back questions, the reporter's disposition and appeal sentences) | 2026-09-02 ruling 8; `STATE.toml:333-335` | the words a member receives | docket items 14 and 16; the scenario harness's second stage; arcs 4b/4c/4d | 22 | ruling 5 of 2026-09-03 ratified the drafts as v0; ruling 10 of 2026-09-12 keeps item 14 "waiting-on-founder" |
| 21 | **The ARCHITECTURE 4 s → 6.0 s written amendment** | 2026-09-03 ruling 26 item 4; `STATE.toml:325-327` | canon agreeing with ratified code | nothing ("Verified still disagreeing") | 21 | none |
| 22 | **FORK_SECTION22** — §22's "the four files" against five sealed blocks (A re-seal / B leave / C establish the meaning) | 2026-09-05 (`exchange/FORK_SECTION22_2026-09-05.md`; `STATE.toml:365-366`) | a sentence in sealed canon | "Nothing waits on it" | 19 | none |
| 23 | **His facts** — the rider's tenant id and on-call name, Sitting ③'s date, the vault amendment, the master-mirror re-mirror, Book IV's ⌁ marks, the D-078 row | 2026-09-02 ruling 20; released 2026-09-03 ruling 12 (`STATE.toml:341-343`) | facts only he holds | nothing critical ("the lane proceeds without") | 22 | none |
| 24 | **D-15 / D-16 numbers** (the ambiguity sweep, the dead-letter ceiling and page target) | 2026-09-02 ruling 4; 2026-09-03 ruling 7 | provisional settings | nothing until a provider exists | 22 | "PROVISIONAL … until a provider's timeouts are known" |
| 25 | **Q14's widening** (A or B) — contingent | "Deliberately NOT asked; ruling 17 made it contingent" (`STATE.toml:349-351`) | whether the `degraded` grading widens | nothing until the pin is re-authored | — | returns "WITH THE COUNT of what would red" |
| 26 | **The letter forks** (`exchange/LETTER_FORKS_2026-09-03.md`): C1's four; the six presence forks; the shadow period; D1's three; F-C4-2…F-C4-12; F-H2…F-H11; the 14 held-out cases; the twin's custody | 2026-09-03 | each at its arc | "nothing lands before they are ruled" (ruling 15); docket items 13, 15 | 21 | partial: answers 3–4 (presence forks 5–10 in substance [inference]); 21–22 (C1 forks 1–4 in direction); 28 (the shadow period's acceptance, not its length); 18 (F-H6, F-H11); 20 (C4-9…C4-12); 8 (four CRITICAL admissions [inference: from the held-out class]); 26/36 (D1 items 1–2 in direction). Residue: F-H2…H5, H7…H10; F-C4-2…C4-8; the remaining held-out cases; the twin's custody (= Q11) |
| 27 | **Ruling 23's two subjects** — order of work (`RULINGS_2026-09-13.md:71`) vs "§4.6 and the stale ceremony" (`STANDING_AUTHORITY.md:167`) | 2026-09-15 (ruling 49: "a conflict already in the record and not resolved here") | which text ruling 23 is | nothing named | 9 | none |
| 28 | **Whether rulings 43, 46, 49 amend `STANDING_AUTHORITY.md`** under its §AMENDMENT | 2026-09-15 (`RULINGS_2026-09-15.md:6-8`: "whether that is an amendment under §AMENDMENT is his to rule") | the standing authority's text | nothing named | 9 | none |
| 29 | **The self-source-hole experiment** (`pull_request_target` / `workflow_run`) — "the founder decides when the experiment runs" | 2026-09-10 (`RULINGS_2026-09-08.md:365-374`) | whether the door's token minting moves to `main`'s workflow | "the first open item the buildout inherits" | 14 | ruling 12 of 2026-09-12 "largely dissolves" P59; the experiment itself unruled |
| 30 | **`pii-report-gap`** — adopt the class-and-cure rule, admit the two withheld reports under a second narrow pin, or accept the gap | 2026-09-05 (`STATE.toml:369-370`; ruling 8 of 2026-09-12: "to be ruled in the consolidation") | two withheld reports' entry | nothing named | 19 | ruling 6 of 2026-09-05 already adopted the class-and-cure rule for new documents; the two reports' fate unruled |
| 31 | **The consolidation inventory** (ruling 8 of 2026-09-12: "a read-only inventory for his rulings … no deletion precedes a ruling") | 2026-09-12 | what is merged or retired | the consolidation arcs | 12 | could-not-determine: no inventory found on either tree (`git grep -il 'consolidation inventory'` returned only the ruling) |
| 32 | **The environment blocker in his checkout** — this worktree's 268 files red the tree-walking person-data suites on every gate run from his checkout; "His act is the last thing between the records landing (and every later landing) and `main`" | 2026-09-24 01:15 IST (`~/Work/libration-campaign/RESUME-2026-09-23.md:234`) | whether any landing can gate on his checkout | the records landing (rulings 53–62), doctrine-min, the amendment, P0, the stamp, item 1, the evidence landing, the thirteen-file cure — the other hand's whole queue | 0 | none; see §7.1 — the worktree is this investigator's |
| 33 | **The never-open accounting** — two breaches (a printed manifest line; nine blobs hashed) and one wall slip (recursive greps), each "for the founder's accounting" | 2026-09-23 (`RESUME-2026-09-23.md:48,98,198`) | whether an accounting or ruling follows | nothing | 1 | none |
| 34 | **The `STANDING_AUTHORITY.md` mirror issue** — "has not yet been created" | 2026-09-13 (`:183-185`) | an admissible rule-36 source | nothing | 11 | could-not-determine whose act (the file does not say) |
| 35 | **Q1–Q8 of 2026-08-30** (`exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:56-136`: the open console reads; "MAY A HUMAN DECLARE A CARD RESOLVED?"; the fifth family; the lean; `u1.campus_relevant`; the shield's 100% home; D-117's consequence; the member surface) | 2026-08-30 | eight product questions | Q2's axis: "the last-mile hand remains under order to map that axis precisely and BUILD NOTHING on it" (`fix_plan.md:21425`) | 25 | could-not-determine: the 2026-09-02 rulings carried Q9–Q14 only; the questions file annotates a ruling only under Q10; no later ruling text names Q1–Q8 (`git grep` over `exchange/RULINGS_*.md`) |
| 36 | **`fix_plan.md` Queue items without a ruling marker in their own entry** — Q-24, Q-25, Q-27, Q-28, Q-31, Q-32, Q-34, Q-35, Q-36, Q-38 (raised 2026-08-07/08; `fix_plan.md:17405-17860`) | 2026-08-07/08 | ten product/policy questions parked under E19.5 | per entry | 47–48 | could-not-determine per item: the Fifth Council banner (`fix_plan.md:7125`, 2026-08-14) says "HIS WHOLE QUEUE DRAINED IN ONE SITTING", and Q-26/Q-29 carry "RULED before the wire gate", but the entries themselves were not annotated |
| 37 | **The re-freeze before the crucible pass** | ruling 1 of 2026-09-03; ruling 62 of 2026-09-23 ("Not now") | the freeze word | the crucible pass-opening (docket item 17) | — | not due |
| 38 | **The worker-latency structural cures** (folding the fence into the lock; narrowing the hold) — "Neither is proposed yet. If either becomes necessary … it comes to you as a fork" | 2026-09-24 (`FOUNDER-DECISIONS:69-83`) | a boundary reviews kept | M-4's latency floor | 0 | information, not yet a fork |

*Counted: 38 rows; of them 31 are open founder questions or acts (rows 1–18, 20–24, 26–34, 36 minus the answered row 19 and the not-yet-askable/contingent rows 13, 25, 37, 38), 1 answered-but-unexecuted (19), 3 could-not-determine (31, 35, 36), 3 not yet askable or contingent (13, 25, 37) and 1 informational (38). The workstream map's own founder-gated list (`evidence/maps/workstreams-2026-09-24.md:839-863`, 20 rows) is a strict subset of this table.*

### 3.2 `session/STATE.toml` — the instrument's stored founder-open list and docket (this tree)

**`[[founder_open]]`, ten tables (`STATE.toml:320-371`), each quoted by its `id` with the ruling it cites:** `d1-forks` (2026-09-03 ruling 26 items 1–2) · `architecture-amendment` (ruling 26 item 4) · `letter-forks` (rulings 15, 16, 17, 21, 24, 26) · `seating-act` (2026-09-02 ruling 8; 2026-09-03 ruling 5; "Ask; do not choose") · `d15-d16-numbers` (2026-09-03 ruling 7; 2026-09-02 ruling 4) · `his-facts` (2026-09-03 ruling 12; 2026-09-02 ruling 20) · `no-pilot` (2026-09-03 ruling 10) · `q14-widening` (2026-09-02 ruling 22, third residue) · `section22-count` (no ruling; the fork) · `pii-report-gap` (no ruling; "His call"). *All ten correspond to rows 11/15, 21, 26, 20, 24, 23, 16, 25, 22 and 30 above. The list was last edited for the stamp (docket item 0 marked done 2026-09-12) and does not carry anything asked after 2026-09-12 — Q11/Q12/Q13, R1/R2, D10, the recovery question, the environment blocker are absent from it.* `no-pilot` was in ruling 24 of 2026-09-13's kill list ("the `no-pilot` founder-open row"); it is still present in this tree's file [could-not-determine whether the restraint landing removed it on `main` — `session/STATE.toml` is not among restraint's landed paths per `NOTE-FOR-THE-OTHER-HAND-2026-09-23.md:9`].

**`[[docket]]`, nineteen items (`python3 tools/session.py docket`, run 2026-09-24):** "19 items = 2 blocked + 1 done + 15 ready + 1 waiting-on-founder; next = the first item in this order whose status is not 'done': f010a · 1 · F-010 (A)". The one `waiting-on-founder` item is 14 (`seating-v0`: "waits on: his seating act on the sentences sheet"); the two `blocked` are 16 (console lane, behind items 3 and 4b/14) and 17 (crucible acts 3–5, behind items 1–13). Item 8 (`sealed-workflow`) is `ready` — the delegated sealed edit of §2.1 that nobody has spent.

### 3.3 The other Claude Code hand's landing queue — the reserved act each item needs from him (per the coordinator's request)

*Source: `~/Work/libration-campaign/RESUME-2026-09-23.md:28-51` (THE BOARD, THE DONE-LIST), `:167` (ORDER NOW), `:169-170`, `:229-243`; `NOTE-FOR-THE-OTHER-HAND-2026-09-23.md`; the rulings named. State as of 2026-09-24 02:28 IST, the board's last entry.*

| queue item | what it edits | reserved act it needs from him | given? | what still stands between it and `main` |
|---|---|---|---|---|
| restraint | `evals/check_landing.py`, `tools/door.py`, `tools/session.py`, `scripts/land.sh`, `door.yml`, `START_HERE.md`, `THE_HANDOFF.md`, `RULINGS_2026-09-13.md`, tests | its merge (a checker change, ruling 27) | **delegated** by ruling 54 (2026-09-23) and **done**: merged by the hand 2026-09-24 00:59 as `187deac9` (`--rebase`, ruling 57) | nothing — landed and verified on `main` |
| the records landing (rulings 53–62 + PR-9) | `exchange/RULINGS_2026-09-23.md`, `exchange/PRESUMED_RULINGS.md` | none of his (a rulings record lands by the hand's ceremony, PR-2; the hand merges under ruling 27) | — | **his environment act**: this worktree in his checkout reds the gate (row 32); then gate, CI door, merge |
| doctrine-min | `AGENTS.md` (sealed), `CLAUDE.md` | his word for the sealed pair | **given**: ruling 21 of 2026-09-13, narrowed to the pair by ruling 43 of 2026-09-15 | the environment act; order after records; the hand's merge (non-checker, ruling 27; ruling 57 `--rebase`) |
| the amendment (rulings 50, 51, 52; check 4's redesign) | `evals/check_landing.py`, `door.yml`, `THE_HANDOFF.md` §4.6/§4.7/§4.8b, `tools/landing_texts.py`, tests | its merge (a checker change, "merged by him under ruling 27" — rulings 51 and 52) | **delegated** by ruling 54 with conditions: CI fully green including `the deterministic checker` and "the CI door RECORDS SAFE with no blocking ground", two local non-builder doors on the exact head, verification on `main` after; "no revert without his word" | the environment act; the records landing first (rule 36: its trailer names rulings 54 and 57); both local doors have signed R17f (`:242`); the gate; the CI door's verdict (a refusal or could-not-judge would return the merge to him under ruling 28) |
| the stamp (ruling 45's two edits; rule-34) | `crucible/boot.sh`, `crucible/BOOK_0_MANIFEST.md`, `THE_HANDOFF.md` §4.2, `test_crucible_boot.py` | its merge (it edits the bound `boot.sh`; ruling 54 names "the stamp") — **not** the freeze word: ruling 62 "Not now"; the drift is measured after it lands | **delegated** by ruling 54 | R13 in preparation (new maker, 02:28); order after P0; the environment act; a re-freeze, if the drift report calls for it, is his word (ruling 20; ruling 31) |
| P0 (`0124_a_shreddable_home_for_ai_prose.sql`; ruling 25) | `db/migrations/0124…`, `envelope.py`, `pipeline.py`, `runs.py`, five test modules, three carried door reports | none: a non-checker landing the hand merges (ruling 27; ruling 47 "autonomous on detection") | ruling 44 gives it `0124`; the 2026-09-24 "say when" is the other lineage's request | R28 in preparation; its three carried door reports may be refused by check 4 ("HOLD any refused line for my ruling" — the orchestrator's ruling, not the founder's); the environment act; its position: "amendment → P0 → stamp" (`:167`) vs "P0 … after the stamp" (`:36`) — §4.10 |
| item 1 (F-010 A) | `route/apply.py`, `walk.py`, `verification.py`, `pipeline.py`, three tests | none (generated under ruling 52 after the amendment; the hand merges) | — | P0 first; the amendment's generator |
| the evidence landing (PR-6; 117 reports) | `evidence/doors/` | the evidence rewrite (16-hex cut) | **given**: ruling 56 | after item 1 |
| the thirteen-file cure | the thirteen files still teaching the door-identity rule | permission to cure | **given**: ruling 60 | after the evidence landing |
| the required-check PATCH | branch protection | his own act (ruling 40; ruling 55) | **done** 2026-09-23 18:30:45 under his one-time exception | — |

*Net: of the nine queue items, the only founder act any of them still needs is the environment act of row 32 (plus a conditional return under ruling 28 and a conditional re-freeze word). Every other reserved act on this queue has been given or delegated.*


---

## 4. CONTRADICTIONS AND TENSIONS — where two records disagree, both texts quoted

### 4.1 The door identity as the substitute for his presence — retired by ruling, still taught by the loaders, and re-selected by him afterwards

- **The amendment (2026-09-08, ratified 09-09):** "A delegated, scheduled, or unattended session is the accountable hand **only when its landing carries an approving review posted by the door identity** … Absent that review, an unattended session stays report-only" (`exchange/RULINGS_2026-09-08.md:151-157`).
- **Its retirement (2026-09-12):** ruling 12 — "Retire the veto, keep the reader … A landing merges on a green suite plus a local checker's signature" (`exchange/RULINGS_2026-09-12.md:237-241`); ruling 13 — "This replaces the substitute named in ruling 5 of 2026-09-05 as amended 2026-09-08, which made the door's approving review the stand-in for his presence. That amendment's mechanism is retired with the veto; its principle is not" (`:269-273`). Ruling 21 of 2026-09-13: "fourteen live instruction files still teach that the door's approving review is what licenses an unattended landing, a rule ruling 13 retired" (`origin/main:exchange/RULINGS_2026-09-13.md:49-53`).
- **Still teaching the retired mechanism, on both trees:** `CLAUDE.md:96-98` and `AGENTS.md:99` — "a delegated, scheduled or unattended session is the accountable hand **only when its landing carries an approving review posted by the door identity `libration-door`**"; `session/STATE.toml:68-80` (`report_only = "… UNLESS its landing carries the approving review of the door identity libration-door"`); this tree's `START_HERE.md:105-107` and `exchange/THE_HANDOFF.md:53-56`, `:78-81`, `:1591-1592`, `:2285`.
- **Cured on `main` only:** `origin/main:START_HERE.md:117-137` — "**That mechanism is retired.** … So a delegated or unattended session declares `Landing-Basis: unattended · …` and names the checker that signed. A door's APPROVE is not a gate; a door's REFUSAL binds the hand that merges."
- **The other lineage's reading (2026-09-15 → 09-23):** `exchange/founder-rulings-followthrough-2026-09-15/README.md:93-94` — "No extra door-identity prerequisite is inferred against this direct ruling"; `exchange/checkpoint-2026-09-23/HANDOFF.md:40` — "Do not add an extra door-identity prerequisite against that later direct ruling"; `AUTHORITY-AND-STATE-REVIEW.md:13`.
- **Yet the founder's own later selection re-states it:** answer 2 of 2026-09-14 — "… no actual refusal, and **the required independent door identity for unattended landings**" (`public-selections-preview.md:42`); the R2 candidate clarification he approved for enactment in answer 30 — "Delegated or unattended landings retain the required independent `libration-door` approval identity" (`BUILDOUT-RESERVED-ACTS-2026-09-14.md:46`); `session/HANDOFF_LOG.md:982` (2026-09-14) — "an unattended continuation remains report-only absent the required independent door identity"; `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md:63` — "the independent `libration-door` condition for delegated/unattended landings".
- **Net:** two days after retiring the mechanism he selected an option text that requires it, and that text is one of the two addenda he approved for enactment. Which is law for an unattended landing is decided today by `evals/check_landing.py` on `main` (`unattended` requires no review), by `START_HERE.md` on `main`, and by ruling 61 of 2026-09-23 ("rulings 27/28 govern merges, 13/19 state the basis") — against the loaders every harness reads first.

### 4.2 Ruling 23 of 2026-09-13 has two subjects

`exchange/STANDING_AUTHORITY.md:167` — "**23** §4.6 and the stale ceremony, cured in the doctrine landing." `origin/main:exchange/RULINGS_2026-09-13.md:71-76` — "## 23. THE ORDER OF WORK — RULED: THE RESTRAINT, THE DOCTRINE, THE P0, THEN ITEM 1". Named and left open by ruling 49: "the standing authority's own list of the session rulings … gives 23 a different subject, a conflict already in the record and not resolved here" (`RULINGS_2026-09-15.md:178-181`). *Both files are on `main`; the standing authority "committed by his own hand" carries the version the 09-13 file contradicts.*

### 4.3 "Never opens … the vault" against "the vault is readable in full"

- Ruling 20 (2026-09-13, PERMANENT): "The hand never: … opens the never-open set **or the vault**" (`exchange/STANDING_AUTHORITY.md:83-84`; `origin/main:RULINGS_2026-09-13.md:36`).
- D-053 (2026-07-28, "the founder's, final"): "**The ENTIRE vault is readable** for his Codex session's initiate and work. Two walls remain … (1) vault writes never; (2) the reproduction wall" (`DECISIONS.md:2518-2525`); `CLAUDE.md:146-149` LAW 1 — "The vault is READABLE in full (founder ruling, D-053 — maximal knowledge)"; `exchange/THE_HANDOFF.md:548-549` — "The vault at `~/Work/Libration Docs` is readable in full and never writable"; `CLAUDE.md` INITIATE step 2 orders vault files read.
- A third text sits between them: the charter, `CAMPAIGN_CONTRACT.md:30-32` — "The vault … is read-only, forever; hold-close … **NEVER enters an agent prompt or reading list**" and `:180` — "hold-close never enters an agent prompt" — seated 2026-07-31, three days after D-053 admitted hold-close to the reading list.
- **Net:** three founder-attributed texts give three widths (never open / read-only but hold-close never in a reading list / readable in full). No text says which supersedes; `STANDING_AUTHORITY.md:88-93` says of ruling 20 "If it differs from what he said, his memory governs and this text is wrong."

### 4.4 The scope of the sealed-pair edit moved three times in ten days

Ruling 21 (2026-09-13): "One landing, all fourteen, on your word for the sealed pair" → ruling 43 (2026-09-15): "Sealed pair only, under ruling 21 … The other thirteen keep it for now … This narrows ruling 21's grant of fourteen to two; it does not widen it" → ruling 60 (2026-09-23): "Cure all 13 … ruling 43's 'for now' ends". Each is disclosed as narrowing or ending the last; none has landed (§2.1).

### 4.5 Numbering collisions in the citation system

- **Ruling numbers 19–26 name three different sets:** `exchange/RULINGS_2026-09-02.md` (19 HELP-records-a-card … 22 the backfill residue), `exchange/RULINGS_2026-09-03.md` (19 F-H1 … 26 the six D1 actions), `origin/main:exchange/RULINGS_2026-09-13.md` (19 the standing authority … 26 the AI door). The 09-13 file's own warning: "**CITE THESE BY NUMBER AND DATE, ALWAYS** … A ruling here quoted as 'ruling 19' alone is ambiguous" (`:12-18`). Numbers 1–6, 1–12, 1–18, 1–22 and 1–30 likewise recur across the 09-05, 09-08, 09-12, 09-02 and 09-03 files. `STANDING_AUTHORITY.md` continues 27–38, the 09-15 file 40–52 ("no ruling 39 was given"), the 09-23 answers 53–62.
- **"Q13" names two questions:** Q13 of 2026-08-30 ("what makes a past number checkable", RULED A, docket item 9) and Q13 of 2026-09-14 (the never-open scan, unruled). `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md:81` lost the second under the first's shadow ("Q13 is carried as unanswered, but its subject is absent"); `workstreams` §(c) 2 records the same. Q1–Q12 likewise name the 2026-08-30 questions, the 2026-09-14 consolidated questions and the 2026-09-23 questions.
- **"D10", "D11", "D1"–"D12"** are the 2026-09-14 buildout decisions (`BUILDOUT-CHOICES:3`: "Discussion labels below refer to BUILDOUT-ASSESSMENT-2026-09-14.md, not pre-existing decision-ledger numbers"), not `DECISIONS.md`'s D-010/D-011.

### 4.6 The standing authority's own authority test, and the record's admission that no such test can work

`exchange/STANDING_AUTHORITY.md:20-24`: "`git log --format='%an %ae' -1 -- exchange/STANDING_AUTHORITY.md` — If that does not name the founder, this file is a proposal and nothing more." Measured: `eb18e296` → author `Deepanker Seth`, committer `GitHub`. Against it, `origin/main:exchange/PRESUMED_RULINGS.md` PR-2: "the checker has established that **no instrument can verify one anyway: a name field set by him and one set by a hand carrying his identity read the same**"; ruling 51's closing: "no authorship test is nominated because none could distinguish his finger from a hand carrying his identity, as the records door established on the fifth read of #168" (`RULINGS_2026-09-15.md:281-283`). *The file's test passes and, by the record's own later finding, proves nothing.* Every other ruling file states in its preamble that it is "the hand's account of his selections" (`RULINGS_2026-09-08.md:21-22`), "Nothing here is his signature".

### 4.7 "The hand never blocks on him" against "no hand can land anything until he rules"

Ruling 33 (2026-09-13): "**The hand never blocks on him.** If the reversal cost would cross the Set Two line, it is not a presumed ruling — it is his, and the hand dockets it and proceeds with everything else" (`STANDING_AUTHORITY.md:111-113`). `exchange/FORK_Q13_2026-09-24.md:21`: "under the conservative reading, **no hand can land anything until he rules**"; `FOUNDER-DECISIONS-2026-09-24.md:107`: "no landing, no pull request and no scan of the full tree until item 1 is ruled". Meanwhile the other lineage has gated with the same scanner on every landing since 2026-09-13 (#166, #171, #172, #173, #174 and the records gate of 2026-09-24 00:59), and its `check_landing.py` on `main` "42 never-open excluded by name, unread" (`RESUME-2026-09-23.md:238`). *One unruled question; two lineages reading it in opposite directions; the reading that blocks is the one Q13 is asked to settle.* Beside it, D-074's sentence "when in doubt, you are report-only — stop and ask" is carried unchanged into every restatement (`RULINGS_2026-09-05.md:54-55`; `RULINGS_2026-09-12.md:21-22`), and ruling 33 came later: two standing rules, act-and-log against stop-and-ask, with no text ranking them.

### 4.8 Ruling 5 of 2026-09-03 against ruling 10 of 2026-09-12 (resolved by him)

"RATIFIED AS v0 NOW … Unblocks 4b, 4c, 4d, the reporter's return, and D-02" (`RULINGS_2026-09-03.md:10`) against "Waits on my seating act … item 14 stays waiting-on-founder" (`RULINGS_2026-09-12.md:199-205`). Recorded as AMBIGUITY A1 (`session/STATE.toml:233-241`) and resolved by him toward waiting. Listed because it is the one place the record shows him ruling twice on one act in opposite directions nine days apart.

### 4.9 `FORKS.md` says "Open forks: 0"

`FORKS.md:11` — "**Open forks: 0** · Ruled: 14". Its preface: "Anything that truly requires the founder's taste or judgment lands here the moment it appears" (`:3-4`). Open forks live instead in `exchange/FORK_SECTION22_2026-09-05.md`, `exchange/FORK_Q13_2026-09-24.md`, `session/STATE.toml` `[[founder_open]]` and `exchange/LETTER_FORKS_2026-09-03.md`; F-012's own text confesses the pattern: "not ledgered until 2026-09-12, against `START_HERE.md`'s own rule that a collision with a ruling is written here" (`FORKS.md:597`).

### 4.10 The landing order is stated two ways on one board

`RESUME-2026-09-23.md:167` — "ORDER NOW: restraint → records (09-23) → doctrine-min → amendment → **P0 → stamp** → item 1 → evidence → the thirteen-file cure"; `:36` (THE BOARD) — "P0 | fully doored R24, instrument signed | **after the stamp**". Earlier orders he ruled: 09-13 "The restraint, then the doctrine, then item 1" with "the P0 lands before item 1"; the hand's 09-15 order "P0 → item 1 → restraint (his merge) → doctrine-min (mine) → stamp" (`RESUME-2026-09-15.md:250`); ruling 49 decoupled the order from his merge. The other lineage's `FOUNDER-DECISIONS-2026-09-24.md:38` asks him to "have P0's owner land it, or say when".

### 4.11 The ceremony's own text still counts ten checks and requires the door's APPROVE

`exchange/THE_HANDOFF.md` §4.5 (both trees, `:1096-1102`) — "**All ten runs must read `completed|success`** … `the door (libration-door)`"; §4.6 condition 3 (`:1113-1124`) — "every review present is by the GitHub App `libration-door` … and the door's most recent review is an `APPROVE`". Against: ruling 12 (reviews 0); ruling 28 ("A checker that cannot judge … does not block"); `RESUME-2026-09-23.md:228` — "11/11 checks pass" (the deterministic checker added 2026-09-23). Rule 35 of the standing authority names exactly this: "No rule states a count that must be re-derived as the system changes … §4.6's 'ten' was falsified by the landing that added an eleventh". The amendment landing (unlanded) carries §4.6's cure.

### 4.12 The charter's leash against the measured practice

`CAMPAIGN_CONTRACT.md:184-186` — "**Don't stop for permission mid-phase.** You have my blessing to run for hours, days, weeks … My attention is spent at forks and gates, nowhere else (E17.1)"; the 2026-09-09 instruction — "Don't ask me for permission every time" (`RULINGS_2026-09-08.md:26-29`). Against the measured record: 22 rulings on 09-02, 30 on 09-03, 6 on 09-05, 11 on 09-08/10, 18 on 09-12, 8 on 09-13, 39 answers on 09-14, 13 on 09-15, 10 on 09-23, 7 items put on 09-24; and ruling 50's own measurement: "of the nine times he was paged in this campaign, six were second refusals of a hand-maintained banner" (`RULINGS_2026-09-15.md:201-203`) — pages spent on prose, not on forks or gates.

### 4.13 Answer 2's reserved list and ruling 20's never-ask list do not match

Answer 2 (2026-09-14): "Reserved: sealed amendments, checker-change merges, consequential policy conflicts, real-person/data crossings, activation, freeze/stamp, repository settings, and **all four parked packages**." Ruling 20 (2026-09-13): the nine classes of §1.8, which add the never-open set and the vault, ruling a fork, deleting or rewriting history, and the push/merge forms, and omit "consequential policy conflicts" and the packages. Neither cites the other. "All four parked packages" (`build/{p0,item1,restraint,doctrine}`) were reserved for one hand on 09-14 while being the other hand's live work — restraint among them landed on `main` on 2026-09-24 under ruling 54.

### 4.14 LAW 3's mechanical proof against the evidence directory's law

`CLAUDE.md:158-163` (LAW 3): "Write ONLY under `exchange/` (create it). Proof is mechanical: post-session `git status` shows additions under `exchange/` and nothing else." Against: ruling 3 of 2026-09-05 (evidence belongs under `evidence/`); `START_HERE.md:121-130` — "`evidence/makers/` … holds what the agent that **did** a piece of work wrote as it went … `evidence/doors/` holds what an agent that **verified** work wrote"; and this session's own state: `git status` shows `evidence/maps/*` (this file among them) written by report-only investigators. *The law's proof sentence is falsified by the directory the same law's sibling ruling created.*

### 4.15 Two stale-state statements a resuming hand would act on

- `exchange/THE_HANDOFF.md:542-544` (both trees): "Migrations `0001`–`0123` are immutable … A new migration is lawful; **the next number is 0124**" — reserved to P0 by ruling 44; a hand following §2.3 would collide.
- `exchange/STANDING_AUTHORITY.md:95-98` (ruling 31): "`bash crucible/boot.sh --verify` refuses with **five files adrift**" against `RESUME-2026-09-13.md:277-279`: "ruling 31's 'five files adrift' where `--verify` names **six**" — one of the five constitutional items in the walled `build/audit/overnight-forks.md`, unruled.
- `RESUME-2026-09-19.md:26` ("branch protection on `main` | … an approving review required") against the same file's `:228` ("required approving-review count on `main` is 0") and `RESUME-2026-09-23.md:18` ("reviews 0") — the 09-19 board disagrees with itself; could-not-determine without network.

---

## 5. GRANTS ALREADY IN FORCE — what the hands may do without him, per the record

*Each grant is quoted with its source and its stated limit, so a proposal does not re-ask for it. "Standing" = no expiry named; "one-time" = spent or spendable once.*

| grant | operative words | limit the same text states | source |
|---|---|---|---|
| **The accountable hand by presence** (standing) | "Any harness he is personally driving may edit canon under his word and land through the ceremony" | "anything delegated, scheduled, or unattended stays report-only … when in doubt, you are report-only — stop and ask" | ruling 5 of 2026-09-05 (`RULINGS_2026-09-05.md:50-55`); `CLAUDE.md:75-92`; `THE_HANDOFF.md:38-91` |
| **Unattended landings** (standing) | "I land without asking when all three hold: the oracle is green, a checker that did not build it signed, and the landing declares its basis. That covers correcting a false or stale statement in the record, curing a defect a checker found, and small mechanical fixes" | "It does not cover anything in the never-ask list"; a sealed path "may move under `founder`, never under `unattended`" | ruling 19 of 2026-09-13; `origin/main:THE_HANDOFF.md` §4.7 fact 8; `evals/check_landing.py:238-241` |
| **The merge** (standing) | "The hand runs `gh pr merge --squash --delete-branch` when the oracle is green, the basis is declared and retrievable, no checker that actually judged has refused, and at least two checkers that built none of it have signed" | "Never `--admin`, never `--auto`, never a force-push, never a direct push to `main`. EXCEPT: any landing that adds or changes a checker is merged by him"; method for single-commit landings now `--rebase` (ruling 57) | ruling 27 (`STANDING_AUTHORITY.md:51-59`); ruling 57 of 2026-09-23 |
| **A could-not-judge does not block** (standing) | "A checker that cannot judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed" | "A checker that does judge and refuses always blocks, with no override below him … a could-not-judge may never be written as an approval" | ruling 28 (`:61-66`) |
| **Act and log a presumed ruling** (standing) | "The hand acts under a written assumption and records it in `exchange/PRESUMED_RULINGS.md` … It has force until he overturns it. The hand never blocks on him" | "If the reversal cost would cross the Set Two line, it is not a presumed ruling — it is his" | ruling 33 (`:107-113`); nine entries so far |
| **A rule is not its own precondition** (SILENT) | "A change whose sole purpose is to cure, amend, or retire rule R is exempt from R" | "must say so in its commit message, and must carry a deterministic checker verifying it touches nothing beyond R" | rule 34 (`:123-126`) |
| **Routine maintenance** (HAND) | "Operations changing no tracked file, no ref, and no object any ref reaches are the hand's; `git gc` among them" | — | rule 30 (`:75-76`) |
| **Codex merges its own** (standing) | "Codex merges its own, under ruling 27's conditions" | "Checker-changing landings stay his regardless of hand" | ruling 46 of 2026-09-15 |
| **Gating on detection** (standing) | "The hand gates when the eight checks in `RESUME-2026-09-15.md` pass, never while an oracle runs, and leaves a one-line note at each merge where the other hand will read it" | never while an oracle runs | ruling 47 |
| **Disjoint landings ahead of restraint** (standing) | "Yes, disjoint + local checker" | "A landing that shares a path with restraint still waits" | ruling 49 |
| **No page for a repeated banner refusal** (standing) | "At the second refusal of one banner the hand may not resend hand-edited text. It regenerates … A third refusal parks the landing behind the ceremony amendment; it does not page him" → "Park behind nothing" | "A page is owed only when a refusal collides with a ruling" | ruling 50 (`RULINGS_2026-09-15.md:196-214`); ruling 59 of 2026-09-23 |
| **Running the reserved landings' windows and gates; merging three checker landings** (one-time set) | "I run them now"; "Delegate all three" (restraint, the amendment, the stamp) | "ONLY when CI is fully green …, the CI door RECORDS SAFE with no blocking ground, at least two local doors that built none of it signed that exact head, and the hand verifies on main afterwards; a failed verification comes to him; no revert without his word" | rulings 53–54 of 2026-09-23 (`RESUME-2026-09-23.md:156-157`) |
| **The evidence rewrite; the thirteen-file cure** (one-time each) | "All 117, abbreviated" (16-hex cut "under a header stating the transformation"); "Cure all 13" | — | rulings 56, 60 of 2026-09-23 |
| **Post-hoc review; the veto retired** (standing) | "You review merged landings after the fact rather than before"; "If the door refused or could not judge, I merge and disclose it to you by name with its reason" | — | rulings 12–13 of 2026-09-12 |
| **The banner's shape** (standing) | "A landing's banner states what changed and points at the checkers' reports. It stops narrating its own history" | "Every number that remains must come with the command that produces it" | ruling 14 of 2026-09-12 |
| **Repository variables; the App's key by path** (standing) | `DOOR_MODEL`/`DOOR_EFFORT` "re-pointed by the hand when a more capable model ships"; "my blessing and my permission to use the new key for every use you need it for" | "find it by name, pass it by path, never open it, never print it"; no model may be pinned | rulings 7, 11 of 2026-09-08 |
| **Discretion** (standing) | "Don't ask me for permission every time. I'm granting you permission to use your highest discretion and go with the recommended route"; "PROCEED AUTONOMOUSLY ON THESE RULINGS" | "It is not a grant to edit a sealed file" | 2026-09-09 (`RULINGS_2026-09-08.md:26-32`); ruling 14 of 2026-09-03 |
| **Full autonomy posture** (standing) | `-s danger-full-access -a never` for a session he drives | "the campaign's own refusals are the only boundary between this work and his machine" | ruling 2 of 2026-09-05 |
| **The sealed-workflow change** (one-time, **unspent**) | "THE LOOP LANDS IT, RATIFIED IN THE COMMIT … the commit message carries 'ratified by the founder, 2026-09-03'" | "one delegation for one change … not a precedent" | ruling 6 of 2026-09-03; `THE_HANDOFF.md:490-507` |
| **The sealed pair edit** (one-time, **unspent**) | "on your word for the sealed pair" → "Sealed pair only, under ruling 21" | the two files only; "no generator lands" | rulings 21 (09-13), 43 (09-15) |
| **The seating drafts as v0** (standing, partial) | "RATIFIED AS v0 NOW; HE EDITS LATER BY STRIKE-AND-AMEND … nothing sends before a provider" | item 14 still "Waits on my seating act" (ruling 10 of 09-12) | ruling 5 of 2026-09-03 |
| **The vault, readable in full** (standing) | "The ENTIRE vault is readable"; LAW 1 | "vault writes never"; the reproduction wall (LAW 2); collides with ruling 20's wording (§4.3) | D-053; `CLAUDE.md:146-157` |
| **Taste-class forks proceed** (standing, D-046) | "taste-class auto-proceeds on the first recommendation with a mandatory review flag"; "covenant/canon/safety forks BLOCK at their decide-by gate" | the class test is the hand's to apply | D-046 item 7 (`DECISIONS.md:2175-2178`) |
| **P0 cures never wait** (standing, D-046) | "any future P0 fires an immediate push notification; the cure never waits on his availability" | — | D-046 item 4 (`:2158-2160`) |
| **The campaign's leash** (standing) | "Don't stop for permission mid-phase … run for hours, days, weeks"; "You are encouraged — not merely permitted — to run multiple agents"; T0–T1 "fully autonomous", T2 "autonomous within pre-authorized classes" | "Do stop, immediately, for: a cliff · a P0 · an evidence-vs-canon collision or genuine fork · any taste call …"; unclassed T3 queues | `CAMPAIGN_CONTRACT.md:58-63, 182-187`; `3_Engineering.md:565` (E16.4), `:607` (E19.6) |
| **Spec-bound delegates** (standing) | "a builder may make in-scope engineering judgments within a written spec, provided every judgment is disclosed in its report and every output passes a door before commit" | "Zero-ambiguity-mechanical remains the standard for undoored work" | `3_Engineering.md:681-685` (§21 pilot topology, seated on his 2026-08-11 rulings) |
| **Ordinary regression tests ride ordinary merges** (standing) | "Ordinary product regression tests that preserve those rules may travel with an independently reviewed feature/cure and merge under the approved autonomous authority" | "gate/reviewer machinery, acceptance rules or thresholds, required-check selection, and anything weakening or replacing a safeguard" stay reserved; "Sealed files remain reserved regardless" | answer 29 (2026-09-14) |
| **Bounded autonomous execution** (approved, conditional) | "sustained implementation and ordinary feature/cure merges for the chosen scope" | reserved list of §4.13; "The question expressly places execution after the decision session"; read by both lineages as taking effect through R1/R2's enactment (`public-selections-preview.md:317-318`; `AUTHORITY-AND-STATE-REVIEW.md:9-11`) — **not yet in force by the record's own reading** | answer 2; answer 30 |
| **Bounded interface-copy delegation, W1–W6** (approved, conditional) | "Approve bounded delegation and W1–W6" | "The initial authority/guard change remains a founder-reserved enactment and merge; later routine catalog entries may accompany ordinary features only under its enacted fixed boundary" — **not in force until D10 is enacted** | answer 31 |
| **Keeper delegation** (approved, conditional) | "A named keeper may ratify non-authoritative annotations/editorial labels that change no routing, recipients, outward instructions, privacy or thresholds" | "Naming/staffing the keeper remains a separate dependency" — no keeper named | answer 21 |
| **What evidence lands** (standing) | ruling 3 of 2026-09-05 moved evidence into the repository; ruling 18 of 2026-09-12: "A report lands when it refuses, discloses a defect, or settles a question a later hand must retrieve" | "Routine clean reports stay in the campaign directory" | `RULINGS_2026-09-05.md:30-35`; `RULINGS_2026-09-12.md:329-339` |
| **The escalation queue as the mechanism** (standing) | "write the fork to `FORKS.md` or `exchange/` with its options, a first and a second recommendation, and the reasoning bare; continue every unblocked thing; and end the turn saying what waits on him"; E19.5 — "all parallel safe work continues; the founder drains the queue asynchronously" | "Acting on a parked item before resolution is a campaign P0" | `THE_HANDOFF.md:1544-1551`; `3_Engineering.md:603` |
| **Supervised one-time grants already spent** | 2026-09-15 ≈06:48: items 3, 4, 5 "under my name while I am supervising and watching … I give ruling 27 permission for these three tasks"; 2026-09-23 18:30: "special permission and my blessing to run the command under my watch this one time" | each spent; "ruling 20 stands for everything else" | `RESUME-2026-09-15.md:17-24`; `RESUME-2026-09-23.md:170` |


---

## 6. HOW RESERVATIONS HAVE BEEN INVOKED IN PRACTICE

### 6.1 The phrase tally — matching defined

**Instrument:** `git grep -I -i -c -P <pattern> -- <scope>` over the tracked files of this worktree, with the walls excluded by pathspec (`:!sheets`, `:!exchange/founder-lane`, `:!exchange/sealed-lane`, `:!*DOSSIER*`, `:!crucible/ANSWERS*`, `:!*.env`) and, to keep the count to prose, `:!*.json :!*.txt :!*.tar.gz :!*.json.gz`. "files" = files with ≥1 matching line; "lines" = matching lines (a line with two hits counts once). Case-insensitive; PCRE word boundaries. *A first run used `\b` under git's default ERE and silently returned zero for three patterns; it was discarded and re-run under `-P` — recorded here because a zero from a wrong instrument is the class of error this campaign's doctrine names.*

| pattern (PCRE) | class it marks | `exchange/` files / lines | `evidence/` | `session/` | `fix_plan.md` | `DECISIONS.md` | `FORKS.md` |
|---|---|---|---|---|---|---|---|
| `stop and ask` | role doubt (D-074) | 4 / 5 | 9 / 21 | 7 / 9 | 1 / 3 | 1 / 1 | 0 |
| `fork for (him\|the founder)` | forks (LAW / ruling 20) | 64 / 66 | 13 / 16 | 2 / 2 | 1 / 1 | 0 | 0 |
| `\breserved\b` | reserved enactments (answers 2, 29–37) | 1,547 / 2,739 | 13 / 50 | 1 / 7 | 1 / 6 | 1 / 9 | 0 |
| `founder[- ](reserved\|only)` | same, explicit | 300 / 340 | 7 / 15 | 1 / 2 | 1 / 1 | 1 / 3 | 0 |
| `\bhis word\b` | sealed edits, the stamp, canon | 363 / 474 | 37 / 85 | 3 / 5 | 1 / 38 | 1 / 2 | 1 / 2 |
| `his to (rule\|lift\|move\|choose\|supply)\|his alone\|founder's alone` | reservations named as his | 368 / 414 | 6 / 15 | 2 / 3 | 1 / 4 | 0 | 1 / 2 |
| `never-ask\|never does these without him` | ruling 20 | 54 / 57 | 0 | 0 | 1 / 2 | 0 | 0 |
| `waits? on (the founder\|him\|his)` | the docket's founder-waits | 5 / 14 | 20 / 35 | 8 / 11 | 1 / 4 | 1 / 1 | 0 |
| `\bunanswered\b` | Q11/Q12/Q13, the recovery question | 728 / 1,311 | 8 / 19 | 1 / 2 | 1 / 2 | 0 | 0 |
| `No answer has (arrived\|been received)` | the two literal "no answer" records | 1 / 1 | 1 / 1 | 0 | 0 | 0 | 0 |
| `page (the founder\|him)\|paged (the founder\|him)` | §4.8b pages | 1 / 2 | 3 / 4 | 1 / 1 | 0 | 1 / 1 | 0 |

**What the big numbers are.** The `exchange/` counts for `reserved` (2,739 lines) and `unanswered` (1,311 lines) are dominated by one lineage's ledgers and candidate patches repeating a boilerplate closing sentence per entry: the top files are `exchange/decision-enactment-2026-09-14/01-publication-candidate.patch` (72), `exchange/BUILDOUT-CONTINUATION-2026-09-15.md` (71 `reserved`, 21 `unanswered`), `exchange/decision-enactment-2026-09-14/README.md` (69 / 18), and nine `candidate.patch` files at 9 each. They measure how often the sentence "Q11/Q12 remain deferred, Q13 unanswered, reserved enactments remain reserved" was re-typed (once per turn entry), not how many times a hand stopped. The `his word` hits cluster in the 2026-09-03 memos (`D1_EVIDENCE` 9, `HONESTY_AT_THE_FRONTIER` 7) and the door reports (`banner-door-letter-records.md` 15, `records-door-115.md` 8) — quotations of his rulings, not stops. Dates: `exchange/` hits span 2026-08-30 (`QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md`) → 2026-09-24 (`FORK_Q13`, `FOUNDER-DECISIONS`); `evidence/` 2026-09-05 (the first door reports) → 2026-09-24 (`evidence/maps/`); `session/HANDOFF_LOG.md` 2026-09-07 → 2026-09-23; `fix_plan.md` 2026-08-05 → 2026-09-23.

### 6.2 The stop events themselves — enumerated, grouped by class

*Definition: a **stop event** is a dated record in which a hand states that it will not proceed on named work until a founder act, or in which the founder's act is recorded as the thing the work waited on. One event per question per date; a question re-asked on a later date is a new event only if the record says work stopped again. 34 events, 2026-08-30 → 2026-09-24, from the files read.*

| class | events (date · record · what it parked) | earliest → latest |
|---|---|---|
| **forks / collisions** (13) | 09-01 F-007 "stuck, on purpose, until you rule" — arc 1's card (`FORKS.md:287-296`) · 09-02 F-008 — arc 3 (`:356-365`) · 09-02 F-009 — arc 4b "waits on this and on the seating act" (`:418-425`) · 09-02 F-010 — arc 4a's card (`:477-491`) · 09-02 F-011 — arc 5 (`:556-563`) · 09-05 A1/A2 "Ask; do not choose" — items 14–16 (`STATE.toml:233-256`) · 09-10 F-012/013/014 "his forks and are not fixed here" — the loaders, gstack, the report-only mechanism (`HANDOFF_LOG.md:344-348`) · 09-13 the stamp clause and the shred default (`RESUME-2026-09-13.md:274-276`) · 09-14 Q13 — every landing (Codex lineage) · 09-15 the `rubric()` fork — decided under his supervised grant · 09-19 the recovery question — M-6/M-7 discharge · 09-24 `FOUNDER-DECISIONS` — "no landing … until item 1 is ruled" · 09-24 run records (a)/(b)/(c) | 2026-09-01 → 2026-09-24 |
| **sealed / canon** (3) | 09-05 FORK_SECTION22 — parks nothing · 09-05 `pii-report-gap` — two reports withheld (`STATE.toml:369-370`) · 09-03 ruling 26 item 4 — the 4 s sentence, owed, parks nothing | 2026-09-03 → 2026-09-05 |
| **HOLD / page** (3) | 09-13 the doctrine HOLD — the doctrine landing · 09-15 the restraint HOLD — restraint, ≈1.5 h, "lift" · 09-15 the third banner refusal — "(a)" the same day | 2026-09-13 → 2026-09-15 |
| **merges / settings** (5) | 09-13 "Merge restraint … The only reserved action" (`RESUME-2026-09-13.md:273`) · 09-15 "STILL THE FOUNDER'S": commit the rulings file, merge restraint, PATCH (`RESUME-2026-09-15.md:372-379`) · 09-19 the founder's queue, four acts (`RESUME-2026-09-19.md:213-220`) · 09-23 18:12 "The loop is stopped until he answers" (`RESUME-2026-09-23.md:101`) → 18:20 · 09-24 00:28 "IF ATTEMPT 2 ALSO CANNOT JUDGE: it goes to him" | 2026-09-13 → 2026-09-24 |
| **freeze / stamp** (1, restated four times) | 09-07 "The stamp, on his word … and it is his" (`HANDOFF_LOG.md:33-34`; restated 09-08 `:70`, 09-11 `:344-345`, `:384-385`) — docket item 0 → the word 09-12 | 2026-09-07 → 2026-09-12 |
| **secrets** (2) | 09-09 #140 "silent until the founder's three repository secrets exist" (`HANDOFF_LOG.md:85-89`) · 09-10 "The founder's two steps — the subscription token as a secret, the rotated App key re-set" (`:192-194`) | 2026-09-09 → 2026-09-10 |
| **seating** (1, standing) | 09-02 → docket item 14 `waiting-on-founder` since 09-05; arc 4b and item 16 behind it | 2026-09-02 → open |
| **continuation / park** (5) | 09-14 07:23 Codex "an explicit local stop at an unanswered founder decision" (`HANDOFF_LOG.md:960`) → continued 10:22 · 09-15 "Do not gate, merge, or touch the platform tree until I say go" (`RESUME-2026-09-15.md:388`) · 09-16 01:31 "PAUSED HERE at the founder's word" (`:569`) · 09-23 the park (`HANDOFF_LOG.md:1022-1030`) and "LIMITS ARE BACK. NOW CONTINUE" (`RESUME-2026-09-23.md:6`) · 09-24 continuation (this branch's `Landing-Basis` trailers) | 2026-09-14 → 2026-09-24 |
| **environment** (1) | 09-24 01:15 "no gate on his checkout can pass until that worktree leaves it. His act is the last thing between the records landing (and every later landing) and `main`" (`RESUME-2026-09-23.md:234`) — the other hand's whole queue | 2026-09-24 → open |

*Of the 34, 22 were answered the same day or the next; 5 within a week; 7 are open (Q13, the recovery question, the 09-24 items, SECTION22 and `pii-report-gap` as parks-nothing, the seating act, the environment blocker). The class that stopped the most work for the longest is not a policy question but the queue of reserved merges and settings (09-13 → 09-24), which ruling 54 has since delegated and which the environment blocker now holds.*


---

## 7. ACCOUNTING — could-not-determine, corrections, counts with definitions, and this file's own disclosures

### 7.1 A disclosure that outranks the rest: this investigation's worktree is the founder-gated environment blocker of §3.1 row 32

`git worktree list` (run here, read-only) names this checkout as `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/new-session-10d07a` on `claude/checkpoint-continuation-20260923`, inside the founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform` (`main`, `187deac9`); the checkout's `.git/info/exclude:8` reads `.claude/worktrees/`. The other lineage's board records (`~/Work/libration-campaign/RESUME-2026-09-23.md:234`, 2026-09-24 01:15 IST) that the records landing's gate on his checkout went RED because `gate: spine-statespec` and `gate-check: pii-lint` "both list 268 files under `.claude/worktrees/new-session-10d07a/` … that 'carry a TELEPHONE NUMBER outside 555-01xx' (values not printed by design)", that "git ignores the folder via `.git/info/exclude:8:.claude/worktrees/`, but the tree-walking suites read the filesystem", and that under ruling 58 ("Keep refusing") "**no gate on his checkout can pass until that worktree leaves it. His act is the last thing between the records landing (and every later landing) and `main`.**" The 268-file count is that hand's measurement and was not re-measured here (re-measuring means running the scanner, which the brief forbids and Q13 holds). This file adds one more file to that folder. Nothing was done about it: the act is his, and this investigator is report-only.

### 7.2 HEAD moved during the work, under `exchange/` and `evidence/` only

Tip gate at start: `d4cc1e36`. At the end of writing: `c1bb123a`. The two intervening commits (`git log --name-only d4cc1e36..HEAD`): `1b90fe8f` (2026-09-24, "the independent enabling review of the source12 worker adapter successor") and `c1bb123a` (2026-09-24, "the one enabled source12 worker run … recorded unedited"), touching `exchange/inference-whole-pass-2026-09-23/monitoring-wait-source12-v1/…`, `exchange/inference-whole-pass-2026-09-23/precheck/…` and `evidence/NEXT_FREE.md` — no path outside `exchange/` and `evidence/`, so the work continued as the brief allows. `origin/main` stayed at `187deac9`. Nothing in those commits touches the authority record inventoried above.

### 7.3 Corrections to this file's own earlier sentences (append-only; the originals stand where they are)

1. **§2.16 sentence (i)** says "ruled the same day in 71 of the 92 dated asks". Re-derived by counting §2's table rows (one ask per row that carries a ruled date; rows bundling several rulings on one date counted once per ruling listed; "0–1 days" counted as not same-day): **58 same-day of 89 dated asks**. The direction of the finding stands; the numbers were written before the count and are corrected here.
2. **§2.6's heading** says "Exercised: 20 forks ruled"; its table, counted the same way, lists **22** ruled asks (F-008–F-011 as four, F-012–F-014 as three, rulings 44/46/47 as three). The "17 at 0–2 days" sub-count is likewise **19** under that definition.
3. **§3.1's closing count** says "31 are open founder questions or acts"; by its own categories (38 rows − 1 answered-but-unexecuted − 3 could-not-determine − 3 not-yet-askable/contingent − 1 informational) the number is **30**.

### 7.4 Could-not-determine (each with why)

| item | why |
|---|---|
| GitHub's live state — `main`'s protection (which checks are required, the review count), whether `187deac9` is PR #174, whether the `STANDING_AUTHORITY.md` mirror issue exists | no network; the record's own last measurements are quoted instead (`RESUME-2026-09-23.md:170,204,228`) |
| whether the "read-only inventory for his rulings" of ruling 8 (2026-09-12) exists | not in either tree by `git grep`; `~/Work/libration-campaign/build/` is walled |
| the dispositions of Q1–Q8 of 2026-08-30 | no ruling text names them; only Q10 is annotated in the questions file; Q2 last recorded as "STILL HIS" (`fix_plan.md:21425`) |
| the dispositions of `fix_plan.md` Queue items Q-24, Q-25, Q-27, Q-28, Q-31, Q-32, Q-34, Q-35, Q-36, Q-38 | their entries carry no ruling marker; the Fifth Council banner (`fix_plan.md:7125`, 2026-08-14) says "HIS WHOLE QUEUE DRAINED IN ONE SITTING"; per-item mapping not established |
| which of the 09-19 board's two protection statements was true (`RESUME-2026-09-19.md:26` vs `:228`) | contradictory in one file; no network |
| the full texts of rulings 53–62 (the "Asked / Selected / Not selected" forms) | only the board's one-line summaries are outside the wall; the package is in `build/rulings-0923/` |
| whether the founder's 2026-09-14 message ("You have my blessings") closed the decision session | the hand's stated interpretation, "not a fabricated quotation saying 'session closed'" (`public-selections-preview.md:313-316`); he did not say it |
| whether ruling 7 of 2026-09-12's Cursor + cloud verification was performed | no record of it found in either tree |
| the exact list of the thirteen files ruling 60 orders cured | ruling 43 says "fifteen of which carry the stale sentence" minus the pair; the list itself is in the walled doctrine package |
| whether `no-pilot` in `session/STATE.toml` was meant to survive ruling 24's kill list | **determined, not CND:** the row is present at `origin/main:session/STATE.toml:345` and in this tree — the kill was not executed on `main`; `session/STATE.toml` was not among restraint's landed paths (`NOTE-FOR-THE-OTHER-HAND-2026-09-23.md:9`) |

### 7.5 Counts, with their definitions

- **Founder-attributed numbered rulings since 2026-07-31: ≈286**, defined as one per numbered entry attributed to him in a dated rulings file, a council banner, or an answer block: 118 in the dated rulings files 2026-09-02 → 2026-09-23 (22 + 30 + 6 + 11 + 18 + 8 + 13 + 10) + 4 RULED entries only the standing authority numbers (27, 28, 33, 36) + 39 public-selection answers + 121 council rulings 2026-08-05 → 08-29 with a stated count (four sittings' unstated counts excluded) + 4 D-decisions (D-076, D-077, D-078, D-135). `FORKS.md`'s eight post-07-31 rulings are inside the dated files and not added. The standing authority's 5 SILENT and 3 HAND entries are, by its own provenance, not his rulings and are not counted.
- **Rulings files: 9** (`RULINGS_2026-09-{02,03,05,08,12}.md` on both trees; `RULINGS_2026-09-13.md`, `RULINGS_2026-09-15.md`, `PRESUMED_RULINGS.md` on `origin/main` only; `STANDING_AUTHORITY.md` on both). **Rulings with no in-tree artifact: 10 + 1 presumed** (53–62, PR-9).
- **Presumed rulings: 9** (PR-1…PR-8 on `main`; PR-9 off-tree); overturned 0.
- **Reserved-act classes: 15** (§2), of which 4 have zero pending founder acts (branch protection, accounts/secrets, pages, continuation) and 1 has no exercise at all (real persons / activation).
- **Open founder questions or acts: 30** (§3.1 as corrected), of which the rows naming blocked work today are 7 (Q13; P0's timing; D10; the run records; the seating act; R1/R2; the environment blocker) [inference: "blocking" = the row's own "what it blocks" names live work].
- **Grants given and unspent: 2** (the sealed-workflow change, 21 days; the sealed-pair edit, 11 days).
- **Stop events 2026-08-30 → 2026-09-24: 34** (§6.2's definition); 22 answered within a day.
- **Same-day rulings: 58 of 89 dated asks** (§7.3 item 1).
- **Landing-basis trailers parsed by git on `origin/main`'s last 14 commits: 2 carry `Landing-Basis`** (`187deac9`: `founder 2026-09-13 · …`; `eb18e296`: `founder 2026-09-13 · his own hand`); the other 12 predate the trailer or, like `92c19335`, lost it to GitHub's squash paragraph (the fact ruling 57 was made to cure). On this branch all 14 commits carry one: three `ruling 19 · …`, four `founder checkpoint-and-park request 2026-09-23 …`, seven `founder 2026-09-24 · work-branch record, not a landing; his live instruction in this session … not yet a retrievable artifact` — the last phrase is the branch's own statement that its basis is not yet citable under rule 36.
- **Days** are calendar days between the record's dates, end-exclusive; where only a file date exists it was used and marked.

### 7.6 Walls, method and scope, restated as performed

No path under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs`, `~/Work/libration-campaign/build/` or `~/.codex` was opened, listed or hashed; every `git grep` carried the pathspec exclusions; `git worktree list` printed one path name under `~/.codex/worktrees/` from repository metadata and nothing was read there. No key and no person-data was printed; where a document cites a walled sheet only the citing text is reported. Nothing was executed beyond git read commands, `python3 tools/session.py docket` (local, read-only) and stdlib Python tallies; no network. This is the only file this investigator wrote; `git status` shows it as the one untracked addition of this work under `evidence/maps/`.

*End of inventory. Measurement only; no policy is proposed here.*

### 7.7 Addendum — HEAD moved again while §7 was being written

After §7.2 was appended, HEAD moved from `c1bb123a` to `c5d0f55f`: c5d0f55f 2026-09-24 evidence: the integration-order map — every preserved product packet's paths, base, migrations, verdict and conflict, and a dependency-ord d92be4c4 2026-09-24 exchange: the Journey-2 wiring investigation, complete — production work-order drafting and the routed-but-unassigned clock, with the foun . Paths touched: evidence/maps/integration-order-2026-09-24.md exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md . Paths outside `exchange/` and `evidence/`: none. `origin/main` unchanged at `187deac9`. Nothing above is affected by it.
