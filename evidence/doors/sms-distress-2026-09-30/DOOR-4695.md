*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from door 4695's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4695: maker 4691's SMS distress unit (PR-126 (4), PR-128, PR-131), judged as built

## Basis
- **Who.** I am Door 4695, Claude Opus 5.5. My definition pins xhigh effort and the founder asked for high. I ran as defined and cannot observe the setting. I built nothing, spawned no agents, and wrote nothing in the maker's worktree, in W2 or in any tree but my own scratch trees.
- **First command.** `git -C ~/Work/.libration-platform-worktrees/gh-sms-distress-4691 rev-parse HEAD` printed `249bbac2e2d807935f3804fdc9c6f2b0d6dbf0ed`. `status --porcelain` printed nothing.
- **What I judged.** Four commits over base `276fde735d2e0a0aef960a2f956c703a3ca380c2`, taken from `git log --format='%H %T %P'`:
  - A `8f72e59d` (tree `568c6b0f`);
  - B `be93f90d` (tree `8c5d152a`);
  - C `7b44f85c` (tree `8be21b94`);
  - D `249bbac2` (tree `7af10273`).
  Each commit's parent is the one before it.
- **W2.**
  - At my start W2 was at `1be34465`. The base is its ancestor (merge-base exit 0), and the one commit between them is `301 0 packages/spine/tests/test_governed_handoff_races.py`.
  - At my end W2 was at `0425c9f9`, moved forward by others. `1be34465` is its ancestor, and the two commits between (`a2a0b71e`, `0425c9f9`) change only `32 1 packages/spine/tests/test_governed_handoff_races.py`, which is not a path of this unit.
- **Scratch worktrees.** All were detached, added through W2's repository under `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4695/`:
  - `wt` at 249bbac2, for the green and module runs and my drive;
  - `wtA` at 8f72e59d, for the red run;
  - `wtB` at 276fde73, for the base runtime and base shard.
  - `wtS` at 249bbac2, for the sabotages.
  The brief named two. I added `wtB` and `wtS` so that no sabotage ever touched the tree the module runs used. This is disclosed, and all four are removed (Closure).
- **Environment.** Container `spine-intake-test-pg-4695`, port 10196 (5501+4695). Python 3.14.3, Docker 29.8.1, PYTHONPATH unset.
  - An import probe in `wtA` resolved to `wtA/packages/spine/triage/handoff.py`, with `_SMS_ONLY_ENGAGED` False.
  - My drive recorded that it imported `wt/packages/spine/triage/handoff.py`, with the arm present.
- **Read.**
  - The maker's brief and its three hand-backs, the plan and its Amendment 1, and door 4687's two reports.
  - The rulings: PR-126, PR-128, PR-131 and PR-132 whole.
  - The contract: lines 13, 43 and 65, and §4–§6.
  - `exchange/TESTING_DOCTRINE.md` whole, and `exchange/THE_HANDOFF.md` §3.14–§3.20, §8 and §8.8.
  - In the tip tree:
    - `handoff.py`: `_UNDISCOVERED` through `_STALE`, `_discover`, `_state`, `_drift`, `_recover`, `_restore`, `_isolated`, `_nominate`, `sweep`, `_episode`, `read_handoffs` and `read_card_handoff`;
    - migration 0127: `eh_predecessor(_stage)`, `eh_episode_guard`, `eh_invalid_reason`, `eh_current_epoch`, the attempt, outbox, permit, page and staging guards, and the mirrors;
    - `app.py`: `sms_inbound` and `deflection_rendered`;
    - `release.confirm_handoff`, `paging._page`, and the relevant parts of the worker and the damper.
- **Walls.** No walled path was opened.
- **Slip, disclosed.** Beyond the named checks I ran one read-only `git merge-tree --write-tree 1be34465 249bbac2`. It exited 0, meaning the unit merges cleanly with that W2 head. It wrote unreferenced tree objects into the shared object store; no ref and no worktree file changed. I use it for nothing below.

## 1. Shape
- **The whole-diff numstat** (`git diff --numstat 276fde73 249bbac2`, exit 0) names only three files. `ARCHITECTURE_MAP.md` is not among them, and `tools/archmap.py --check` passed (§3).
  - `5 3 packages/spine/tests/test_governed_handoff.py`
  - `332 0 packages/spine/tests/test_overlay_release.py`
  - `45 11 packages/spine/triage/handoff.py`
