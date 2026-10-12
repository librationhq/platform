*Saved verbatim by the orchestrating hand from worker 4922's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:21 IST, 2026-10-11. Disclosure: the text below is the investigator's own draft; the hand edits and owns the landing texts.*

INVESTIGATOR 4922: draft landing texts for ACT-0. Report-only. I wrote nothing to any worktree and kept no file. Clock: 08:17 IST, from `date`.

Before you paste these, two things need your decision, because the texts state them as facts:
- **Commit `8e4aaed7c` was checked by no door.** Door 4894 covered `a9294a148..cbf3fcd89` (DOOR-ACT0-c:9). That last commit changes only comments and docstrings. The only evidence for that is the maker's own AST script (M-ACT0-2-prose:36-41), which no door re-ran.
- **The trailer's founder basis cannot be checked from the repository.** The command exists only in your session, so a records door will write NOT ESTABLISHED for it. The message carries one sentence where you attest it, as R1 did.

=== BLOCK 1: landing message ===

ACT-0: the common campus enclosure and its first capability

What it is, in the code's words. packages/spine/enclosure.py opens "THE COMMON CAMPUS ENCLOSURE (ACT-0), with one declared capability so far." (:1). It goes on: "`require_enclosure` reads the campus's own row for every capability `CAPABILITIES` declares, and today that is `ride_back.terminal` alone. The older readings of the same column stay their own." (:3-5). Then: "The campus is read from `spine.tenants.synthetic` in the database, never from a request, and anything but `True` refuses `not_fictional`. A refusal names the capability, the purpose and a code — never a value." (:24-27). And: "Real-campus capabilities (rule 5) wait on ACT-1's trusted evidence, so none is declared; the inventory, its generator and the activation sheet are a later unit's." (:44-46). ride_back.closable asks it first (ride_back.py:506-511). worker._terminal asks it before selecting (worker.py:1527-1534) and again at each close: "a close asks the campus again, in its own transaction and under the campus row's lock (`require_enclosure`'s `terminal_commit`), so a flip committed after `closable` selected the card is seen and refused, and a flip racing the close waits for it. A refusal rolls back: no move, no seal." (worker.py:1613-1617)

For a person on the campus. The step is the ride-back window's end, the prove leg (worker.py:1466). A reporter who was asked to confirm a fix and did not answer inside the window still has the card closed closed_unverified on the fictional campus (E1's restore leg, M-ACT0-2-product:61). On a campus whose row is not fictional, nothing closes. The card stays (active, work_done, protect_complete), and the terminal's beat output carries "enclosure": "not_fictional", present only when that refusal fires (worker.py:1569, :1681). A flip committed after selection holds the card at layer enclosure (worker.py:1654-1655). A lock conflict holds it at layer contention, and the next beat retries (worker.py:1656-1661). No words for a reporter or an operator change. No API or console surface reads the terminal's held list (DOOR-ACT0-a:53).

Eight commits over a2eed0dfb (git log --oneline a2eed0dfb..8e4aaed7c). They are one witness commit, five product commits (a9294a148 and 8e4aaed7c change comments and docstrings only) and two map regenerations:
150d47a78 ACT0: the accepted E1–E4 witness, byte for byte, for one native run under main's fixture
f4ddf868e ACT-0: the common campus enclosure, and closable keeps to it
c0008258a ACT-0: the terminal asks the enclosure again, under the campus row's lock
c845e9311 ACT-0: regenerate the architecture map
a9294a148 ACT-0: name the ceiling of the terminal close's lock
f2cabc3a3 ACT-0: name the selection refusal and lock contention; refuse an aborted transaction by name
cbf3fcd89 ACT-0: regenerate the architecture map after the enclosure header
8e4aaed7c ACT-0: the header names every route and the comment says who gets the 503
They land as one unit, because the intermediate commits are red on their own (DOOR-ACT0-a:137-140; DOOR-ACT0-c:165).

Who checked what, from the doors' own reports. All three doors were read-only and built none of this.
- Door 4880 checked 150d47a7..a9294a14 (DOOR-ACT0-a:10, :14). Of σE1, σE2-narrow, σE3 and σE4 it wrote: "Each turned exactly its own leg red" (:30). Under spine_app: "Fictional `terminal_commit` was admitted, holding `RowShareLock`" (:43). The outer transaction is "a correction, not a regression" (:72). BLOCKING "None." (:124-125). Verdict SAFE (:151).
- Door 4881 checked races, locks and privileges at a9294a14 (DOOR-ACT0-b:9). "No path admits." (:76). "PostgreSQL resolves the cycle, and both victims were witnessed (X1, X5)." (:108). BLOCKING "None." (:101). Verdict SAFE (:150).
- Door 4894 checked the cure, a9294a14..cbf3fcd89 (DOOR-ACT0-c:9). Both new witnesses were red on the pre-cure code and green after (:30-34). "witness 1 is the only check that refuses this sabotage, which gives it signal under the doctrine" (:38). σE1 still bites (:48). BLOCKING "None." (:141). Verdict SAFE (:177).
- 8e4aaed7c answers door 4894's A2 and A5 in comments and docstrings. No door checked it. That it changes no code rests on the maker's own AST comparison (M-ACT0-2-prose:36-41).

