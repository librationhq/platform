*Saved verbatim by the orchestrating hand from worker 5079's SubagentHandback message (DOOR-EM1-ordinary, the ordinary door over EM-1's re-cut onto main, claude/em1-recut-5072 at 50385f18f; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:12 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5079: the ordinary door over EM-1's re-cut onto main (`claude/em1-recut-5072` at `50385f18f`)

## Opening, measured
- **Who I am.** Door 5079, worker 5079. Report-only. I built none of EM-1: not its plan, not its witnesses, not its build, not this re-cut. I did not read the reports of doors 5077 or 5078. I spawned no agents. I pushed nothing, fetched nothing with git, ran no `gh` and called no provider.
- **Clock** (`date`, IST):
  - started Mon Oct 12 02:03:37;
  - the harness's session limit cut me off at about 02:30;
  - resumed 05:35:22;
  - closed 06:06:17.
- **At the start:**
  - W HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`; its porcelain, ignored entries included, was `!! web/node_modules/` only.
  - `git log --oneline a2eed0dfb..50385f18f` lists 10 commits, `34d02bc51` … `50385f18f`.
  - H HEAD `a2eed0dfb`, with the hand's five dirty entries.
  - Docker `29.8.2`. Containers named 5079: 0.
- **On resume, before anything else:**
  - W HEAD `50385f18f…`, porcelain `!! web/node_modules/` only.
  - Containers named 5079: none (`grep exit 1`). No unittest, vitest or driver process was left running.
  - Export porcelain: 0 lines. `git diff --quiet HEAD` exit 0. Its `ls-tree -r HEAD` is `cmp`-equal to `git -C W ls-tree -r 50385f18f` with the walled paths removed.
  - Nothing died mid-flight: the last sabotage before the cut (`b-swap-without-seal`) had already restored and `cmp`'d its file.
  - Done before the cut: items 1 and 2, and item 3 up to and including my own sabotage (b). Done after resuming: the rest of item 3, then items 4 to 7.
- **The export.**
  - Made with `git -C W archive -o <S>/5079/tip.tar 50385f18f -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf`.
  - Walled names in the listing: `0`. Tracked files: 1,768. That equals the tip's file count without the walls; 43 walled files were excluded, and I did not list their names.
  - `npm --prefix <export>/web ci` exited 0.
  - I made the export a scratch git repo (`git init`, then one commit as `door5079@example.edu`), because `test_fictional_register` lists the tree with `git -C <root> ls-files`. Its tree is the tip's, blob for blob.
- **How every test ran.** Through `<S>/5079/run.py`. It does `subprocess.run([python3, "-P", "-m", "unittest", …], cwd=<export>)` with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5079 PYTHONPATH=<export>` and `TMPDIR` under my scratchpad, and it records the exit status, the wall time and the dirty count. This is the brief's command with the working directory set without a `cd`. Python 3.14.3.

## 1. The product on main's base, read
I read `release.py` whole, plus the diffs of `handoff.py`, `fold.py`, `console_api.py`, `holds.py` and `Holds.tsx` with their surrounding code: `fold.py:425-464`, `console_api.py:356-395` and `:1140-1202`, `session.py:383-405` and `:556-575`, and `pii.py:20-182`.

**What EM-1 does, end to end:**
1. A person texts a danger word. The tripwire sets the card `engaged`. The beat's pass 1b takes an SMS-only `engaged` card as `manual_required / no_compatible_predecessor / discovery_only`, and pages where a contact is configured.
2. The operator's holds read now carries `sms_only`. It is `release.sms_only`, read on the same cursor: at least one report, and none whose `source_channel <> 'member_sms'`.
3. `Holds.tsx`'s texted branch shows W-1, the mark "DRAFT, not locked", and the act "Hold to record your attempt".
4. That act is `POST /api/console/cards/{id}/contact-attempted`:
   - It sits behind `Depends(require_operator)`. Its body is `HandoffIn` (`extra="forbid"`, 1–512 characters, `storable_text`).
   - Before any connection opens it runs two belts: an invisible reason gets 422 W-11; then `non_fictional_pii(body.reason)` gets 422 W-15, which names the kind only.