- **`test_overlay_release.py`.**
  - `git diff -U0 base tip` shows exactly one hunk, `@@ -226,0 +227,332 @@ class OverlayRelease(unittest.TestCase):`, and 0 removed lines.
  - Base lines 227–228 are `if __name__ == "__main__":` / `    unittest.main()`. Tip lines 559–560 are the same bytes: sha256 `b08279bb…` both.
  - The incumbent `OverlayRelease` (lines 29–224) hashes `208f6713d62af671…` at base and at tip. Lines 1–226 hash `b751635eeadb34ff…` at both.
  - Run both ways from `wt`, the same 11 tests ran; a `diff` of the sorted ids is empty (8 `OverlayRelease` + 3 `SmsDistressCardIsSeenByTheHumanOnCall`).
    - Suite: `Ran 11 tests in 34.193s` / `OK`, real 34.85, exit 0.
    - Script (`python3 -B packages/spine/tests/test_overlay_release.py -v`): `Ran 11 tests in 34.528s` / `OK`, real 35.20, exit 0.
- **`test_governed_handoff.py`.** One hunk, `@@ -3482,12 +3482,14 @@`, entirely inside C-W3's docstring, and no assertion line:
  ```
  -        `engaged`-only card discovered. With adapter=None and window_at=None:
  +        `engaged`-only WEB card discovered — its deflection may still render
  +        (an SMS-only `engaged` card is pass 1b's manual obligation, PR-126 (4),
  +        witnessed in test_overlay_release). With adapter=None and window_at=None:
  -        (d) an engaged-only card → no episode; (e) a second beat → no second
  -        episode and no second `discovered` fact.
  +        (d) an engaged-only WEB card, never rendered → no episode; (e) a second
  +        beat → no second episode and no second `discovered` fact.
  ```
- **`handoff.py`.** `grep -c '^-[^-]'` returns 11, and every removed line is a comment or a docstring line:
  - two `#:` comment lines (`Pass 1 (A): contact_attempted cards with no episode yet; \`engaged\`-only` and `cards are Contract §1's visible exclusions.`);
  - nine lines of `sweep`'s docstring: the pass list, `discovered` ×2, `recovered` ×2, `held` ×3 and `failures` ×1.
  - An AST comparison with docstrings stripped: 57 functions and classes at each end. Only `sweep` differs, by the two-line pass-1b loop. The only module assignment added is `_SMS_ONLY_ENGAGED`; none changed or removed.
  - `sweep`'s first docstring line is identical at base :1411 and tip :1435.
- **Nothing forbidden is touched.**
  - None of the 14 files bound by `tools/stranger_sources.json` (a script intersected them with `git diff --name-only`, result empty).
  - None of `tools/session.py`'s `SEALED` (12 entries), and none of the brief's sealed list.
  - Nothing under `exchange/`, `web/` or `db/`.
- **Trailers and manifests.** For all four commits, `%(trailers)` parses the same four lines:
  - `Landing-Basis: founder 2026-09-30 · PR126/PR128 SMS distress card under live continuation`;
  - `Claude-Session: 1aea38f1-…`;
  - `Co-Authored-By: Claude Fable 5.1`;
  - `Co-Authored-By: Claude Opus 5.5`.
  Each commit's `Work manifest:` block is byte-equal to its own numstat (a script compared all four).
