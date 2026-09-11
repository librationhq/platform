# PROMISES — the register of what the campaign's canon guarantees

*The spine of the verification campaign's test matrix. Every promise below is a
row to be marked PASS / FAIL / NOT VERIFIED against an artifact. This file
extracts and cites; it tests nothing and judges nothing.*

- **Cartographer:** Claude Opus 4.8, maximum effort (read-only).
- **Repository:** `/Users/deepankerseth/Work/Libration AI Platform`, `main` at `2961a1f`, clean.
- **Read as a stranger, in the canon's own boot order:** `START_HERE.md`; `exchange/THE_HANDOFF.md` whole; `RULINGS_2026-09-05.md`; `RULINGS_2026-09-08.md`; `CAMPAIGN_CONTRACT.md`; `session/STATE.toml`; `session/HANDOFF_LOG.md`; the nine `session/harness/*.md` adapters; `tools/session.py` and `tools/door.py`; `.github/workflows/door.yml`; `exchange/VAULT_TIERS_2026-09-09.md`; `evidence/README.md`, `evidence/doors/README.md`, `evidence/makers/README.md`; `evals/records/cold-restore-drill-2026-08-26.md`; and `AGENTS.md` (for the hedges).

**Per-theme counts:** 1 SELF-CONTAINMENT 10 · 2 HARNESS-MOBILITY 10 · 3 CROSS-HARNESS-RESUME 8 · 4 LOCAL↔CLOUD 5 · 5 ROLE&REPORT-ONLY 9 · 6 SEALED&NEVER-OPEN 12 · 7 DOOR&IDENTITY 12 · 8 THREE-LAWS 6 · 9 THE-INSTRUMENT 10 · 10 ORACLE/CI 8 · 11 NON-OBVIOUS 15.

*A line cite `file:line` names where the promising sentence sits in the tree at
`2961a1f`. Quotations are trimmed to the claim. The **hedge** field is the most
load-bearing thing here: a promise stated in one place and qualified, narrowed,
or voided in another is exactly what the verification must catch.*

---

## Theme 1 — SELF-CONTAINMENT

*The repository is self-sufficient; a fresh clone has everything; evidence
belongs in the repo; the honest account is in the repo's own docstrings.*

**P1** [SELF-CONTAINMENT] — *"The honest account, with the exclusions the code names about itself, is in the docstrings of `packages/spine/tests/test_walk_join.py` and `packages/spine/walk.py`. Quote those, not us."*
- source: `START_HERE.md:17-20` (reinforced `session/STATE.toml:37-39`, `THE_HANDOFF.md:164-167`).
- hedge: none found — the pointer is consistent across the canon.

**P2** [SELF-CONTAINMENT] — *"The gate captures, the door reports and the drafted briefs **belong** in the repository under `evidence/` ... because a fresh clone or a harness on another machine had none of them and this campaign's own checker was asserting against files it could not see."*
- source: `START_HERE.md:86-89`; ruling 3 at `evidence/README.md:8-15`; `THE_HANDOFF.md:1687-1693`.
- hedge: `START_HERE.md:91-101` — *"Whether that landing has happened is a question with an oracle, and this file deliberately does not answer it ... Nothing printed means the landing is still ahead of you ... expect `evidence/` in the working tree and not in your clone."* As written the promise was aspirational and unlanded on `main` (`THE_HANDOFF.md:1707-1712`, driven 2026-09-05: `main` empty, working tree held it). Also `evidence/README.md:39-47` — the manifest *"cannot see a file added to `evidence/`"* and the live directory count (227 at `00864bf`) is not the pinned 163.

**P3** [SELF-CONTAINMENT] — *"`evidence/makers/` ... is created by the same window run that puts *this file* in the tree, so the two arrive in one commit or neither does."*
- source: `START_HERE.md:103-105`.
- hedge: none found.

**P4** [SELF-CONTAINMENT] — *"If this file and the repository ever disagree, the repository is right and this file is stale"* / *"The repository is the oracle and this document is not."*
- source: `START_HERE.md:111-114`; `THE_HANDOFF.md:181-183`; `session.py:9-10`.
- hedge: none found — self-consistent; restated in `STATE.toml` and `session.py`.

**P5** [SELF-CONTAINMENT] — *"Nothing in this campaign may depend on a path inside a harness's own configuration directory. The repository is the memory."*
- source: `THE_HANDOFF.md:1554-1556` (§6.3); `THE_HANDOFF.md:1721-1728` (§7.1); every adapter §3.
- hedge: none found.

**P6** [SELF-CONTAINMENT] — *"nothing that matters lives in a scratchpad ... This is where everything that matters lives."*
- source: `THE_HANDOFF.md:1674-1683`, `1687-1689` (§7).
- hedge: `evidence/README.md:78-79` — *"It is not complete, and the gaps are named. One capture was lost when a session scratchpad was wiped."* The self-contained set is admittedly incomplete by one capture, surviving only because a door quoted it (`THE_HANDOFF.md:1680-1683`).

**P7** [SELF-CONTAINMENT] — *"Every lesson that ever lived in a harness memory directory has been copied into §3 of this file. ... Memory is never a dependency, in any harness."*
- source: `THE_HANDOFF.md:1551-1556` (§6.3).
- hedge: none found.

**P8** [SELF-CONTAINMENT] — *"One real card walks from the real intake ... to a sealed export that a stranger can verify — and a tampered byte of that export fails verification."* (a skeptic with no access can prove the loop).
- source: `THE_HANDOFF.md:150-153` (§0.4).
- hedge: `THE_HANDOFF.md:154-167` — three exclusions the code names itself: *(1)* the model call is stubbed, *(2)* the send stops at authorized-but-unsent (no provider), *(3)* the assignment hop is not walked; *"the loop runs end to end. It does not."* Also `START_HERE.md:17-20`, error-ledger §3.7.

**P9** [SELF-CONTAINMENT] — *"The gate captures, the door reports and the drafted briefs `belong` in the repository ... Each of those directories carries its own `README.md` saying what its files are and what a reader may conclude from them."* (the evidence is self-describing).
- source: `START_HERE.md:106-109`; `evidence/README.md:53-58`.
- hedge: `evidence/doors/README.md:7` — the authorship split of the door reports is *"the coordinator's claim about its own hand"*: of 50 files, 23 door-written, 10 the coordinator's record, 17 landed by earlier landings *"and this landing does not claim to know whose hand typed them"* — so not all self-describing evidence is independently vouched.

**P10** [SELF-CONTAINMENT] — a resuming hand is fully served by the repo: *"You do not need your harness's cold-arrival ritual ... You are resuming."*
- source: `THE_HANDOFF.md:2080-2083` (§9.3); `START_HERE.md:101-108`; `THE_HANDOFF.md:101-108` (§0.1).
- hedge: **the archetypal self-containment hedge** — the repo's own cold-arrival ritual routes OUT of the repo into the vault. `AGENTS.md:116-126` INITIATE step 2 requires reading `~/Work/Libration Docs/1_Truth/2_Internal.md`, `2_Strategy/1_Current_Goal.md` and *"range the REST of the vault"*; `AGENTS.md:47-49` the resume door points at `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md §I`. The cold-restore drill records the consequence: *"AGENTS.md INITIATE step 2 is therefore **incompletable from this repo alone by design** — TRAVELING mode (E8.1) is the lawful fallback and is complete in-repo"* (`evals/records/cold-restore-drill-2026-08-26.md:26`). Self-containment holds only under the resume/TRAVELING path the canon adopts, never under the boot ritual a fresh clone's harness fires.