5. It then calls `record_contact_attempt`, which:
   - re-checks name and reason;
   - in one transaction runs `assert_session_tenant`, then `SELECT overlay … WHERE tenant_id AND card_id FOR UPDATE` (no row → `LookupError` → 404 `_FLAT_MISS`);
   - checks `sms_only`, else 409 W-9;
   - checks the state is `engaged` or `contact_attempted`, else 409 naming the state;
   - on the first attempt, swaps `engaged → contact_attempted` with a CAS on `overlay='engaged'`;
   - on every attempt, stages `redirect.contact_attempted{variant: human_recorded, by, reason, _actor: {type: human, ref: handle}}`.
6. `fold.py` now seats that literal in `HUMAN_ACT_LITERALS`. An omitted actor, or a human actor naming nobody, quarantines (`fold.py:449-464`). Declared machine writers still fold as declared.
7. The incumbent `confirm_handoff` (CAS `contact_attempted → handoff_confirmed`) releases the hold. The beat ends the episode `human_confirmed`, and the stranger's export verifies both attempts under the human.

**Where PII-1's guard sits:** at exactly one point, the route's second belt, `console_api.py:1180` `dirty = non_fictional_pii(body.reason)`. That is before `_conn()` and before the act. The act itself has no person-data check; it was built with that check in the route only, and the route is the act's only caller by name (`grep`: `console_api.py` calls it; every other hit is a comment or docstring).
- The rule at `:1166-1175` ("EM-1 lands only after PII-1") is met on main. `git diff --stat 954e5804 a2eed0dfb -- packages/spine/pii.py` printed nothing, so main's `pii.py` is PII-1's build-tip `pii.py`.
- Main's only product change since the old base is `pii.py`: `git diff --stat d3c31be4 a2eed0dfb -- packages web db tools evals verifier` shows `pii.py` plus seven test files. DL1 is test-only. No migration changed, and none of EM-1's files changed.

## 2. W-I1 whole, with I4b
**The run:** `run.py overlay-v -v packages.spine.tests.test_overlay_release` printed `exit 0 wall 136.1s`. All fourteen lines read `... ok`, among them:
- `W-I1 — the act's refusals (plan v2 §5.2; Errata 1 E1; the hand's ... ok`
- `W-E1 — end to end (plan v2 §5.1). ... ok`
- W1, W2, W-E28, W3, and the eight incumbent tests.

The run ended `Ran 14 tests in 134.812s` / `OK`.

**What green means for I4b on main's `pii.py`.** I4b is `refuses("I4b", "".join(("+1","212","555","4242")))` (`:936`), with the assertions at `:902-905`: status 422, the number not in the response text, and the staged count of card (a) unchanged. Green means:
- the route's belt refuses a reason holding `+1` and ten digits written together;
- the refusal does not echo the number.

**It bites, driven:** my sabotage c-e164 removed only `rb"|\+\d{8,15}(?!\d)"` from main's `pii.py`. I4b then turned red: `line 936 … line 903, in refuses` / `AssertionError: 409 != 422 : I4b`.

**My value-free probe** of `non_fictional_pii`, with probes assembled at run time:

| probe | result |
|---|---|
| I4's dashed form | `['phone']` |
| I4b's form | `['phone']` |
| an eleven-digit run starting 1, no `+` | `[]` |
| the `00` prefix, then digits together | `[]` |
| two fiction forms | `[]` |
| no digits | `[]` |

So the route docstring's remaining-ceiling sentence is true as written.

**What green does not mean.** I4b runs after I7, when the hold is no longer live. Without the belt, the act would answer 409 and stage nothing anyway, so the leg's "nothing staged" assertion is vacuous there; the 422 status carries it (A4).

