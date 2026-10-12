*Saved verbatim by the orchestrating hand from worker 5040's round-3 SubagentHandback message (DOOR-J6-a round 3, the ordinary door over maker 4956's round-3 delta 685fe4f51..ba6d5cdf7; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:03 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5040, round 3: the ordinary door over J6 (`claude/j6-held-card-4956`, delta `685fe4f51..ba6d5cdf7`)

Worker 5040, report-only. I built none of J6. I made no edit, commit, fetch, push or gate in W or any other repository.

**Verdict: SAFE.** There are no blocking findings. All nine items of round 3 check out:
- Every sabotage I applied turned its witness red, including all four of door 5041's.
- vitest is green at 380 of 380.
- `test_overlay_release` fails only on the known I4b leg on EM-1's old base. The other four modules are green.
- The addendum's counts and verbatim lists match my own AST count.

Four small advisories follow.

## Opening (measured)

**Clock (`date`, IST).**
- Started Mon Oct 12 02:15:01.
- The session limit cut me off at about 02:30. At that point the σC run had finished red, but I had not yet restored its file.
- Resumed 05:35:24, finished 06:01:35.

**W at each measurement (02:15:01, 05:35:24, 06:01:23).**
- HEAD: `ba6d5cdf70a42b4f3cb00725261e79af9f2055db`.
- `git status --porcelain | wc -l`: `0`.
- `--ignored` lists only `web/node_modules/` (the maker's install).

**Containers.**
- `docker ps -a … | grep 5040` was empty at the start, at the resume (grep exit 1), after every run, and at the end (`0`).
- Nothing was left over to remove.

**Export integrity at the resume.**
- The pristine copy equals a fresh `git archive ba6d5cdf7` (`diff -r` exit 0).
- The working copy differed only in `escalation.py`, where σC was still applied. I restored it and checked it with `cmp` (exit 0). The whole tree then compared equal (exit 0).

**Exports.**
- `git archive ba6d5cdf7` with the walled paths excluded (`:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS* :!*.env :!.env`). The tar listing holds 0 walled names.
- After every edit I restored the file from the pristine copy and ran `cmp` (exit 0). The final whole-tree compare exited 0.
- The export and my scripts are deleted (`ls` → "No such file or directory").

**What was done before the cut, and what I did after it.**
- Done before the cut: item 4; most of item 1; σA and σC of item 2; the J6-H7 part of item 3; and, from item 5, `test_overlay_release`, vitest, archmap and the person-data scan.
- Done after the resume: σF and σH; the `cadence_from` sabotage; the three 409 cases; `test_governed_handoff`, `test_deflection_channel`, `test_console_panel_sentences` and `test_suite_integrity`.

**Commits and numstat.**
- `git log 685fe4f51..ba6d5cdf7` lists 9 commits, the same as the maker's report.
- The numstat matches the report's seven rows: CHECKER_CHANGES 60/0, PROVISIONAL_SETTINGS 2/0, escalation.py 6/1, test_overlay_release 149/0, release.py 16/4, Holds.test.tsx 40/5, Holds.tsx 21/2.
- That is 294 added lines. The whole unit is `11 files changed, 1802 insertions(+), 34 deletions(-)`.

**Slip.** One command's first redirect wrote into a scratch folder that did not exist yet. Its fallback created the folder and copied main's `pii.py` there. Nothing was written outside my scratch.

## 1. My A1, A2 and A4

**The pre-M5a consequence: true to the code, with one caveat (A1 below).**

Each step, read in the code:
- Pass 1c skips a card with a member-web render seal (`handoff.py:915-916`, round 2).
- Pass 1 takes only `contact_attempted` cards; pass 1b takes only SMS-only cards.
- With no episode there is no pass-5 page and no claimed-owner clock (that arm joins `emergency_handoffs`).
- The act refuses the card (driven below), and `confirm_handoff` needs `contact_attempted`.
- When the page re-confirms, the render route moves `engaged → contact_attempted`.

Three further checks:
- **On main nothing changes.** `a2eed0dfb` has no pass 1c and no recorded-attempt act.
- **S2's reason is true to the code.** On such a card `unrendered_web` is false and the overlay is not releasable, so the row reads "No attempt can be recorded here for this channel."
- **PS-104's new scope correction** says the same as the code.

**The act's 409, driven.** I temporarily added a `print` to W-J6-6 and W-J6-9 in my export, ran both (`Ran 2 tests in 39.496s` / `OK`), then restored the file and ran `cmp` (exit 0).
- The four cards (pre-M5a, report-less, `operator_console`, `campus_email`) each got the identical 409:
  > "a contact attempt is recorded here only for a card whose every report arrived by text, or a web report whose page never confirmed the guidance; this card is neither — it holds no report, holds one from another channel, or its page confirmed the guidance (a rendered web report's contact attempt is the member surface's rendered deflection, not a recorded one)"
- The sentence is an "or" of three causes, and one of them is true for each card. Both 409s now carry an in-code DRAFT marker (`release.py`).
- The maker's red→green for this cure is in commit `ff9799cad`. W-J6-9's new `assertIn('holds no report' / 'another channel')` passed in my module run.

**The heading count, mine.** I walked the register at `ba6d5cdf7`, tracking code fences:
- 730 lines; no fence is left open.
- **25 `## ` lines outside fences** (the real headings, lines 5 through 460).
- 24 inside fences, at lines 486 to 637.
- `grep -c '^## '` gives 49.
- All of this matches commit `6a9fdac39`'s text. Round 3's own lists use `·` markers, so they add no `## ` lines.

**A1 is cured.** `release.py`'s constant comment now carries a dated correction naming `console/holds.py`.

## 2. Door 5041's A1: four new witnesses, each sabotage applied alone in my export

| σ | My edit | Witness | Measured red |
|---|---|---|---|
| σA | in holds.py's late-render read, the seal and surface clauses become `d.literal LIKE 'redirect.%%'` | W-J6-11 | `:1686 Tuples differ: (True, True) != (True, False)`, 37.401s |
| σC | the literal and variant filters dropped from the attempt read | W-J6-12 | `:1732 Lists differ: ['card_waiting_owner_assigned'] != ['card_waiting_owner_assigned', 'handoff_unconfirmed']`, 168.117s |
| σF | `AND t.kind = 'handoff_unconfirmed'` dropped from the re-open check | W-J6-12 | the same message at `:1732`, 145.155s |
| σH | `HANDOFF_ATTEMPTS_PER_RUNG = 1` | W-J6-13 | `:1769 Lists differ: ['handoff_unconfirmed'] != []`, 151.074s |

Each red matches the maker's report. After every run I restored the file and ran `cmp` (exit 0). On the real code all three witnesses are green (the module run in item 5).

## 3. Door 5042's A1, A3 and A4

**A1: the sealed key `cadence_from`.**
- The code now reads `"cadence_from": since.isoformat()`, where `since` is `greatest(claim, the latest of the first three human-recorded attempts after it)`.
- `git grep` finds no reader of `owner_last_acted_at` outside the register; the only other mention is W-J6-3's assertion that the key is absent.
- **Red:** with the key renamed back, W-J6-3 fails at `:1302` with `Tuples differ: (None, True) != ('2026-10-12T00:12:06.454719+00:00', False)` (145.697s). I restored the file (`cmp` exit 0).
- **Green:** W-J6-3 passed in the module run.

**A3: the wordings, read against what the product does.**
- **The anchored S1** ("The page has not confirmed the guidance. From N minutes after the report arrived, a named human may record their own attempt here.") is true:
  - the clock is `cards.created_at`;
  - intake inserts a card and its one report in a single transaction, so that moment is when the report reached the server;
  - before the clock the row offers no act, and after it the act sits beside a sentence that is still true.
- **The web counterpart to W-1 (`WEB_REACH`)** shows only on the engaged web row that has not rendered, mirroring the texted row: W-1 at `engaged`, W-2 at `contact_attempted`.
  - `Holds.tsx` shows no reporter contact; report text appears only in `Storm.tsx`.
  - Whether the console as a whole has no way to "write to" a reporter I did not establish (see Could not verify).
- **"Confirmed the guidance"** stays, with a comment in the code saying the design round settles it.
- **The minutes fix:** with the `Number.isFinite(minutes)` guard replaced by `true`, J6-H7 fails (`expected '…' not to contain 'undefined'`; `Tests 1 failed | 39 passed (40)` in Holds.test.tsx). I restored the file (`cmp` exit 0).

**A4** is covered by the 409 drive in item 1.

## 4. The hand's three readings (`23d679a97`)

**Quotes.** Each quotation in the addendum appears verbatim in `STATE-2026-10-11.md` (`grep -c -F` → 1 for each):
- **Ruling 189 per episode** (19:53 section, line 556).
- **The pre-M5a exclusion** (19:53 section, line 557).
- **The answered task as custody** (20:27 section, line 616).

They are attributed to the hand, not the maker. The three round-2 door quotations (mine, 5041's, 5042's) also match their reports.

**True to what the code now does:**
1. **Ruling 189 per episode.** The attempt read counts `human_recorded` attempts by any `by`, after the newest `owner_claimed` for the episode.
2. **Pre-M5a.** Both predicates read the seal (round 2).
3. **The answered task.** The re-open check skips any `handoff_unconfirmed` task, open or answered, opened at or after the latest of the claim and the attempts since. A new attempt or a re-claim re-arms it. W-J6-3's F4 and F5 hold both halves (round 2).

## 5. Module runs and checks

Every test run below used the pristine export, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5040`, one module per call.

| Check | Result |
|---|---|
| `test_overlay_release` | `Ran 27 tests in 651.825s` / `FAILED (failures=1)` |
| `test_governed_handoff` | `Ran 91 tests in 832.531s` / `OK` |
| `test_deflection_channel` | `Ran 12 tests in 36.844s` / `OK` |
| `test_console_panel_sentences` | `Ran 16 tests in 0.131s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 46.751s` / `OK` |
| `npm ci`, then `npm test`, in the export's `web/` | exit 0; `Test Files  11 passed (11)`, `Tests  380 passed (380)`; J6-H1 to J6-H7 all ✓ |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| main's `non_fictional_pii` over round 3's added lines | 294 lines in 7 files (equal to the numstat); per line `[]`, per file `[]` |

**The one `test_overlay_release` failure** is exactly the known one: W-I1, `TextedEmergencyEndsByANamedHumansOwnAttempt.test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT`, `AssertionError: 409 != 422 : I4b`, at line 973 (inside `refuses`, line 940). This is EM-1's PII-1 limit on `df4ffa791`.

**The counts, by my own AST walk** (same definition as round 2): `685fe4f51` → `ba6d5cdf7`.
- Test methods and helpers: 24/22 → **27/23**.
- Assertion calls inside test methods: 241 → **255**.
- No def removed. Two methods changed, each with nothing taken away.
- TSX: 97 → **101** statements; `it(` lines 32 → **34**.
- The changed and added assertions equal the round-3 addendum's lists line for line. That includes the one base case re-pinned again ("an ENGAGED overlay says the row will OFFER ITS ACT", `after 2 minutes …` → `From 2 minutes after the report arrived …`), which is a re-wording of equal strength.

## BLOCKING

**None.**

## Advisory

- **A1. "No page" in the round-3 addendum and in PS-104's correction is stronger than the code.**
  - What is true: a pre-M5a card gets no handoff episode, so no pass-5 page and no claimed-owner clock.
  - But the incumbent clocks ignore the overlay. The waiting-card arm opens `card_waiting_<base>` for any card at a pre-track base past its minutes (`escalation.py`), and the page lane's arm 1 pages every open task after hours (`paging.py`).
  - So such a card can still be paged, exactly as on main. This is by reading, not driven.
  - Suggested wording: "no handoff page".
- **A2. Two quotations in the addendum are cut without a mark.**
  - The 19:53 heading is quoted without its tail "; the mind's round-3 doors out".
  - The 20:27 sentence stops at "which ruling 189 does not state", but the source goes on: "and which the page lane's after-hours arm already approaches."
  - Each quoted part is verbatim. An ellipsis would show the cut.
- **A3. One clock, two phrasings (for the design round).**
  - The row's S1 says "From N minutes after the report arrived".
  - The young-card 409 says "{N} minutes after the card was created".
  - In the product these are the same moment, because intake creates a card and its one report in one transaction.
- **A4. A re-pin the addendum does not label.**
  - Round 3 re-pins one assertion of the base case "an ENGAGED overlay says the row will OFFER ITS ACT" a second time. That is the case entry 32 is about.
  - The addendum lists the change verbatim but does not say which of the three removed TSX lines belongs to that base case (the other two are J6-H5's own).

## Could not verify

- **CI's interpreter.** CI pins Python 3.12; I ran 3.14.3 locally.
- **vitest in W.** I ran it in my export of the same tip bytes, not in W.
- **The whole console.** Whether any surface can write to a web reporter. I read only `Holds.tsx` and checked for report text in `web/src/console`.
- **The after-hours page** for a pre-M5a card's waiting-card task was not driven (A1).
- **Modules not run this round:** `test_journey_1_member_reports`, `test_tenancy_guard`, `test_stale_clock`, `test_fictional_register` (outside this brief).
- **The maker's timings** are the maker's; mine differ.

SAFE
