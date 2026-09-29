*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4696's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4696 — the ride-back ask's witnesses, committed RED (G-LS-1; PR-130, PR-134, PR-135)

I wrote no report file; this message is the whole report. Effort: the brief says my definition pins xhigh and the founder asked for high. I ran as the harness set me and have nothing more to say about it.

## Basis
- **Pinned base:** `1be34465a26686865a02027b66069b2bfc4de706`.
  - `git -C "<W2>" merge-base --is-ancestor 1be34465… HEAD` → `exit=0`.
  - W2's HEAD when I began: `1be34465a26686865a02027b66069b2bfc4de706`, `status --short` empty.
  - W2's HEAD at the end: `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`. Others moved it forward.
  - My only commands against W2: the brief's `merge-base`, `rev-parse` and `status` reads, and its `worktree add`. I edited nothing there and ran nothing from it.
- **WT:** `~/Work/.libration-platform-worktrees/gh-ride-back-witness-4696`.
- **Branch:** `claude/gh-ride-back-witness-4696`.
- **Tip:** `f7b82e814d5d07ee4b14257a3543bfec993aaaa2`, tree `7bde380141fdc94a5013c97f7938be4fc0eee9ed`, parent `1be34465`.
- **Not pushed; no PR.** The brief forbids both, so there is no pushed sha.
- **Read whole before starting:** PLAN-V2, AMENDMENT-1, door 4689 REPORT and RECHECK-REPORT, and PR-130 to PR-136 (records checkout C was at `2bcad017`). Also SEATED §1, the named code, TESTING_DOCTRINE, and HANDOFF §3.14–§3.20, §8 and §8.8.
- **Anchors:** every line number was re-grepped at the base.

## D-13, measured first (`S/4696/d13.py`, run from WT on worker 4696)
- **The campus:** my own graph release (ratified 2026-08-14, so it is in force) with one `entrance` node and a `route_to` edge `{"issue_class":"access.entrance"}` to a duty seat.
- **The one person:** member `rb-d13-reporter`, with a `role` membership on the entrance, SMS `+15550161`, an example.edu email, and the campus timezone set.
- **The walk:** SMS report by route, then one beat with the stub mind (leaf `access.entrance`, that entity).

Output:
```
tenant synthetic, name: (True, 'Meridian Ridge University (synthetic)')
sms_inbound: 200 admitted
reports (card, report, channel, shield, ref==phone): [(…, …, 'member_sms', 'default', True)]
beat errors: {}
card tuple: ('active', 'owner_assigned', 'guiding', 'none')
snapshots (count, harm_correction): [(1, False)]
newest ordinary recipient_count: 1
signed audience: ['rb-d13-reporter'] live: ['rb-d13-reporter'] withdrawn: []
live sms contact of that person == report's reporter_ref: 1
D-13 HOLDS: True
```
My script's first attempt errored on its own SQL (it asked for a column `name`; the column is `display_name`). I fixed it and re-ran.

**Second measurement (`S/4696/walk.py`):** a batch of 3 SMS cards, 1 web card and 1 zero-audience card, walked by routes and beats.
- All five reached `('active','work_done')`. Protect became `protect_complete` after the notice's resolve route with no UPDATE; the zero-audience card rests at `impact_estimated`.
- Today's attestation with a lawful weakening answered **200** on all five.
- `web/dist` is absent in WT, so the missing approve route answers **404**. An unknown token answers `404 b'{"detail":"no such notice page"}' {'content-length': '32', 'content-type': 'application/json'}`.
- Its first attempt died: the intake damper collapses identical texts, so every report now carries distinct text. The walk also waits (≤75 s) for damper headroom, because 20 unverified texts per minute is the cap.

## What I wrote: two files, one commit, additions only
| file | lines | sha256 (16 hex) |
|---|---|---|
| `packages/spine/tests/test_verification.py` | 3046 | `92d1f54848549df6` |
| `web/src/console/Holds.test.tsx` | 519 | `5d497842af253c79` |