- **The new section** is test_overlay_release.py:227–558.
  - No skip (the one `skip` hit is the docstring's "no skip"), no `acceptance_` method, no trigger or role override, no clock override, no `sleep`, `while`, `wait(` or `patch`.
  - No duplicate test name in either class (AST).
  - Its only external wait is `_skeptic`'s verifier subprocess, `timeout=600`.

## 2. RED first, at commit A (re-run by me)
I ran `env -C wtA SPINE_TEST_WORKER=4695 python3 -B -m unittest -v packages.spine.tests.test_overlay_release.SmsDistressCardIsSeenByTheHumanOnCall`. It returned `Ran 3 tests in 16.991s` / `FAILED (failures=3)`, real 17.59, exit 1. All three are FAILs; there is no ERROR.
- **W1** failed at line 380, leg 5, the list naming the SMS card (the named first assertion): `AssertionError: Lists differ: [] != ['f7b0bc9f-…'] : the person who texted is on no human's list`.
- **W2** failed at line 526, the WITNESS assertion: `AssertionError: Items in the second set but not the first: '9baa3eb4-…' : WITNESS: the taken set is []`. That is `set() != {a}`.
- **W3** failed at line 556, the count after beat 1: `AssertionError: 0 != 20`.

## 3. GREEN at the tip (re-run by me)
**The class alone, three times in a row**, from `wt`. There was no flake.
- Run 1: `Ran 3 tests in 17.789s` / `OK`, real 18.39, exit 0.
- Run 2: `Ran 3 tests in 17.995s` / `OK`, real 18.64, exit 0.
- Run 3: `Ran 3 tests in 17.860s` / `OK`, real 18.49, exit 0.

**The whole modules**, sequentially, one container, from `wt`, as `SPINE_TEST_WORKER=4695 /usr/bin/time -p python3 -B -m unittest -v packages.spine.tests.<module>`. Each passed on its first run; nothing was re-run.

| module | summary | real (s) | exit |
|---|---|---|---|
| test_overlay_release | `Ran 11 tests in 34.193s` / OK | 34.85 | 0 |
| test_governed_handoff | `Ran 91 tests in 617.604s` / OK | 618.16 | 0 |
| test_governed_handoff_races | `Ran 42 tests in 332.586s` / OK | 333.19 | 0 |
| test_journey_1_member_reports | `Ran 1 test in 20.260s` / OK | 20.98 | 0 |
| test_living_loop | `Ran 20 tests in 34.017s` / OK | 34.60 | 0 |
| test_terminal_organ | `Ran 28 tests in 23.669s` / OK | 24.24 | 0 |
| test_triage_exits | `Ran 36 tests in 19.209s` / OK | 19.87 | 0 |
| test_deflection_channel | `Ran 12 tests in 18.597s` / OK | 19.10 | 0 |
| test_sms_help | `Ran 4 tests in 19.053s` / OK | 19.72 | 0 |
| test_sms_inbound | `Ran 13 tests in 17.452s` / OK | 17.74 | 0 |
| test_suite_integrity | `Ran 6 tests in 35.371s` / OK | 35.58 | 0 |
| test_fictional_register | `Ran 13 tests in 10.821s` / OK | 10.94 | 0 |
| test_archmap | `Ran 13 tests in 5.397s` / OK | 5.53 | 0 |

- `python3 -B tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, real 1.21, exit 0.
- I did not run `test_stranger`.
- The E\* reach, by grep: of all test modules that create an SMS report, only four run beats — governed, journey 1, living loop and overlay release. All four were run above; the modules with beats and SMS but no SMS report (journey 3's `STOP`, health seam's `{}` body) create no card.

## 4. σ, applied by me
Each sabotage was one hunk on `wtS` by `…/4695/sigma.py`, which refuses unless its text occurs exactly once. After each, `git checkout` restored the tree, and `status lines=0 head=249bbac2` was printed every time. The E\* column is measured on journey 1, terminal organ and the living loop only; it is not the whole E\* set.

| σ | hunk | witness result (the class) | named witness failing? others | E\* subset |
|---|---|---|---|---|
| W1's | delete the pass-1b loop (0/2) | `Ran 3 … FAILED (failures=3)` | W1 FAIL at :376, leg 5, `Lists differ: [] != ['55726347-…']`. W2 and W3 also red: the arm is gone, as expected | j1 `Ran 1 test in 20.155s` OK · terminal `Ran 28 tests in 23.682s` OK · living `Ran 20 tests in 33.866s` OK |
| σ1 | drop `NOT EXISTS(…<>'member_sms')` (0/2) | `FAILED (failures=1)` | W2 FAIL at :522, WITNESS: `the taken set is ['a_danger_sms', 'b_mixed']`. W1 and W3 ok | j1 20.599s OK · terminal 22.689s OK · living 34.641s OK |
| σ2 | drop `EXISTS(…='member_sms')` (0/2) | `FAILED (failures=1)` | W2 FAIL at :522, WITNESS: `['a_danger_sms', 'c_reportless']`. W1 and W3 ok | j1 20.401s OK · terminal 23.451s OK · living 34.655s OK |
| σ3 | drop the arm's `NOT EXISTS emergency_handoffs` (0/2) | `FAILED (failures=1)` | W3 FAIL at :554, the second count, `self._taken() == set(cards)`: `Items in the second set but not the first`. W1 and W2 ok | j1 20.141s OK · terminal 22.895s OK · living 33.439s OK |
| σ4 | drop `AND c.overlay='engaged'` (1/1) | `FAILED (failures=1)` | W2 FAIL at :522, WITNESS: `['a_danger_sms', 'd_ordinary_sms']`. W1 and W3 ok | j1 19.858s OK · terminal 23.186s OK · living 33.407s OK |

- The σ1, σ2 and σ4 logs each contain 0 lines with `FIXTURE`. Every red above is an assertion of the named witness, a FAIL, and not a fixture.

**My own sabotages**, one per witness, run on the class only:
- **For W1, d1:** `_PAGE_OWED`'s `(h.phase='manual_required' OR h.first_due_at<clock_timestamp())` becomes `(h.first_due_at<clock_timestamp())`. The episode is discovered but never paged. **CAUGHT by W1 alone:** a FAIL at :379, leg 5's field tuple, `First differing element 8: 'not_due' != 'recorded_seam'`. W2 and W3 ok. `Ran 3 tests in 17.209s` / `FAILED (failures=1)`.
- **For W2, d2:** `r.source_channel<>'member_sms'` becomes `r.source_channel NOT IN ('member_sms','member_web')`, so the arm tolerates web reports. **CAUGHT by W2 alone:** WITNESS `['a_danger_sms', 'b_mixed']`. `Ran 3 tests in 17.665s` / `FAILED (failures=1)`.
- **For W3, d3:** the arm's `h.card_id=c.card_id` becomes `h.episode_id=c.card_id`, a wrong-column join. **CAUGHT by W3 alone:** a FAIL at :554. `Ran 3 tests in 17.647s` / `FAILED (failures=1)`.
- **A probe, d4:** the arm's `ORDER BY c.created_at,c.card_id` becomes `ORDER BY c.created_at DESC,c.card_id`. **NOT caught:** `Ran 3 tests in 17.445s` / `OK`. Oldest-first has no witness; see A1.

## 5. The predicate, by attack
My drive is `…/4695/drive.py`, driven against `wt`: `Ran 6 tests in 19.768s` / `OK`, exit 0. Its records are in `drive-out.jsonl`. Campus A is fresh and isolated. Before its beat I measured the arm's own nomination (`_nominate(_SMS_ONLY_ENGAGED)`) apart from pass 1's (`_UNDISCOVERED`).
- **(control) A danger text through the webhook, `engaged`:** taken by the arm. It is `manual_required` / `no_compatible_predecessor` / `discovery_only`, marked `unconfigured_contact` because campus A has no contact.
- **A WEB card, `engaged`, never rendered:** not nominated by the arm or by pass 1. No episode after the beat.
- **A card with two SMS reports:** taken, with the same episode shape. That is right by the arm's words ("every report `member_sms`") and by the reason for them: neither report can ever render. In product a card holds one report, so this is fixture-only.
- **SMS cards at other overlays:**
  - `none`: no episode.
  - `handoff_confirmed`: no episode.
  - `contact_attempted`: not nominated by the arm, but nominated by incumbent pass 1 (which keys on overlay alone). The store holds `manual_required` / `no_compatible_predecessor`. This state is fixture-only: the render route answers 409 to every non-web report (app.py:443–446), so no product path puts an SMS-only card at `contact_attempted`.
  - `acknowledged` is not a stored overlay value. My INSERT was refused `CheckViolation` `cards_overlay_check` (the store's set is none, engaged, contact_attempted, handoff_confirmed).
- **SMS cards that already have an episode, in each of five phases** (awaiting_human, waiting_proof, queued, manual_required, human_confirmed):
  - Each episode was made by real producers on a campus with a ratified authority. awaiting_human came from a refused contact through the fake by the worker's beat; human_confirmed came from the confirm route, which answered 200. Owner-DSN fixture UPDATEs then made each card's report `member_sms` and its overlay `engaged`.
  - The arm nominated `[]`. The beat's `discovered` was 0. Episodes went 5 → 5, with one `discovered` fact per card.
  - Incumbent pass 2a then manualized three of them for the fixture's rewritten source (`predecessor_changed` ×2, `source_incompatible` ×1). That is the guard's own reason on tampered rows, not the arm's doing.
- **Tenant isolation.** Campus B lives in the same database with its own danger text.
  - After campus A's beat, B's card had no episode.
  - B's own beat took it (`discovered 1`).
  - Campus A's counts were unchanged by B's beat (3 episodes).
- **A non-synthetic campus holding an SMS-only `engaged` card.**
  - The beat returned `errors = {"emergency_handoff": "HandoffRefused: This handoff unit serves the fictional enclosure only."}`.
  - A direct `sweep` raised `HandoffRefused`, code `not_fictional`.
  - The campus's counts were all 0 before and after: episodes, emergency pages, progress staged, attempts, outbox, permits, delivery projections, and all staging.

## 6. The forbidden acts
The campus had a ratified `fake_auto` artifact with a two-contact ladder (`CUTC_DESK`, `CUTC_SECOND`), an on-call row, and the concrete fake in the seam. As a positive control I added a rendered, folded web card, and then one danger text.
- **Three beats.**
  - Beat 1: discovered 2, pages sent 1, and claimed/entered/accepted 1 each (the web control, sent through the fake).
  - Beats 2 and 3: discovered 0, pages sent 0.
- **The SMS episode.** `manual_required` / `no_compatible_predecessor` / `discovery_only`, with artifact None, owner None, `next_due_at` None, `first_due_at` None and predecessor None.
  - It has attempts 0, outbox 0, permits 0 and pages 1.
  - Tenant `delivery_projections` count 0 before and 0 after.
  - The fake store holds 1 receipt in all, for the web control, and **0 receipts for any of the SMS episode's four preallocated attempt slots**.
  - The web control has 1 attempt and sits at awaiting_human: the seam was live and sent for an eligible card.
- **What was staged for the SMS card:** `["report.received", "redirect.handoff_progress", "page.sent"]`. No seal.
- **The human acts.** Acknowledgement 200, claim 200, confirmation **409**, with the detail `the overlay is 'engaged', not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered to the person (…)`. `to_jsonb` of the card was byte-identical before and after the 409. The episode stayed `manual_required`, owned.
- **By reading.** `_discover`'s only write is `INSERT … emergency_handoffs ON CONFLICT DO NOTHING`. The guard's INSERT branch (0127:768–803) derives `manual_required` for any card without an eligible `member_web` predecessor. `handoff.py`'s only staging write is `page.stale_escalated` (:1393), and `git grep deliver` finds nothing in `handoff.py` or 0127.
- **The guards, driven.** I attempted each forbidden write myself on the owner DSN, each in a transaction that was rolled back:
  - attempt INSERT: refused `eh_entry_authority` (`eh_current_epoch`, inside `eh_attempt_guard`);
  - outbox INSERT: refused `eh_outbox_transition`;
  - permit INSERT: refused `eh_permit_claim`;
  - episode `manual_required` → `queued`: refused `eh_episode_transition`;
  - governed `redirect.contact_attempted` stage: refused `eh_contact_binding`;
  - a forged `redirect.handoff_confirmed` stage: refused `eh_episode_transition`, through `eh_existing_fact_mirror`'s episode UPDATE;
  - a second page for the subject: refused `page_one_per_subject`, which is 0120's UNIQUE, not 0127's.
  - `redirect.deflection_sealed` staged for the SMS card: **accepted.** No 0127 guard covers that literal.
    - With it added, `eh_predecessor` still read `no_compatible_predecessor`.
    - With a forged `member_web` `redirect.contact_attempted` added as well, it read `source_incompatible`, and `eh_invalid_reason` read `no_compatible_predecessor`. Eligibility did not widen. See A5.
  - No 0127 guard names delivery rows; the barrier there is that the organ has no writer of them.

## 7. What leaves the machine, and what is recorded
- **The scan.** Same campus as §6. I acknowledged, claimed and folded, then scanned each target for eight patterns: the number, the number without `+`, its seven digits, its `555-01xx` form, the label, "stairwell", "smoke", and the whole message.
- **Targets with no hit:**
  - the page rows and the episode row;
  - the operator's list entry and the card read;
  - the three beat reports;
  - the captured log (3 lines, including `worker._log_beat` on each beat) together with stdout and stderr;
  - the fake store;
  - staged and sealed `redirect.handoff_progress`, `page.sent` and `page.acknowledged`.
- **The only hits are incumbent, not this unit's.** Staged `report.received` hits the number, its `+`-less form and its seven digits, under the key `_actor` only (intake.py:141). The sealed `report.received` has `actor_ref` equal to the number. See A6.
- **No word of the message** appears anywhere; `report.received` carries only a content commitment.
- **Times, read from the database:** `received_at ≤ origin_at` True and `origin_at ≤ sent_at` True.
  - origin − received = 0.054 s; sent − origin = 0.216 s; `first_due_at` null.
  - By reading: `origin_at` is the guard's `clock_timestamp()` (0127:762, :776) and `sent_at` is `transaction_timestamp()` (0127, `eh_page_guard`).
  - `worker.beat` does not pass its `now` to the handoff organ (worker.py:1714–1716).

## 8. Two beats at once
Driven with the races module's own apparatus (`races.cutc_app`: spine_app role, a `before_statement` hold), as C-W10 does. The campus had one on-call row and one danger text.
- The loser paused at its `INSERT INTO spine.emergency_handoffs` (paused = True). It was released only once the winner's episode had committed. Both threads finished.
- Winner: discovered 1, pages sent 1, failures `[]`, errors `{}`.
- Loser: discovered 0, pages sent 0, failures `[]`, errors `{}`.
- `discovered` sums to 1 and pages sent to 1. The store holds 1 episode, 1 page and 1 `discovered` fact.
- The number, its digits, the label and a word of the message appear in neither report (`[]`).

## 9. The words
- **The pass list:** "1. discovery (A), then 1b. SMS-only `engaged` cards as manual obligations (PR-126 (4))". TRUE. The loop order is sweep:1525–1528.
- **`discovered`**, "pass-1 and pass-1b episodes this sweep's INSERT created". TRUE.
  - `_discover` is called only from those two loops.
  - It counts on `RETURNING`.
  - `ON CONFLICT` creates nothing for a concurrent discovery, measured in §8.
- **`recovered`**. TRUE.
  - `_recover` is called only from pass 3's arms 1 and 2 (:1534, :1537). It counts once after `_observe` appends the lookup (:1119, :1131), whatever `seen.status` was.
  - It counts nothing on `fake is None`, a store mismatch, or a regression.
  - `_restore` appends a lookup (:1167) and counts nothing for it. It counts `restored` (:1172) only when it writes the restoration.
- **`held.drift`**. TRUE.
  - `_isolated` sends `eh_entry_authority`, `eh_entry_claim` and `_MOVED` refusals to `_drift` (:1421–1422).
  - `_drift` counts only when `_state` returns None (:1052).
  - `_state` manualizes only a live or seam-manual row with a non-null reason other than `human_confirmed` (:1036), counted in `manual`.
  - `eh_invalid_reason` returns `human_confirmed` for a confirmed overlay and the stored reason for a non-recoverable manual row, and nothing is written for either.
  - One edge: `_state`'s bind branch would count both `bound` and `drift`. It is unreachable in a drift re-read, because no episode returns to `waiting_proof`.
  - `cap` is TRUE (:1417).
- **`failures`**, "card_id in passes 1 and 1b". TRUE (`label="card_id"` on both loops).
- **The comment above `_UNDISCOVERED`.** TRUE.
  - A web `engaged` card inserted before its render is derived `no_compatible_predecessor`, which the guard makes absorbing (0127:900–903, :921–925).
  - The quotation from contract §3 is verbatim from line 43.
- **The arm's doc comment.** TRUE in mechanism. Its "and pass 5 pages the on-call human" holds only where a contact is configured; see A2.
- **The first `ponytail:`.**
  - "No product path changes a card's reports or moves an SMS-only card's overlay": TRUE for the predicate's inputs. Reports are inserted only by intake.py:163, one per new card. The overlay writers are app.py:501, which refuses non-web; release.py:53, which moves only from `contact_attempted`; and `commit_action`, whose product callers pass no `overlay_*` action. As literally worded it is broader than true: store/envelope.py:64 does change a report's `content_text` (A2).
  - "The guard derives every recorded value under the card lock": TRUE (0127:769–773).
  - "Revisit when a merge performer lands (G-A15-a)": TRUE, the ledger row is at `CAPABILITY_LEDGER.md:197`.
- **The second `ponytail:`.** TRUE. No index on `spine.cards (tenant_id, overlay)` exists in the migrations.
- **C-W3's amended docstring.** It now says only what C-W3 checks. Its leg (d) is a WEB report through `POST /api/reports`, never rendered, and its assertion `rows == [(card,)]` covers that card.

## 10. What a person can expect (advisory by nature)
- **With an on-call contact.** The page goes out in the same beat that discovers the card. Measured in-process: 0.054 s from received to origin, and 0.216 s from origin to sent.
  - In a deployment, `run_forever` beats, then sleeps 30 s (`BEAT_SECONDS=30`, `--interval` configurable), and the handoff organ runs first in each beat.
  - At worst, a text that lands just after pass-1b's nomination waits the rest of that beat, then 30 s, then the next beat's organ.
  - Each 20 older undiscovered SMS-only cards ahead of it add a beat (batch 20; 20 then 5 measured).
  - Nothing in this unit bounds the wait when:
    - the worker is down;
    - contention defers a card (counted, taken next beat);
    - there is an intake flood. A danger text is still subject to the 20-per-60-s cap per tenant and channel (damper.py:845–860: the tripwire carve-out removes only the burst term). Under arrivals held at the cap, the overflow queue "grows without bound" (intake/worker.py docstring), so there is **no worst-case bound under a sustained flood**.
  - The page is a row and a fact on the seam. Nothing physical is sent.
- **With no contact.** The episode is visible in `GET /api/console/emergency-handoffs`: 401 without a session, measured; with a session, 25/25 items with `page_status` `unconfigured_contact`. It is also visible in the card read and the queue row. Only signed-in operators of that campus see it, and nobody is pushed.
- **The first beats after deploy, on a campus already holding 25 SMS-only `engaged` cards.**
  - With a contact: 20 paged in beat 1, 5 in beat 2.
  - With no contact: 20, then 5, marked unconfigured. The first beat after a contact is configured paged all 25 in one beat, with a `sent_at` spread of 0.154 s. That confirms door 4687's 25 (it measured 0.184 s). Because these episodes cannot close, "all" is every SMS distress episode accumulated while no contact existed.
- **What the operator can do** once paged:
  - acknowledge the page (200);
  - claim the episode (200);
  - read the list, the card and the holds;
  - route and draft the card as ordinary work (incumbent).
- **What the operator cannot do:**
  - confirm (409), with the card unchanged;
  - terminate it (the I2 check in 0003, `overlay_blocks_terminals`);
  - move the episode off `manual_required`. It stays in the open list for good: oldest-first, default limit 50 (E-25).
  - After 30 minutes unacknowledged, the page is sealed stale with `cascade: none_configured` (read, not driven).
  - The Holds row still says the member surface will record an attempt (Holds.tsx:365–368). That is S2, the founder's.

## 11. Runtime and shard
- **`test_overlay_release` wall time.**
  - At the base (`wtB`): `Ran 8 tests in 16.261s` / `OK`, real 16.58.
  - At the tip: `Ran 11 tests in 34.193s` / `OK`, real 34.85.
  - So +18.27 s real, measured locally with other agents' databases running.
- **Shard.** `partition(discover(), 6)` from `evals/statespec_shards.py`, imported read-only by `…/4695/shards.py`. At both tip and base: 153 modules, sizes `[26, 26, 26, 25, 25, 25]`.
  - `test_overlay_release` is in shard 5 at both.
  - `test_governed_handoff` is in shard 6, and `test_governed_handoff_races` in shard 1.
  - Modules that changed shard: `[]`.

## BLOCKING
**None.**

## Advisory
- **A1. The arm's oldest-first order has no witness.**
  - σ d4 (`ORDER BY c.created_at DESC`) left all three witnesses green (`Ran 3 tests in 17.445s` / `OK`).
  - No card is starved: W3 and σ3 witness that. But in any backlog over 20 (the deploy, worker downtime), which texter is paged first is unwitnessed.
  - The hand decides whether the plan's "oldest first" is owed a witness.
- **A2. Words that promise slightly more than the bytes.** Words only; nothing blocks.
  - The arm's doc comment (handoff.py:848–849) and the new section's header (test_overlay_release.py:237–238) say pass 5 "pages the on-call human" unconditionally. It does so only where a contact is configured; otherwise the episode reads `unconfigured_contact` (§10). This is door 4687's recheck A5, applied to these two comments.
  - The first `ponytail:`'s "no product path changes a card's reports" is broader than true. The content shredder (store/envelope.py:64) changes a report. What is true is that no product path changes a report's channel or card.
- **A3. W2's failure-mode sentence names a card W2 does not build.**
  - It names "a web card that may still render" among its failure modes, but its four cards contain no pure web card.
  - That failure is witnessed elsewhere: by W1's leg-5 web control and C-W3(d). And any single hunk that admits a pure web card also admits card (b).
  - Words only.
- **A4. W1 leg 12's no-send has no positive control on its own campus.**
  - "Authority and a live seam present, and still no send" runs on a campus with no eligible card, so by itself it cannot tell "SMS never sends" from "nothing sends".
  - My §6 drive supplied the control: a web card on the same campus was sent through the fake (1 attempt, accepted), while the SMS card got 0.
  - If the hand wants the witness to carry that proof, one rendered web card on leg 12's campus would do it.
- **A5. 0127 has no store guard against staging an SMS card's deflection seal.**
  - `redirect.deflection_sealed`, or a non-governed `member_web` `redirect.contact_attempted`, staged for an SMS card is accepted by the store (driven, then rolled back).
  - The only barrier is that no product writer does it. Even so, forged, it widens no eligibility (`source_incompatible`).
  - This is incumbent, not this unit's regression. Record it for FF-8's option B.
- **A6. Incumbent: `report.received` carries the sender's number.**
  - It sits in the staged `_actor.ref` and the sealed `actor_ref` (intake.py:141), in the same route export that this unit's facts now join.
  - Not this unit. Recorded because the brief's §7 wording ("every staged payload and every sealed event for the card") is not literally met by the incumbent event.
- **A7. A commit message made stale by a later commit.**
  - Commit A's body says the class was "appended after the last line … nothing above it is edited". Commit C made that untrue of the tree, and commit C's body says so.
  - History is immutable. The record should cite C beside A.

## Could not verify
- My own effort setting.
- CI timings and CI shard loads; every figure here is local.
- σ against the whole E\* set. I measured journey 1, terminal organ and the living loop only.
- The `held.drift` edge cases (a confirmed or already-manual re-read) and `recovered` under a refused commit: established by reading only.
- The race in any interleaving other than the one I drove (the loser paused before its INSERT). The others are argued from `ON CONFLICT`, `page_one_per_subject` and the ROWS lock.
- The 30-minute stale seal of an SMS emergency page (a real wait; read only).
- The phases in §5 other than `manual_required` exist on an SMS-only `engaged` card only through owner-DSN fixture rewrites. They show the arm's refusal on those states, not a product path to them.
- Whether the unit merges cleanly with W2's current head `0425c9f9`. My read-only merge-tree check was against `1be34465`.
- The full oracle and `test_stranger`: not run (never-line; PR-132's cause).

**Closure**
- `docker ps -a --filter name=spine-intake-test-pg-4695 -q` shows 0 containers.
- Volumes by id against my saved start list: one new id, `274d2505…`, mounted by `spine-intake-test-pg-4702`, which is not mine. No volume of mine remains.
- `worktree remove --force` exited 0 for each of `wt`, `wtA`, `wtB` and `wtS`. `worktree list` shows 0 entries under `scratchpad/4695`. No process of mine is alive.
- The maker's worktree is still at `249bbac2` with an empty status. W2 is at `0425c9f9` (moved by others, test-only) with an empty status.
- Evidence stays under `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4695/`:
  - the red run: `red-A.log`;
  - the green runs: `green-class-{1,2,3}.log`;
  - the module runs: `mod-*.log`, `modules-summary.txt`, `ids-suite.txt`, `ids-script.txt`;
  - the base run: `base-overlay.log`;
  - the sabotages: `sigma-*.diff`, `sigma-*-*.log`, `sigma-summary.txt`;
  - the drive: `drive.py`, `drive-out.jsonl`, `drive.log`;
  - the shard partition: `shards.py`, `shards-wt.json`, `shards-wtB.json`;
  - the scripts: `sigma.py`, `run_sigma.sh`, `run_all_sigma.sh`, `run_modules.sh`.

SAFE
