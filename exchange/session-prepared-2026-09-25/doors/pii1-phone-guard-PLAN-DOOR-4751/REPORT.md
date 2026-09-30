*Saved by the orchestrator from door 4751 (PII-1 plan door)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4751: plan door on PII-1 (the person-data guard sees a number written in E.164), investigator 4748's plan

## Basis
- **Who.** I am door 4751, an Opus 5.5 sub-agent, run as my definition sets it (extra-high effort; the founder asked for high). I cannot read my own effort setting from inside the run. I made none of what I judge: not the plan, not its probes, not the finding it cures, not any witness. I spawned no agent.
- **Tips.**
  - Judged against `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, confirmed in W2's object store: `git rev-parse origin/main` returned that sha.
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read from the object store only.
  - Records checkout C at HEAD `83721028b`, read-only.
  - The plan: `C:exchange/session-prepared-2026-09-25/investigations/pii1-phone-guard-E164-PLAN-INV-4748/PLAN.md`.
- **Read whole:**
  - both of my briefs, and investigator 4748's brief;
  - the plan;
  - THE_HANDOFF §2, §3, §4.7 and §8;
  - TESTING_DOCTRINE whole;
  - STANDING_AUTHORITY rules 28, 36, 38 and the 2026-09-14 amendment (:220);
  - CHECKER_CHANGES entries 1–8 whole, plus the headings of 9–24;
  - rulings 6 of 2026-09-05; 63, 64, 88 and 89 of 2026-09-24; 126 and 127 of 2026-09-30; ruling 159 (in C); SR-2 in the decision brief;
  - `packages/spine/pii.py` whole and `test_pii.py` whole;
  - `test_fictional_register.py` :1–560, :840–940, :1100–1150 and :1425–1538.
- **Read in part:**
  - `check_landing.py` :345–372, :815–918, :955–1065;
  - pipeline :775–850, :1280–1500;
  - worker :415–445, :585–700, :1627–1808, :2235–2260;
  - prompts :555–660, :745–775;
  - app.py :618–860;
  - session.py :2695–2790;
  - test_living_loop :90–200, :400–640;
  - G-1 of R0-RECORD, read with digits stripped;
  - PLAN-V2's phone lines, read through my own digit mask.
- **Ran.** Everything ran in my own detached scratch worktree `<S>/4751/wt` at `aec4670b` and in my own container `spine-intake-test-pg-4751`. Every script and output is under `<S>/4751/probe/`. Every probe value was built at run time. Output was shape names, booleans, paths and counts only; a final scan found 0 long digit runs outside 555-01xx in the 15 output files.
- **Clock:** `date` read `Wed Sep 30 21:24:50 IST 2026` at the start and `22:06:14 IST` at closure.

## 1. The blind spot and the cure, re-measured (`blind.py` → `blind.out`)

**How the table was read.** Each cell gives three readings of one shape: `PHONE.findall` (Y seen, - missed), `non_fictional_pii` (p = phone, . = none) and `addresses_a_person` (T/F). The three columns are main, the cure with today's unanchored rule, and the cure as planned.

**The plan's table holds, row for row:**

| shape | main | cure with unanchored rule | cure |
|---|---|---|---|
| `+` then 8, 9 or 11–15 digits: bare, in prose, sentence-final, JSON, `To=/From=`, glued on both sides, hex letter after, hex letter before, `whatsapp:+…` | `-.F` | `YpT` | `YpT` |
| `tel:+…` / `sms:+…` | `-.T` | | `YpT` |
| `+` then 7 digits; `+` then 16; `%2B`; `00` prefix, separated or not; 11-digit run starting 1; 7-digit local | `-.F` | | `-.F` (unchanged) |
| repo's own SMS fixture shape `+1 555 01xx` | `-.F` | | `Y.T` (the plan's D-1 point) |

**Shapes a person would plausibly type, or a provider send, that the cure still misses and the plan does not name.** Every one reads `-.F` at main and under the cure:
- an international number without its `+`, longer than 11 digits (12-digit runs starting 4 and starting 9 measured);
- `+ ` with a space after the plus;
- 3+7 groupings: `NPA NXXXXXX`, `(NPA)NXXXXXX`, `+1 (NPA) NXXXXXX`, `NPA.NXXXXXX`;
- slash separators: `NPA/NXX-XXXX`, `030/NNNNNNNN`;
- national trunk forms: `0NNNN NNNNNN`, `06 NN NN NN NN`;
- `+44 (0)…`;
- international groupings the `+CC` branch cannot group: `+33 6 NN NN NN NN`, `+91 NNNNN NNNNN`;
- non-ASCII separators and digits: NBSP, the non-breaking hyphen U+2011, en dash, thin space, a bidi-wrapped contact-card copy carrying U+2011, full-width digits, a full-width plus.

All of these already exist at main; none is introduced by this unit. See A3.

## 2. Every hard-won boundary survives
- **The diff is two hunks and nothing more.** My scratch cure against main differs only in the appended alternative and the anchored rule. The hex look-arounds and the Q-39 branch are byte-identical.
- **The module's own tests are green under the cure.** I ran them with the walk narrowed to exclude the walled paths, which were never opened:
  - `test_the_TELEPHONE_pattern_is_not_vacuous`, `…does_not_cry_wolf`, `test_a_PLANTED_violation_is_caught` and `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`: `Ran 4 tests in 3.971s` / `OK` (at main: `Ran 4 tests in 4.103s` / `OK`);
  - `PiiDetectorTest`, which includes `test_the_Q39_NANP_band_as_ruled`: `Ran 9 tests in 0.000s` / `OK`.
- **The existing pin still holds.** `a28583fa…` still matches its hit, and 0 of main's 32 spans are absent under the cure.
- **Classes that stay quiet under the cure:** sha256 hex, git id, uuid4, epoch in seconds and in milliseconds, ISO `+00:00` and `+05:30`, basic `+0530`, RFC 2822 date, 11-digit run id, semver, pre-release, a Python local version, a diff hunk header, `1e+10`, `+053000`.
- **Classes the new branch fires on (`quiet.out`):**
  - semver build metadata of 8 or more digits;
  - `vX+NNNNNNNN`;
  - `now+86400000`;
  - signed quantities of 8 or more digits;
  - a form-encoded body in which the space before an 8-digit number is encoded as `+`.
- **Base64 digests.** 0 of 200,000 random sha256 digests and 0 of 200,000 sha512 digests fired. One was constructed: `base64(sha256(str(i)))` at i = 4,832,021 fires under the cure and not at main. So the planned comment "no digest … carries one" is false for base64 (A1). All of these are over-refusals, the fail-safe direction, and none is in the tree today.
- **The plan's §1 sentence "a shape no earlier branch can match" is inexact.** `+` then ten digits starting 2–9 was matched by branch 2 as the ten digits alone. Under the cure the hit starts at the `+`, 11 bytes long. Measured consequence: fiction written `+NPA55501xx` goes from admitted at main to refused under the cure. No tree hit moves, so no pin moves (A2).

## 3. The anchored admission rule
**The hole is confirmed by construction.**

| shape | main | cure with unanchored rule | cure |
|---|---|---|---|
| straddle bare ten (area code x55, exchange 501) | `Y.T`, admitted | | `YpT` |
| its E.164 spelling | `-.F` | `Y.T`, admitted | `YpT` |
| `+44 555 01xx` | `Y.T`, admitted | | `YpT` |

**Every fiction form I built is admitted, reading `Y.T` under the cure:** `+1 NPA 55501xx`, `+1 55501xx`, the bare ten, dashed, `+1-555-01xx`, `1-NPA-555-01xx`, `(NPA) 555-01xx`, `+1 NPA 555 01xx`, `+1(NPA)555-01xx`, `+1 (NPA) 555-01xx`, `tel:+1NPA55501xx`.

**In the tree:** the anchored rule refuses 15 hits in 5 files, against 13 unanchored. The extra two are `test_send_worker.py:306` and `:316`, as the plan says.

**Refused under the cure at run time but admitted at main (`non_fictional_pii` returns `[]` at main and `['phone']` under the cure):**
- (i) straddles (correct);
- (ii) a non-`+1` prefix before fiction digits (correct by the register's own definition);
- (iii) fiction followed by a trailing digit: the `:183` f-string's nine-digit forms;
- (iv) the canonical short fiction followed by a separated 2–4-digit group, for example "Call +1-555-0142 24 hours a day", "Text +1 555 0142 24/7" and "+1.555.0142 20 min". Branch 3 takes in the trailing group and the anchored rule then refuses the whole hit;
- (v) `+NPA55501xx`, through the span shift in §2.

**Which of those reach a person.** None reaches a real person: real numbers are refused both before and after. Classes (iii)–(v) are false refusals of fiction on the fictional campus:
- an operator gets the 422 "non-fictional person-data (phone) in the operator's typed line…" about a fictional number;
- a notice carrying such a value is not drafted;
- a fiction report lands with a human instead of the mind.

These are fail-safe under Q-39 ("over-refusal parks a card to a human"). The plan does not name (iv) or (v) (A2).

**Reader modules under the cure:**
- with the database, `test_pii test_console_instruction test_notice_templates test_sms_inbound test_prompts test_corpus test_lifecycle test_send_worker test_reason_visible test_replay`: `Ran 269 tests in 293.577s` / `OK`. So the fixture values the plan moves pass every runtime guard; they trip only the tree scan;
- without the database, `test_check_landing test_session_tool test_landing_control`: `Ran 317 tests in 116.185s` / `OK`.

## 4. The false-positive cost (counts over a walk that excludes the walled paths)
**My walk.** `git ls-files` at main, with the scanner's own suffix, vendor and self exclusions, minus the 43 walled tracked paths, which were never opened: 1,697 files, 52.8 MB.

**The tree (`treescan.out`):**
- main has 32 hits; the cure has 344: 312 new spans, and 0 of main's spans absent;
- 297 of the new spans are admitted fiction, in 61 files: root 4, db 5, evals 1, evidence 74, exchange 3, packages 210;
- 11 are eight-digit forms that are refused;
- 2 are nine-digit forms, admitted only under the unanchored rule;
- 2 are eleven-digit forms that are refused;
- refused hits: 13 in 5 files unanchored, 15 in 5 files anchored, at exactly the plan's lines; main refuses 0.

**The last ten landings (`landings.out`).** Landings were grouped by the rebase merge's committer timestamp: 70, 3, 5, 7, 15, 10, 3, 53, 1 and 1 commits. Their added lines were 27,886 / 799 / 1,077 / 1,535 / 2,623 / 3,847 / 1,064 / 37,230 / 3,279 / 840. None touches a walled path. Replaying check 5's own reading gave 0 phone-refused files in every range under main, under the cure with the unanchored rule, and under the cure.

**r17** (`aec4670b..d3c31be4`): 28 paths and 4,771 added lines (the plan's figure), with 0 refused.

**What rests on the walled read.** Every itemised figure the plan rests on reproduces without the walled read. The plan's walk of 1,739 equals my 1,697 plus 42 walled files: the 43rd walled path is a `.sha256` that the walk drops. The one thing that rests only on the plan's disclosed slip is that no walled path carries a span the cure newly refuses (Could not verify).

**Timing.** One pass takes 3.63 s at main against 3.69–3.72 s under the cure, for two passes per run.

**C's exchange tree at `83721028b`.** 34,820 files were scanned (10 walled paths excluded). Main already refuses 12,595 runs there. The cure adds 143 runs in 115 files, 116 of which are admitted only by the unanchored rule. The plan measured 139 in 114 files, with the same 116, at `6f5db3c3`. The addition is marginal against what main already refuses.

## 5. The three landed records and the pins
**What the three values are**, value-free:
- `research/FORK_SWEEP_RAW.md:447`: 11 digits, `+1555…`, on the same line as the existing pinned bare spelling;
- `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:98`: 11 digits, `+1555…`;
- `fix_plan.md:17788`: 8 digits, `+1555` plus four digits outside 01xx.

Main sees none of them. Each byte string occurs once in its file. All three are 555-prefixed, so none is an assignable number.

**Bypass answer: NO.**
- Every main hit survives under the cure, either with the same span or `+`-extended.
- Anchored admission is a subset of unanchored admission.
- The three new digests are of `+1555…` strings, which main's pattern cannot produce as a hit and which a shifted `+[2-9]…` span cannot equal. So no hit main refused is admitted after.
- Check 5, the template, console, prompt and corpus guards, and the pause apply no pin, and each refuses strictly more.
- The pin on the pins moves from 1 row to 4, exactly what the unit adds.

**Narrowest form.** One value in one file is narrower than ruling 6's "one address under one directory". A (path, line, digest) triple would be narrower still, since `fix_plan.md` is append-only, but the table has no such form. Each digest can be reversed by enumeration (C's `copy-report.py` says so of its own list); that adds no exposure, because each value already sits at its pinned path.

**F-1** is stated fairly: it is conditional, offers three options and gives recommendations. It omits the test's own text "a row is a ruling, and a ruling shows in the diff" (`test_fictional_register.py:1479-1480`) (A9).

**V1n** (option b) measured: 2 new spans, and 2 refused hits in 2 files (FABLE and FORK_SWEEP_RAW), as the plan says.

## 6. What a person sees after the cure (driven at main, with the cure applied in my scratch worktree only; `w1-cure*.out`, `w1-main.out`)
**Web leg and SMS leg.**

| | at main | under the cure |
|---|---|---|
| intake | `disposition=admitted` | `disposition=admitted` |
| `emergency_redirect` (a non-danger text) | False | False |
| steps whose prompt carried the number | `['u1','u2','u3','u4','u6','u7','u8']`, 7 model calls | `[]`, 0 model calls |
| card state | walked by the mind | `base=triage_review` |
| sealed events | | `['report.received','understand.pipeline_degraded']`, `build_failed` = `PersonalDataInPrompt` |
| `ai_runs` rows for the card | | 0 |

Under the cure the card is also in the queue.

**Nothing echoed the number in:**
- the intake responses;
- the beat output;
- any event payload, sealed or staged;
- the ledger;
- the 21 captured log lines.

**The operator's queue does carry the report's words, number included.** That is the person asking to be called back, shown to the human who will call.

**Emergency leg: an SMS reading "911 … call me on" plus the number.** Identical at main and under the cure:
- the reply leads with the redirect and does not echo the number;
- the overlay is `engaged` at intake;
- the handoff organ, which runs first in `beat` before understanding (`worker.py:1719-1722`), reports `discovered 1, entered 0, failures 0, held 2, manual 0, pages 3` in both runs.

The only difference is the card's base: `active` at main, where the mind routed it, and `triage_review` under the cure.

**So what a person is owed at the floor does not depend on the mind:** the redirect, the engaged hold and the page.

**What does depend on the mind** is machine triage: urgency, routing to an owner, and U1's recall-biased `emergency_like`. At main, every separated-form number already goes to a human the same way.

"Lands with a human, unread by the machine" is the ruled outcome (Q-39). A path in which the machine reads the report with the number masked would keep triage; that is a product question and a founder fork, not this unit's (A12).

## 7. The witnesses W1–W5
- **W1, my own scratch build of §5.** At main, both legs fail at `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'] != []`, with `FAILED (failures=2)`; under the cure the run is `OK`. My three-test run took `Ran 3 tests in 17.311s`. With a W1-shaped module in place, `test_suite_integrity` gave `Ran 6 tests in 36.153s` / `OK`. The cured guard reads that module file as `[]`, with 0 hits.
- **W2.** At main all five forms are invisible, so each subTest fails. unittest counts each failing subTest as a failure (measured: one test with five failing subtests counts 5). The witness maker will therefore see `FAILED (failures=5)`, not the plan's `(failures=1)` (A4).
- **W3.** Green at main and under the cure. The σ that drops `(?!\d)` turns it red. **The σ that lowers the floor to 7 digits turns none of W2–W5 red** (`sigma.out`), so the plan's "σ with signal" claim is false for W3 as listed (A5).
- **W4.** At main all seven forms read `[]`, as predicted.
- **W5.** At main the refused side is admitted, as predicted. The admitted side's `+12125550134` and `+15550151` also read `addresses_a_person` False at main.
- **My own sabotages, one hunk each:**

