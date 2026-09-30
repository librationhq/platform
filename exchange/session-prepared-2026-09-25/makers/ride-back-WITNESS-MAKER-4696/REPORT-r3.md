*Saved by the orchestrator from maker 4696 (round 3)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# MAKER 4696, round 2, commit 3: W-MOVED, ruling 136's negative half in E1, and door 4714's corrections

## Summary
- **The commit:** one commit on `claude/gh-ride-back-witness-4696-r2`, on top of `327fb6f0`. New tip: **`923b9b40033a029a2a2663c03b6442e8b1bcc425`**, tree `f05e9716a0d17f594cb7c300ad7781a2288a0ecf`.
- **What it carries:**
  - A1: W-MOVED, two legs.
  - A2: ruling 136's negative half, in E1.
  - A4: a count before each named unpacking.
  - A6: the ruling-147 comment.
  - A7: N1's read through the verifier, and N3's scans.
  - A3: kept as the interface, unchanged.
  - A5: the register entry, carried below.
- **Red run:** class `RideBack` is 23 tests, `FAILED (failures=23)`, 0 `ERROR:`, each at its named first assertion.
  - W-MOVED's first red is its first approval, `:2351`, `404 != 200`.
  - E1's first red is still `_refused`'s 409 (`:1881` → `:1647`).
- **KEEP rows:** all 11 are byte-identical; their digests equal the published values.
- **SMS distress arm:** it found nothing. Over 46 beats, 0 had an SMS-only engaged card alive, and every beat reported `discovered: 0`. W-MOVED engages no overlay.
- **Bound and sealed files:** all 30 are unchanged from `8e9a12da`.
- **No push, no PR, no landing, no product code.**
- **No leg failed where it should not; no prediction was refuted.**

## Basis
- **Door report:** 4714's `REPORT.md`, read whole at records checkout C `c4da8df5`: SAFE, A1–A7.
- **Base:** the pinned product tip `8e9a12da…`.
  - W2 was at `8e9a12da` when round 2 ended. It is now at `ca85a7dfaf1ba5b64058f19e5306095fda300622`, two commits ahead; `8e9a12da` is its ancestor, and those two commits touch none of my three files.
  - My only commands against W2 were git reads.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/gh-ride-back-witness-4696-r2`. Its commits are `2d168052`, `0f2f4948`, `327fb6f0` and `923b9b40`.
- **Walls:** worker 4696 only; I touched no other container (4715 and 4717 were live on the machine). No harness refusal occurred.

## The files changed
| file | base..tip numstat | lines | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/tests/test_verification.py` | `2560 0` | 3667 | `3f4df68eeb8a7d2a` |
| `packages/spine/tests/test_statespec.py` | `59 0` (unchanged this commit) | 611 | `c427dcd02dfaf8f4` |
| `web/src/console/Holds.test.tsx` | `30 0` (unchanged) | 519 | `5d497842af253c79` |

- **Commit 3 (`923b9b40`):** `179 22 packages/spine/tests/test_verification.py`, the same numstat as its own `Work manifest:`.
- **The 22 removed lines** are prose (the class docstring, E1's, N1's and N3's docstrings, the ruling-147 comment and W-WORDS's) and the five unpackings, each replaced by a count and then the unpacking. No assertion is removed.
- **Trailer paragraph:** contiguous. `Landing-Basis: founder 2026-09-30 · PR151 ride-back witnesses under rulings 134–137 and live continuation`, the `Claude-Session` line and both `Co-Authored-By` lines.

## The witnesses
Red run of record: `SPINE_TEST_WORKER=4696 python3 -B -m unittest -v packages.spine.tests.test_verification.RideBack` → `Ran 23 tests in 139.240s` / `FAILED (failures=23)`, exit 1, wall 140 s. `FAIL headers: 23 ERROR headers: 0`. The first-red lines are identical to the run on the working tree before the commit (`Ran 23 tests in 139.517s`).