Limits the doors and makers named:
- CI, Python 3.12 and the full oracle were not run. Every run used Python 3.14.3 (DOOR-ACT0-a:146; -b:146-147; -c:170).
- The terminal takes the campus row before the card row, the reverse of the handoff performer's _intent. Two processes on one campus and one card can deadlock, and nothing enforces one campus per process (-b:105-111; -c:173). The E3 witness forces that order (-b:111).
- The contention label is witnessed only through a mocked commit_action. No live conflict was driven against the cured terminal (-c:151-154, :172). Errors 40001 and 57014 still read seal (-c:148-150).
- The lock span is unmeasured beyond one fixture reading of about 0.036 s net (-a:148; -b:47).
- Which role the production database secret names is not established. Both roles work (-b:142, :62).
- Only the close leg is fenced. seal_proof, reterminalize, reopen_verdict_error and resolve_pending_proof do not ask (-b:138; -c:159).
- The witness comment at test_activation_enclosure.py:322-323 is inaccurate, but the verdict stands (-a:141; -b:86-93).
- No door ran evals/check_landing.py (-a:149; -c:170).

This landing may NOT claim any of these:
- that ACT-0 is complete
- a single implementation of the campus reading
- that handoff writers "wait out" a close
- that each commit is green
- that CI or Python 3.12 has passed (-a:117-122)
- that a live deadlock or lock timeout against the terminal is in the committed suite
- that the enclosure fences the whole terminal (-c:131-138)
- that 8e4aaed7c was doored

Runs, verbatim. All used PYTHONDONTWRITEBYTECODE=1 on Python 3.14.3; the seconds are one run's wall time.
At 8e4aaed7c, by the maker (M-ACT0-2-prose:44-46):
  tools/archmap.py --check: archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  test_activation_enclosure: Ran 8 tests in 40.120s / OK
  test_terminal_organ: Ran 30 tests in 24.954s / OK
On f2cabc3a3's code, by the maker (M-ACT0-2-cure:94-104):
  test_activation_enclosure: Ran 8 tests in 39.942s / OK
  test_terminal_organ: Ran 30 tests in 23.062s / OK
  test_tenancy_guard: Ran 11 tests in 17.678s / OK
  test_suite_integrity: Ran 6 tests in 37.842s / OK
  test_archmap at f2cabc3a3: Ran 13 tests in 5.271s / FAILED (failures=1)
  test_archmap after regeneration: Ran 13 tests in 5.178s / OK
  test_verification: Ran 47 tests in 183.004s / OK
  test_living_loop: Ran 20 tests in 37.066s / OK
  test_cascade_wire: Ran 11 tests in 19.232s / OK
  compileall: compileall_exit=0
Door 4894's own eleven runs at cbf3fcd89 were green (DOOR-ACT0-c:92-104). The witness was red at 150d47a7: "FAILED (failures=6, errors=1)" (M-ACT0-1:74; DOOR-ACT0-a:23).

Numstat (git diff --numstat a2eed0dfb 8e4aaed7c):
11	2	ARCHITECTURE_MAP.md
108	0	packages/spine/enclosure.py
14	0	packages/spine/ride_back.py
463	0	packages/spine/tests/test_activation_enclosure.py
77	0	packages/spine/tests/test_terminal_organ.py
65	16	packages/spine/worker.py
That is 6 files, 738 insertions and 18 deletions (git diff --shortstat).

What is unchanged:
- None of the six paths is in the 12 entries of tools/session.py's SEALED list (re-derived at 8e4aaed7c; DOOR-ACT0-a:18, -c:13).
- git diff --stat a2eed0dfb 8e4aaed7c -- tools/stranger_sources.json prints nothing (exit 0).
- No migration, api/, triage/, pii.py or tenancy.py changes.
- The witness is 25999 B, sha256 32163f196525d504…, and unchanged since 150d47a7 (-a:16; -c:15).
- No floor, ledger state, sealed file or hold changes, and no door said one does.

The basis below is the founder's continuation command, given only in session. A records door cannot retrieve it, so the hand attests it here.

Landing-Basis: founder 2026-10-11 · his continuation command of this date, given in the Claude Code session "Libration Phase 1 delivery", which directs the build of the committed Phase 1 platform with capabilities reaching main by normal PR merge; checkers that built none of it: doors 4880, 4881, 4894
Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>

