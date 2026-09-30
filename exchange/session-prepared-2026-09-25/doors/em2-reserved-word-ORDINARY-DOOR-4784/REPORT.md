*Saved by the orchestrator from door 4784 (ordinary door on EM-2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4784: the ORDINARY door on EM-2 (ruling 127). A texted reserved word places the emergency hold and the next beat pages

## Basis
- **Who I am.** I am Door 4784, the ordinary door, running on Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined and cannot observe the setting.
- **Independence.** I made none of what I judge:
  - not plan 4729 and not door 4738's report;
  - not maker 4747's witnesses (`82506f44`, `8bcfe9b7`);
  - not maker 4759's build (`ef3c77bd`, `f7b5fc5c`, `372f1fdb`, `552eeac9`).
  - I spawned no agent, pushed nothing, and used no network and no `gh`.
- **The tips.**
  - Judged: `claude/em2-reserved-word-build-4759` at `552eeac917002ede9aba732627468c285857ed54`, which is six commits on `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
  - W2's `origin/main` is `85434a0e40a8baea4ca094a29e73f407a55e47ff`. `aec4670b` is its ancestor (`merge-base --is-ancestor` exit 0), with one records commit between them.
  - C was read at `cbff5cbe1`.
- **Read whole:**
  - both briefs;
  - `THE_HANDOFF.md` §2, §3 and §8 (with §8.8);
  - `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 28–38;
  - `CHECKER_CHANGES.md`: its header, entries 1–3 and 14–24, and the notes;
  - rulings 123 and 127 verbatim, plus the outline of `RULINGS_2026-09-30.md`;
  - PR-184 and PR-187;
  - plan 4729, door 4738, maker 4747's two reports, and maker 4759's report and brief.
- **Product files.**
  - Read whole: `intake.py`, `tripwire.py`, `quarantine_read.py`.
  - `damper.py`: 1–140, 186–230, 320–1210, and its outline.
  - `app.py`: 1–60, 215–450, 600–833, and its outline.
  - Tests: `test_sms_inbound.py` 405–988, journey 1 85–125, and the helpers the witnesses borrow.
- **What I ran.** Everything ran in my own detached worktree `<S>/4784/wt`, with `SPINE_TEST_WORKER=4784`, one container, sequentially. Every Python run used `-B` with the worktree first on `sys.path`.
- **Clock** (`date`, IST): started Thu Oct 1 02:18:02 2026; last read 03:12:55.
- **Slip, disclosed.** One read-only command began `cd /private/tmp 2>/dev/null;`, which is a `cd` in a command chain and forbidden by the walls. It read the tip's `tripwire.py` and wrote one file under `<S>/4784/`. I did not repeat it.
- **Harness refusal, verbatim.** A `sleep 45; tail …` was refused with: "Blocked: sleep 45 followed by: tail -3 "…/4784/batch-tip.txt" date. To wait for a condition, use Monitor with an until-loop (e.g. `until <check>; do sleep 2; done`). To wait for a command you started, use run_in_background: true. Do not chain shorter sleeps to work around this block." I did not re-issue it. I read the background run's own output file instead.

## Findings (numbered as the unit brief's charges)

### 1. Red first, green at the tip, and the witnesses untouched
- **At `8bcfe9b7`:** `Ran 20 tests in 36.887s` / `FAILED (failures=6)`. There were 0 `ERROR` lines and 0 `FIXTURE` lines; 14 tests were ok, W6 among them. The six reds are at maker 4747's lines:
  - :583, W4a: "intake.engages does not exist…";
  - :614, W4b: `'normal' != 'tripwire_lexicon'`;
  - :716, W1: `'none' != 'engaged'`;
  - :821, W2: `…('queued', True)…`;
  - :866, W3: `('normal', None) != ('tripwire_lexicon', None)`;
  - :914, W5: `'normal' != 'tripwire_lexicon'`.
- **At `552eeac9`:** `Ran 20 tests in 35.581s` / `OK`.
- **The builder did not touch the witness file.** `git diff --quiet 8bcfe9b7 <c> -- packages/spine/tests/test_sms_inbound.py` exits 0 at each of `ef3c77bd`, `f7b5fc5c`, `372f1fdb` and `552eeac9`. The witness commits (18:36:33 and 21:29:16 +0530) precede the build (22:54:01).
- **W4a's table, counted by `ast`:** 84 rows, 84 distinct. That is 44 SMS held + 38 SMS not held + 1 web held + 1 web not held.
- **The stdlib script** `<S>/4747/w4a_rule_table.py` exits 0 under both 3.12.14 and 3.14.3, printing "RESULT all 84 rows agree".

### 2. Ruling 127 against the bytes, and the interpreter divergence
- **The rule as built** (`tripwire.py:337–349`):
  - "ONLY" means every token is reserved: `all(w in _RESERVED …)`.
  - "911 or SOS as its own word anywhere" is `not _ANYWHERE.isdisjoint(words)`.
  - Tokens are `_TOKEN = re.compile(r"[^\W_]+")` (:340), taken over `_fold(text).casefold()`.
  - Other scripts' decimal digits are read through `unicodedata.decimal`.
  - The reading is the hand's (PR-187 (3)): emoji and separated forms are not held, and EMERGENCY or URGENT beside an SMS keyword is not held. The rows pin all three.
  - The web is never reached: the channel condition is in `intake.engages` (`intake.py:41–49`), and W6 plus the web row witness it.
- **The divergence, re-driven on my own plane.** I loaded the tip's `tripwire.py` by file path and excluded NUL and surrogates, which the route refuses (`session.storable_text`, `session.py:556–574`).

  | probe | 3.12 holds | 3.14 holds | 3.12 only | 3.14 only |
  |---|---|---|---|---|
  | `c + "SOS"` | 973,451 | 968,425 | 5,026 | 0 |
  | `"SOS" + c` | 973,404 | 968,374 | 5,030 | 0 |
  | "911" in each digit script | 68 | 76 | 0 | 8 |

  - The 8 digit zeros are U+10D40, 116D0, 116DA, 11BF0, 16130, 16D70, 1CCF0 and 1E5F1.
  - These equal both headers (`tripwire.py:189–202`, `damper.py:386–403`) and the builder's planes. The builder's sets differ from mine only by U+0000, which I excluded.
- **Is CI's 3.12 the one that holds less? Not on the headers' main probes.**
  - On adjacency, 3.12 holds more: those 5,026 / 5,030 code points are unassigned at 15.0.0, so they act as a boundary, and at 16.0.0 they glue.
  - 3.12 holds less on the 8 digit scripts.
  - My own probe found a third class neither header names: 11 OUTLINED LATIN CAPITAL letters of the four words read as the word on 3.14 only.
    - They are U+1CCD8, 1CCDA, 1CCDC, 1CCE2, 1CCE3, 1CCE4, 1CCE7, 1CCE8, 1CCE9, 1CCEA and 1CCEE.
    - `"S"+U+1CCE4+"S"` is held on 3.14 and not on 3.12.
  - The image that ships runs 3.14 (`Dockerfile:58 FROM python:3.14-slim`). CI runs 3.12 (`ai-code-gates.yml:53`).
- **It reaches a person on the fictional campus's own route.** I drove `POST /webhooks/sms/inbound` on 3.14:
  - `"SOS"+U+1C8A` got the plain reply, `overlay='none'` and lane `lep_low_confidence`. By the plane, 3.12 holds it.
  - Garay-digit 911 (U+10D49 U+10D41 U+10D41) got the redirect, `engaged`, and was paged.
  - W4a excludes every table-dependent row (`test_sms_inbound.py:445–451`), so neither CI nor the local gate witnesses either side.
  - Both headers disclose the divergence as OPEN, and the fork is his. The list is incomplete (advisory A4).

### 3. The seventeen sabotages, the end-to-end subset, and mine
- **All 17 of `<S>/4759/sigma/*.diff`**, each applied uncommitted to the tip with `git apply`, then EM-2's two classes (7 tests) run, then restored. `restored-clean True` was printed after every one. Each went red where the builder says:

  | σ | first red |
  |---|---|
  | W1-s1 | :716 (also W2 :830, W5 :916) |
  | W1-s2 | 47 failures: W1 :715, W4b :614, 43 W4a rows, W3 :866, W2 :821 |
  | W1-s3 | :715 (also W3 :868, W2 :821) |
  | W1-s5 | :734 `(None, False) != ({'version': 'v1', 'hit': True}, False)` |
  | W1-s6 | :724 and 7 carve-out rows |
  | W2 | :821 only |
  | W3 | :866 only |
  | W4a raw-casefold | 6 rows |
  | W4a no-digit-mapping | 3 rows |
  | W4a substring | 9 rows |
  | W4a channel-dropped | the web row, plus W4b :616 and W6 :973 |
  | W4b | :614 |
  | W5 σ4 | :914 |
  | W6 | :967 |
  | OWN-underscore | rows `911_` and `sos_help` |
  | OWN-empty | rows 🆘 and `!!!` |
  | OWN-verdict-every-channel | :979 |

- **The end-to-end subset (doctrine S2)** is journey 1, the living loop, the terminal organ and the overlay release. Under each σ below it gave `Ran 60 tests … OK`:
  - the channel σ (W4a-channel-dropped): 126.6 s;
  - W6-hold-without-channel: 128.6 s;
  - the overlay σ (W1-s1): 120.7 s.
  - This confirms the builder: no test in that subset refuses them.
- **Mine** (diffs in `<S>/4784/sigma/`):
  - `_ANYWHERE={"911"}`: **red**, at 8 W4a rows and W3 :866.
  - The sealed verdict's `"hit": held` in place of `rw`: **survives**. `test_sms_inbound`, `test_overlay_release` and `test_intake` gave `Ran 48 tests … OK` (advisory A3).
  - `.casefold()` dropped: **survives**. Six modules gave `Ran 97 tests … OK` (advisory A2).
  - `intake_report`'s `rw` computed on `content_text.splitlines()[0]`: **survives** the same 97 tests.
    - Driven under it, "…is stuck\ncall 911" got reply redirect True and lane `tripwire_lexicon`, but overlay **`none`**.
    - At the tip the same text is `engaged`.
    - This is B1's evidence and advisory A1.

### 4. The false-alarm cost until EM-1 (F-3)
- **The drive** (seed campus, one on-call row, one signed beat). "EMERGENCY" and "room 911 heater broken in the fictional hall" each got:
  - the reply `SMS_EMERGENCY_REDIRECT + " Your report was received."`, whose constants the diff does not touch;
  - `emergency_redirect` True, `engaged`, lane `tripwire_lexicon`;
  - sealed `reserved_word {v1, True}` beside `tripwire {v1.6, False}`.
- **The beat:** `errors {}`, discovered 4, `pages {'sent': 4}`. The list tuple was (manual_required, no_compatible_predecessor, discovery_only, recorded_seam).
- **The operator's acts:** acknowledge 200, claim 200, confirm **409**: "the overlay is 'engaged', not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered…".
- **The render route refuses a texted SOS** with 409 ("This endpoint cannot confirm a web deflection for this report.") and stages nothing past `report.received`.
- **So a false alarm's card has no lawful close until EM-1**, as F-3 says.
- **The operator's view.**
  - The lane is raw: the queue row's `intake_priority`, which `Storm.tsx:139` renders as-is.
  - A destroyed texted SOS renders loud in `Quarantine.tsx:314`.
  - The handoff codes reach the operator only through the API: no consumer exists in `web/src`.
  - The ledger words for `page.sent` and `redirect.handoff_progress` are null (`lexicon.ts:245`, `:272`).
  - **No design door is owed.** `git diff --stat aec4670b 552eeac9 -- web design` is empty, and ruling 147 / PR-177 key on a change to a screen.
- **AC-14.** Its row stays AMBER / UNMEASURED (`CAPABILITY_LEDGER.md:150`), and nothing claims the per-lane ceiling for the SMS decision. That is no risk to a claimed floor. But the hand's reading recorded with ruling 127 promises the precision "measured against AC-14's floor and reported", and EM-2 does not measure it (advisory A7).
- **A campus that is not synthetic:** "SOS" is held. The beat's error is "HandoffRefused: This handoff unit serves the fictional enclosure only."; there are 0 episodes and 0 pages.

### 5. The words-only journey-1 commit `f7b5fc5c`
- **My own AST comparison** (docstrings neutralised, `assert*` attribute calls counted):
  - `ef3c77bd`: 96;
  - `f7b5fc5c`: AST-equal True, 96;
  - `552eeac9`: True, 96;
  - `aec4670b`: True, 96;
  - control `9cbb570b`: **False**, so the comparison can fail.
- **The hunk** is one, `@@ -104,8 +104,13 @@`, inside the module docstring. The strike-and-date idiom `~~…~~` is the precedent's own: `8255e63d` in the same file, and `quarantine_read.py:91` and `:260`.
- **Every corrected sentence is true of the built bytes:**
  - the redirect AND the hold (my drive, W1);
  - "paged as an SMS tripwire card is": the same pass 1b and pass 5 path, and no page off the fictional enclosure;
  - "witnessed in `test_sms_inbound`, not walked here": true. Journey 1 texts no reserved word, and it gave `Ran 1 test in 20.544s` OK.
- **Signature (ruling 123, condition 1).** I sign the bytes of `packages/spine/tests/test_journey_1_member_reports.py` at `f7b5fc5c`: sha256 `ff616c264f4b5de738f6016adf7b85d29282dd76a36d1391c2ae7d78311e7ab4`. That equals the digest `372f1fdb` binds, and the file is unchanged at `552eeac9`.
  - This signature is on those bytes only. The unit is refused below on B1, which lies in `app.py` and `tripwire.py`.
  - If B1's cure leaves journey 1 byte-equal, this signature stands.

### 6. Rule 36
- **Measured at `85434a0e`:** `exchange/PRESUMED_RULINGS.md` has 188 `## PR-` headers, the last PR-188, and both `## PR-184 ` and `## PR-187 ` are present. At `aec4670b` it has 154, the last PR-154.
  - **The brief's "PR-154 the last presumed ruling on main" is true of `aec4670b` and false of `85434a0e`.**
- **Rulings 123 and 127:** present at both tips. `6192c2f3` added them and is an ancestor of `aec4670b`.
- **Rulings 64 and 89:** in `RULINGS_2026-09-24.md` at `aec4670b`.
- **What the six commits cite:**
  - ruling 127 (20 mentions in added lines);
  - ruling 123 (four commits);
  - ruling 64 (`372f1fdb`);
  - PR-187 (1) and "PR-184's D-8" (`f7b5fc5c`'s body).
- **On a landing based on `85434a0e` or later, every citation is lawful and nothing need be dropped.** On the branch's own base `aec4670b`, PR-184 and PR-187 are absent, so the landing must be re-cut on `85434a0e` or later.
- **Rule 38 is a separate matter.** The added text cites door 4738 (13 mentions) and plan 4729 (5), and the commits cite the maker reports. `git ls-tree` finds none of them at `85434a0e`, and `RETRIEVABLE-2026-09-30.md` pins none (advisory A5).

### 7. Register draft, instruments, partition, seconds, ledger, evidence map
- **The map (475 → 477), cross-run both ways.**
  - `archmap --check` is byte-equal at the tip and at the base.
  - The base's map over the tip's tree exits 1: "differs … at line 15, committed 475, generated 477".
  - The tip's map over the base's tree exits 1: "committed 477, generated 475".
  - This is ordinary, by register entry 3's consequence.
- **Bound files.**
  - The top-level keys are equal.
  - `reviewed_base` (`ac26388c7d81…`) and the 6 `required_ids` are unchanged.
  - The 14 names are unchanged and in order.
  - Exactly one digest moved (journey 1), and of the 14 bound files only journey 1 changed.
- **Sealed fifteen:** `git diff --quiet` exit 0.
- **Canon, `exchange/`, `evidence/`, `session/`, `fix_plan.md`:** exit 0.
- **Paths:** exactly nine.
- **`check_landing`:** "✓ all five checks clean" (6 commits; person-data clean over 740 added lines).
- **Partition.** It is identical at the base and the tip: whole-partition sha `36018d23f226b66c` both, 153 modules, `[26, 26, 26, 25, 25, 25]`, with `test_sms_inbound` in shard 5.
- **Seconds.**
  - `test_sms_inbound` went from `Ran 13 tests in 17.574s` (base) to `Ran 20 tests in 35.581s` (tip): **+18.0 s to shard 5**, one run each.
  - Shard 5's 25 modules, summed from my own sequential per-module runs at the tip: **530.4 s wall** against the sealed 1,800-s cap. That is local; the CI factor is unknown.
  - `test_governed_handoff` is in shard 6. It is byte-unchanged and texts no reserved word (grep). EM-2 moves nothing there, and I did not re-run its 631 s.
- **Register draft:** the right shape against entries 14 and 23; its particulars are in advisory A9.
- **Ledger:** see advisory A10.
- **Evidence map** `evidence/maps/journeys-2026-09-24.md:109`: **no dated line is owed.**
  - The map describes `origin/main` `187deac9` on 2026-09-24, and line 109 was true of it.
  - The precedent `7bd83e50` appended a note only for lines false from the map's own date.
  - Journey 1's corrected sentence no longer cites it.

### Standing charges not covered above
- **3 (the build against the plan).**
  - Four of the five consumers read `engages`:
    - `priority_of` (:450), which also serves the quarantine read with the claimed channel (`quarantine_read.py:310`);
    - the burst carve-out (:891);
    - the lane line (:900);
    - the reply (`app.py:826`).
  - `intake_report` computes `hit` and `rw` itself (the hand's A11, and the builder's departure 3).
  - The floor keys on `held` (:155).
  - `reserved_word` is sealed on `member_sms` only (:167–171).
  - `priority_of`'s channel parameter is keyword-only.
  - The dead import is gone, and no test references `damper.tripwire_hit`.
  - I brute-forced every single-code-point substitution whose `.upper()` spells a retired keyword: **0** texts the retired tuple forced are not held now, on either interpreter.
  - No SQL, lock, transaction or migration is added. The floor comment's re-word became a dated append (named, lawful).
- **4 (what the machine may not do).**
  - It sends nothing: attempts `[]`.
  - The reply is unchanged and claims no page.
  - There is no seal for SMS (render 409, confirm 409).
  - The web is untouched (W6).
  - `TRIPWIRE_VERSION` stays v1.6, and `test_corpus` is green.
  - `reserved_word_hit` cannot raise.
- **5 (privacy and tenancy).**
  - The sealed addition is `{version, hit}` and nothing else.
  - I scanned 14 blobs (the pages, the `page.sent` payloads, the progress facts and the beat report) and 2,370 bytes of captured logging for every number and phrase: **0 hits**.
  - The incumbent `_actor.ref` (the sender's number, door 4695's A6) is unchanged by EM-2.
  - The added test SQL carries its tenant: `test_tenancy_guard` green.
- **10 (lean).**
  - Nothing is added beyond `engages` (five callers) and one constant (two readers).
  - The duplicated formula is named in `engages`' docstring.
  - The `ponytail:` note names its ceiling and its upgrade.
  - `.casefold()` is load-bearing for 415 code points but unwitnessed (advisory A2).
  - I re-measured the cost at the 20,000-character cap: `reserved_word_hit` 1.23–3.93 ms, `tripwire_hit` 9.36–10.74 ms (one run on a contended machine).
- **Whole modules at the tip, run by me, every one `OK`:**
  - test_sms_inbound 20, sms_help 4, overlay_release 11, deflection_channel 12, intake 17, damper 57, console_quarantine 25, api 23, corpus 53, triage 19;
  - journey_1 1, living_loop 20, human_act_actor 10, suite_integrity 6, archmap 13, capability_ledger 3, fictional_register 13, pii 14, stranger 34;
  - drain_worker 14, terminal_organ 28, tenancy_guard 11, console 54, pipeline 82;
  - the rest of shard 5: assignment 28, cascade 13, client 28, console_freeze 15, console_panel_sentences 16, criteria_seal 34, door_verdict 58, gate_shards 15, journey_5 1, member_surface_floor 4, notice_templates 47, proof_chain 1, q34_q35 2, reassess_rides_order 6, route_properties 26, send_policy 10, store_hold_upgrade 1, taxonomy 8, walk_join 1.
  - The batch printed "DONE worst exit 0". Wall times are per module in `<S>/4784/batch-tip.txt`.
- No web work was done, so vitest was not run.

## What a person sees
- **The texter** of "SOS", "EMERGENCY", "call 911 now", or a false alarm such as "room 911 heater broken":
  - The reply leads with "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received. Your report was received." These are the incumbent, unseated machine words (F-2), and the duplication is incumbent.
  - Nothing says whether anyone was paged. Nothing sends.
  - "EMERGENCY HELP" gets the ordinary reply, with the safety line last and no hold.
  - On 3.14, "SOS" glued to a letter assigned in Unicode 16 gets the ordinary reply; on 3.12 it is held.
- **The operator:**
  - The card sits at the top of the queue with the raw `tripwire_lexicon` lane. The code names the lane, not the cause.
  - Through the API the handoff reads `manual_required / no_compatible_predecessor / discovery_only / recorded_seam`.
  - The operator can acknowledge and claim.
  - Confirm answers 409 with a sentence naming a render that can never happen for a text. A false alarm cannot be closed until EM-1.
- **The maintainer:** discovered and `pages.sent` each rise by one per held text. On a campus that is not synthetic the beat names "HandoffRefused: …fictional enclosure only." every beat.
- **The verifier:** the chain `report.received{reserved_word v1 true, tripwire v1.6 false}`, then `redirect.handoff_progress{discovered}`, then `page.sent`. The published verifier returns GREEN (W1 leg 10, green at the tip).
- **The web reporter:** unchanged (W6).

## BLOCKING
**B1. A false statement in product text that lands.** `packages/spine/api/app.py:713–716` (the `sms_inbound` docstring) says: "`intake.engages` is the one answer the hold, the lane and this reply's redirect all read." **The hold does not read it.**
- `intake_report` places the overlay from its own `held = hit or rw` (`intake.py:128–133`) and never calls `engages`. The unit knew this: `engages`' own docstring says "`intake_report` below computes the same two parts once each" (`intake.py:45–46`), and the builder's report names it as departure 3.
- `tripwire.py:335–336` carries the same overclaim in weaker words: "`intake.engages` is where the two become one answer for a text".
- The false sentence asserts the one property the plan's design existed to guarantee ("so the tripwire path and the reply path cannot disagree", plan §1.2), a property the hand's A11 traded for computing once.
- My sabotage shows the claim is enforced by nothing. With `intake_report`'s `rw` computed on the first line only, 97 tests in six modules (the EM-2 witnesses, journey 1, the living loop, the terminal organ, the overlay release, intake) stayed `OK`. Driven under it, a two-line text ending "call 911" got the redirect reply and the `tripwire_lexicon` lane while its card stayed `overlay='none'` and was never paged. That is exactly the "answered by a machine and held by nobody" failure ruling 127 cures.
- A maker who trusts this docstring and widens `engages` alone would reproduce it. That is a live prospect: PR-184 puts 🆘 and the separated forms to the founder.
- **Cure (the minimum that lifts this block):** a words-only correction, by the builder or another maker, of `app.py:713–716` and `tripwire.py:335–336`, so they say that `engages` answers the lane, the carve-out, the quarantine lane and the reply, and that `intake_report` computes the hold from the same two parts.
  - Advisory A1's witness, or one shared helper that both call, would restore the guarantee itself.
  - A re-check by this door is needed, and it is small if journey 1 stays byte-equal.

## Advisory
- **A1. The hold's own expression is witnessed on only a handful of short ASCII texts.**
  - The first-line σ (B1) survives 97 tests.
  - Cure: a witness by a maker who is not the builder that drives W4a's SMS rows, or at least a multi-line and a dressed subset, through the real webhook and asserts `overlay == engages(text, "member_sms")`. Or have `engages` and `intake_report` share one `(hit, rw)` helper.
- **A2. `.casefold()` in `reserved_word_hit` is load-bearing and unwitnessed.**
  - `_fold` emits an ASCII capital for 415 code points (it lowercases before NFKD).
  - The σ that drops `.casefold()` survives 97 tests.
  - Cure: add a table-independent row, `"\U0001F142\U0001F13E\U0001F142"` (🅂🄾🅂) or math-bold "𝐒𝐎𝐒". Both are held on 3.12 and 3.14 only through casefold (measured).
- **A3. The truth of the sealed verdict is unwitnessed.**
  - `"hit": held` in place of `rw` survives 48 tests, and a tripwire-held SMS would then seal a false reason.
  - Cure: one leg asserting that an SMS tripwire text seals `reserved_word {v1, False}` beside `tripwire.hit` True.
- **A4. Both divergence notes are exact for their probes but not exhaustive, and they do not state direction beside the shipping interpreter.**
  - Unnamed: 11 outlined Latin capitals (U+1CCD8…1CCEE) and the 1 and 9 of 8 new digit scripts read as the word on 3.14 only.
  - 3.12 holds more on adjacency and less on these, and 3.14 ships.
  - Cure: dated appended notes in both headers.
- **A5. The landing: cut it on `85434a0e` or later, and carry or pin the reports the text cites.**
  - Rule 36: PR-184 and PR-187 are present only from `85434a0e`.
  - Rule 38: door 4738, plan 4729, and makers 4747 and 4759 are cited in product comments and commit bodies and are on the records branch only.
- **A6. "Put to him in the digest" appears in `tripwire.py:328` and in every commit's `Landing-Basis`.**
  - C's `exchange/digests/2026-10-01-night.md` names EM-2 as built but carries no line putting the reading of "ONLY", of the fold or of "as its own word" to him.
  - Make it true before landing, or say "to be put".
- **A7. The hand's reading recorded with ruling 127 ("measured against AC-14's floor and reported") is not met.**
  - The landing and the digest should say it is owed at TW-2.
  - They should list the false-alarm shapes the rows pin as held: "Room 911", "911.5", "$911", "sos@example.edu", "911-555-0100", and "SOS button in lot C is broken".
- **A8. Sentences that restate the tripwire-only floor now omit the texted word (§3.15):**
  - `damper.py:1017–1018` (the drain comment), `:1203–1204` (the readmit docstring) and `:1074–1075` (`sweep_expired_keys`: "non-tripwire arrivals");
  - `statespec/model.py:414–415` and `TRANSITIONS.generated.md:33`, which follow canon's cell, F-4 and his;
  - `tripwire.py:340`'s "letters and digits": `[^\W_]` is letters and every numeric.
  - Cure: dated notes.
- **A9. The register draft.**
  - Date the entry by the landing.
  - Name `f7b5fc5c` where it says "After that commit".
  - Give condition 4 its time and a retrievable home, as entries 14 and 23 do: the refusal log reads 23:03 IST, before `372f1fdb` at 23:04:32 +0530.
  - Add MB-1 to the ceilings. `claude/mb1-receipt-door-witness-4766` (`604cfc7d`) changes journey 1 at `@@ -97,8`, next to EM-2's `@@ -104,8`, and moves the same contract line.
  - Condition 1 is this door's signature on `ff616c26…`.
- **A10. The ledger.**
  - J-1.distress AMBER → AMBER is right.
  - Its clause "an SMS tripwire card keeps `engaged`…" should cover a reserved-word card too (F-3).
  - W1 qualifies for E\* by §2's letter; admission is the hand's under ruling 159, door-checked.

## Could not verify
- Every line of `app.py` (1,608) and `damper.py` (1,453). I read the regions and outlines named in Basis.
- CI's 3.12 run of the module. This machine's 3.12 has no psycopg or fastapi, so I drove 3.12 at the rule level only (plane and stdlib script), never through the route.
- Whether the hand's readings have already been put to the founder anywhere but the digest files I read (advisory A6).
- The storm of about 100 pages. It was not driven; plan §1.6 and door 4738 computed it.
- AC-14 precision. Nobody has established it.
- The CI factor on shard 5, shard 6's total, and `test_governed_handoff` (not re-run).
- The revert paths. None was run.
- Merge conflicts with r17, MB-1 or EM-1. I compared hunk ranges only.
- Ruling 123's own question. That is door 4785's, and I ran neither `check_source` nor the replay.
- Whether W2's `origin/main` ref is live. There was no network.
- My effort setting.

## Closure
- **Container.** `spine-intake-test-pg-4784` was removed with `docker rm -f -v`. The incumbent `SmsInbound` class leaves it up after its run; the class cleanups removed the rest. `docker ps -a --filter name=spine-intake-test-pg-4784 -q | wc -l` returned 0. I touched no other container.
- **Worktree.** It was clean before removal (porcelain 0). `git -C W2 worktree remove <S>/4784/wt` exited 0, and `worktree list | grep -c scratchpad/4784` returned 0.
- **Processes.** None of mine is running.
- **What I wrote.** Only under `<S>/4784/`:
  - scripts: `run.py`, `sigma.py`, `batch.py`, `plane.py`, `casefold.py`, `casefold2.py`, `foldset.py`, `sq.py`, `shards.py`, `sum5.py`, `astcmp.py`, `drive.py`, `drive2.py`, `drive3.py`;
  - outputs: the plane and foldset JSONs, `tripwire-tip.py`, the result texts, `sigma/` (4 of my diffs) and `logs/`.
  - The σ edits were made only in my scratch worktree. Each was restored and proved clean.
- **What the harness refused:** the `sleep`, quoted in Basis.

REFUSED
