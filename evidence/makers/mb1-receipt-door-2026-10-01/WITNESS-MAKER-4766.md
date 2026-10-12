*Saved by the orchestrator from maker 4766 (MB-1 witnesses, red first)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4766 — MB-1-W: the witnesses of the receipt's door, red first (ruling 144)

Clock (`date`): started Wed Sep 30 23:00:27 IST 2026; closed Thu Oct 1 00:13:46 IST 2026.

I ran as Claude Opus 5.5 under my definition, which pins extra-high effort. The founder asked for high; I ran as defined. I spawned no agent, and I did not push or land.

## Summary

**Commits.** Six, on local branch `claude/mb1-receipt-door-witness-4766` in worktree `~/Work/.libration-platform-worktrees/mb1-receipt-door-witness-4766`, built on r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. None is pushed.

| # | sha | subject |
|---|---|---|
| 1 | `858887d9b3aeb1dda32186841870ddaae1ecefdf` | test: journey 1 walks the receipt's door — her status page at every leg, red at ① (MB-1-W, ruling 144) |
| 2 | `8dfae0dafd10974c9912a77f159a106feeb526eb` | test: the receipt's door — M1, M2, M4, M5, M7 and M6, red first (MB-1-W, ruling 144) |
| 3 | `37c76b59c39fab73f1e2a4575bbf99508cc6097e` | test: the channel-neutral read-back reads her receipt's page, whole (MB-1-W; the deflection tooth rewritten) |
| 4 | `151d4c83f40e850eb719d09f0c1b377d04521070` | test: the reporter's read becomes her receipt's status, whole — test_the_reporters_status_opens_only_through_her_receipt (MB-1-W; REPLACE) |
| 5 | `5364070bd222b341325decc04f70d3a848c7a82a` | test: W1 and W1b — the web receipt and the deflection link her report's status (MB-1-W) |
| 6 | `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de` | chore: ARCHITECTURE_MAP.md regenerated |

- **Tip:** `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de`, tree `984e817837b040f63a07c63ca540bae80675a445`.
- **What the unit now does:** it is witnesses only, with no product byte. Every MB-1 witness the plan names is red at the base at its named first assertion, or at a named ERROR for M6. W1b's queued case is the one addition that is green at birth.
- **Every commit's trailer** is the unit brief's paragraph, exactly: `Landing-Basis: …`, then one `Claude-Session:` line, then one `Co-Authored-By: Claude Opus 5.5` line. Each commit's `Work manifest:` equals its own `git diff --cached --numstat`.

## Basis

- **Base:** r17 `d3c31be4`, taken from W2's object store with the brief's exact `worktree add` command.
  - The ruling cited in the trailer holds: `6192c2f3` is an ancestor of `aec4670b` (`merge-base --is-ancestor` exit 0), and it carries `exchange/RULINGS_2026-09-30.md` with `## 144 `.
  - W2's `origin/main` now reads `85434a0e`. I built on the brief's base regardless.
- **Read whole:**
  - the standing build brief and my unit brief;
  - C's `…/member-receipt-door-PLAN-INV-4732/PLAN-V2.md` and `…/member-receipt-door-PLAN-DOOR-4740/V2-RECHECK-REPORT.md`, plus the door's probes under `<S>/4740/py/`;
  - `exchange/THE_HANDOFF.md` §2, §3 and §8 (with §8.8), `exchange/TESTING_DOCTRINE.md` and `exchange/STANDING_AUTHORITY.md`;
  - rulings 122–149 (144 and 147 closely), 100 and 69.
  - Every product and test anchor the witnesses touch.
- **Web dependencies:** the two `web/package-lock.json` files had equal digests (`b30a7670…`), so `web/node_modules` was copied from 4721's tree. It stays in my worktree, ignored.

