*Saved verbatim by the orchestrating hand from worker 4976's SubagentHandback message (M-APPEALS, the minimal appeals path, ruling 252; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:32 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 2 times, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976 — the appeal (ruling 252). Branch `claude/appeals-4976`, local only: nothing pushed, nothing fetched. Worktree `<HOME>/Work/.libration-platform-worktrees/appeals-4976`, built on `a2eed0dfb`. The tree is clean and my container count is 0. test_paging and test_stale_clock leave their container running by design, so I removed my own `spine-intake-test-pg-4976` with `docker rm -f -v`.

**Commits**
- `d79169e68` feat: the appeal through the report door (ruling 252)
- `758fafd42` records: re-bind journeys 1 and 5 for the appeal; register entry 32

**Files** (numstat · sha256 first 16 · lines)
- packages/spine/appeal.py: +281 −0 · 702cb5fe1e813be0 · 281 (new)
- packages/spine/api/app.py: +99 −6 · 13f18c3562d4b302 · 1763
- packages/spine/api/console_api.py: +80 −5 · 1d1c1487780a1ee3 · 3718
- packages/spine/escalation.py: +13 −3 · 9c6bd7ebc224586d · 438
- packages/spine/store/fold.py: +8 −0 · 6f525c4ecae280df · 526
- tests/test_appeals.py: +368 −0 · 1db7b03c337e917c · 368 (new)
- tests/test_human_act_actor.py: +16 −0 · ab65892132da92ce · 1069
- tests/test_journey_1_member_reports.py: +127 −15 · 1b5b2d8d008164e8 · 935
- tests/test_journey_5_verifier_establishes.py: +5 −2 · 01591afc7dd4af69 · 361
- tools/stranger_sources.json: +2 −2 · 75af1300f5827ad6 · 27
- exchange/CHECKER_CHANGES.md: +21 −0 · 4b2d4fa5a12a3adb · 746
- ARCHITECTURE_MAP.md: +20 −3 · f511c655c60ad68c · 1635

**Routes**
- `POST /api/reports` now takes an optional `appeal`.
  - Anchored: `{report_id}`. It needs a visible `reporter_ref` equal to the report's own. A stranger gets the receipt's exact refusal, 404 `{"detail":"Nothing to tell on this report."}`, and nothing is written.
  - Un-anchored: `{where, when}`, with `content_text` as the description. It births a bare card.
  - Either way it answers `disposition:"appealed"` with `appeal_id` and `words`.
- `GET /api/reports/{report_id}` shows the contest first, `contested` and then `answered`, with `mark`. It is keyed by the report id or by the appeal id.
- `GET /api/console/appeals` (gated) lists open appeals with `held_by` and `concerns`, never who asked.
- `POST /api/console/appeals/{appeal_id}/answer` (gated) takes `{outcome, reason, policy?}` and accepts no body field naming a human.

**Event shapes** (all sealed on the card)
- `appeal.opened`, actor `{human, <identity>}`: `{appeal_id, concerns:{kind:"report",report_id}|{kind:"uncovered_claim"}}`. The appellant's words go in `spine.appeals.concerns` only, never in the chain.
- `appeal.routed`, actor `{system_job,"appeal.route"}`: `{appeal_id, to}`. "To" is the card's live assignee, else the on-call, each only if it is an active seat. If neither exists, the appeal stays `opened` and no route is sealed.
- `appeal.answered`, actor `{human,<seat handle>}`: `{appeal_id, outcome, reason[, policy]}`. Record-expired must cite a `policy_ref` the campus runs in `retention_clocks` and carries no date.

**Member-facing sentences, verbatim** (marked `DRAFT, not locked`)
- "You said this was wrong. A named human holds that: <seat id>."
- "You said this was wrong." (when nobody holds it)
- "Answered: <outcome>. <reason>", where outcome is one of:
  - "you were covered"
  - "you should have been covered, and a correction follows"
  - "you were correctly not covered"
  - "the record has expired under <policy>"

The seat id is shown because ruling 215's published name does not exist on main. The console would show one line: "Appeal · held by <seat> · '<words>' · answer: covered / should have been / correctly not covered / record expired".

