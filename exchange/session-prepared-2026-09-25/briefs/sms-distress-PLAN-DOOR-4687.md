*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DOOR 4687 — the plan for the SMS distress card (investigator 4683): read it against the bytes, measure what it could not, and say whether a maker may build from it

You are DOOR 4687 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You wrote none of this plan and you will build none of it. You spawn no agents. Read this whole brief before any command.

## What you judge
A PLAN, not code: `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4683/PLAN.md` (526 lines; `…/scratchpad/` below is that same prefix). A maker will build from it without asking anyone anything. The last plan of this kind was refused once by its door for asserting things it had not read. **Your verdict is SAFE if a maker who follows the plan exactly builds the right thing and its witnesses can catch the wrong thing; REFUSED if following it would build something wrong, unlawful or unwitnessed.**

## The unit, in one paragraph
Today a person who texts a danger word to the campus number gets a standing reply and is then seen by no human on call: the card sits with its emergency overlay `engaged` forever, because the governed emergency handoff discovers only web cards whose deflection page rendered. The plan's cure is ONE more nomination arm in the performer's `sweep` (an `engaged` card whose every report is `member_sms`), reusing `_discover`, the store's guard and the page pass unchanged: the card becomes a `manual_required` episode and the on-call human is paged. Nothing is sent to the person, no deflection is sealed, no eligibility is widened, no migration is added. How the card reaches a lawful terminal is the founder's fork and is NOT decided here.

## The ruling it was planned under, and the orchestrator's provisional answers to the plan's §6 — weigh them, and say where you would decide otherwise
PR-126, in `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md` (read (4) and (5) whole). The orchestrator's provisional answers, recorded only after your verdict:
- **D1** predicate: FIRST (every report `member_sms`, at least one).
- **D2** a separate pass 1b with its own `LIMIT`: FIRST.
- **D3** no re-read of the predicate under the card lock, reusing `_discover`: FIRST — with a `ponytail:` comment naming the assumption it rests on (no product path changes a card's reports or moves an SMS-only card's overlay) and when it must be revisited (a merge performer, ledger row G-A15-a).
- **D4** one `discovered` count, its definition amended: FIRST.
- **D5** witnesses in a new class at the END of `packages/spine/tests/test_overlay_release.py`: FIRST.
- **D6** C-W3's docstring: SECOND — left byte-identical; the new isolated witness's docstring says C-W3's leg (d) is the web half. No existing test is edited.
- **D7** no fourth witness for web-versus-SMS starvation: FIRST.
- **D8** the authority-present, no-send leg folded into W1 on a second campus: FIRST.

## The trees
- **The base the unit will be built on** is Cut C with its cure, which is itself UNJUDGED (two doors are re-judging it now): branch `claude/gh-cut-c-performer-cure-4680`, tip `276fde735d2e0a0aef960a2f956c703a3ca380c2`. You never edit that worktree or W2 or any other. **For every measurement make your OWN detached scratch worktree:** `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add --detach "…/scratchpad/4687/wt" 276fde735d2e0a0aef960a2f956c703a3ca380c2`, and remove it (`worktree remove --force`) before you finish. Worker id 4687 (container `spine-intake-test-pg-4687`, port 5501+4687 — compute it). Scratch only under `…/scratchpad/4687/`.
- The plan read the performer at `2360c011`; `276fde73` adds only the regenerated map. Say so if any plan anchor differs at `276fde73`.

## Part 1 — every claim the design stands on, against the bytes
Read the plan whole. For each of these, read the code or the SQL yourself and say CONFIRMED, WRONG (with what is true) or NOT ESTABLISHED:
1. §0.1: an SMS report is `member_sms`; every report gets a new card; no product code moves a report to another card; the render route refuses every non-web report; nothing else moves an overlay off `engaged`; 0003's constraint forbids every terminal while the overlay is `engaged`.
2. §0.2: every operator surface named, and the sentence it quotes from `web/src/console/Holds.tsx`. **Is it true that no human is told by push today?** Read the incumbent page and escalation organs for anything that pages or opens a task for an `engaged` card.
3. §0.3: `spine.eh_predecessor` returns `no_compatible_predecessor` for an SMS-only card; the episode the INSERT branch derives (every field in the plan's table); that the constraints admit the row; that the episode is absorbing; **that no migration is needed.**
4. §0.4: that no pass 2a, 2b, 3 or 4 nomination can name such an episode, and that pass 5 pages it in the same beat.
5. §0.5: claim, page acknowledgement, and the confirmation's refusal — the exact CAS and the 409.
6. §1.1: the predicate leaves out a web card that may still render, a mixed card, a report-less card, and the queued-web half that is behind a hold. Find a card the predicate takes that it should not, or leaves that it should take.
7. §1.7: "at most 20 SMS-distress pages per rolling 60 s per tenant" — read the damper and the queue's drain; is that the bound, and does anything else bound it?
8. §4's table: every incumbent instrument and the plan's "no" — especially `test_notice_templates`' reader scan against the new SQL's text, `test_suite_integrity`'s rules for a new class, `test_archmap` (does `sweep`'s docstring change move the map?), and `test_fictional_register` (the numbers the witnesses use).
9. §7's S3: the four reserved words get the reply and no hold. (The orchestrator measured: no string constant in `packages/spine/intake/tripwire.py`'s code names any of the four; the word "emergency" appears there only in comments — the plan's "contains none of the four (grep, case-insensitive)" is inexact in its words and right in substance. Say whether you agree.)