- **numstat against the base:** `1939 0 packages/spine/tests/test_verification.py`; `30 0 web/src/console/Holds.test.tsx`.
- **Removed lines** (`grep -c '^-[^-]'`): `0` and `0`.
- **Hunks:** `@@ -1103,5 +1103,1944 @@ class Attestation` and `@@ -487,3 +487,33 @@`.
- **Placement check:** `tip[:1105]==base[:1105]: True`, tail equal `True`. The class sits after `Attestation`'s last line (1103) and before `if __name__` (now line 3045).
- **Imports:** none added at the top of the module. `packages.spine.ride_back` is imported only after each test's first assertion.
- **Borrowed fixtures** are imported as modules (`test_living_loop`, `test_notice_page`, `test_cascade_wire`, `test_proof_export`).
- **Other rules held:** no skip, no clock override, no trigger disablement. None of the 14 files bound by `tools/stranger_sources.json` is touched, and neither changed file is one of them.

## The red run, of record
`SPINE_TEST_WORKER=4696 python3 -B -m unittest -v packages.spine.tests.test_verification.RideBack` → `Ran 19 tests in 84.735s` / `FAILED (failures=19)`, exit 1, wall 86 s, **0 ERROR**. No test is green at birth.

| witness | failure mode | first red as run (FAIL line → assertion) | σ as designed |
|---|---|---|---|
| E1 `test_E1_the_REPORTER_is_ASKED…` | the operator attests alone; the reporter's YES is not what ends the card | :1811 → `_refused` :1590 `assertEqual(r.status_code, 409)` — `200 != 409` | delete the refusal hunk in `attest_verification` |
| W-AT `test_W_AT_the_ATTESTATION…` | refusal fires where the reporter cannot be asked, or is silent while an ask is open/NO/lapsed | :1966 → :1590 — `200 != 409` | remove the open-ask branch |
| W-ENCL | a non-fictional campus is texted | :2035 `assertEqual(r.status_code, 200)` — `404 != 200` | drop the synthetic clause (askable + approve) |
| W-FREEZE | the ask reaches the wire under a freeze | :2082 — `404 != 200` | skip the freeze switch-read at T1 |
| W-HOLDS | a holding ask is invisible, or a finished one is shown | :2133 — `404 != 200` | the holds read omits the list |
| W-LAPSE | a run-out window stays `sent` forever | :2184 → :1590 — `200 != 409` (before any fixture row) | skip LAPSE |
| W-NO | a NO is sealed, attested over, closed, or hidden | :2230 — `404 != 200` | `no` routed to `resolve_verified` |
| W-NW | with no wire, an approved ask never ends and the attestation is refused | :2299 → :1590 — `200 != 409` | remove NOT_SENT or move it into dispatch; (leg 2) housekeeping after the expiry |
| W-PRIV | number, token or report text copied into seals, approval, page or logs | :2370 — `404 != 200` | `endpoint` added to the `ride_back_sent` payload |
| W-QUIET | a routine ask texted in quiet hours, or the bound runs through the night | :2454 — `404 != 200` | skip the quiet check at send; unsent bound from creation alone |
| W-RACE | two asks from two simultaneous approvals | :2554 `assertEqual(sorted(statuses), [200, 409])` — `[404, 404] != [200, 409]` | drop the partial unique index |
| W-RECOVER | `sending` held forever, or re-sent | :2591 → :1590 — `200 != 409` (before any fixture row) | invert the RECOVER comparison |
| W-STOP | a STOPped person is texted; or a STOP kills the link already held | :2653 — `404 != 200` | skip consent at T1; ask consent in WITHDRAW for sent asks |
| W-TOK | a dead link is told apart from an unknown one, or answered | :2738 — `404 != 200` | drop the window clause in `answer` |
| W-UNSURE | the third answer is read as YES/NO or spends the link | :2794 — `404 != 200` | route `unsure` into the whole yes branch |
| W-WHO | ask sent on an overlay, elevated, two-report or zero-audience card | :2856 → `refused` :2850 `assertEqual(r.status_code, 409)` — `404 != 409` | drop the elevated clause |
| W-WITHDRAW | a moved card's approved send is cancelled silently, or sent | :2903 — `404 != 200` | skip WITHDRAW |
| W-WORDS | an unseated word reaches a person; the page is unusable or unprotected | :2941 — `404 != 200` | one byte of a constant |
| W-WORDS-CHANGED | words nobody approved are sent | :3010 — `404 != 200` | skip the words-hash re-check |