**Facts in the plan or the briefs that I found wrong against the bytes:**
1. **M6's first red.** The plan says `ModuleNotFoundError: packages.spine.api.receipt_door`. Measured: `ImportError: cannot import name 'receipt_door' from 'packages.spine.api'`. M6's docstring carries the measured form.
2. **σ (d).** The plan says "Only a restricted-role run catches (d)". Measured over my scratch prototype, σ (d) (both `set_config` and `assert_session_tenant` deleted) also reddens M5 and J1 on the bypassing role. The graph views are filtered by `spine.current_tenant()`, so the place and role cannot fill without the setting. M1 is the only witness that catches it at the received page. This is measured on my prototype, not on the builder's code.
3. **The plan's name `told(when, texts)` for journey 1's helper.** It collides with ⑥b's `told` variable, which the kept-words loop (kept byte-unchanged) reads. The helper is named `shown` instead.
4. **The trailer.** The standing brief's trailer adds a `Co-Authored-By: Claude Fable 5.1` line. The unit brief gives only the Opus line, and the unit brief governs, so I used it as given.

## What was built

The contract the witnesses hold the builder to is written in `test_member_door`'s docstring:
- `packages/spine/api/receipt_door.py` with `token`, `read`, `TITLE`, `REFUSED`, `UNAVAILABLE`, `REENTERED_TRIAGE` and `NOT_SEATED`;
- `SEATED`: key → his seated §3 sentence, byte for byte, slots unfilled;
- `DRAFTS`: key → the hand's draft;
- `NO_NEED_TO_REPORT_AGAIN` (D11) and `ANYONE_WITH_THE_LINK` (D12);
- `BASE_KEY` and `RESOLVE_KEY`;
- `GET /r/{receipt}` and `ReportOut.receipt` in `app.py`.

The plan named only `TITLE`, `REFUSED`, `UNAVAILABLE`, `BASE_KEY`, `RESOLVE_KEY` and "the words table"; the other names are mine.

| file | lines | sha256 (16 hex) | +/− | plan section |
|---|---|---|---|---|
| `packages/spine/tests/test_journey_1_member_reports.py` (bound) | 935 | `ed6c17f0460381d3` | +156 −44 | §5 J1; door 4740's A2, A5, A9 |
| `packages/spine/tests/test_member_door.py` (new) | 618 | `569b18015793e30f` | +618 −0 | §5 M1, M2, M4, M5, M6, M7; A1, A3, A7, A10, A11, A17 |
| `packages/spine/tests/test_deflection_channel.py` | 318 | `32775799a224ab5b` | +30 −8 | §5 "the two rewrites"; A4 |
| `packages/spine/tests/test_disposition_preflight.py` | 211 | `a523106e35c20d21` | +28 −11 | §5 "the two rewrites"; A4 |
| `web/src/a11y.test.tsx` | 658 | `885b595ba0535f3e` | +83 −0 | §5 W1, W1b; A7 |
| `ARCHITECTURE_MAP.md` | 1618 | `2f4683476c37810f` | +2 −1 | standing brief step 6 |