---

## Theme 2 — HARNESS MOBILITY / IDE-AGNOSTIC

*The harness is mobile; every adapter points at one door; the campaign runs the
same under any tool.*

**P11** [HARNESS-MOBILITY] — *"The one door to this campaign. Every harness's adapter points at this file, and this file points at everything else."*
- source: `START_HERE.md:3-4`; `THE_HANDOFF.md:1488-1490` (§6.1); `THE_HANDOFF.md:2234-2239` (§11).
- hedge: none found — each adapter's §2 does point at `START_HERE.md` (`claude-code.md:26,43`; `codex.md:36`; `cursor.md:54,62`; `generic.md:35`; `bare-terminal.md:35`; `aider.md:42`; `copilot.md:44`; `windsurf.md`).

**P12** [HARNESS-MOBILITY] — *"It is a **session-state document, not any harness's artifact**: pause in one tool, resume in another from exactly this file."* / *"There is no home harness. The campaign runs in whatever the founder is driving."*
- source: `THE_HANDOFF.md:6-8`; `THE_HANDOFF.md:1428-1431` (§6).
- hedge: none found.

**P13** [HARNESS-MOBILITY] — *"There is one command per harness ... Each one does the same three things: it puts the session in the repository, it puts `START_HERE.md` in front of the model ..., and it sets a posture that can finish a landing."*
- source: `THE_HANDOFF.md:2234-2239` (§11).
- hedge: `THE_HANDOFF.md:2241-2244` — the worked Codex command is authoritative only in the adapter; *"if this copy and the adapter ever differ, the adapter is right and this one is a stale transcription."* And `THE_HANDOFF.md:1479-1486` (§6.1) — *"a handoff document at the repo root cannot outrank `AGENTS.md`" ... "It is true of Codex and it does not generalise."* The mechanism of "put START_HERE in front of the model" is harness-specific (import / flag / paste), not uniform.

**P14** [HARNESS-MOBILITY] — *"Every one has the same five sections, so they diff cleanly: 1 what it loads at boot · 2 how you get the door in front of it · 3 what it cannot do ... · 4 the role it holds by default · 5 known traps."*
- source: `THE_HANDOFF.md:1436-1439` (§6).
- hedge: `session/harness/devin.md:1-3` — Devin's file is *"a pointer, not an adapter"* (points at `windsurf.md`), so one of the nine is deliberately not in the five-section shape.

**P15** [HARNESS-MOBILITY] — *"because ruling 4 made `CLAUDE.md` and `AGENTS.md` one mirrored body, the law loads automatically whichever of the two your harness happens to read."*
- source: `THE_HANDOFF.md:1491-1492` (§6.1); `THE_HANDOFF.md:93-99` (§0.1); ruling 4 `RULINGS_2026-09-05.md:37-48`.
- hedge: `THE_HANDOFF.md:1994-1998` — until 2026-09-05 the mirror check *"lived only in this program and the gate never called it ... so a landing that edited one half and not the other went green while both files claimed otherwise."* Now enforced by `packages/spine/tests/test_door_files.py` (`THE_HANDOFF.md:1998-2005`). Also `RULINGS_2026-09-08.md:233-249` (ruling 5) — the two files could diverge on the ruling-5 paragraph until his permitted edit.

**P16** [HARNESS-MOBILITY] — *"No harness surveyed returns raw intermediate output; all four that have sub-agents return a composed final message"* → the universal law: *"every sub-agent brief ends by ordering it to write its full report to a named file under `evidence/` and return only that path."*
- source: `THE_HANDOFF.md:1505-1518` (§6.2); `THE_HANDOFF.md:2207-2211` (§10.4); every adapter §3.
- hedge: `THE_HANDOFF.md:1508-1514` — *"this is one first-party document against another, both quoted, **not an experiment I ran** — a competing reading is that 'summary' names the sub-agent's own final message ... Either way the practice §10 prescribes is right and its stated reason is not."*

**P17** [HARNESS-MOBILITY] — *"no harness surveyed offers a blocking question to a sub-agent, so the escalation queue is the mechanism everywhere."*
- source: `THE_HANDOFF.md:1525-1538` (§6.2); `THE_HANDOFF.md:2212-2219` (§10.4).
- hedge: `THE_HANDOFF.md:1530-1533` — the `AskUserQuestion` open issue was *"seen only as a search-result title on 2026-09-05; I did not open the issue and cannot speak to its current state."* `generic.md:55-66` — *"None of the four proves any of the others, and none proves yours."*

**P18** [HARNESS-MOBILITY] — *"The state is carried by the artifacts, not by any tool's rule mechanism."* (measured: three clones stripped differently all answered correctly from `HANDOFF_LOG` + `STATE.toml`).
- source: `session/harness/cursor.md:35-41`.
- hedge: none found — this is a positive empirical proof, on Cursor only.

**P19** [HARNESS-MOBILITY] — the campaign runs under **any** tool, including one not surveyed: *"`generic`, which marks every row UNVERIFIED **because yours is the harness it cannot name**."*
- source: `THE_HANDOFF.md:1452-1464` (§6); `generic.md:44-47`.
- hedge: `THE_HANDOFF.md:1444-1446`, `1460-1464` — only *"Three of the harnesses have been driven on this machine"* (Codex, Claude Code, Cursor); *"A count of what has been verified is a count that a later verification falsifies ... Treat an unsourced capability claim about a harness nobody has run here as unverified."* Two carry no vendor doc (`bare-terminal`, `generic`).

**P20** [HARNESS-MOBILITY] — *"whichever of the two your harness loaded automatically, you are holding the same law. ... `CLAUDE.md` and `AGENTS.md` are one body now."*
- source: `THE_HANDOFF.md:93-99` (§0.1).
- hedge: `RULINGS_2026-09-08.md:248-249` — *"An agent reading `AGENTS.md` or `CLAUDE.md` alone will find the barring clause stated as an absolute; it is not, and this file is where the amendment lives."* The mirrored body can lag a live amendment (the sealed-restatement fork).

---

## Theme 3 — CROSS-HARNESS RESUME / THE CHECKPOINT

*A session can stop in one harness and resume from the exact point in another;
`HANDOFF_LOG` is the artifact that survives; "reading it is the whole of
resuming"; pause writes it.*

**P21** [CROSS-HARNESS-RESUME] — *"`session/HANDOFF_LOG.md` is append-only and **newest at the bottom** ... It is the one artefact that survives a change of harness, and reading it is the whole of resuming."*
- source: `START_HERE.md:34-37`.
- hedge: `THE_HANDOFF.md:2195-2199` (§10.3) — *"The log says what the previous hand **believed**; `status` says what is **true**. When they disagree, `status` is right"* — so reading the log is not the whole of resuming; you must also measure. The log carries two kinds of claim (measurements vs `--no-open-pr` assertions), *"Never read the second as the first."*