**Red, then green**
- The first test_appeals run against main was `FAILED (failures=9, errors=3)`. Six failures were my fixture's own defect: identical texts were queued by the damper, so I varied the texts. A corrected run against main was not captured.
- With the organ built: `FAILED (failures=1)`, F14 only: `[('card_waiting_received',)] != []`.
- After the clock cure: `Ran 9 tests … OK`.
- Journey 1's red was not captured before the build; it would have been an ImportError on the new module. Its teeth are the sabotages below.

**Sabotage** (each restored byte for byte)
- Journey 1 goes RED on: S1 (owner check removed: `(200,…) != (404,…)`), S4, S10, S11, S12.
- test_appeals alone goes RED, with journey 1 green, on: S2 burst, S3 policy, S5 tenant predicate, S6 assignee-first, S7 clock, S8 seat read naming who asked.
- test_human_act_actor alone goes RED on S9 (fold seat removed).
- S1–S12 ran against appeal.py `f2d77089`. Only the return-dict change that reached `702cb5fe` came after them.
- Two Docker daemon outages, not mine, interrupted S2, S5 and S6 once; they were rerun.

**Final runs at `758fafd42`**, each a separate process, each `OK`: test_api 23, test_damper 57, test_tenancy_guard 11, test_access_matrix 6, test_journey_1 1, test_verification 47, test_suite_integrity 6, test_appeals 9, test_human_act_actor 10, test_stale_clock 21, test_paging 12.
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `check_source()` refused before the re-binding with `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` and passed after it with `source contract OK`.
- The last four modules are beyond your list: my change touched each one's pins or code.
- My first clock predicate (report-carrying cards only) turned test_stale_clock and test_paging RED. Their witnesses build bare waiting cards, so I narrowed it to cards born by an un-anchored appeal.

**Base assertions changed (journey 1, verbatim)**
- `self.assertEqual([v for v in served if "appeal" in v], [])` → that list equals `["GET /api/console/appeals", "POST /api/console/appeals/{appeal_id}/answer"]`, plus a new assertion that both are gated.
- `self.assertEqual(cur.fetchone()[0], 0)` → the same count, now taken after the stranger's refusal, with a message added.
- `{wren, fire}` → `{wren, fire, bare}`.
- Fire's story gains three appeal literals.
- Fire's act list gains three acts.
- test_access_matrix's law and pins did not move: there is no migration, and spine_app already holds S/I/U.

**Register entry and guard**
- Entry heading: "## 32 · 2026-10-11 — the appeal (ruling 252): journey 1's ⑦ walks it and its census admits the seat's two appeal routes, journey 5's sentence is corrected, the human-act census registers `appeal.py`, and the named replay re-binds journeys 1 and 5 (maker 4976; rulings 64, 89, 123 and 235)". The number is provisional.
- Both doors that ruling 123 requires are still owed.
- The guard did not refuse my edit of `stranger_sources.json` (sed exited 0).

**Not done, and why**
- SMS door: its reply gives no id to anchor on, and a keyword would need new sentences.
- "Re-opens it": no statespec edge exists that a member's appeal can perform, and escalation tasks cannot sit on terminal cards. The routed row is therefore the task on the named human, and the card's state is untouched.
- Not built: appeal aging or pages, the departed member's door, and an automatic correction for should-have-been.
- Fork under ruling 236: an un-anchored row's `card_id` is the card it births, against 0004's comment "NULL = un-anchored". The published verifier refuses card-less seals (RED [coverage]). This is reversible.
- Ceilings, marked `ponytail:` in the code: the identity is the self-asserted `reporter_ref` (no member session on main), so a caller who varies it defeats the collapse; collapsed words are dropped; `concerns` cannot be shredded.
- Owed, not mine:
  - The console sentence "Reporter return and appeal are not available for this disposition." and `disposition_read.appeal="unavailable"` are now false (ruling 147).
  - console_api's gated-reads paragraph was already stale and I left it.
- One slip: one command contained a `cd`. It was harmless, since every path in it was absolute.

**Ledger rows the records unit corrects:** J-1.appeals, AC-13, J-1.interrupted, J-1.outsider, J-all.privacy.

**Revert:** `git -C <HOME>/Work/.libration-platform-worktrees/appeals-4976 revert --no-edit 758fafd42 d79169e68`

758fafd42c06f07db4e6181b4b9064e9a455e859