=== BLOCK 2: banner (unwrapped; the window wraps it) ===

**⟢ 2026-10-11 · THE COMMON CAMPUS ENCLOSURE AND ITS FIRST CAPABILITY JOIN MAIN.** `packages/spine/enclosure.py` reads the campus's own row, `spine.tenants.synthetic`, and refuses `not_fictional` on anything but `True`. Today it declares one capability, the ride-back terminal. At the ride-back window's end the terminal now asks it before selecting and again inside each close, under the campus row's lock. So a campus that is not fictional closes no card unverified: the card stays where it was, and the beat names `enclosure` only when that fires. A lock conflict holds the card at `contention`, and the next beat retries. Eight commits over `a2eed0df` land as one unit: the accepted E1–E4 witness, five product commits and two map regenerations. The witness was red at `150d47a7` and is green at the tip on Python 3.14.3. Doors 4880, 4881 and 4894, read-only and builders of none of it, each returned SAFE with no blocking item. The last commit, `8e4aaed7c`, changes only comments and docstrings, and no door checked it. CI, Python 3.12 and the full oracle were not run. Named limits: the terminal's lock order is the reverse of the handoff performer's and can deadlock across two processes on one card; the `contention` label is witnessed only through a mock; only the close leg is fenced; ACT-0's inventory, generator, sheet and words are a later unit's. No floor, ledger state, sealed file or hold changes, and no door said one does.

=== BLOCK 3: handoff-log entry ===

## 2026-10-11 — code landing: ACT-0, the common campus enclosure and its first capability

Eight commits from `claude/act0-product-4870` over `a2eed0dfb`, tip `8e4aaed7c`, land as one unit:
- `packages/spine/enclosure.py`, which is new;
- the enclosure asked by `ride_back.closable`, and twice by `worker._terminal`: before selection, and inside each close under the campus row's `FOR SHARE`;
- two new witnesses in `test_terminal_organ.py`;
- the accepted E1–E4 witness, byte for byte;
- the regenerated map.

Doors 4880 (ordinary, at `a9294a14`), 4881 (races, locks and privileges, at `a9294a14`) and 4894 (the cure, `a9294a14..cbf3fcd89`) each returned SAFE with BLOCKING none. Their reports stay in `exchange/session-2026-10-11-claude/act0/`, and this landing does not carry them. No door checked `8e4aaed7c` (comments and docstrings only, by the maker's AST check).

Basis: the founder's continuation command of 2026-10-11, given in session.

Unfinished:
- ACT-0's inventory, generator, sheet, words and ledger rows, and ACT-1's real-campus capabilities;
- the thin wrappers for the two `_fictional` readings, which are the named upgrade;
- a dated correction record for the witness comment at `test_activation_enclosure.py:322-323`;
- the lock-order trade against E3, which door 4881 left to the orchestrator;
- a live lock-conflict witness in the suite;
- runs on CI and Python 3.12.

No floor, ledger state, sealed file or hold changes.

=== WHAT I COULD NOT ESTABLISH (you decide) ===

1. **Test pins.** No existing assertion was edited: every test-file change is a pure addition (+77/−0 in test_terminal_organ.py, plus the new witness file). But the new module shifts the statespec shard partition, which deals modules round-robin in alphabetical order (evals/statespec_shards.py `partition`). Whether that changes anything for neighbouring modules in CI is unknown.
2. **The person-data check.** No maker or door ran test_fictional_register. Door 4880 scanned 137 added lines and door 4894 scanned 144; neither count includes the witness's 463. The witness carries `+1555010x` contacts (test_activation_enclosure.py:33-36), the same shape main already carries at test_channel_suppressions.py:219.
3. **PROVISIONAL_SETTINGS.** The product adds no numeric constant; the 250 ms in the worker is a comment citing handoff.py:212. The witness has test-only bounds: 10 s at :319 and 30 s at :329 and :343. Whether those owe a row, following the PS-102 precedent for test bounds, is not established.
4. **Stale witness header.** test_activation_enclosure.py:1 says "all native behavior is UNRUN". No door flagged it. It could go in the same correction record as :322-323.
5. **Citations that will not resolve on main.** The code cites doors 4880 and 4881 by advisory number and "the ACT-0 plan's §B". `git grep` at a2eed0dfb finds no ACT-0 record. INV-G:38 places the witness's acceptance record on another history (INV-G:9 gives the abbreviations). Whether to carry the door reports beside the code, as R1 did, is yours.
6. **Whether remote main has moved.** I did not fetch; local main and origin/main both read a2eed0dfb.
7. **My slip.** One read-only command began with a chained `cd /tmp;`, which is E-3's class of mistake. It wrote nothing. No search printed a line from a walled path.

Word count: about 1,780.