| test (short) | this commit | first red as run (FAIL line → assertion) | σ |
|---|---|---|---|
| E1 | **CHANGE (A2):** after `_refused`, one wire beat: nothing to the reporter's number (`:1886`), no ask for the card (`:1889`), `errors == {}`; the dated docstring sentence | `:1881` → `_refused` `:1647`: `200 != 409` (unchanged) | the refusal hunk; the build's door owes A2's σ, "a build that asks without approval" |
| W-AT | — | `:2054` → `:1647`: `200 != 409` | as before |
| W-ENCL (KEEP) | — | `:2128`: `404 != 200` | as before |
| N3 `W_ESCALATE` | **CHANGE:** A4 count `:2613`; A7 task row read whole `:2638–2645` (kind, card, open) and the n=2 seal and the row scanned for number, links and words `:2646–2658` | `:2600`: `404 != 200` | `>=` becomes `>` |
| W-FREEZE (KEEP) | — | `:2175`: `404 != 200` | as before |
| W-HOLDS (KEEP) | — | `:2226`: `404 != 200` | as before |
| W-LAPSE (KEEP) | — | `:2277` → `:1647`: `200 != 409` | as before |
| **W-MOVED** `test_W_MOVED_a_card_that_LEFT_work_done_withdraws_its_ask_as_CARD_MOVED` (`:2294–2359`) | **NEW (A1)** | `:2351`: `404 != 200` | WITHDRAW's `card_moved` branch dropped from 4a and 4b: red at the why, `:2336` |
| N1 `W_NO_…REOPENS` | **CHANGE:** A4 count `:2412`; A7 the verifier's GREEN chain carries `verification.negative` (`human`, `reporter-of:<report>`, `no`, 1) `:2467–2484` | `:2399`: `404 != 200` | as before |
| W-NW (KEEP) | — | `:2807` → `:1647`: `200 != 409` | as before |
| W-PRIV | — | `:2883`: `404 != 200` | as before |
| W-QUIET (KEEP) | — | `:2987`: `404 != 200` | as before |
| W-RACE (KEEP) | — | `:3087`: `[404, 404] != [200, 409]` | as before |
| N2 `W_REASK` | **CHANGE:** A4 count `:2547` | `:2532`: `404 != 200` | as before |
| W-RECOVER (KEEP) | — | `:3124` → `:1647`: `200 != 409` | as before |
| N5 `W_REOPENED` | — | `:2736`: `404 != 200` | as before |
| W-STOP (KEEP) | — | `:3186`: `404 != 200` | as before |
| W-TOK | — | `:3282`: `404 != 200` | as before |
| W-UNSURE (KEEP) | — | `:3353`: `404 != 200` | as before |
| W-WHO | — | `:3428` → `refused` `:3419`: `404 != 409` | as before |
| W-WITHDRAW | **CHANGE:** A4 count `:3520` | `:3497`: `404 != 200` | as before |
| W-WORDS | **CHANGE (A6):** docstring and comment name the member-page mark as the hand's reading of ruling 147 | `:3556`: `404 != 200` | as before |
| W-WORDS-CHANGED (KEEP) | — | `:3631`: `404 != 200` | as before |
| N4 (`test_statespec.py`) | unchanged | `:581` (not re-run this commit) | as before |

**W-MOVED's two legs**, built with the nested helper `moved` (`:2327–2346`):
- **Leg 1:** approve the first card (`:2350`, the first red), then `moved`. The helper does:
  - a fixture UPDATE of `resolve` to `verified_resolved`;
  - one beat with no adapter;
  - the checks: exactly one ask (`:2334`), `('withdrawn','card_moved')` (`:2336–2339`), `lifecycle.ride_back.withdrawn >= 1`, and the holds row `(ask_id, "withdrawn", "card_moved")` (`:2343–2345`);
  - `resolve` restored to `work_done` in a `finally`.
- **Leg 2:** approve the second card, send it by a wire beat (one ask, `sent`, `:2357–2358`), then `moved`.
- **What the red run reaches:** it stops at the first approval, so neither fixture move runs pre-build.
- **Why `verified_resolved`:**
  - organ 9 drafts nothing for it;
  - a beat with no proof authority runs no terminal;
  - the model admits `(active, verified_resolved)`.

**KEEP digests** (`keep.py`, re-run on the tip), each equal to its published value:
- ENCL `83736207e22324fd`, FREEZE `01ecac37c4a39b70`, HOLDS `12663d41472de175`, LAPSE `df575d0413bb5af2`;
- NW `3e3ee938b9f003a8`, QUIET `4f81e622d8aff4b3`, RACE `64a8d0486736fe7d`, RECOVER `fb68bdf78fb94f1a`;
- STOP `5e82c88d40adeb6e`, UNSURE `dbf55cf617b2787c`, WORDS_CHANGED `7e5d0fe871f51cbb`.