## 3. Door 4801's sabotages, re-driven on the re-cut
**Method.** `<S>/5079/sig.py <name>` works like this:
- It applies an exact replacement and asserts the snippet occurs exactly once.
- It runs the named witness by single test id, through `run.py`, or vitest for `Holds.test.tsx`.
- It restores the pristine HEAD blob, then checks `cmp` against it and the porcelain line count.
- Every run below printed `restored; cmp exits [0…] porcelain lines 0`.

I wrote each σ from door 4801's description. The builder's σ diff files are not available to me, so mine are not `cmp`'d to them. My H σ1 is `false && smsOnly && (…)` rather than a deletion; the effect is the same.

**Door 4801's table, plus its D1–D4:**

| σ | witness | result on the re-cut | door 4801 |
|---|---|---|---|
| W-E1 σ1, the swap deleted | W-E1 | RED `:760` `'engaged' != 'contact_attempted'` | same |
| W-E1 σ2, `_actor` dropped | W-E1 | RED `:812` `Lists differ` (the attempts are missing: quarantined) | same |
| W-I1 σ1, `NOT EXISTS` dropped | W-I1 | RED `:890` `200 != 409 : b mixed` | same |
| W-I1 σ2, `EXISTS` dropped | W-I1 | RED `:890` `200 != 409 : c report-less` | same |
| W-I1 σ3, state check dropped | W-I1 | RED `:893` `200 != 409 : e ordinary text` | same |
| W-I1 σ4, route visible-reason belt dropped | W-I1 | RED `:899` `409 != 422` | same |
| W-I1 σ5, person-data belt dropped | W-I1 | RED `:910 → :903` `200 != 422 : I4` | same |
| W-I1 σ6, tenant dropped from the lock | W-I1, then `test_tenancy_guard` | RED `:918` `409 != 404`; the tenancy guard is RED too: `test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` `{'triage/release.py': [('cards', 'SELECT o…')]} != {}`, `Ran 11` `FAILED (failures=1)` | same |
| H σ1, attempt act removed | vitest | RED `holdFor Holds.test.tsx:124:15` from `:545:17` and `:569:5`; `2 failed \| 31 passed (33)` | same |
| H σ2, mark block removed | vitest | RED `:552:8` `expected +0 to be 1`; `1 failed \| 32 passed (33)` | same |
| H σ3, texted meta branch unreachable | vitest | RED `:550:12` and `:571:39`; `2 failed \| 31 passed` | same |
| D1, `texted = False` | W-E1 | RED `:761` `False is not True` | same |
| D2, `FOR UPDATE` dropped | W-I1, W-E1 | **GREEN in both** (`Ran 1 test … OK` ×2). The hole: no test witnesses the lock (A2, contention below) | same, and now with no I4b ceiling to mask it |
| D3, foreign card answered 409 | W-I1 | RED `:913` `409 != 404` | same |
| D4, seal under constant `"operator"` | W-E1 | RED `:813` `[('human', 'operator', …)] != [('human', 'dean-rivera', …)]` | same |

**Mine.**
- **(a) The attempt admitted without the named human's identity.**
  - *a-route.* I removed `Depends(require_operator)` and passed `actor_ref="anonymous"`. RED in two places:
    - `test_console_route_guard`'s `test_EVERY_console_route_is_gated_except_the_named_exemptions`: `Lists differ`, the route shows as ungated;
    - W-E1 `:813`: `[('human', 'anonymous', {'by': 'anonymous', …})] != [('human', 'dean-rivera', …)]`.
  - *a-act-nobody.* I dropped the act's name belt and the route passed `actor_ref=""`. RED at W-E1 `:812` `Lists differ`: the fold quarantined both nameless attempts, so the chain lacks them.
  - *a-act-belt.* The act's name belt dropped alone: **GREEN** in W-I1, W-E1 and `test_human_act_actor` (`Ran 10 … OK`). The hole is named in A3. The route's handle is never blank: `0092_the_seat_gets_a_witnessed_name.sql:60` `CHECK (handle ~ '^[!-~]{1,64}$')`.
  - *a-act-reason-belt.* The act's reason belt dropped alone: **GREEN** in W-I1 and W-E1. The route's 422 belt masks it.