| sabotage | which witness turns red |
|---|---|
| hex look-behind on the new branch | **none** |
| drop `\Z` from the rule | **none** |
| drop `\A` from the rule | W5 |
| new branch accepts `+1` only | W4, W5 |
| rule accepts any `+CC` | W5 |
| hex look-ahead on the new branch | W2, W4 |
| unanchored rule | W5 (W1 stays green) |

  (A6)
- **Literals.** W2's literals are fiction. W3's are not phone-shaped. W4 and W5's refused side are assembled at run time. No witness writes a real-shaped literal.
- **Cost and shard.** Partitioning 153 modules plus the new name moves 0 modules. The new module lands in shard 4 of 6, with shard sizes 26, 26, 26, 26, 25, 25.

## 8. Instruments and the cut
- **What rulings 64 and 89 owe:** an ordinary door, a bypass door, a register entry, a revert path and a digest line. The plan names all five.
- **Bound files.** The unit's seven paths do not overlap the 14 paths in `tools/stranger_sources.json`.
- **Sealed files.** The unit's paths do not overlap the 12 in `SEALED`.
- **No migration**, and 0111 is left alone (D-6 is sound per 0111's own text at :34-36).
- **The map must be regenerated**, because a new test name arrives.
- **The pii-lint row** (`run_evals.py:145`) runs `test_fictional_register` and `test_pii`.
- **The adapters.** PLAN-V2 (:594-595) asks for `^\+1[2-9]\d{2}55501\d{2}$` and the short `+1555015x`; the cure admits both (measured). PLAN-V2 assembles the KV-T1 numbers at run time. Raw `%2B` bodies stay unseen. A form-encoded `Body` holding a space-encoded 8-digit number would be refused (A1).
- **The cut contradicts the plan's reading of ruling 63** (A8).

## What a person sees
- **Reporter on the web or by text:** admitted with the usual receipt or reply. The report reaches a human's queue. The model never reads it. No refusal, log line or event carries the number.
- **Texter in danger:** the reply still leads with the redirect, the hold is engaged at intake, and the on-call page organ runs as before. None of this waits on the mind.
- **Operator:**
  - sees the words, number included, in the queue;
  - the ledger shows `understand.pipeline_degraded`, which renders raw because `web/src/console/lexicon.ts:305` maps it to null;
  - a typed E.164 number gets the existing 422;
  - on the fictional campus, a typed short fiction followed by a digit group also gets that 422, which falsely calls fiction non-fictional (A2).
- **Maintainer:** the existing value-free lines.

## BLOCKING
**None.**

## Advisory
- **A1. The planned comment makes a false claim and leaves the branch's over-refusals unnamed.** "`+` is the discriminator (no digest, UUID, epoch or id carries one)" is false for base64 digests (constructed at i = 4,832,021).
  - The branch also over-refuses semver build metadata of 8 or more digits, `x+NNNNNNNN` arithmetic, signed quantities of 8 or more digits, and form-encoded bodies. The adapters' raw-body fixtures meet that last class.
  - Cure: reword the sentence, and name these as the branch's `ponytail:` ceiling (fail-safe).
- **A2. Two classes the anchored rule newly refuses at run time are unnamed:** the short fiction followed by a separated 2–4-digit group, and `+NPA55501xx` through the span shift.
  - Cure: name both in the rule's comment and in §3. Correct §1's "a shape no earlier branch can match".
- **A3. The NOT CHECKED sentence is incomplete.** Name the misses listed in §1, or say the list is not exhaustive.
  - The header's CHECKED "`+CC` international" overclaims, given `+33 6…`, `+91 NNNNN NNNNN` and `+44 (0)…`.
  - "a `+` number of seven digits or fewer" should say *unseparated*.
  - The separated `00` form is not "a bare run".
  - Mirror the sentence into `test_fictional_register.py`'s NOT CHECKED list at :34-40.
- **A4. The cut's predicted reds need correcting.** W2's witness-commit run reports `FAILED (failures=5)`, one per new form, not `(failures=1)`. Say also that W5's admitted-side `+12125550134` and `+15550151` are red at main.
- **A5. W3's floor-7 sabotage claim is false.** Either add a quiet form of `+` followed by seven unseparated digits, or name the tree scan as that sabotage's only witness.
- **A6. Two boundaries have no witness.**
  - A hex look-behind on the new branch: add a W2 fiction form with a hex letter just before `+`, such as `Called+1…`.
  - Dropping `\Z` from the rule: add to W5's refused side a form of fiction plus a trailing digit, **assembled at run time**. As a literal it would refuse the landing.
- **A7. Say what W2 is redundant with.** Under the doctrine, deleting the alternative is also refused by W1, so W2 has signal only through its other sabotages (hex look-ahead). The test file is carved out, so this is a disclosure, not a deletion.
- **A8. The plan's reading of ruling 63 conflicts with its own cut.** §9 reads ruling 63 as excusing "only the unmodified scanner run by the oracle". Yet §8 has both makers run the scanner module, modified by the unit, over every tracked path.
  - Cure: the hand states the reading in the briefs. The runs are of the module as committed, by the pii-lint row's own command, reporting names and classes only; never an in-memory patch, never a replica walk.
  - Name the failure path: if that run names a walled path, the maker stops, because no digest can be derived without reading the value, and the matter goes to the founder.
- **A9. F-1 should carry two more facts.** Quote the test's own text "a row is a ruling, and a ruling shows in the diff". State that all three values are 555-prefixed and not assignable numbers.
  - Optional: a (path, line, digest) triple as a narrower form.
- **A10. The pin-derivation command depends on the working directory.** It needs cwd at the worktree root (relative paths, `sys.path.insert(0,".")`), which is awkward under the no-`cd` law. Give it an absolute worktree path.
- **A11. Two small citation errors.**
  - `lexicon.ts:305` is `web/src/console/lexicon.ts:305`.
  - The slip read 42 walled files, not 43: one of the 43 is a `.sha256` the walk drops.
- **A12. §3 should name the cost of a person giving their number.** Such a person loses machine triage, exactly as with every separated form at main. A masked-number read by the machine is a founder fork, not this unit's.
- **A13. r17 compatibility is measured only statically** (0 refused in 4,771 added lines). r17's modules were not run under the cure, by the plan or by me. The landing's own oracle is the witness.

## Could not verify
- Whether any walled tracked path carries a span the cure newly refuses. I opened none. The plan's only evidence is its disclosed slip. The lawful witness is the pii-lint row, or CI, at the builder's landing.
- The full oracle, and CI on Linux with Python 3.12, under the cure. The journeys, the living loop and every module I did not list were not run by me under the cure.
- The whole `test_fictional_register` module under the cure. Its tree-walking legs read the walled paths, so I ran only four pattern-level tests, over a walk that excludes them.
- PostgreSQL's 0111 CHECK on E.164 node ids. Not run.
- Real providers' number formats, such as international numbers without `+`. I had no network.
- The web emergency path carrying a number. I drove only the SMS `911` leg.
- Whether ruling 127's bare-reserved-word hold is complete at main. I measured only that one `911` text behaves identically at main and under the cure.
- Today's shard-4 runtime.
- My own effort setting.

## Closure
- **Container.** `spine-intake-test-pg-4751` is gone: `docker ps -a` lists no container with 4751 in its name. The only volume created during my window (22:05:39 IST) belongs to `-4752`, not to me.
- **Processes.** None of mine is running.
- **Scratch worktree.** Removed: `git worktree list` shows 0 entries for 4751.
- **What I wrote.** Only under `<S>/4751/probe/`. No tree edited, nothing committed, nothing pushed.
- **The harness refused nothing.**
- **My slips, disclosed:**
  - One command chain used `cd "<S>/4751/wt" &&`, in breach of the no-`cd` rule. It ran the four pattern tests at main in my own scratch worktree.
  - One run of `python3 -B -m unittest …PiiDetectorTest` imported from the harness's checkout, through the cwd, instead of from my scratch worktree. It was read-only with no database. I discarded the result and re-ran by path against my scratch.
  - My first grep of R0-RECORD printed Twilio's documented example numbers into my own tool output. They were written nowhere, and I used a digit mask from then on.

SAFE
