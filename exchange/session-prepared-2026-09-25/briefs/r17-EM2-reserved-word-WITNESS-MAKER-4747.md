# MAKER 4747 — EM-2-W: the WITNESSES for the reserved-word hold, red first (the founder's ruling 127; ledger rows J-1.distress, G-A4-a's SMS half, AC-14's lane)

**Read `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/briefs/STANDING-BUILD-BRIEF-r17.md` whole first — it is the other half of this brief and binds you.** Your id is 4747 (worker id, container `spine-intake-test-pg-4747`, scratch `<S>/4747/`). **You are the WITNESS maker and not the builder:** you write the witnesses, show each red at its named assertion, commit, and stop. A different maker builds; you touch no product byte.

## Read, whole, in this order (all in C, `~/Work/.libration-platform-worktrees/claude-continuation-20260923`, under `exchange/session-prepared-2026-09-25/`)
1. **The plan** (investigator 4729): `investigations/em2-reserved-word-hold-PLAN-INV-4729/PLAN.md` — §5 is your part; §1 is the design the builder will make (you must know it to write witnesses that can only go green by it); §8 is the cut.
2. **The plan door's report** (door 4738, SAFE, fourteen advisories): `doors/em2-reserved-word-hold-PLAN-DOOR-4738/REPORT.md` — its charge 5 measured every predicted first red at the base.
3. **The founder's ruling 127**, on `main` in `exchange/RULINGS_2026-09-30.md`: "A text that is ONLY a reserved word, or that contains 911 or SOS as its own word, is held and paged. EMERGENCY and URGENT inside a longer text stay with the danger tripwire, because they are ordinary words in facilities reports. A false alarm costs a page; a miss costs far more."

## The hand's adjudication of the door's advisories (where this differs from the plan, THIS governs)
- **The reading that is built (D-3, A4, A5).** Exactly the recorded reading of ruling 127: no emoji, no separated forms ("S.O.S.", "9-1-1"), and a reserved word beside an SMS keyword ("EMERGENCY HELP", "HELP URGENT") is NOT held — each of those would widen his recorded words and is being put to him. **The fold IS part of the built reading:** the rule runs on the tripwire's own fold, so compatibility forms, combining marks of nonzero class and other-script decimal digits count as the word. Every token reserved ("ONLY a reserved word", D-4) is the hand's reading. Your witnesses pin this reading; if he widens it, the widening is its own small unit.
- **A1 — W5 is added** to the database class: one `member_sms` overflow row carrying a bare reserved word, written directly at `priority='normal'` as a fixture standing for a row queued before EM-2 lands (name the fixture precedent the door cites), drained through the REAL drain; the landed report must be at lane `tripwire_lexicon` with overlay `engaged`. Its first red at the base is measured by you, not predicted here. The plan's σ4 (the floor keyed on the hold) becomes W5's sabotage; it is no longer W1's.
- **A2 — commit A is FAILURES, not import errors.** Every reference to a symbol absent at the base (`RESERVED_WORD_VERSION`, `engages`, `reserved_word_hit`) is reached lazily inside the test (`getattr(module, name, None)`, W4a's own pattern), so the incumbent 13 tests stay green and each new test fails at its named assertion with 0 errors.
- **A3 — the 3.12 leg.** The module imports `psycopg`, which this machine's python3.12 lacks, so "W4a under python3.12" cannot be the module. Keep W4a's table of cases where a stdlib-only script can load it without importing the test module (decide the smallest way and say why); the BUILDER runs that script under 3.12 and 3.14 once the rule exists. CI's 3.12 shard is the module-level witness.
- **A4 — W4a's table gains the door's measured cases**, each with its expected answer under the reading above: NOT held — the four reserved-word-with-HELP combinations, a format character or a class-0 mark inside the word, a line break inside the word, a Cyrillic look-alike, "9/11", "9:11", "411"; HELD — "STOP SOS", "SOS STOP", "INFO 911", "YES 911", "HELP 911", "SOS HELP", "HELP SOS", "$911", "911.5", "Room 911", and a reserved word inside an address-shaped or phone-shaped text. **Every literal you write is fictional and passes the person-data guard** (`example.edu`; phone shapes only as `555-01xx`): run `test_fictional_register` and `test_pii`, and where a door's example would be refused by the guard, choose a fictional shape that carries the same token structure and say so.
- **A12 — W1 asserts the verified chain exactly** after one signed beat: the door measured `['report.received', 'redirect.handoff_progress', 'page.sent']` with `errors {}` on the analogous SMS-only engaged card at the base. Measure it yourself on the post-intake path before you pin it.
- **A9 — no new witness for the two edges** (no on-call row → `unconfigured_contact`; a non-synthetic campus → `not_fictional` every beat): they are the landed handoff's behaviour, unchanged by EM-2. If you find neither is witnessed anywhere on `main`, say so in your report (do not add them here).
- **The privacy scan** (the plan's assertion over sealed payloads): the matched word itself must never be sealed — `reserved_word{v1,true}` and nothing more. Keep the door's note: the scan avoids bare "911" and "emergency" for the reasons it gives.

## Base, branch, worktree
Base `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. `git -C "<W2>" worktree add -b claude/em2-reserved-word-witness-4747 "$HOME/Work/.libration-platform-worktrees/em2-reserved-word-witness-4747" aec4670ba83f7613a85f83a33628e2034ffa5c3e`.

## What you make
**Commit A: `packages/spine/tests/test_sms_inbound.py` ONLY** (plus, if A3's smallest way needs it, one data file beside it — say why). The plan's §5 classes: `ReservedWordTextIsHeldAndPaged` (database: W1, W2, W3, W5 and the quarantine-lane witness the plan calls W4b, wherever §5 places it) and `ReservedWordRule` (pure: W4a). One container, sequential.

## Evidence, pasted from tool output
- the two new classes: every new test FAILED at the assertion you name for it, 0 errors, no `FIXTURE` line; state the count and enumerate it (the plan said 5 before W5);
- `packages.spine.tests.test_sms_inbound.SmsInbound`: `Ran 13 tests … OK`;
- `git diff --stat aec4670ba83f7613a85f83a33628e2034ffa5c3e`: the file(s) above and nothing else;
- `test_suite_integrity`, `test_fictional_register`, `test_pii` green; `python3 -B tools/archmap.py --check` byte-equal;
- the module's wall time before and after, and its shard by `evals/statespec_shards.py::partition` (import it; never run `main()`).

## For the builder's brief (you run none of it — no product exists)
For each witness, the sabotage the builder must run once the build is green: the exact product hunk whose removal must redden it and at which assertion (from the plan's §5 and the door's charge 5; σ4 now belongs to W5). Say which witness each of the plan's hunks (§1.3) is caught by, and name any hunk no witness catches.

## Trailers for the commit
```
Landing-Basis: founder 2026-09-30 · ruling 127 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3) · the hand's reading of "as its own word" and of "ONLY a reserved word" is put to him in the digest
Claude-Session: https://claude.ai/code/session_013AbZj4T1ENzVnQQK4eUre6
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