- **(b) The confirmation sealed before an attempt is recorded.**
  - *b-confirm-at-engaged.* I widened `confirm_handoff`'s CAS to `overlay IN ('engaged','contact_attempted')`. RED in two places:
    - W-E1 L2 `:752`: `200 != 409 : {… "overlay":"handoff_confirmed" …}`;
    - the incumbent `OverlayRelease` `:106`: `ValueError not raised`, `Ran 8` `FAILED (failures=1)`.
  - *b-swap-without-seal.* The overlay moves but the attempt's INSERT never runs. W-E1 is RED at `:812` (the chain has no attempts). W-I1 is GREEN, which is lawful: W-I1 witnesses the refusals, and W-E1 refuses this sabotage.
- **(c) The E.164 branch removed from main's `pii.py`:** RED at I4b, as shown in item 2.

## 4. Leg 12's reverse direction
- **Main's assertion restored beside the web control** (inserted after the struck comment at `:476`, with the replacements left in place): **FAIL**. `test_overlay_release.py", line 477` / `AssertionError: Tuples differ: ([{'accepted_at_fake': …}], {…: 1}) != ([], {})`, `Ran 1 test in 22.153s` `FAILED (failures=1)`.
- **Main's own shape on the re-cut's product** (`_, web_there = gh.cutc_card(self)` removed, and the three replacements swapped back for main's one assertion): **PASS**, `Ran 1 test in 20.153s` / `OK`.
- **So the old assertion was not false on main; it was inexact.** It claimed "this campus's fake store holds no receipt and no call". That is true only on a campus where nothing sends, so it cannot coexist with any positive control. It also cannot tell "the text is refused" from "nothing here can send" (door 4695's A4).
- **The replacement is the precise form, not a weakening.** It asserts exactly the control's one receipt and `{"accepted": 1}`, and it keeps `cutc_attempts(other_sms) == []`. A send or a rejected call for the text would change the receipts or the calls.
- I did not drive a send for the text: I could not build one without changing the arm. That bite is argued, as doors 4802 and 5041 also argued it.
- This fills register entry 32c's sentence "is not measured by any hand on record".

## 5. Door 4801's open advisories on main's base
- **Its A2 (the lock): standing, and now driven.**
  - D2 is GREEN in W-I1 and W-E1 (item 3).
  - `<S>/5079/contend.py`, on my own container 5079: a card is attempted once; a second attempt is paused for 2 s just after its lock SELECT; meanwhile `confirm_handoff` runs on another connection. The D2 run used an in-memory copy of `release.py` with `FOR UPDATE` removed; no file was written.
  - Tip: `attempt=ok confirm=ok confirm_finished_while_attempt_held_its_read=False commit order: attempt committed before the confirm; overlay=handoff_confirmed`. The confirmation waited on the lock: a lawful order.
  - D2: `attempt=ok confirm=ok confirm_finished_while_attempt_held_its_read=True commit order: confirm committed BEFORE the attempt; overlay=handoff_confirmed`. An attempt was sealed after the hold was released, which is the state I7 says must refuse.
  - In both runs the staged list is the same (`['redirect.contact_attempted' ×2, 'redirect.handoff_confirmed']`): `created_at` is the transaction's start time, so even the chain cannot show the misorder.
  - The lock is correct, and it matters. No test witnesses it.
- **Its A3: standing.** `handoff.py`'s `_UNDISCOVERED` comment still says "measured once by EM-1's builder, held by no witness". W-E1 discovers `osms` at O1 before its attempt at L5. I did not drive the attempt-before-any-beat order.
- **Its A4: standing.** `Holds.tsx:102` still says "in its own comment", and three comments (`:388`, `:432`, `:445`) mark W-1 to W-8. These are words, in the design door's ground too.
- **Its A6: standing.** `release.py`'s ponytail names the ceiling and gives no upgrade path, and no test pins `sms_only` against `_SMS_ONLY_ENGAGED`. The premise still holds on main: `source_channel NOT NULL` (`0004:68`), and no migration changed since the old base.
- **Its A7: standing.** W-9 is unchanged: `release.py` is byte-equal to the old tip.
- **Not asked, but measured:**
  - Its A5 is cured on this tip. The contract holds `c3284e34…`, the export's `shasum -a 256` of journey 1 prints the same, and `test_stranger` is 34 OK.
  - Its A1 is part met, part open (my A1).

## 6. Journey 1 and the sweeps (one module per call, from the export)

| module | result | wall |
|---|---|---|
| `test_journey_1_member_reports` | `Ran 1 test in 74.418s` OK | 75.5 s |
| `test_governed_handoff` (run in the background, nothing beside it on the database) | `Ran 91 tests in 833.207s` OK | 834.1 s |
| `test_human_act_actor` | `Ran 10 tests in 25.202s` OK | 26.1 s |
| `test_journey_3_recipient_guided` | `Ran 1 test in 36.822s` OK | 37.7 s |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 52.052s` OK | 53.1 s |
| `test_send_worker` | `Ran 20 tests in 36.967s` OK | 37.3 s |
| `test_delivery_receipt_matrix` (DL1, on EM-1's bytes) | `Ran 16 tests in 144.844s` OK | 145.2 s |
| `test_pii` | `Ran 18 tests in 30.976s` OK | 31.4 s |
| `test_stranger` | `Ran 34 tests in 7.339s` OK | 7.5 s |
| `test_suite_integrity` | `Ran 6 tests in 42.941s` OK | 43.2 s |
| `test_fictional_register` | `Ran 13 tests in 19.499s` OK (it scanned my scratch repo's index: the tip minus the 43 walled files) | 19.6 s |
| `test_tenancy_guard` | `Ran 11 tests in 32.361s` OK | 32.6 s |

- **No skip, error or failure** in any module log: `grep -lE 'skipped|^ERROR|^FAIL'` exit 1.
- **The census 24 → 25, imported from the export:** `payloads 25 fold HUMAN_ACT_LITERALS 25 release site (2, ('redirect.handoff_confirmed', 'redirect.contact_attempted')) … contact_attempted seated True`.
- **Web:** `npm --prefix <export>/web test` exit 0: `Test Files 11 passed (11)`, `Tests 373 passed (373)`, 33.53 s.
- **Map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. Its root comes from `__file__` (`archmap.py:43`), so it checked the export.
- **The person-data guard** (main's `pii.py`) over `git diff --unified=0 a2eed0dfb 50385f18f -- <the 12>`: `files 12 added lines 818 non_fictional_pii hits [] …`, and `joined: []`. Eleven added lines are fiction-shaped by `addresses_a_person`, which does not exempt fiction; that is expected.

## 7. Close
- **W:** HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`; porcelain, ignored entries included, `!! web/node_modules/` only. Unchanged, and no new ignored file.
- **H:** HEAD `a2eed0dfb`; porcelain still the hand's same five entries.
- **Docker:** `docker ps -a --format '{{.Names}}' | grep -c 5079` → `0`; volumes named 5079 → `0`.
- **The export:** `<S>/5079/x` and `tip.tar` deleted. What remains, only under `<S>/5079/`:
  - scripts: `run.py`, `sig.py`, `contend.py`;
  - `logs/`, `tmp/`, `npm-ci.log`, `em1-12.diff`, `export-tree.txt`, `tip-tree.txt`.
- **Slips and disclosures:**
  - I ran `git -C H status --porcelain` at start and close. It is a read, but it can refresh H's index stat cache; the maker disclosed the same class of slip.
  - `npm ci` fetched packages from the npm registry, as the brief directs.
  - W-I1 σ5 staged a run-time-assembled dashed probe into my test database, which the class cleanup destroyed with the container (count 0).
  - The harness interruption is described in the opening.

## BLOCKING
**None.**

## Advisory
- **A1. The landing conditions on main's base: one met, two open, and the hand's to settle.**
  - PII-1 is met: main's `pii.py` equals PII-1's build tip, I4b is green, and the sabotage in item 2 shows I4b bites.
  - EM-2 is not on main. The maker measured main's contract and journey 1 byte-equal to the old base. Door 4801's A1 named EM-2 first because of journey 1's byte order. Landing EM-1 first means EM-2 re-cuts journey 1 on `c3284e34…`. This is an ordering call, not a behaviour defect.
  - The partition was not re-derived after PII-1's new test module, by the maker (departure 5) or by me.
  - The maker's three commits carry no `Landing-Basis` trailer (departure 2). I did not run `evals/check_landing.py`.
- **A2. The act's card lock is correct and load-bearing, and no test witnesses it.**
  - The contention in item 5 shows the failure mode: without `FOR UPDATE`, a confirmation commits while a paused attempt holds its stale read, and the attempt then seals on a `handoff_confirmed` card.
  - The cure is plan D-5's second option: a two-connection witness of exactly this interleaving (pause after the lock read, then assert that the confirmation waits or the attempt refuses). The alternative is a `ponytail:` naming the ceiling.
- **A3. The act's own two belts beneath the route are witnessed by nothing.**
  - Dropping the name belt (a-act-belt) or the reason belt (a-act-reason-belt) alone leaves W-I1, W-E1 and the census green.
  - It is safe today: `require_operator` guards the route, 0092's CHECK keeps the handle non-blank, the route's 422 belt catches an invisible reason, and the fold quarantines a nameless human.
  - The sibling act's belts are witnessed (`test_the_handoff_needs_a_NAME_and_a_REASON`, `test_overlay_release.py:88-97`).
  - A witness of the failure mode "a non-route caller records an attempt by nobody, or with no reason", or a named ceiling, would close it.
- **A4. I4b's position limits what its third assertion proves.**
  - After I7, "staged count unchanged" holds whatever the belt does. The 422 status carries the leg, and the E.164 sabotage proves it.
  - The belt is in the route only, so any future caller of `record_contact_attempt` is unbelted.
  - The guard's documented blind shapes (an eleven-digit run starting 1, the `00` prefix) measured `[]` again. The route's ceiling paragraph states them.
- **A5. Door 4801's A3, A4, A6 and A7 stand unchanged on main's base** (item 5, one line each). Its A5 is cured on this tip.
- **A6. Register entry 32c says the leg-12 reverse direction is unmeasured; it is now measured.**
  - Main's assertion beside the control fails; main's shape passes on the re-cut product (item 4).
  - The hand may record this in a dated append. It is not a defect.

## Could not verify
- CI shard walls and timings. Every figure here is local, on Python 3.14.3; CI runs 3.12.
- The partition, and `check_landing`.
- Any send for the texted card in leg 12 (item 4): the replacement's bite on a real text send is argued, not driven.
- Door 4801's A3 order (attempt before any beat): read, not driven.
- The contention: one interleaving each way, not a race search.
- Ruling 64(b) and 123 (door 5077's) and ruling 147's design questions (door 5078's). I did not read either report.
- EM-2's bytes, and the production database role.
- `Holds.tsx`'s "NOT on that sheet": `sheets/` is walled, and I did not open it.
- That my σ edits are byte-equal to the builder's or door 4801's diff files, which I do not have. I wrote each from 4801's descriptions, and each red where theirs did.

SAFE