**Journey 1** (one commit, per the unit brief's A2):
- `_page_texts`, the stdlib reader of the `<p>`/`<h1>` texts, is committed first (A5).
- The legs:
  - ① `assertIsNotNone(receipt.get("receipt"))`.
  - The session-less pin swaps `GET /api/reports/{report_id}` for `GET /r/{receipt}`, one for one: 23 → 23.
  - ④'s member-surface list loses its read.
  - ④ opens `nowhere` = `/r/` + 43×"A", her receipt on a fresh client (200, the received page), and her report id at `/r/` (text equal to `nowhere`).
  - `ids` gains `receipt`.
  - `shown(when, texts)` is used at `:678`, `:694`, `:702`, ⑥b and `:738`, each a whole-list comparison plus the status code. ⑥b's kept-words loop is unchanged.
- The dated words-only corrections, in the file's strike-and-date style:
  - the docstring's ⑥b table row;
  - its ④ span, its ⑥b span and the J-1.interrupted bullet;
  - the "⑥b's words" span;
  - the SESSIONLESS comment and its dated entry;
  - ④'s comment and ⑥b's comment, the two spans door 4740 found.
- The now-unused `import uuid` is removed.
- `tools/stranger_sources.json` is not touched: ruling 123's ceremony belongs to the builder's landing.

## The witnesses

**First reds.** Measured at the clean tip `604cfc7d`, product unchanged from the base:
- `Ran 25 tests in 73.424s · FAILED (failures=8, errors=1)`, the nine named reds and nothing else. The deflection module's other 11 tests and the preflight's other 5 pass.
- M1, M4, M5 and M7 fail at `_file`'s assertIsNotNone (`test_member_door.py:137`): `AssertionError: unexpectedly None : the web receipt carries no key to her report's status (the receipt's door, ruling 144)`.
- M2 fails at `:337`: `AssertionError: Tuples differ: (404, []) != (404, ['If this is an emergency, call 911 or cam[186 chars]ed'])`.
- M6 errors at `:596`: `ImportError: cannot import name 'receipt_door' from 'packages.spine.api'`.
- J1 fails at ① (`:470`), with the same sentence as M1.
- The deflection tooth fails at `:262`: `AssertionError: 'If this is an emergency, call 911 or campus safety now.' not found in '{"detail":"Not Found"}' : there is no receipt's door to read a status at`.
- The preflight tooth fails at `:155`: `AssertionError: unexpectedly None : the web receipt carries no key to her report's status`.
- Vitest: `Tests 3 failed | 372 passed (375)`, with exit status 1.
  - W1 (`:618`) and W1b (`:644`): `AssertionError: expected null not to be null`.
  - W1's no-receipt case (`:632`): `expected 'Received. Your report is on the recor…' not to contain 'you can ask about this report'`.
  - W1b's queued case is green at birth (the N3 precedent).
  - The 371 incumbent tests pass.

**Green, and each σ.** This part was measured against a throwaway implementation of PLAN-V2 §1: my scratch prototype, never committed and not the builder's. It went in uncommitted and came out again; the witness diff after removal was byte-identical to the pre-prototype backup (`cmp exit 0`).
- Over it: the three Python modules gave `Ran 24 tests in 55.471s · OK`; J1 gave `Ran 1 test in 21.314s · OK`; vitest gave `Tests 375 passed (375)`.
- The diffs are in `<S>/4766/sigma/*.diff` and the logs in `*.log`. The Python σ were run over `test_member_door`, J1, the deflection module and the preflight module (25 tests); the web σ over `a11y.test.tsx`.

| σ (one hunk of the prototype) | what went red, at which line |
|---|---|
| M1(a) the mint omitted | M1, M2, M4, M5, M7 (`:137`); J1 (`:470`); preflight (`:155`) |
| M1(b) `RESOLVE_KEY["owner_assigned"]="received"` | M1 and M5 (`_says` `:178`); J1 (`shown` `:728`); preflight (`:176`) |
| M1(c) the route's `set_config` deleted | M1, M2, M4, M5 at `_get`'s HTML assertion (`:170`, a text/plain 500); J1, deflection and preflight ERROR with `ValueError: this session has no tenant context` |
| M1(d) `set_config` and `assert_session_tenant` both deleted | M1 (`:178`, refused 404 as `spine_app`); M5 (`:178`); J1 (`:728`) |
| M2 `compare_digest` skipped | M2 only (`:170`) |
| M2 the re-encode check dropped | M2 only (`:170`) |
| M4 `AND t.synthetic` dropped at the read | M4 only (`:422`) |
| M4 the mint ignores `synthetic` | M4 only (`:434`) |
| M5 the raw `owner_ref` printed as the role | M1 and M5 (`:178`); J1 (`:728`) |
| M5 `html.escape` removed | M5 only (`:178`) |
| M5 `r.tenant_id = %s` made a tautology | M5 only (`:556`, the second campus) |
| M6 `merged` dropped | M6 (`:597`) and M5 (`:170`, KeyError 500) |
| M6 one byte of S:51 | M6 only (`:606`) |
| M6 D12 over 20 words | M6 only (`:612`) |
| M7 the `except` removed | M7 only (`:170`) |
| M7 the receipt logged | M7 only (`:582`) |
| J1 the verdict-error `returned` key ignored | J1 (`:728`); deflection (`:289`); preflight (`:170`) |
| J1 a bare report id accepted | M2 (`:170`); J1 (`:572`, ④); preflight (`:181`) |
| deflection: the read restricted to `member_web` | deflection only (`:280`) |
| W1 href built from `report_id` | W1 (`:619`) |
| W1 the mark removed | W1 (`:622`) |
| W1 the draft sentence unmarked | W1 (`:621`) |
| W1 the old clause kept | W1 (`:623`) and W1's no-receipt case (`:632`) |
| W1b the deflection link removed | W1b (`:644`) |
| W1b the link rendered with no receipt | W1b's queued case (`:655`, `<a href="/r/null">`) |

**Hunks no witness catches** (each `Ran 25 tests … OK` under its σ):
- the MAC's domain prefix `libration.receipt\x00` dropped;
- the role lookup's `node_type = ANY(ROLE_TYPES)` made always true (no witness has an `owner_ref` that names a non-role node);
- `include_in_schema=False` removed;
- the mint's `try/except → None` narrowed.

Two witnessing gaps with no σ run:
- S:50's place-filled branch has no witness, because I found no lawful path that puts a routing seal on a card still in triage.
- The `isascii` guard was not sabotaged.

**Slip, disclosed.** My first pass of the M5 tautology σ and the role σ used an untyped `%s IS NOT NULL`, which made every read a 503 (a database error, not the sabotage meant). Both were re-run as clean tautologies; the rows above are the re-runs.

## Runs

Every run went through `<S>/4766/run.py`, which records the command's own exit status, the HEAD and the dirty count.

| run | HEAD | dirty | exit | wall | summary line |
|---|---|---|---|---|---|
| base: J1 + deflection + preflight | `d3c31be4` | 0 | 0 | 61.3 s | `Ran 19 tests in 60.412s` · `OK` |
| red: J1 | `d3c31be4` | 1 | 1 | 18.9 s | `Ran 1 test in 18.004s` · `FAILED (failures=1)` |
| red: web | `d3c31be4` | 5 | 1 | 31.7 s | `Tests 3 failed \| 372 passed (375)` |
| red: member door + deflection + preflight | `d3c31be4` | 5 | 1 | 54.3 s | `Ran 24 tests in 53.420s` · `FAILED (failures=7, errors=1)` |
| tip: four witness modules | `5364070b` | 0 | 1 | 74.6 s | `Ran 25 tests in 73.424s` · `FAILED (failures=8, errors=1)` (all named) |
| tip: guard set¹ | `5364070b` | 0 | 0 | 85.4 s | `Ran 60 tests in 83.919s` · `OK` |
| tip: `test_stranger` | `5364070b` | 0 | 1 | 1.5 s | `Ran 34 tests in 1.410s` · `FAILED (errors=44)` (expected, see Instruments) |
| tip: `tools/archmap.py --check` | `5364070b` | 0 | 1 | 1.2 s | "differs from regeneration at line 989", so regenerated as #6 |
| tip: `tools/archmap.py --check` | `604cfc7d` | 0 | 0 | 1.3 s | "ARCHITECTURE_MAP.md is byte-equal to regeneration" |
| tip: `test_archmap` | `604cfc7d` | 0 | 0 | 5.6 s | `Ran 13 tests in 5.447s` · `OK` |
| tip: `npm --prefix web test` | `604cfc7d` | 0 | 1 | 30.7 s | `Tests 3 failed \| 372 passed (375)` (the named reds) |
| tip: `npm --prefix web run build` | `604cfc7d` | 0 | 0 | 3.4 s | "✓ built in 511ms" |

¹ The guard set, in one run: `test_suite_integrity`, `test_fictional_register`, `test_pii`, `test_readability_floor`, `test_tenancy_guard`, `test_capability_ledger` and `test_console_route_guard`.

**The partition** (`evals/statespec_shards.partition`, read and not edited):
- `modules 153 -> 154 ; new in shard 5`; `moved 77 of 153`; `sizes [26, 26, 26, 25, 25, 25] -> [26, 26, 26, 26, 25, 25]`; `check_complete []`. This is the plan's figure.
- J1 (shard 1), the deflection module (1) and the preflight module (3) do not move.

## Instruments

**(1) Journey 1's session-less pin** (a pinned set), measured by the test's own rule (`_resolved()` plus `_is_gated`, the SPA key set aside):
- Old value: 23 routes with `GET /api/reports/{report_id}`. New value: 23 with `GET /r/{receipt}`.
- Over the base tree, the base pin equals the tree; this branch's pin is red with missing `['GET /r/{receipt}']` and extra `['GET /api/reports/{report_id}']`.
- Over the prototype tree, this branch's pin equals the tree, and the base pin is red on the same swap. That is the control that the pin has teeth.
- ④'s member-surface list over the prototype tree was `['POST /api/reports', 'POST /api/reports/{report_id}/deflection-rendered']`.
- The move is inside journey 1's single commit, because the unit brief's A2 asks for one journey-1 commit. That departs from the standing brief's "its own commit".

**(2) The bound file (ruling 123).**
- Journey 1's bytes moved: digest `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16` at my tip.
- The refusal is measured first: `test_stranger` `FAILED (errors=44)`, all 44 errors `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- The re-binding is the builder's, after the ordinary door signs the final bytes (the hand's A2). I touched no bound-file contract.

**Drafted register entries.** These are for the landing to enter; I did not edit the register.

*(i) Journey 1's re-binding (ruling 123).*
- **What changed:** one digest in `tools/stranger_sources.json`, `65c7ab56…713c51d` → the landed file's sha256. At my tip that is `ed6c17f0…b5e86aa16`, if the builder's landing leaves journey 1 as committed.
- **Why:** MB-1's witness legs and the dated corrections in the bound journey (#1 `858887d9`).
- **The refusal first:** `test_stranger` `FAILED (errors=44)` on this one cause, at `5364070b`.
- **The second door's charge, as ruling 123 gives it:** "does this bind unreviewed bytes or weaken the instrument?", answered NO in writing.
- **One digest per changed file:** one.
- **Revert:** `git revert` of the re-binding with, or after, the journey commit.
- **Digest:** the next digest.

*(ii) The census moves.*
- **What changed:** `SESSIONLESS` swaps `GET /api/reports/{report_id}` for `GET /r/{receipt}`, 23 → 23, and ④'s member-surface list loses its read (`858887d9`).
- **Why:** ruling 144; the read keyed by a public id is replaced by the receipt's capability.
- **The measurement and control:** as in (1).
- **Revert:** with MB-1's route, never alone.

*(iii) The preflight REPLACE.*
- **What changed:** `test_reporter_read_keeps_its_existing_triage_only_scope` becomes `test_the_reporters_status_opens_only_through_her_receipt` (`151d4c83`). It keeps the intake and the interleaved console reads. The three status codes become whole-page comparisons: returned ×2, routed D4 where there was a 404, and not-campus where there was a 404. The report id at `/r/` gets REFUSED.
- **Strengthening:** every old assertion's subject is still asserted, each more strictly.
- **Revert:** with MB-1's route.

*(iv) The deflection rewrite (moved privacy-boundary teeth).*
- **What changed:** `test_nonweb_successful_reentry_readback_remains_channel_neutral` keeps its name and snapshot equality around each read, and reads `/r/{token(tenant, report)}` (`37c76b59`).
- The received page is now pinned before the return where a 404 was, and the returned page after it where JSON was.
- A signed link over no report gives REFUSED where an unknown id gave a 404.
- Its unique σ (the read restricted to `member_web`) is refused by it alone.
- **Revert:** with MB-1's route.

## Words and screens

This unit renders no sentence: it is tests only. The witnesses read every word through `receipt_door` or `ride_back` constants, with three exceptions:
- M2's first assertion writes out the hand's `REFUSED` and "Report status" (PLAN-V2 §3), because the module cannot be imported before it exists.
- M6 pins `NOT_SEATED == "DRAFT — not seated"`, ruling 69's label.
- The fixture labels ("Loop Hall", "Loop Facilities", "Loop <Wing> & Annex") are the only other literals.

Per the plan, the witnesses require:
- seated sentences bare, and drafts followed by "DRAFT — not seated";
- "DRAFT, not locked" once per page (through `ride_back._html`);
- on the web, "DRAFT, not locked" once beside the link, and "DRAFT — not seated" inside the live region.

## Departures

- **The scratch prototype.** I built one only to prove each witness can go green and to measure each σ, as the brief's "each witness's sabotage once green" asks. It was never committed and is disclosed here.
  - It lives at `<S>/4766/proto/` (`receipt_door.py`, `apply.py`, `prototype-app-page.diff`).
  - My recommendation: the builder does not read it, for independence. That is the orchestrator's call.
- **Beyond the plan, in `test_member_door`:**
  - M5 adds `done` with no place (D5), a row of the plan's own §3 table.
  - M5 adds a positive control: the second campus's own receipt opens on its own campus.
  - M2 adds `len(receipt) == 43` and `read(receipt) == report`, and asserts that a signed link over no report asked the database.
  - `_get` checks HTML, the three `_PAGE_HEADERS` and no staged write on every GET.
  - M1 requires every read to open at least one connection through `_conn`, all of them `spine_app` (not exactly one connection).
- **Beyond the plan, on the web:**
  - W1 asserts the link sits inside the live region and the draft label is present.
  - W1b gains a queued case, green at birth.
- **Journey 1's helper** is named `shown`, not `told` (see Basis).
- **No `ponytail:` comment was added:** no deliberate ceiling lives in test code.

## For the ledger

This witness unit alone moves no row. With the builder, MB-1's landing would move these, as claims for the landing:
- J-1 stays AMBER.
- J-1.interrupted RED → AMBER (the returning half, the hand's move).
- J-1.outsider stays AMBER, its mechanism becoming `route:GET /r/{receipt}` (the builder's words).
- The builder also updates the accessibility matrix: row M and the 3.1.1 row.

## Could not verify

- **CI's Python 3.12:** I ran 3.14.3 only.
- **The σ table on the builder's code:** it was measured over my prototype, so the builder must re-run each σ on its own bytes.
- **Seconds:** each is a single run on a shared machine.
- **`web/dist` at green:** the green runs had no `web/dist` present; how J1 and M2 behave at green with it present is not measured.
- **Real assistive technology** and **the deploy's access log** are not tested.
- **S:50's place-filled branch** has no witness.
- **Five of MB-1-B's paths** were not run by me: `ReportPage.tsx` for the readability floor, the ledger rows, the matrix, and a real campus.

## Closure

- **Worktree:** `git status --porcelain` is empty at `604cfc7d` (0 lines). The only ignored content is `web/node_modules`, copied in; my build's `web/dist` and `web/tsconfig.tsbuildinfo` were removed. The worktree is left in place for integration.
- **Container:** `docker ps -a` count for 4766 is 0. `spine-intake-test-pg-4766` was removed by `db_util.stop_db`'s `docker rm -f -v` with its anonymous volume. I touched no other container.
- **Scratch:** only `<S>/4766/`: `run.py`, `commit.py`, `sigma.py`, `sigma_table.py`, `census.py`, `shards.py`, `msg/`, `logs/`, `sigma/`, `proto/` and `backup/`.
- **Harness refusals:** none.
- **Slips:** one call began `cd /private/tmp &&` (a `cd` in a command chain). It changed nothing and was not repeated. The two malformed σ are disclosed in The witnesses.
- **Not done, and why:**
  - No push, per the brief.
  - `tools/stranger_sources.json` is the builder's under the hand's A2.
  - No ledger or matrix edit: those belong to MB-1-B.
- **Revert:** the branch is local and unlanded, so not integrating it is the revert. Once integrated: `git revert --no-edit 604cfc7d 5364070b 151d4c83 37c76b59 8dfae0da 858887d9`, newest first.
- **Branch sha:** `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de` (not pushed).