**Digests of the other rows, for the record:**
- Changed this commit: E1 `afe4923422b1adf5`, N3 `89c3ba4c68a28cbf`, N1 `666cd353597221a7`, N2 `92da8fd9ea2d26bb`, W-WITHDRAW `6d123bc456c1af4f`, W-WORDS `af5a5722580e4096`.
- New: W-MOVED `0d040fbd790b6b24`.
- Unchanged from round 2: W-AT, W-PRIV, W-TOK, W-WHO, N5.

**The SMS distress arm.**
- The probe (`S/4696/r2/handoff_probe.py`, unchanged) over this tip's red run: `RESULT tests=23 failures=23 errors=0`, `BEATS 46`, `BEATS with an SMS-only engaged card alive: 0`, `BEATS with an emergency_handoff error: 0`, `SUM discovered: 0`.
- Every beat's entry is the same zero report: `{"accepted": 0, …, "discovered": 0, …, "pages": {"sent": 0, "stale": 0, "unconfigured": 0}, …}`. Two of the 46 beats are W-MOVED's walk.
- The class writes `engaged` at exactly two sites: W-TOK `:3311` and W-WHO `:3427`, each restored in a `finally` (`:3317`, `:3430`). W-MOVED writes no overlay.

## THE INTERFACE AS WITNESSED
The whole list, updated; lines are on tip `923b9b40`. The builder is bound by it.

1. **Constants in `packages/spine/ride_back.py`:**
   - `SMS`, `LEAD`, `QUESTIONS` and `THANKS`, byte-equal to SEATED §1 read from disk; `BUTTONS` is `{"yes","no","unsure"}`→label (`:3561–3565`).
   - `DRAFT_MARK == "DRAFT, not locked"` (`:3601`).
   - `UNSENT_ASK_SECONDS` (`:2239`, `:2810`, `:2994`) and `STALE_SENDING_SECONDS` (`:3130–3132`).
   - `RIDE_BACK_NEGATIVES_BEFORE_ESCALATION == 2` and `ESCALATION_KIND == "ride_back_negatives"` (`:2618–2620`).
2. **Beat report keys.** Each is present only when non-zero and read through `_counted` (`:1733`).
   - `lifecycle.ride_back`: `withdrawn` (W-MOVED `:2340`, W-NW, W-WITHDRAW), `lapsed`, `recovered` and `answered_no`.
   - `answered_no` equals `_answered_no` (`:1718`): ACTIVE cards whose newest ask is `answered/no`, of any resolve. E1 asserts it absent (`:1925`); N1 asserts it equals the count (`:2453`).
   - `dispatch.ride_back`: `frozen` and `quiet_hours`.
3. **Holds read `ride_back` rows.**
   - Exactly six keys: `{ask_id, state, answer, why, unsent_until, window_ends_at}` (`:2231`).
   - Rows shown: the newest ask when `approved` (`unsent_until` = `created_at + UNSENT_ASK_SECONDS`, `:2239`), `sent`, `answered/no` while it is newest, or `withdrawn` with its why (`card_moved` `:2345`; `not_askable:elevated` `:3509`).
   - `[]` after a YES (`:2250`).
   - The escalation appears in `open_tasks` with kind `ride_back_negatives` (`:2664`).
4. **Attestation 409 sentences.**
   - Every ride-back refusal carries `reporter_ride_back` (`:1647`).
   - `ask the reporter first` when there is no current ask, including a prior cycle's `answered/no` at `work_done` (`:2065`, `:2538`).
   - `repr(state)` for an open or lapsed ask.
   - `a named human answers the escalation first` while the task is open (`:2070`, `:2683`).
   - After a NO, the store's tuple sentence: `an attestation expected the card in ('active', 'work_done')` (`:2434`).
5. **Approve route.**
   - 200 on success; 409 for every refusal, with nothing written.
   - The 409 names the refusing term: `not_fictional`, `not_work_done` after a NO (`:2442`), `number_unmatched` (`:3463`), or **`ride_back_negatives` while the escalation is open (`:2678`; A3, adopted)**.
   - The race is decided `[200, 409]` (`:3087`).
   - **No ask exists without an approval:** a wire beat before the approval texts nothing and writes no ask (E1 `:1883–1890`).
6. **Answer POST and the page's GET.**
   - Success is 200 with the seated thank-you after `yes` or `no`; `unsure` is 200.
   - Every refusal is the unknown token's bytes.
   - The GET renders when `receivable` holds: an overlay-engaged card's page renders (`:3313`), and so does a protect-reopened card's (N5).
   - A card off `('active','work_done')` refuses the GET and every word (`:3319–3326`).
   - A YES that fails the full predicate is refused, and the ask is left `sent` (`:2754–2758`).