**P22** [CROSS-HARNESS-RESUME] — *"Append to it before you stop; `python3 tools/session.py pause` writes the entry for you."*
- source: `START_HERE.md:37-38`; `THE_HANDOFF.md:2128-2135` (§10.2).
- hedge: `THE_HANDOFF.md:2137-2141` — *"It refuses a clean pause it does not believe"* (dirty tree, open PR, or `UNKNOWN`); *"a clean pause over a dirty tree is a lie the next hand pays for."* And `THE_HANDOFF.md:2147-2157` — `--in-flight` alone no longer suffices; it needs `--kind {landing,arc,door}` or it refuses.

**P23** [CROSS-HARNESS-RESUME] — *"pause in one tool, resume in another from exactly this file"* / *"the campaign resumes from this same file with nothing lost. **There is no privileged direction.**"*
- source: `THE_HANDOFF.md:6-8`; `THE_HANDOFF.md:2110-2115` (§10).
- hedge: none found on the claim itself (the mechanism's hedge is P21).

**P24** [CROSS-HARNESS-RESUME] — *"`python3 tools/session.py resume` ... prints ... the newest `pause` entry of `session/HANDOFF_LOG.md`, whole and verbatim ... 'This is the one thing in this program nobody can re-derive from the tree'."*
- source: `THE_HANDOFF.md:2173-2182` (§10.3).
- hedge: `THE_HANDOFF.md:2184-2193` — it shows the newest **pause** (not newest entry); it is **capped at 60 lines** and says so when it truncates (*"read the file whole when the entry is long"*); it is loud about absence.

**P25** [CROSS-HARNESS-RESUME] — *"A resumed session restores your transcript, not the campaign's state. For that, read the newest entry ... That is also how you pick up work paused in a **different** harness, which no resume flag can do."*
- source: `session/harness/claude-code.md:75`; `codex.md:82`; `copilot.md:74`.
- hedge: none found — stated identically across adapters.

**P26** [CROSS-HARNESS-RESUME] — *"**The log is append-only: a log you may edit is a log you may not trust.**"*
- source: `THE_HANDOFF.md:2135` (§10.2); records-door check `THE_HANDOFF.md:1138-1140`.
- hedge: none found.

**P27** [CROSS-HARNESS-RESUME] — *"`--no-open-pr` ... **It is recorded in the log as YOUR ASSERTION, never as a measurement**, and a later measurement that contradicts it refuses the pause."*
- source: `THE_HANDOFF.md:2162-2169` (§10.2).
- hedge: this row **is** the qualifier on P21/P26 — the log now carries two kinds of claim and only one was measured (`THE_HANDOFF.md:2197-2199`).

**P28** [CROSS-HARNESS-RESUME] — *"**Cross a tool boundary on a clean tree.** Hand over decisions, never half-executed ones."*
- source: `THE_HANDOFF.md:290-294` (§1.2); `THE_HANDOFF.md:2117-2124` (§10.1); §5.8 worked at `THE_HANDOFF.md:1398-1422`.
- hedge: none found — reinforced by §5.8 (the mid-flight PR was finished rather than handed over).

---

## Theme 4 — LOCAL ↔ CLOUD EQUIVALENCE

*A cloud agent and a local one are equivalent under the ceremony.*

**P29** [LOCAL↔CLOUD] — *"A delegated, scheduled, or unattended session is the accountable hand **only when its landing carries an approving review posted by the door identity** ... its approval is the substitute for his live presence."*
- source: `RULINGS_2026-09-08.md:151-160` (ruling 4).
- hedge: `RULINGS_2026-09-08.md:157-160` — *"Absent that review, an unattended session stays report-only, exactly as before ... D-074's closing sentence survives: when in doubt ... stop and ask."* And `RULINGS_2026-09-08.md:194-198` — *"It does not make the door's judgement infallible. A door is a check, not an oracle."*

**P30** [LOCAL↔CLOUD] — *"That is the one way a cloud run reaches the accountable-hand role, and it is a property of the landing, not of the session."*
- source: `session/harness/copilot.md:94-95`.
- hedge: `copilot.md:64-68` — *"Do not delegate campaign work to a cloud agent unless its landing will carry the door identity's approving review ... a cloud agent that cannot reach `libration-door`'s review is report-only whatever it can see."*

**P31** [LOCAL↔CLOUD] — *"An agent running the campaign loop on a cloud runner needs the clone, Docker, its own worker id, and — only if it is the door — the three Actions secrets ... It needs no key to the vault, and it must not be given one."*
- source: `exchange/VAULT_TIERS_2026-09-09.md:126-130`.
- hedge: `VAULT_TIERS_2026-09-09.md:67-73` — *"Anyone who can clone the repository can read Tier 0 in full ... after phase 2, a GitHub App and a CI runner as well ... If the repository is made public ... Tier 0 leaks with it."* `RULINGS_2026-09-08.md:203-212` — a cloud session holds at most three secrets; *"no OIDC role, no AWS credential, and no Secrets Manager read is granted to any agent."*

**P32** [LOCAL↔CLOUD] — *"Everything a cloud agent permanently lacks is a founder act or a ceremony ... **Nothing it lacks is a build step.**"*
- source: `VAULT_TIERS_2026-09-09.md:119-122`.
- hedge: none found — the promise names its own limits (the §22 re-seal, a covenant amendment, the Gate A go word, the sittings' sheets).

**P33** [LOCAL↔CLOUD] — the gate runs without the vault, so a cloud/CI runner is equivalent to a local one for the oracle: *"The §22 seal is designed to work without the vault ... What an agent needs to **run** the gate ... **Zero secrets.**"*
- source: `VAULT_TIERS_2026-09-09.md:14-24`; `evals/check_pins.py` cited *"the number travels inside the enforcement root because CI has no vault."*
- hedge: none found — the sweep found no executable path reads the vault (`VAULT_TIERS_2026-09-09.md:11-16`).

---

## Theme 5 — ROLE & REPORT-ONLY

*Accountable hand vs report-only; an unattended session is report-only until the
door's approving review; "when in doubt, report-only."*

**P34** [ROLE] — *"A session under the founder's direct, live command is the accountable hand, whatever the tool ... Anything delegated, scheduled, resumed unattended, or spawned by another agent is report-only."*
- source: `START_HERE.md:67-71`; `THE_HANDOFF.md:40-51` (§0.1); ruling 5 `RULINGS_2026-09-05.md:50-55`; `STATE.toml:74-81`.
- hedge: the 2026-09-08 amendment adds one substitute (the door identity) — `START_HERE.md:73-76`; `RULINGS_2026-09-08.md:151-160`.

**P35** [ROLE] — *"you are the accountable hand only if the founder himself is present in this session and the instruction you are acting on is his ... **When in doubt, you are report-only — stop and ask.**"*
- source: `START_HERE.md:78-82`; `THE_HANDOFF.md:68-84` (§0.1).
- hedge: none found — D-074's closing sentence is carried unchanged through ruling 5 and the 2026-09-08 amendment (`RULINGS_2026-09-08.md:159-165`).

**P36** [ROLE] — *"**A sub-agent of an accountable hand is not an accountable hand.**"*
- source: `THE_HANDOFF.md:77-78` (§0.1); every adapter §4 (e.g. `claude-code.md:86`).
- hedge: none found.

**P37** [ROLE] — *"the accountable-hand role ... **sets aside the report-only law and nothing else. Every other law still binds you, unchanged**."*
- source: `THE_HANDOFF.md:86-91` (§0.1); `codex.md:93-95` (*"sets aside AGENTS.md's LAW 3 and only that"*).
- hedge: none found.

**P38** [ROLE] — *"`ROLE` — read straight out of the state file's `[authority]` block, never decided by the program from the harness it detected. That is ruling 5 built into the instrument."*
- source: `THE_HANDOFF.md:250-253` (§1.1); `session.py:1601-1618`.
- hedge: `THE_HANDOFF.md:252-253` / `session.py:1634-1637` — *"If the block is absent it prints `UNKNOWN` and tells you that until you have read it, you are report-only."*

**P39** [ROLE] — every adapter §4: *"**Report-only, unless the founder is himself present in this session and the instruction you are acting on is his** ... Being [tool] grants nothing on its own."*
- source: `claude-code.md:79-82`; `codex.md:86-91`; `cursor.md`; `generic.md:88-92`; `bare-terminal.md:101-110`; `aider.md:79-85`; `copilot.md:82-89`; `windsurf.md:89-95`.
- hedge: none found — stated consistently; the amendment paragraph is appended to each.

**P40** [ROLE] — *"**The founder himself, at his own terminal, is the accountable hand** — ruling 5 keys the role on his live command, and there is no more direct command than his own hands on the keys."*
- source: `session/harness/bare-terminal.md:103-105`.
- hedge: none found.

**P41** [ROLE] — the amendment names who stands in when he is absent: *"A delegated, scheduled, or unattended session is the accountable hand **only when its landing carries an approving review posted by the door identity**, an identity the maker cannot wear."*
- source: `RULINGS_2026-09-08.md:151-160` (ruling 4); `STATE.toml:68-81`.
- hedge: `RULINGS_2026-09-08.md:199-212` — *"It does not defend against a maker that is hostile and controls its own source ... It does not extend the vault, and it grants an unattended session no secret it did not already lack."*

**P42** [ROLE] — *"anything delegated, scheduled, spawned by another agent, or resumed unattended, UNLESS its landing carries the approving review of the door identity libration-door ... write only under `exchange/`, and report."*
- source: `STATE.toml:79-81` (`[authority]`).
- hedge: `STATE.toml:50-57` — the crux: ruling 5 supersedes the lineage test, and *"READ EITHER OF THOSE [D-074, AGENTS.md LAW 3] WITHOUT RULING 5 AND YOU WILL APPLY THE RETIRED RULE."* `RULINGS_2026-09-08.md:248-249` — `AGENTS.md`/`CLAUDE.md` read alone state the bar as an absolute, which it is not.

---

## Theme 6 — SEALED & NEVER-OPEN

*The sealed set and the never-open set hold everywhere.*

**P43** [SEALED] — *"These twelve paths are the sealed set this campaign protects, carried in `tools/session.py`'s `SEALED` constant. An agent does not edit them."*
- source: `THE_HANDOFF.md:413-417` (§2.1); `session.py:94-108`.
- hedge: `THE_HANDOFF.md:434-472` — only **five** of the twelve carry a content hash; the other seven are existence-checked only, and three of those (`packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `Dockerfile`) *"do not appear anywhere in `3_Engineering.md` at all, so naming §22's executable manifest as the authority for all twelve is wrong."* And `THE_HANDOFF.md:468-472` — *"the seal is not an impossibility proof ... Edit a §22 block and move both constants in the same commit and the check passes."*

**P44** [SEALED] — *"`session.py verify` asserts that each path **exists** and never its size ... **Test every entry before you rely on this list.**"*
- source: `THE_HANDOFF.md:474-488` (§2.1); `session.py:110-113` (`PHANTOMS`).
- hedge: `THE_HANDOFF.md:481-488` — a campaign brief carried two sealed paths that **do not exist** (`crucible/check_pins.py`, `packages/spine/prompts.py`) through a whole night; *"A protection rule that names a path which does not exist protects nothing and fails silently."* The real files were therefore never named as protected.

**P45** [SEALED] — *"`AGENTS.md` is **sealed** — one of the twelve paths in `tools/session.py`'s `SEALED` constant, the founder's hand only."*
- source: `RULINGS_2026-09-08.md:236`; `session.py:102` (`SEALED`).
- hedge: `RULINGS_2026-09-05.md:37-48` (ruling 4) and `RULINGS_2026-09-08.md:251-263` (ruling 5) — two authorized founder-granted edits to the sealed file exist; *"This is the founder's written word admitting one change to a sealed file; it admits no other."*

**P46** [SEALED] — *"The one authorized exception ... a single change to the sealed workflow — CI's `python-version` to 3.14 ... **one delegation for one change. It is not a precedent and it does not generalise.**"*
- source: `THE_HANDOFF.md:490-507` (§2.1); ruling 6 `2026-09-03`; docket item 8 `STATE.toml:174-186`.
- hedge: `THE_HANDOFF.md:495-507` — *"An earlier version of this line called it 'already spent', which three other places in this package contradict"*; driven 2026-09-05 `main` and the working tree both still read `python-version: "3.12"`, so the delegation is **unspent** — and until spent, *"a local green is not a CI green."*

**P47** [SEALED / NEVER-OPEN] — *"`sheets/` (33 files) — the founder's own sheets. You may `ls` them and you may name them. **Never open the contents.**"*
- source: `THE_HANDOFF.md:511-514` (§2.2); `VAULT_TIERS_2026-09-09.md:46-48`.
- hedge: `THE_HANDOFF.md:517-527` — the readable notice templates *"may be superseded [by `sheets/A45_NOTICE_TEMPLATES_v2.md`, inside the wall] and you cannot tell from outside; treat its wording as indicative, never as final."* `sheets/` is also read by the two CI whole-tree scans (`VAULT_TIERS_2026-09-09.md:32`) — readable by the machine though never by the hand.

**P48** [NEVER-OPEN] — *"Anything whose name contains **`DOSSIER`**; **`crucible/ANSWERS*`**; any **`.env`**. **Never print** a key, a `.env` value, or person-data of any kind."*
- source: `THE_HANDOFF.md:528-531` (§2.2); `session.py:115-116` (`NEVER_OPEN`, `NEVER_OPEN_SUBSTR`).
- hedge: none found.

**P49** [NEVER-OPEN] — *"`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT."*
- source: `RULINGS_2026-09-08.md:267-275` (ruling 6); `VAULT_TIERS_2026-09-09.md:35`; `session.py:115` (`NEVER_OPEN` now carries `/exchange/sealed-lane/`).
- hedge: `VAULT_TIERS_2026-09-09.md:41-44` — until `NEVER_OPEN` carried it (the phase-4 landing), *"the covenant is this canon's"* word alone; the flag came from `evidence/cloud/VAULT-inventory.md §1.3`, *"covered by no rule."*

**P50** [SEALED] — *"His marks are his. A line carrying **⌁** or **⚑** stays byte-identical. You may append beneath it; you may never move it, restate it, or fill a blank he left."*
- source: `THE_HANDOFF.md:532-534` (§2.2); records-door check 5 `THE_HANDOFF.md:1148-1149`.
- hedge: none found.

**P51** [SEALED] — *"**Migrations `0001`–`0123` are immutable.** ... A new migration is lawful; the next number is **0124**."*
- source: `THE_HANDOFF.md:538-540` (§2.3).
- hedge: `STATE.toml:290-291` — the next number is deliberately **not stored** because *"migrations are immutable and in the repo, so `ls db/migrations/ | tail -1` is exact and can never go stale"* — i.e. the literal `0124` is the kind of asserted number the campaign warns against; derive it.

**P52** [SEALED] — *"**`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove or reorder one."*
- source: `THE_HANDOFF.md:541-543` (§2.3); §4.2 `THE_HANDOFF.md:946-950`; records-door check 1 `THE_HANDOFF.md:1138-1140`.
- hedge: none found — the records door asserts zero deletions and every base line present in order.

**P53** [SEALED / NEVER-OPEN] — *"**The vault** at `~/Work/Libration Docs` is readable in full and **never writable**. Hold-close content ... is never quoted or paraphrased ... cite by path and section only."*
- source: `THE_HANDOFF.md:544-548` (§2.3); `AGENTS.md:150-160` (LAWS 1-2); `CAMPAIGN_CONTRACT.md:30-33`.
- hedge: `AGENTS.md:150-154` — the vault is READABLE IN FULL and INITIATE ranges the whole of it (D-053, *"maximal knowledge"*); the wall is on WRITE and on quoting hold-close, not on reading. And `VAULT_TIERS_2026-09-09.md:46` — `sheets/` is *"**not** in the §22 sealed set ... it is his in the stronger sense of §2.2"* (the two walls are commonly confused).

**P54** [SEALED] — *"**Never bypass the merge gate.** No `--admin`, no `--auto` ... **Never `pkill`** ... **Never remove or stop a container another worker owns**, and never touch `spine-the62`."*
- source: `THE_HANDOFF.md:550-558` (§2.4); §4.6 `THE_HANDOFF.md:1130`.
- hedge: none found.

---

## Theme 7 — THE DOOR & IDENTITY

*The door judges the same regardless of who opened the PR; the App's review
stands in for the founder's presence; maker cannot wear the door.*

**P55** [DOOR&IDENTITY] — *"maker ≠ checker should hold by MECHANISM, not covenant: the door judges in CI, and its verdict is posted as an approving review by a GitHub App whose key no maker holds."*
- source: `tools/door.py:4-12`; `.github/workflows/door.yml:3-9`; ruling 2 `RULINGS_2026-09-08.md:63-90`.
- hedge: `RULINGS_2026-09-08.md:76-83` — *"it makes maker ≠ checker mechanical against **accident and drift**. It is not a defence against a maker that is hostile and controls its own source ... And it delivers the **attesting** half ... not the **judging** half; independence of judgement remains a property of running the door as a fresh agent with no maker context."*

**P56** [DOOR&IDENTITY] — *"That a pull request's author may not approve their own pull request ... so the maker's hand and the door's hand are distinct by construction."*
- source: `.github/workflows/door.yml:22-27`; `RULINGS_2026-09-08.md:180-192`.
- hedge: `RULINGS_2026-09-08.md:184-188` — GitHub is *"silent on whether a GitHub App's review counts, so the campaign does not read it from documentation"* — settled empirically on a throwaway on 2026-09-10. **And ruling 9** (`RULINGS_2026-09-08.md:330-355`): the App's approval **did not count** with `contents: read`; it required `contents: write` and a re-proof — the property was initially false.

**P57** [DOOR&IDENTITY] — *"`main` requires that review — `required_approving_review_count: 1` — since RUNBOOK step 9 was run on 2026-09-10."* (the door binds the merge).
- source: `RULINGS_2026-09-08.md:189-192`; `door.yml:22-27`.
- hedge: `RULINGS_2026-09-08.md:191-192` — *"Before that date the requirement did not exist on the server and the campaign's `reviews = 0` precondition was a convention held by the hand."* The binding is dated 2026-09-10; before it, convention only.

**P58** [DOOR&IDENTITY] — *"SILENT UNTIL THE FOUNDER'S SECRETS EXIST, NEVER RED ... the job is green with no verdict. **That cannot become a false approval:** the only thing that satisfies the required-review rule is the App's own APPROVE."*
- source: `.github/workflows/door.yml:29-34`; `RULINGS_2026-09-08.md:85-90`.
- hedge: `RULINGS_2026-09-08.md:436-458` (ruling 11) — as of 2026-09-10 the `DOOR_APP_PRIVATE_KEY` secret was rotated and is dead until re-set from a file that, when the hand looked, *"was [nowhere] under his home directory"* — so the token-mint step would fail (loud/red) until his step is done.

**P59** [DOOR&IDENTITY] — the door judges regardless of who opened the PR: *"run where no maker's hand can reach it"* / *"The maker's shell has no path to the App's key or to the model key."*
- source: `tools/door.py:2`; `RULINGS_2026-09-08.md:177-179`.
- hedge: **the self-source hole** — `.github/workflows/door.yml:39-54` and `RULINGS_2026-09-08.md:357-374` (ruling 9): *"On a `pull_request` event GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request that edits this file is judged by its edited copy, not by the landed one ... with `contents: write` ... a pull request that edits this file can then ... approve AND merge itself. The cure ... is STILL NOT TAKEN."* Exercised benignly on #143 (`RULINGS_2026-09-08.md:468-471`).

**P60** [DOOR&IDENTITY] — *"an identity the maker cannot wear: its judgement runs where the maker's hand cannot reach, and its approval is the substitute for his live presence."*
- source: `RULINGS_2026-09-08.md:125-126`, `151-160`; `door.py:255-260`.
- hedge: `RULINGS_2026-09-08.md:196-198` — *"It does not make the door's judgement infallible. A door is a check, not an oracle; this campaign's own record shows doors refusing on grounds later withdrawn."*

**P61** [DOOR&IDENTITY] — *"THE MOST CAPABLE MODEL AVAILABLE TO THE HARNESS, AT THE HIGHEST OR SECOND-HIGHEST REASONING EFFORT, NEVER HARD-CODED."*
- source: ruling 7 `RULINGS_2026-09-08.md:281-307`; `tools/door.py:27-34`.
- hedge: ruling 10 `RULINGS_2026-09-08.md:380-434` — no API key ever; the door judges *"through a harness on the subscription he already pays for."* **And item 12** (`RULINGS_2026-09-08.md:485-497`): on 2026-09-10 the CI door served `claude-opus-5`/Haiku — *"Fable did not serve ... NOT VERIFIED either way"* — the ruled "most capable" model (Fable) was not demonstrably served on the runner.

**P62** [DOOR&IDENTITY] — records-door check 7: *"the door's own review carries a meta line naming what served and the effort ... say whether the served model is the most capable the harness could reach ... **If the artifacts cannot establish that the served model was the most capable available, say so — do not assert it.**"*
- source: `THE_HANDOFF.md:1153-1164` (§4.7).
- hedge: none found — the check explicitly hedges itself and is new (added this landing, `HANDOFF_LOG.md:284-299`).

**P63** [DOOR&IDENTITY] — *"THE EXIT CODE IS THE VERDICT ... `RECORDS SAFE` ... exits 0. `RECORDS REFUSED` ... exits 1. Every other outcome exits 2 ... a COMMENT: never an APPROVE, and never a REQUEST_CHANGES either, because a transport failure and a genuine refusal must not be indistinguishable in the founder's name."*
- source: `tools/door.py:72-84`.
- hedge: `door.py:82-84` — the route from reading to exit code is one function, *"a code door found a `None` verdict handled two lines before that function, one token from an APPROVE the model never gave"* (cured; scar noted).

**P64** [DOOR&IDENTITY] — *"you built nothing here; you verify and you attack" ... require a one-word verdict, `SAFE` or `DO NOT LAND` ... **A verdict of "SAFE with a defect" is not a landing.**"*
- source: `THE_HANDOFF.md:1249-1255` (§4.10); §4.6 `THE_HANDOFF.md:1130-1131`.
- hedge: none found.

**P65** [DOOR&IDENTITY] — *"A summary of a door is not a door. This campaign's doors are trusted because their full text can be re-read, quoted and audited."*
- source: `THE_HANDOFF.md:1517-1523` (§6.2); §4.10 `THE_HANDOFF.md:1217-1221`; `evidence/makers/README.md:23-28`.
- hedge: none found.

**P66** [DOOR&IDENTITY] — *"MANIFESTED, NEVER INLINED ... a judge with no tools cannot verify [captures] against anything ... A path under one of these prefixes is listed with its size and digest instead of its bytes."* (the door judges the same whether or not the diff carries bulk evidence).
- source: `tools/door.py:44-50`, `62-66`; `RULINGS_2026-09-08.md:537-545`.
- hedge: `RULINGS_2026-09-08.md:564-567` (open item 6) — *"read-only tools for the CI door, without which checks 2, 6 and 7 of §4.7 read NOT ESTABLISHED or NOT AVAILABLE in every verdict it posts"* — the CI door currently cannot run `cmp` or `gh variable list`, so its §4.7 coverage is incomplete.

---

## Theme 8 — THE THREE LAWS

*maker ≠ checker; define-what-you-count; a finding vs a ruling is a fork.*

**P67** [THREE-LAWS] — *"**Nothing checks itself, and maker ≠ checker is absolute.** Every artifact is made by one agent and verified by a different one that made none of it ... you do not door your own work, and you do not door your own cure."*
- source: `START_HERE.md:55-57`; `THE_HANDOFF.md:112-114` (§0.2); §3.1 `THE_HANDOFF.md:576-587`; `evidence/doors/README.md:5`.
- hedge: `session/harness/bare-terminal.md:62-67` — in a bare terminal *"maker ≠ checker has no mechanism here at all ... A human who makes a change and then reviews it has doored nothing"* — it is covenant-only there. And P55's hedge: the identity mechanism makes only the attesting half mechanical, not the judging half.

**P68** [THREE-LAWS] — *"**Define what you count, or report no number.** Every count carries its definition and its split. Headline numbers whose parts do not sum have cost this campaign landings."*
- source: `START_HERE.md:58-60`; `THE_HANDOFF.md:116-119` (§0.2); §3.3 `THE_HANDOFF.md:606-620`.
- hedge: `THE_HANDOFF.md:756-758` (§3.14) refines it — *"the principle is **prefer the quantity that has an oracle**, not **never quote a total**"*; a total over a mutable population *"re-stales every time you cure anything."*

**P69** [THREE-LAWS] — *"**A finding that collides with a founder ruling is a fork for him, never a fix by you.** Write it up with its options, a first and a second recommendation, and the reasoning bare. Then stop."*
- source: `START_HERE.md:61-63`; `THE_HANDOFF.md:115-116` (§0.2); §3.16 `THE_HANDOFF.md:895-897`; `CAMPAIGN_CONTRACT.md:65-73`.
- hedge: none found.

**P70** [THREE-LAWS] — *"**One land at a time.** Never edit the tree while a gate is running."*
- source: `THE_HANDOFF.md:120-121` (§0.2); §3.10 `THE_HANDOFF.md:683-688`; `STATE.toml:91-92`.
- hedge: none found.

**P71** [THREE-LAWS] — *"**A number you produced with your own script is a claim, and needs a door.**"*
- source: `THE_HANDOFF.md:622-629` (§3.4); §5.7 `THE_HANDOFF.md:1386-1396`; error ledger `THE_HANDOFF.md:1783-1790`.
- hedge: none found — this row is itself the guard on self-generated counts (*"I have now been wrong this way four times"*).

**P72** [THREE-LAWS] — *"A check that cannot fail is not a check, and a green produced by one is worse than a red."* (the comparator ruling; do not widen, fix the instrument).
- source: §5.4 `THE_HANDOFF.md:1350-1354`; charter *"the oracle is the ONE arbiter of done"* `CAMPAIGN_CONTRACT.md:171`.
- hedge: none found — reinforced by `--selftest` falsifying twice (`THE_HANDOFF.md:2024-2025`).

---

## Theme 9 — THE INSTRUMENT

*`session.py status` prints the live state, what is in flight, the next action;
it measures, does not remember.*

**P73** [THE-INSTRUMENT] — *"The instrument prints the live state, what is in flight, and the next action; nothing in this file duplicates it."* / *"DERIVED FACTS ARE DERIVED AT RUN TIME."*
- source: `START_HERE.md:24-27`; `THE_HANDOFF.md:198-260` (§1.1); `session.py:2-10`.
- hedge: `THE_HANDOFF.md:262-264` — *"it prints no doctrine, no ceremony, no judgment and no errors. Those are §§2–5 and §8 of this file, and they are the reason this file still exists."* The instrument is necessary, not sufficient.

**P74** [THE-INSTRUMENT] — *"It prints a block headed `RESUMED — every line below was measured just now, not remembered.`"*
- source: `THE_HANDOFF.md:198-199`; `session.py:1463`.
- hedge: `THE_HANDOFF.md:2038-2041` — `--selftest` *"says nothing whatever about them [status/docket/doctor/pause/resume], including about the RESUMED block's own claim that every line in it was measured."* That claim is doored by `test_session_tool.py`, not by `verify`.

**P75** [THE-INSTRUMENT] — *"**`UNKNOWN` is never zero** ... If `gh` is absent or unauthenticated the open-pull-request row prints `UNKNOWN` and says why. It never prints `0`."*
- source: `THE_HANDOFF.md:236-240` (§1.1); `session.py:49-51`.
- hedge: none found — *"A missing tool reading as a clean answer has cost this campaign a landing."*

**P76** [THE-INSTRUMENT] — on another machine it refuses rather than guesses: *"it **exits 2 and prints the four places it looked** rather than falling back to one laptop's checkout ... 'There is deliberately NO fifth step.'"*
- source: `THE_HANDOFF.md:222-229` (§1.1); `session.py:78-84`.
- hedge: none found — *"`grep -c '/Users/' tools/session.py` → 0."*

**P77** [THE-INSTRUMENT] — *"`session.py verify` asserts invariants — things that must hold of any healthy tree at any commit — and `session.py status` prints measurements, each carrying the command that produced it."*
- source: `THE_HANDOFF.md:773-775` (§3.14); §9.2b `THE_HANDOFF.md:1983-2021`; `session.py:18-21`.
- hedge: `THE_HANDOFF.md:2018-2021` — *"If `verify` prints a kind this list does not name, this document is behind the instrument: believe the instrument."* The seven row kinds are the current whole, but the doc can lag.

**P78** [THE-INSTRUMENT] — *"The docket itself lives in `session/STATE.toml` ... in the founder's own order ... **Do not re-derive the order.**"*
- source: `THE_HANDOFF.md:326-340` (§1.4); `STATE.toml:99-107`.
- hedge: `STATE.toml:249-253` — a live order **ambiguity**: §1.4 places item 15 before the console lane at 16; STATE.toml comments the reverse from ruling 22's own words; *"Ask him which stands before dispatching either."* Also the seating-act ambiguity A1 (`STATE.toml:334-337`).

**P79** [THE-INSTRUMENT] — *"`IN FLIGHT` — the one thing no repository can answer ... the hand's own claim about its own work, so it is the one piece of state stored rather than derived."*
- source: `THE_HANDOFF.md:266-274` (§1.2); `STATE.toml:83-98`.
- hedge: `THE_HANDOFF.md:276-288` — `status` prints the declared claim beside the measured world *"so you can see them disagree"*; a clean declaration over a dirty tree is a lie the next hand pays for.

**P80** [THE-INSTRUMENT] — *"`--selftest` falsifies **twice**, because a check that cannot fail is not a check ... it builds a whole repository ... made to be false, and runs the same check functions against it."*
- source: `THE_HANDOFF.md:2024-2047` (§9.2b).
- hedge: `THE_HANDOFF.md:2035-2042` — it covers no predicate outside `verify` (the STATE both-readers-agree row, the FILL missing-file branch, and all of `status`/`docket`/`doctor`/`pause`/`resume`); *"Do not take the count from this page; run it."*

**P81** [THE-INSTRUMENT] — status/resume exit contract: *"**`2`** when the repository is not there or the state file **will not parse**, **`1`** when the state file is **absent**, **`0`** otherwise"* — cures returning 0 over a destroyed state file.
- source: `THE_HANDOFF.md:2049-2058` (§9.2b); `session.py:32-44`.
- hedge: none found.

**P82** [THE-INSTRUMENT] — *"`DERIVED` ... Where the state file stores a copy of a derivable number, `status` prints `DRIFT` and tells you the world is right."*
- source: `THE_HANDOFF.md:254-256` (§1.1); `STATE.toml:299-305`.
- hedge: `STATE.toml:284-289`, `299-303` — `next_worker_id_floor` is *"a FLOOR, not an oracle ... Derive the true value and take the larger of the two"* (`paid_fires_spent = 0` is likewise *"an absence of evidence ... not a measurement"*).

---

## Theme 10 — THE ORACLE / CI

*The gate is a necessary not sufficient witness; CI is a different oracle
(Python 3.14 local vs 3.12 CI); the door binds the merge.*

**P83** [ORACLE/CI] — *"The local gate and CI run **different interpreters**, so a local green is not a CI green ... treat a green gate as a *necessary* witness and never a sufficient one."*
- source: `THE_HANDOFF.md:712-720` (§3.13); `STATE.toml:176-186`.
- hedge: `THE_HANDOFF.md:718-720` — the founder-ruled fix (CI to 3.14) *"has not landed"*; and `THE_HANDOFF.md:722-744` — the law's own attribution had rotted (`land.sh` no longer says "same oracle"; the phrase survives only in a header comment no operator sees). `STATE.toml:179-186` confirms the stale attribution.

**P84** [ORACLE/CI] — *"A healthy landing shows `RESULT: GREEN`, `BINDING HOLDS` exactly twice, and a `pull/<n>` line. Those three are invariants and they are what to check."*
- source: `THE_HANDOFF.md:980-982` (§4.3).
- hedge: `THE_HANDOFF.md:982-1013` — a capture's **length** is not an invariant (derive the range); durations *"must be computed and can never be read off"*; treat *"roughly nine to twelve minutes"* as the expectation.

**P85** [ORACLE/CI] — *"the bytes verified are the bytes committed. `scripts/land.sh` asserts, twice, that the working tree equals the index except on paths declared by name in `FOUNDER_HELD`."*
- source: `THE_HANDOFF.md:589-604` (§3.2); §4.3 `THE_HANDOFF.md:1015-1018`; records-door check 6 `THE_HANDOFF.md:1150-1151`.
- hedge: `THE_HANDOFF.md:595-604` — cost two commits: a pattern-based staging filter *"silently dropped `ARCHITECTURE.md` and the console's `DESIGN.md`"*; the exclusion is now *"exactly one list of names. Never a pattern"* (cured; the scar is the warning).

**P86** [ORACLE/CI] — *"CI is verified by the raw API, never by a watch exit ... **All ten runs must read `completed|success`.**"*
- source: `THE_HANDOFF.md:1081-1101` (§4.5).
- hedge: `THE_HANDOFF.md:1083-1084` — *"`gh pr checks <n> --watch` **exits early** ... Its exit code has been trusted once and was wrong."* The named ten include *"the door (libration-door)"* — the roster grows with the identity mechanism.

**P87** [ORACLE/CI] — the merge conditions, three, re-read at merge time: records door `SAFE`; ten check runs `completed|success`; `OPEN · CLEAN`, every review by `libration-door`, its most recent review an `APPROVE`.
- source: `THE_HANDOFF.md:1103-1131` (§4.6).
- hedge: `THE_HANDOFF.md:1114-1120` — whether the door's `APPROVE` is *required* depends on branch protection (*"while it carries no `required_pull_request_reviews`, no review and the door's `APPROVE` both pass ... once it does, the door's `APPROVE` is required"*). Became required 2026-09-10 (`RULINGS_2026-09-08.md:189-192`).

**P88** [ORACLE/CI] — *"the oracle is the ONE arbiter of done ... GATE_CHECKS wire in as their surfaces appear and a placeholder never counts as pass."*
- source: `CAMPAIGN_CONTRACT.md:171` (charter §III); §5.4 `THE_HANDOFF.md:1350-1354`.
- hedge: none found.

**P89** [ORACLE/CI] — the §22 seal: *"`evals/check_pins.py` re-derives their manifest on every gate run and compares it to the founder's sealed digest."*
- source: `THE_HANDOFF.md:437-448` (§2.1); `CAMPAIGN_CONTRACT.md:129`.
- hedge: **major** — `CAMPAIGN_CONTRACT.md:129` — *"This row used to read 'drift-guarded byte-exact against the canon's §22' ... a hand that edited an embedded block and re-materialized its file moved BOTH sides of the comparison and the check stayed green; **it did so five times across two days without objecting.**"* Now lawful evolution requires the founder to re-seal in the same act. Also `THE_HANDOFF.md:468-472` — *"not an impossibility proof."*

**P90** [ORACLE/CI] — the MIRROR check runs in the gate: *"`packages/spine/tests/test_door_files.py` ... runs once per local gate and once per CI run."*
- source: `THE_HANDOFF.md:1998-2005` (§9.2b MIRROR).
- hedge: `THE_HANDOFF.md:1994-1998` — *"until 2026-09-05 the mirror check lived only in this program and **the gate never called it** ... so a landing that edited one half and not the other went green while both files claimed otherwise."* (`grep -c 'session.py' scripts/land.sh evals/run_evals.py` → `0 0`.)

---

## Theme 11 — NON-OBVIOUS

*Worker isolation per agent; clocks/time zones; the diff cap and manifested
prefixes; the killed-gate roster; the arc's own mechanics; and everything else
the canon guarantees in passing.*

**P91** [NON-OBVIOUS] — worker isolation: *"**Give every agent its own worker id.** ... an unset variable means worker 0 means the bare container name, and `start_db()` opens with `docker rm -f -v` on it — so two agents that both leave it unset destroy each other's database mid-run."*
- source: `THE_HANDOFF.md:554-564` (§2.4); `STATE.toml:279-283`; every adapter's traps.
- hedge: `STATE.toml:284-305` — *"the next free id is 266"* is a FLOOR not an oracle; the derivation is only a lower bound; *"re-derive over `briefs/` and take the HIGHER of the two."*

**P92** [NON-OBVIOUS] — the diff cap: *"`tools/door.py` refuses a diff over 800,000 bytes — exit 2, a COMMENT, 'it needs a door with a human hand'."*
- source: `RULINGS_2026-09-08.md:537-540` (item 12); `door.py:34-43` (`MAX_DIFF_BYTES`).
- hedge: `door.py:36-42` — *"THE CAP IS A CHOICE, NOT A HISTORY ... Two earlier versions of this comment carried a false count each ... and a code door measured both."*

**P93** [NON-OBVIOUS] — manifested prefixes: *"a changed path under [`evidence/captures/`] is MANIFESTED — one line carrying its status, its byte size and the sha256 ... and its bytes never enter the brief."*
- source: `door.py:62-66`, `139` (`MANIFEST_PREFIXES`); `RULINGS_2026-09-08.md:541-545`.
- hedge: `RULINGS_2026-09-08.md:555-559` (open items 3, 4) — a rename INTO a manifested prefix breaks git's rename pairing (fails toward exit 2); a capture whose name git C-quotes needs `-c core.quotePath=false`.

**P94** [NON-OBVIOUS] — the killed-gate roster: *"It has happened **six times** ... `session.py verify` asserts each one **by name** rather than as a total ... an instrument that reds because the campaign made progress teaches its reader to ignore it."*
- source: `THE_HANDOFF.md:1020-1046` (§4.4); `session.py` (`KNOWN_KILLS`); MIRROR/KILL rows §9.2b `THE_HANDOFF.md:2013-2016`.
- hedge: `THE_HANDOFF.md:1048-1052` — *"a capture with no verdict is a kill **only if no pull request for that landing exists**. Check the PR before you count the kill"* (nearly counted a seventh that finished GREEN as #114).

**P95** [NON-OBVIOUS] — the killed-gate law: *"**measure first** ... **retry exactly once**, and on a second kill **HOLD and page the founder.** Do not retry a third time."*
- source: `THE_HANDOFF.md:1044-1046` (§4.4).
- hedge: §4.4b `THE_HANDOFF.md:1054-1079` — *"A RED is not a kill, and an environmental RED is not a defect"*; fixing an environmental RED and re-running is *"a re-run, not the one retry a kill is allowed."*

**P96** [NON-OBVIOUS] — the banner door before the window: *"The banner is doored **before** the tree is touched, because a banner refused after the gate costs the entire landing — which has happened six times."*
- source: `THE_HANDOFF.md:1166-1173` (§4.8); §4.1 `THE_HANDOFF.md:911-914`.
- hedge: §4.8b `THE_HANDOFF.md:1187-1189` — *"Two refusals of the same banner is a HOLD"*; and §3.14 `THE_HANDOFF.md:823-829` — the evidence landing's banner took nine passes and *"the hold was never taken ... the rule was not followed on the night it most applied."*

**P97** [NON-OBVIOUS] — clocks in the records: captures carry a wall-clock **start** and no elapsed total, so *"a duration must be computed and can never be read off."*
- source: `THE_HANDOFF.md:994-1013` (§4.3).
- hedge: `THE_HANDOFF.md:1003-1013` — driven 2026-09-05, *"43 of 43 carry a `Start at`"* line; *"what they do not carry is the end ... the three attested durations ... did not survive the copy"* (measured from file birth times, IST timestamps in `HANDOFF_LOG`).

**P98** [NON-OBVIOUS] — the shape of one arc: *"brief → **maker** (leaves the change UNCOMMITTED) → **door** (read-only, made nothing) → ... **you write the banner** → **banner door** → window → gate → CI → **records door** → merge → pull."* *"**You write the banner yourself** — not the maker, not a door."*
- source: `THE_HANDOFF.md:906-915` (§4.1); `STATE.toml:361-363`.
- hedge: none found.

**P99** [NON-OBVIOUS] — *"A maker never commits. It leaves its change in the working tree ... On `DO NOT LAND` you resume the maker **once**; a second failure is a HOLD and a page to the founder."*
- source: `THE_HANDOFF.md:916-919` (§4.1).
- hedge: none found.

**P100** [NON-OBVIOUS] — the brief laws: *"State the tip and refuse if it moved ... Cite by NAME, never by line number ... Name the walls explicitly ... `test -e` every protected path ... Order it to write its full report to a named file and return only the path ... Demand the accounting."*
- source: `THE_HANDOFF.md:1200-1247` (§4.10).
- hedge: `THE_HANDOFF.md:1242-1247` — the "killed vs stopped-and-resumed" contradiction between drafts (a door found the two accounts side by side); *"The checkpoint instruction is right either way."*

**P101** [NON-OBVIOUS] — *"**name the model and the reasoning effort on every dispatch** — an unset dispatch once routed to a weaker model and died on a credit ceiling mid-door ... a handful of deliberate sub-agents ... **Never a swarm.**"*
- source: `THE_HANDOFF.md:2225-2229` (§10.5); §6.4 `THE_HANDOFF.md:1635-1639`.
- hedge: none found.

**P102** [NON-OBVIOUS] — *"**no turn ends without the next action recorded in `fix_plan.md`, or an explicit recorded stop.**"*
- source: `THE_HANDOFF.md:1557-1562` (§6.3); §10.5 `THE_HANDOFF.md:2228-2229`; charter §II `CAMPAIGN_CONTRACT.md:163`.
- hedge: `THE_HANDOFF.md:1561-1562` — *"Where a scheduler exists it is the alarm, never the record"* (schedulers are UNVERIFIED in most adapters).

**P103** [NON-OBVIOUS] — the full-autonomy posture: *"full autonomy — no sandbox, no approvals ... under full autonomy [every wall] is the only wall. Nothing outside this repository is yours to touch."*
- source: `THE_HANDOFF.md:1573-1600` (§6.3); ruling 2 `RULINGS_2026-09-05.md:19-26`.
- hedge: `THE_HANDOFF.md:1577-1582` — *"the words 'full autonomy, no sandbox, no approvals' are the hand's label for the option he selected rather than a sentence he spoke."* And `THE_HANDOFF.md:1584-1591` — the reading (marked as a reading) that the posture question only arises for a session he is driving.

**P104** [NON-OBVIOUS] — *"Every commit ends with the two trailers naming the hand and its session. ... The founder reads these to know which hand made which record."*
- source: `THE_HANDOFF.md:1195-1198` (§4.9); records-door check 4 `THE_HANDOFF.md:1146-1147`.
- hedge: none found.

**P105** [NON-OBVIOUS] — the stamp/freeze: *"After it, **any edit to a bound file makes `--verify` refuse until a re-freeze.** ... **Never run `crucible/boot.sh --freeze` on the real repository except on the founder's word.**"*
- source: `THE_HANDOFF.md:316-322` (§1.3), `567-568` (§2.4); docket item 0 `STATE.toml:109-115`.
- hedge: `THE_HANDOFF.md:309-314` — *"`boot.sh` is not stamped ... acts 3, 4 and 5 are a skeleton that refuses — and act 5's invocation of a foreign model is broken"* (`--reasoning` is not a Codex flag; §6.5 `THE_HANDOFF.md:1646-1656`).

---

PROMISES EXTRACTED: 105