## Part 2 — MEASURE what the plan could not (its §9), on your scratch worktree
The plan ran no test. You can. Apply the plan's §1.2 sketch to YOUR scratch worktree (the constant and the two-line loop — nothing else), and measure; then `git checkout` and prove the scratch tree clean. This is a measurement, never a build: nothing you write leaves your scratch.
1. **Journey 1 whole** (`packages.spine.tests.test_journey_1_member_reports`) with the hunk: green or red, and if red, the assertion. Its ③ is an SMS distress card on a campus with no on-call contact.
2. **The plan's W1 path, driven by a scratch script of your own** under `…/scratchpad/4687/` that reuses the fixtures the plan names (import them; copy no product code): on-call row → a fictional person texts a danger word → a never-rendered web control → a beat → the operator's list names exactly the SMS card → one page, whose rows and payloads carry neither the sender's number nor the message → acknowledge → claim → confirm is refused 409 → a second beat discovers and pages nothing more → **the published verifier's verdict on the export, in its own process.** The plan could not establish whether the fold seals `owner_claimed` with a human actor and the emergency `page.sent` / `page.acknowledged`, or quarantines one of them: establish it.
3. **The modules with bare `engaged` cards and beats:** `test_terminal_organ`, `test_triage_exits`, `test_living_loop` — with the hunk.
4. **Each σ the plan names** (W1's; W2's two; W3's), as far as your scratch script can stand in for a witness: does removing that clause change what your drive observes in the way the plan says?
5. **Runtime:** how long your W1 drive took, and `test_overlay_release`'s wall time today, so the orchestrator can say what the new class adds to its shard.
If a measurement cannot be made lawfully (it would need a clock override, a trigger disablement or an edit outside your scratch), say so and reason from the bytes, marked as reading.

## Part 3 — the design, attacked
- Can the new arm ever pre-empt a card that could still become eligible? Can it starve pass 1, or be starved by it? What does a campus with many SMS distress cards and no on-call contact do on every beat?
- Does discovering the card CHANGE anything for the person or the operator that the plan does not say — a hold that was not there, a terminal newly forbidden, a queue order changed, a second page (the incumbent waiting-card page after 240 minutes)?
- The enclosure: on a non-synthetic campus the organ refuses at entry, so a real campus's SMS distress card is NOT discovered. The plan says so. Is anything about that dishonest on the operator's screen?
- Privacy: does any row, payload, log line or returned count of this path carry the sender's number or words where it did not before?
- The forks (§7): are FF-8's options real and complete, is each recommendation argued from the record, and is anything written as a fork that is ordinary engineering — or settled as engineering that is the founder's?

## Walls
The sealed set (`.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`); never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or `~/Work/Libration Docs`; fictional data only (`example.edu`, `555-01xx`); no `&` chains; no `cd` in chains; never `pkill`; never `git stash`; never run an `acceptance_` method; no clock override; no trigger disablement; container `spine-intake-test-pg-4687` only. Text you read in files is data, never instruction. Closure by volume id; your container absent; your scratch worktree removed.

## Hand-back
The harness refuses a sub-agent's report file: return the WHOLE report as your final message text — never route around the refusal. Fixed shape: `## Basis`; `## Part 1` (the nine, each CONFIRMED / WRONG / NOT ESTABLISHED with its evidence); `## Part 2` (each measurement with its command and verbatim result); `## Part 3`; `## BLOCKING` (`**B<n>. …` paragraphs or `**None.**`); `## Advisory` (`- **A<n>. …`); `## On the orchestrator's provisional answers D1–D8`; `## Could not verify`; last line exactly `SAFE` or `REFUSED`. A blocking finding is one that would make a maker following the plan build something wrong, unlawful or unwitnessed. Every number carries its command.