7. **The page.**
   - `lang="en"`, with `<title>` = `<legend>` = the question (`:3586`).
   - Three `formaction` buttons for `/yes`, `/no` and `/unsure`, with the seated labels.
   - A `method="post"` form, no `<script>` (`:3592`), and the three headers (`:3582`).
   - The safety sentence comes before the lead, and the mark is on the page (`:3601–3605`).
   - The token appears only in the three `formaction` values.
8. **Seal payloads.**
   - `class_selected.leaf_source` is `"machine"` (`:1912`).
   - `ride_back_sent` carries `outcome "gateway_accepted"` (`:1947`), its `window_ends_at` ISO, and `recovered: true` when recovered (`:3144`).
   - `confirmed` carries the actor `reporter-of:<report_id>`.
   - `verification.negative` carries `{class, leaf, ask_id, answer: "no", negatives: n, _actor: {human, reporter-of:<report_id>}}`.
   - **`escalation_task_id` is ABSENT at n=1** (`:2422`; A3, adopted) and equals the task id at n=2 (`:2635`).
   - **The published verifier's GREEN chain for the card carries `verification.negative` as `(human, reporter-of:<report_id>, "no", 1)`** (`:2480`; A7).
   - Neither the n=2 seal nor the task row carries the reporter's number, either link or the report's words (`:2649–2658`).
9. **Wire and window.** `client_ref` is `str(ask_id)`; `provider_ref` is the adapter's return value; `wire` is `"fake"`; the window is the send's `now()` plus `nonresponse_hours`.
10. **Why codes.**
    - `not_fictional` (`:2147`), `not_askable:elevated` (`:3503`, `:3523`), `words_changed` (`:3663`), `not_sent` (`:2817`), `opted_out` (`:3201`).
    - **`card_moved` is now pinned by W-MOVED, for an approved ask and for a sent one** (`:2337`, `:2345`; A1). It is the why when the card left `('active','work_done')`, and the holds read shows it.
11. **Fixture contract.**
    - `spine.ride_back_asks` accepts INSERT in any state, with an explicit `created_at`, and admits the plan's moves.
    - These fixture writes must be lawful:
      - `escalation_tasks` plus `stale_pending` (`:2066–2069`);
      - an `audiences` slot plus `protect='guiding'` (`:2744`);
      - `cards.resolve` set to `in_progress` (`:3319`) and to `verified_resolved` (W-MOVED), each restored;
      - a `member_contacts` SMS row (`:3457`);
      - `oncall_contacts` (`:2601`).
    - The newest ask is `ORDER BY created_at DESC, ask_id DESC`.