A first red of "404" is only what this worktree gives, because `web/dist` is absent. The docstrings say only "not 200/409".

## The web witness
- **Install:** `npm --prefix web ci` → `added 167 packages, and audited 168 packages in 2s`, exit 0.
- **Run:** `npm --prefix web test -- Holds` → `Test Files 1 failed (1)` / `Tests 1 failed | 30 passed (31)`, exit 1, wall 12 s.
- **My case failed where designed:** `Holds.test.tsx:517:52 AssertionError: expected <p class="esccalm"></p> to be null`. The calm sentence renders.
- **Incumbents:** all 30 passed.
- **Typecheck:** `node web/node_modules/typescript/bin/tsc -p web --noEmit` → exit 0. This is a check, not a module test. `web/node_modules` is left in WT; it is gitignored.

## Incumbent modules (sequential, one container)
| run | result line | exit | wall |
|---|---|---|---|
| base: `python3 -B -m unittest packages.spine.tests.test_verification` | `Ran 20 tests in 18.831s` / `OK` | 0 | 20 s |
| tip: same, `-v` | `Ran 39 tests in 101.385s` / `FAILED (failures=19)` | 1 | 102 s |
| `packages.spine.tests.test_suite_integrity` | `Ran 6 tests in 36.942s` / `OK` | 0 | 37 s |
| `packages.spine.tests.test_archmap` | `Ran 13 tests in 5.200s` / `OK` | 0 | 6 s |
| `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 | 1 s |

- In the tip run, all 19 failures are RideBack's and none is Attestation's. Attestation ran 20 tests at the base and 20 at the tip.

## Runtime and shard
- **Partition:** the sealed runner, imported read-only with `partition(discover(), 6)`, gives `modules: 153`, `test_verification in shard: [3]`, shard sizes `[26, 26, 26, 25, 25, 25]`.
- **No module changes shard.** The module set is unchanged, and the deal depends only on module names and the file sizes of the five `HEAVY` modules. `test_verification` is not heavy, and I touched none of them.
- **Time the class adds, red:** +82.6 s measured on this machine (module 18.831 s → 101.385 s). On shard 3's 667.6 s (the brief's figure, not re-measured) that is about 750 s.
- **Time green: not established.** A green class will take longer: E1 and W-NO run proof-authority beats that export and verify the whole campus, and every walk and beat runs to completion.
- **Real waits, all bounded:** damper headroom ≤75 s, the W-RACE lock poll ≤10 s, the verifier's own 600 s. There is no wait on the 72 h window.

## THE INTERFACE AS WITNESSED (names the plan leaves open; the builder may not rename them)
1. **`packages/spine/ride_back.py` constants.**
   - `SMS`, `LEAD`, `QUESTIONS` (dict leaf→question) and `THANKS`, each byte-equal to SEATED §1 read from disk (W-WORDS :2946–2950).
   - `BUTTONS`, a dict `{"yes": "Yes", "no": "No", "unsure": "I can't tell from here"}` (W-WORDS :2949).
   - `UNSENT_ASK_SECONDS` (W-HOLDS :2146, W-NW :2302, W-QUIET :2461) and `STALE_SENDING_SECONDS` (W-RECOVER :2597/2599). The plan's lowercase setting names are spelled uppercase here.
2. **Beat report keys.** Each is present only when non-zero and read through `_counted` (:1673).
   - Under `lifecycle.ride_back`: `withdrawn` (:2310, :2909), `lapsed` (:2198), `recovered` (:2615), `held_by_no` (E1 :1845 absent; W-NO :2257 equals the campus count, `_held_by_no` :1661).
   - Under `dispatch.ride_back`: `frozen` (:2096) and `quiet_hours` (:2473).
3. **The holds read's `ride_back` rows.**
   - Exactly six keys `{ask_id, state, answer, why, unsent_until, window_ends_at}`; `why` is my addition to the plan's five (W-HOLDS :2138).
   - Rows shown: the newest ask when approved (:2140; `unsent_until` = `created_at + UNSENT_ASK_SECONDS` with the quiet window off the present, :2144), sent (`window_ends_at` equal to the row's, `unsent_until` null, :2151), answered/no (W-NO :2248), and withdrawn with why `card_moved` (W-WITHDRAW :2911).
   - An empty list after YES (:2157).
4. **The attestation's 409 sentences.**
   - Every one carries `reporter_ride_back` (`_refused` :1591).
   - With no ask on an askable card, it also carries the plan §1.4e phrase `ask the reporter first` (:1811, :1966, :2184, :2299, :2591).
   - With an ask, it carries `repr(state)`: `'approved'` :1968, `'sending'`, `'outcome_ambiguous'`, `'answered'` with `'no'` (:1977, :2250), `'sent'` :1981, `'lapsed'` :1983.
5. **Approve route.**
   - Success is 200; the body is not pinned.
   - Refusals are 409. A non-synthetic campus's refusal carries `not_fictional` (:2043).
   - The race is decided `[200, 409]` (:2554).
6. **Answer POST.** Success is 200 with HTML carrying the seated thank-you for `yes` (:1892) and `no` (:2237); `unsure` is 200. Every refusal is the unknown token's response, byte for byte (`_dead` :1632).
7. **The page.**
   - `lang="en"`, with `<title>` and `<legend>` both equal to the leaf's seated question (:2970).
   - Three `<button>`s whose `formaction` ends `/yes`, `/no` and `/unsure`, in that order and with the seated labels (:2973).
   - A `method="post"` form (:2976), no `<script>` (:2977), and the three incumbent headers (:2967).
   - The seated safety sentence comes before the lead, compared whitespace-insensitively.
   - The token appears only in the three `formaction` values (:2381–2384).
8. **Seal payloads.**
   - `class_selected.leaf_source` is `"machine"` for a machine-routed card (:1833).
   - `ride_back_sent.window_ends_at` is an ISO string that `datetime.fromisoformat` parses, equal to the row's (:1867).
   - A recovered send carries `recovered: true` (:2611).
   - The confirming actor is `reporter-of:<report_id>` (:1906).
9. **Wire and window.**
   - `client_ref` is `str(ask_id)`; `provider_ref` is the adapter's return value; `wire` is `"fake"` (:1848–1853).
   - `window_ends_at` is the send's (or the recovery's) `now()` plus `nonresponse_hours` (:1854, :2607).
10. **Row why-codes chosen:**
    - `card_moved` for an engaged overlay (:2908);
    - `words_changed` (:3042), `not_fictional` (:2054), `not_sent` (:2309/:2327), `opted_out` (:2668).
11. **Fixture contract for `spine.ride_back_asks`.**
    - INSERT is lawful in any state, with an explicit `created_at` (`_fixture_ask` :1549, which reads every plan column through `ASK` :1241).
    - The trigger must admit these UPDATE moves (`_move` :1568; W-AT :1969–1982): approved→sending, sending→outcome_ambiguous, outcome_ambiguous→answered/no, sent→lapsed.
    - "Newest ask" means `ORDER BY created_at DESC, ask_id DESC` (:1670).
12. **`askable()` clause 5** reads the live SMS contact whatever its opt-out; consent is clause 6's alone. Both W-STOP legs require this (:2668, :2683).
13. **The page's GET refuses a moved card's live token** (W-TOK :2766–2767). This goes beyond the plan §1.4d GET filter; the brief's list governs.
14. **A raising notice sweeper stays visible** in `out["errors"]["lifecycle"]` (W-NW :2322).
15. **Holds.tsx:** a 200 carrying a non-empty `ride_back` list renders neither the calm nor the amber admission (Holds.test.tsx :516–517).

## Where I departed from the letter, said plainly
- **W-PRIV.** "No page contains the token" cannot hold: the page has to post to `/n/{token}/{word}`. What I witness instead: the token appears nowhere in the page except its three answer targets. The scan also starts at the approval, because `report.received` already seals the reporter's number as its actor (`intake/intake.py`), before this unit existed.
- **W-TOK, bad word by GET.** `GET /n/{token}/{word}` is the SPA fallback by incumbent design (`_MACHINE_PREFIXES`), so the bad word is witnessed by POST only.
- **W-TOK, moved card by GET.** The brief requires this, and it needs the GET to ask `askable()`, which plan §1.4d's GET filter does not. **This is for the orchestrator to confirm.**
- **Overlay "by the tripwire route".** No route can engage an existing card; the only writer of `engaged` is intake's INSERT of a new card. W-WITHDRAW, W-WHO and W-TOK therefore engage the overlay with a fixture UPDATE.
- **W-NW leg 2.** The poison is the incumbent's own "sweeper is DOWN" leg: `worker.expire_due_notices` is swapped for `test_living_loop._boom` for one beat and restored in `finally`. It is not a notice whose own ending raises.
- **W-NO's zero half** lives in E1. W-AT sorts before W-NO and leaves a NO on the shared campus.
- **W-QUIET** uses the incumbent `test_cascade_wire.CascadeWire._set_quiet`, with no clock override or trigger disablement. The class sets the window off the present in `setUpClass`, and W-QUIET restores that in `finally`.

## Not done
- No push and no PR (the brief).
- No σ applied: the product does not exist yet.
- No green run or green runtime.
- No full oracle.
- `test_tenancy_guard` not run. It is not in the brief's list, and it skips `/tests/` itself (`test_tenancy_guard.py:566, :618, :698`), so it cannot see this change.
- `LateDisposition.tsx` not touched (out of scope).

## Could not verify
- Every post-build behaviour. In particular, whether the builder's schema and trigger admit the fixture shapes above, which follow the plan's own list.
- Whether rows one witness leaves behind disturb a later witness after the build. I reasoned about it: sends are filtered by number or `client_ref`, and counts are read `>=`.
- The E1 verifier path on the new seals.
- **An interaction risk once integrated:** if the SMS-distress unit (maker 4691) adds an organ that pages engaged SMS-only cards, the fixture-engaged cards in W-WHO, W-WITHDRAW and W-TOK could put errors into later walks' `errors == {}`.

## Revert
`git -C "~/Work/.libration-platform-worktrees/gh-ride-back-witness-4696" revert --no-edit f7b82e814d5d07ee4b14257a3543bfec993aaaa2`

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4696` → 0 containers.
- Volumes, compared by id with the 6 saved at start: 2 are new, and both belong to other workers' live containers (`spine-intake-test-pg-4702`, `spine-intake-test-pg-4695`). None is mine.
- No child process of mine is alive. The one running unittest seen belongs to another agent (`test_overlay_release`).
- WT `git status --short` is empty.
- Scratch files are only under `S/4696/`: `d13.py/.log`, `walk.py/.log`, `rideback_class.py`, the run logs, `shards.py`, `commit-msg.txt`, and the volume lists.
- Commit trailer, one paragraph: `Landing-Basis: founder 2026-09-30 · PR135 ride-back witnesses under live continuation` / `Claude-Session: 1aea38f1-…` / `Co-Authored-By: Claude Fable 5.1` / `Co-Authored-By: Claude Opus 5.5`.