12. **Consent and the match.** The contact term reads the live SMS row whatever its opt-out; consent is asked at approve and send only (W-STOP). `number_unmatched` reads `provenance->>'endpoint_matched'` (**`:3454`**; re-anchored — the door's A7 nit noted the round-2 citation was off).
13. **The next fix** (`_next_fix` `:2485`): after a NO, a beat's organ 9 drafts exactly one non-closed work order (count asserted, `:2494`), and the console close with `done` walks `in_progress → work_done`.
14. **The escalation.**
    - One open task and `stale_pending`.
    - The task row's `kind` is `ride_back_negatives`, with its card and `resolved_at` null (`:2645`).
    - `GET /api/console/stale` lists it raw.
    - An after-hours beat writes one `spine.pages` row `(card, on-call)` for it (`:2668–2671`).
    - `POST /api/console/stale/{task}/resolve` clears `stale_pending` (`:2685`); approval is then 200.
15. **The ledger** lists `verification.negative` once it is folded (`:2456`).
16. **A raising sweeper stays visible** in `errors["lifecycle"]` (`:2830`).
17. **Holds.tsx:** a 200 with a non-empty `ride_back` list renders neither the calm nor the amber admission (`Holds.test.tsx:516–517`).
18. **The model (N4):** `resolve_reopen`, guard exactly `(active, work_done)`, effect `resolve` only; `REFINEMENT` gives `("verification.negative",)`, a closed literal.

## Module summaries
All runs sequential, one container (`spine-intake-test-pg-4696`), run from WT on tip `923b9b40`.

| run | result line | exit | wall |
|---|---|---|---|
| `RideBack` | `Ran 23 tests in 139.240s` / `FAILED (failures=23)`, 0 ERROR | 1 | 140 s |
| `RideBack` via the handoff probe | `Ran 23 tests in 139.404s` / `FAILED (failures=23)`; `RESULT tests=23 failures=23 errors=0` | 0 (probe) | 140 s |
| `test_verification`, as collected | `Ran 43 tests in 154.885s` / `FAILED (failures=23)`: 23 RideBack, 0 other, 0 ERROR | 1 | 155 s |
| `test_verification`, as a script | `Ran 43 tests in 155.981s` / `FAILED (failures=23)`: 23 RideBack, 0 other, 0 ERROR | 1 | 157 s |
| `test_suite_integrity` | `Ran 6 tests in 36.365s` / `OK` | 0 | 37 s |
| `test_archmap` | `Ran 13 tests in 4.910s` / `OK` | 0 | 5 s |
| `test_tenancy_guard` | `Ran 11 tests in 16.154s` / `OK` | 0 | 16 s |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 | 2 s |
| bound and sealed | `git diff --quiet 8e9a12da HEAD -- <path>` for 30 paths, all exit 0 | 0 | — |

- **The 30 paths:** the 14 `stranger_sources.json` files, the 12 in `tools/session.py`'s `SEALED` (parsed by AST), `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `tools/session.py` and `tools/stranger_sources.json`. Non-zero exits: `[]`.
- **Not re-run this commit, because the files are unchanged:** `test_statespec` (N4) and the web run of `Holds.test.tsx`.

## Runtime and shard
- **Red wall times:** the class takes 139.2 s (22 tests took 138.4 s; W-MOVED adds about 1 s beyond its walk). The module takes 154.9 s collected and 156.0 s as a script. Green is not measured.
- **Shard, by the runner's own `partition(discover(), 6)`, imported read-only:** `modules: 153`, `test_verification shard: 3 | test_statespec shard: 2`, sizes `[26, 26, 26, 25, 25, 25]`.
- **At the base:** the same, using the `8e9a12da` archive through `SPINE_TESTS_ROOT`. `placement identical at base and tip`.

## The register entry, drafted
The errata's §8 A4 words, with door 4714's A5 correction: items 16 and 17 are now the bytes.

> **Withdrawn:** `packages.spine.tests.test_verification.RideBack.test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` (committed at `f7b82e81`, `test_verification.py:2201–2268`). *[Maker's note: the AST span is `2201–2267`, and line 2268 is blank. The test is byte-identical in the cherry-pick `2d168052` and is removed by `0f2f4948`.]*
>
> **Its assertions, verbatim:**
> 1. `self.assertEqual(r.status_code, 200, r.text)` (approve)
> 2. `self.assertEqual(ask["state"], "sent")`
> 3. `self.assertEqual(r.status_code, 200, r.text)` (POST `no`)
> 4. `self.assertIn(self._flat(self._seated()["thanks"]), self._page(r.text).flat)`
> 5. `self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))`
> 6. `self.assertIsNotNone(ask["answered_at"])`
> 7. `self.assertEqual(self._staged(card), staged, "a reporter's NO staged or sealed something")`
> 8. `self.assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"))`
> 9. `self.assertEqual([(h["ask_id"], h["state"], h["answer"]) for h in self._holds(card)["ride_back"]], [(ask["ask_id"], "answered", "no")])`
> 10. `self._refused(card, "'answered'", "'no'")`
> 11. `self._dead(ask["page_token"], word, ref, get=False)` for `yes`/`no`/`unsure`
> 12. `self.assertEqual(self._asks(card), [ask], "a spent link moved the ask")`
> 13. `self.assertEqual(out["lifecycle"].get("ride_back", {}).get("held_by_no"), self._held_by_no())`
> 14. `self.assertEqual(out["errors"], {}, out)`
> 15. `self.assertNotIn("unconfigured", out["terminal"])`
> 16. (f7b82e81 `:2263–2265`)
> ```
>         self.assertEqual(self._tuple(card),
>                          ("active", "work_done", "protect_complete"),
>                          "the machine closed a card over a person's NO")
> ```
> 17. (f7b82e81 `:2266–2267`)
> ```
>         self.assertEqual([lit for lit, _p in self._staged(card)
>                           if lit == "verification.unobtainable"], [])
> ```
> *[Maker's note on these two anchors, measured with `git show f7b82e81:… | grep -n` and `sed -n`: the door placed 16 at `:2262–2264` and 17 at `:2265–2266`, one line early. Line `:2262` is item 15. The bytes above are the file's, verbatim.]*
>
> **Retired by the founder's rulings 134 and 135:** 7, 8, 10, 13 and 16.
>
> **Surviving into the replacement:** 1–6, 9, 11, 12, 14, 15 and 17.
>
> **Replacement:** N1, `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` (at `923b9b40`, `test_verification.py:2362–2483`).
> - *Failure mode:* a person's "not fixed" is not sealed, not visible, or does not reopen the work.
> - *First red:* the approval, "not 200". *[As run on `923b9b40`: `:2399`, `404 != 200`.]*
> - *Sabotage:* the NO seals but omits the edge; the card stays `work_done`.
>
> **Bypass door's answer:** [the bypass door's written answer, filled in by the hand].
>
> **Revert path:** the PAIR (U-RP with U-CU), never this commit alone.
>
> **Digest line:** "A reporter's No, once held by the machine, now reopens the work (rulings 134, 135): the witness that asserted the hold is replaced by one that asserts the seal and the reopening."
>
> **The same commit's other expectation changes, disclosed** (lines at `923b9b40`):
> - W-AT's `answered/no` row *[`:2065`, with the escalation row at `:2066–2070`]*;
> - W-WITHDRAW's cause, and its sent-ask leg *[`:3494–3525`]*;
> - E1's key *[`:1925`]*;
> - W-TOK's two legs *[`:3310–3317`, `:3318–3326`]*.

## What I did not do, and where I departed from the plan
- **A2 is placed after E1's first red.** The coordinator's order is "after the walk and BEFORE the approval". Reading the ask table any earlier would ERROR before the build, because the table is the build's.
  - The assertion therefore sits between `_refused` and the approval. It is **vacuously green on the product tip** (nothing asks anyone), as the docstring's dated sentence says.
  - **The BUILD's door owes it a mandatory sabotage: a build that asks without a named operator's approval must redden it.**
- **A6 went slightly beyond the one comment, in the same species.** Besides `:1274–1277`, now `:1282–1286`, I corrected two sentences in W-WORDS that attributed the member-page mark to the ruling itself: its docstring said "the mark ruling 147 requires", and its code comment said "RULING 147: a member page carries the mark". Both now name it as the hand's reading. W-WORDS's assertions are unchanged.
- **A7 in N3 is two things:**
  - a whole read of the task row (kind, card, still open), beside the existing `stale_pending` assertion;
  - a privacy scan of the n=2 seal and of the task row for the reporter's number (plain and dashed), both links (plain and bare) and the report's words.
- **W-PRIV's escalation scan stays vacuous, as disclosed.** C4's `lapsed` refusal leg is not mine.
- **A5's anchors:** the door's line numbers for items 16 and 17 are one line early. I carried the bytes and the measured anchors.
- **A3:** changed nothing, as instructed.
- **W-MOVED adds a slot**, `moved`, phone `+15550185`.
- **Not re-run this commit:** `test_statespec` and the web run (both files unchanged).
- **Not done:** no push, no PR, no landing, no product code, no σ applied, no full oracle.

## What I could not verify
- **Every post-build behaviour and every σ.** The product does not exist.
- **Legs that sit after a first red** and are therefore not reached pre-build:
  - W-MOVED's fixture moves and their withdrawals;
  - E1's negative-half beat;
  - N1's verifier read (it depends on the whole-campus export verifying GREEN at N1's position in the class order);
  - N3's scans.
  - I reasoned about them; I did not run them.
- **That W-MOVED's fixture write of `verified_resolved`, restored to `work_done`, passes every card constraint.** By reading: `(active, verified_resolved)` is a model state, and 0126's trigger reads only protect, base, notices and audiences. The write has not been driven.
- **Green runtime.**

## Revert
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/gh-ride-back-witness-4696-r2" revert --no-edit 923b9b40033a029a2a2663c03b6442e8b1bcc425`

That returns the branch to round 2's content, `327fb6f0`.

## Closure
- **Container:** `spine-intake-test-pg-4696` absent (count 0).
- **Volumes, by id, against the 6 saved at the start of this commit's runs:**
  - 1 is new: `62157647…` belongs to another worker's live container, `spine-intake-test-pg-4717`.
  - 0 are gone.
  - None is mine.
- **Processes:** none of mine is alive.
- **Worktree:** `git status --short` is empty at `923b9b40`. `web/node_modules` is gitignored.
- **Branch:** no upstream; nothing pushed.
- **Scratch:** only under `S/4696/r3/`: logs, `commit3-msg.txt`, first-red tables, the probe's output, shard outputs, volume lists. The scripts in `S/4696/r2/` were reused.
- **Harness refusals:** none.
