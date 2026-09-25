*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# DISPOSITIONS — G8, the console surface (`web/src`) and its text guards (INV-4521)

> **RE-EMITTED FROM CONTEXT AFTER A LOSS.** The build machine rebooted at about 07:30 IST on 2026-09-25 and cleared the session scratchpad, taking the first emission of this file (written 2026-09-25 ~02:00 IST) and all of `…/scratchpad/4521/` with it. This file was written again at 07:4x IST on 2026-09-25 from the investigator's context, as the coordinator directed; **no sabotage was re-run.** Every number below was measured before the loss and is copied from what the context still holds; where a detail is no longer in the context it is marked **(in the lost scratch; not re-derived)**. The evidence paths `S/…` below name files that **no longer exist**; they are kept so the record says where the evidence was. The per-test identifiers (V001–V281, P01–P62) were re-derived from context: the V order is the baseline JSON's order (the full list was read before the loss), the P order is `unittest -v`'s ASCII order over the five modules, re-derived and checked against 41 id→test pairs printed before the loss (all 41 agree).

*Investigator 4521 (report-only), Claude Opus 5.5. I made nothing that lands, committed nothing, pushed nothing, opened no pull request and spawned no agents. Every σ was applied in my own detached worktree, one at a time, and reverted before the next; the worktree was clean after every σ and was removed at the end (`git worktree remove`, no `--force`; `git status --porcelain` → 0 lines first). I wrote only under `…/scratchpad/4521/` (now lost), `…/scratchpad/4521-reemit/` (this re-emission's two helper files) and this file. No walled path was opened: every search ran over `web/`, `packages/spine/tests/`, `design/console/` or `db/`. The run was interrupted by a session limit at 18:49 UTC on 2026-09-24 (the first pass had finished) and resumed at 20:08 UTC.*

`S/` = `/private/tmp/claude-501/-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4521/` (lost). It held every σ as `S/sigma/<id>.diff`, its vitest JSON `S/sigma/<id>.vitest.json`, its Python log `S/sigma/<id>.py.log`, one line per σ in `S/results.jsonl`; the σ specifications `S/sigmas.py`; the runner `S/run_sigmas.py`; the further witnesses `S/run_extra.py` → `S/extra.jsonl`; the analysis `S/analyze.py` → `S/analysis.json`; the tables `S/gen_tables.py`.

## 0. The tree and the group

- **Tree.** `origin/main` = **`30c6f77673891b22f07625ef1249081e3739ae4a`** ("evidence: door 4510's report on P-2d …", 2026-09-24 20:05:58 +0530), read by `git -C "…/Libration AI Platform" fetch origin && git rev-parse origin/main` at 2026-09-24 20:35 IST. Worktree `~/Work/.libration-platform-worktrees/inv-4521`, detached at that sha. `npm --prefix web ci` from the tracked lock (node v26.0.0; Python 3.14.3).
- **Main moved during the run, and W-1b landed.** At 2026-09-25 ~01:55 IST `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`. W-1b landed as **`90d1591e`** (2026-09-24 21:36:30 +0530), a cherry-pick of `4ba676ce`: the five files it touches are blob-identical on `origin/main` and on `4ba676ce` (`git rev-parse origin/main:<f>` = `git rev-parse 4ba676ce:<f>` for all five). Its `web/` change is 3 files, 10+/7−: `ReportPage.tsx:46` (`throw new Error(await r.text())` → `throw new Error(r.statusText)`) and comment-only lines in `CaseRoom.tsx` and `Escalations.tsx`. **Consequences:** (i) every σ below applies to current main's `web/src` byte-for-byte except `report-submit-ok-b`, whose anchor is the line W-1b rewrote (its finding — no test drives the member report's non-OK path — is unchanged; door 4514 A7 says the same); (ii) W-1b adds two tests to `test_console_lexicon` (`NoReaderRendersARawDetail`, 2 tests), so the five guards are **64** tests on current main, not 62. I ran those two tests on every σ from a read-only copy of the branch file (`S/w1b/`, with `web/`, `db/`, `design/` symlinked to my worktree); they are disposed in §2e.
- **The doctrine read:** `git show origin/claude/checkpoint-continuation-20260923:exchange/TESTING_DOCTRINE.md` (branch tip `b76ea4d9` at my start), §1–§8.1. The coordinator relayed, mid-run, §8.2 (FOLD when T asserts what no E asserts about the same σ; DELETE when every assertion is already E's; "assertion class"), §8.3, then **ruling 110** (a test no sabotage reddens is DELETE, "nothing caught" named — the UNDECIDED hold lifted) and **ruling 112** (no design source of truth is named, so the console surface's carve-out rests on the accessibility/readability floors and privacy boundaries only). I did not read §8.2, §8.3 or those rulings in the repository; I apply them as relayed.
- **The group (inventory §6a, §6b).** G8 owns `web`. Product: 16 `.ts/.tsx` product files under `web/src` (plus 3 CSS sheets); the inventory's grep `grep -c -E '^\s*(export )?(function|const) [A-Za-z_]+\s*(=\s*(\(|async)|\()'` gives **74** (reproduced). **What the 74 are, read:** 64 top-level components/helpers, **9 nested functions** (`commit`/`start` inside the hold panels) and **1 non-function** (`ConsoleShell.tsx:151`, `const body = (await r.json()…` inside `SignIn`, matched by `= (`). The grep **misses** `async function` (the two `post()` helpers, `Dispatch.tsx:212`, `Holds.tsx:237`; the two nested `submit`s), the route objects and arrow components in `router.tsx`, and the `LEXICON` data; I gave those bytes σ too (§2b's second table), and some to the CSS sheets and to the drawing file a guard reads.
- **Covering tests.** 10 vitest files, 281 tests (vitest's count); the five Python guards (`test_console_design` 20, `test_console_lexicon` 17 at my tip, `test_console_panel_sentences` 16, `test_member_surface_floor` 5, `test_readability_floor` 4 = 62). My static import closure matched the inventory's §2b exactly. **Two further Python witnesses of `web/src` bytes that the inventory's §2b list did not name** were found and run: `test_reason_visible::ConsoleGateIsShared` (4 tests, DB-free; the inventory names "part of `test_reason_visible`") and `test_console_freeze::FreezeRoute.test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms` (reads `web/src/console/*.tsx`, `test_console_freeze.py:69`, `:542`).
- **Method (one recipe).** For each σ: apply one hunk (exact, unique match, asserted), save `git diff`, run **all ten vitest files** (`npx vitest run --reporter=json`, a superset of "the files that import the file") and **all five guards** (`SPINE_TEST_WORKER=4521 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v …`), record every test's red/green, `git checkout --`, assert `git status --porcelain` empty. Then, per σ, `test_reason_visible.ConsoleGateIsShared` + `NoGateMayGoBackToStrip` and W-1b's guard class. σ classes are the inventory's §6b: (a) invert a condition, (b) drop a guard/refusal branch, (c) wrong constant/text/attribute, (d) skip a write/render/effect, (e) swallow an error; (f) has no instance on this surface. **432 σ** in all (c 202, d 98, a 71, b 44, e 17): on 15 of the 16 `.ts/.tsx` product files (all but `main.tsx`, which holds no function by the grep and is imported by no test), the two console CSS sheets, one new file (`console/Appeals.tsx`, a new surface) and one file removed (`console/Quarantine.tsx`), and one line of `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html` (read by a guard). Wall: the first pass (390 σ) 15:22:38Z–18:49:57Z on 2026-09-24; later passes 20:09:19Z–20:30:31Z and single σ after; vitest per σ mean 31.1 s, max 70.4 s, sum 13,452 s.
- **Determinism check.** 8 σ were re-run from scratch (`reason-vis-c1`, `sp-early-release-d`, `fz-early-release-d`, `d-hts-early-d`, `q-enter-a`, `h-hts-space-b`, `e-onresolved-d`, `cm-reload-d` — the timer-driven hold legs among them): all 8 red sets were **identical** to the first run. No σ reddened a test in a file that does not import the sabotaged file (0 such cases).
- **Load-red is not signal.** One σ removes `Quarantine.tsx` whole (`file-quarantine-delete-d`); four vitest files then fail to load and all 98 of their tests "fail". By the reasoning of §6b rule 8 (fixture-red) that is recorded as *load-red* and not counted as a reddening of those tests.

## 1. The baseline

| set | command | result | wall |
|---|---|---|---|
| vitest, before the first σ | `cd web && /usr/bin/time -p npx vitest run --reporter=json --outputFile=S/baseline-vitest.json` (15:06:47Z) | **281 / 281 passed**, 10 files | real **31.69 s** |
| the five guards, before | `SPINE_TEST_WORKER=4521 PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -p python3 -m unittest -v packages.spine.tests.{test_console_design,test_console_lexicon,test_console_panel_sentences,test_member_surface_floor,test_readability_floor}` | **Ran 62 tests … OK** | real **0.65 s** |
| vitest, after the last σ | same (20:43Z) | **281 / 281 passed** | real **31.97 s** |
| the five guards, after | same | **Ran 62 tests … OK** | real **0.69 s** |
| W-1b guard class (scratch copy) | `python3 -m unittest -v test_w1b_lexicon.NoReaderRendersARawDetail` | 2 tests OK | < 1 s |
| `test_reason_visible` DB-free classes | `… ConsoleGateIsShared NoGateMayGoBackToStrip` | 5 tests OK | < 1 s |

Per vitest file (tests; in-suite seconds from the JSON): a11y 14 (0.33) · CaseRoom 69 (11.99) · ConsoleShell 33 (27.98) · Dispatch 26 (8.87) · Escalations 27 (6.87) · Holds 29 (9.88) · Ledger 21 (0.25) · Quarantine 30 (8.70) · Storm 13 (0.25) · reason 19 (0.06). No PostgreSQL container was needed for any of this; the one DB run (§2a) used `spine-intake-test-pg-4521` and removed it (`docker ps -a --filter name=spine-intake-test-pg-4521` → none).

## 2. Dispositions

### 2a. The end-to-end question, answered by running

- **No E\* test reads or executes `web/src`.** E\* is the inventory's §3b list (171 tests, 25 modules). Its tests drive the Python API/beat/CLI; none imports or reads `web/src`. The only E\*-holding modules that read `web/src` at all are `test_console_freeze` (its E\* tests are five refusals; the one test that reads `web/src` is `test_the_FREEZE_HOLD_…`, not E\*) and `test_reason_visible` (its E\* tests are `Routes.*`; the classes that read `web/src` are `ConsoleGateIsShared`/`NoGateMayGoBackToStrip`, not E\*) — `grep -n -E '"web"|web/src|web" /'` over `packages/spine/tests/*.py`, read per hit.
- **Run, not assumed.** With σ `fz-hold-c` applied (`FREEZE_HOLD_MS = 3000` → `900`): `python3 -m unittest -v packages.spine.tests.test_console_freeze` → `Ran 15 tests … FAILED (failures=1)` — the one red is `test_the_FREEZE_HOLD_…` (non-E\*), **all five E\* refusal tests green**; `packages.spine.tests.test_health_seam` (the module that serves a console build; its E\* test `test_the_REAL_api_routes_are_untouched_by_the_mount`) → `Ran 31 tests … OK` (was `S/estar-demo.log`). No Python test builds the web bundle; `test_health_seam` serves a temporary stand-in `web/dist` (`test_health_seam.py:32-33`).
- **The vitest render-root tests ran on every σ** (they are in the full run): `a11y.test.tsx` (mounts the production router), `ConsoleShell.test.tsx` (production router at `/console`), and `Ledger.test.tsx`'s two shell legs. They are **not E\*** by the doctrine's §2 (no named artifact; E\* grows only by a dated append), so by §3's letter they cannot FOLD anything. I give the "render-root" reading as an advisory only.
- **Therefore, by §3's table:** every test that some σ reddens is **KEEP (§3 row 1)** — no E\* test reddens on any G8 σ, so FOLD and DELETE-naming-E never arise; a test no σ reddens is **DELETE (nothing caught; ruling 110)** unless carved (§4) or undecided (§5).

### 2b. Per function — the σ, and what went red

`Nv+Mp: IDs` = N vitest tests and M guard tests went red (IDs resolve in §2c; `O1`–`O5` below the table). The right-hand column lists σ that reddened nothing at all on main. **Cells ending in "…" were cut at 260 characters in the only copy the context holds; the rest of each such cell is in the lost scratch, not re-derived.**

| # | function (file:line) | σ (class) → what went red | uncaught σ |
|---:|---|---|---|
| 1 | `Entry` `web/src/console/Entry.tsx:25` | `entry-presumed-mark-d` (d) → 1v+0p: V019<br>`entry-presumed-sentence-d` (d) → 1v+0p: V019<br>`entry-class-c` (c) → 3v+0p: V019, V020, V021<br>`entry-presumed-gate-a` (a) → 1v+0p: V019 | `entry-withheld-d` (d) |
| 2 | `age` `web/src/console/Dispatch.tsx:115` | **nothing red** | `d-age-c` (c) |
| 3 | `ackState` `web/src/console/Dispatch.tsx:129` | `d-ackstate-a` (a) → 2v+0p: V124, V125 | `d-ackstate-nan-c` (c) |
| 4 | `HoldToSign` `web/src/console/Dispatch.tsx:149` | `d-hts-disabled-b` (b) → 3v+0p: V131, V132, V133 · also O3<br>`d-hts-early-d` (d) → 1v+0p: V135<br>`d-hts-enter-a` (a) → 1v+0p: V136<br>`d-hts-ring-d` (d) → 1v+0p: V137<br>`d-hold-c` (c) → 1v+1p: P15, V137 | — |
| 5 | `commit` (nested in HoldToSign) `web/src/console/Dispatch.tsx:162` | `d-hts-commit-d` (d) → 7v+0p: V128, V129, V131, V132, V133, V138, V139 | — |
| 6 | `start` (nested in HoldToSign) `web/src/console/Dispatch.tsx:166` | `d-hts-settimeout-literal-c` (c) → 0v+1p: P14 | `d-hts-start-b` (b) |
| 7 | `Unsigned` `web/src/console/Dispatch.tsx:230` | `d-unsigned-c` (c) → 1v+0p: V126<br>`d-unsigned-class-c` (c) → 1v+0p: V126 | — |
| 8 | `AckPageAct` `web/src/console/Dispatch.tsx:243` | `d-ap-url-c` (c) → 1v+0p: V128<br>`d-ap-seat-b` (b) → 2v+0p: V125, V126<br>`d-ap-small-c` (c) → 1v+0p: V127<br>`d-ap-swallow-e` (e) → 1v+0p: V139<br>`d-ap-onacted-d` (d) → 1v+0p: V138 | — |
| 9 | `OnBehalfAct` `web/src/console/Dispatch.tsx:301` | `d-ob-ready-a` (a) → 1v+0p: V131 · also O3<br>`d-ob-body-c` (c) → 1v+0p: V131<br>`d-ob-lead-c` (c) → 1v+0p: V130<br>`d-ob-url-c` (c) → 1v+0p: V131 | — |
| 10 | `ReassignAct` `web/src/console/Dispatch.tsx:378` | `d-ra-trim-d` (d) → 1v+0p: V132<br>`d-ra-ready-a` (a) → 1v+0p: V132 · also O3<br>`d-ra-mins-c` (c) → 1v+0p: V132<br>`d-ra-url-c` (c) → 1v+0p: V132 | — |
| 11 | `AckAssignmentAct` `web/src/console/Dispatch.tsx:476` | `d-aa-owner-a` (a) → 3v+0p: V129, V130, V131<br>`d-aa-seat-b` (b) → 3v+0p: V123, V125, V126<br>`d-aa-url-c` (c) → 1v+0p: V129 | — |
| 12 | `AssignAct` `web/src/console/Dispatch.tsx:528` | `d-as-shape-c` (c) → 1v+0p: V133<br>`d-as-trim-d` (d) → 1v+0p: V133<br>`d-as-mins-c` (c) → 1v+0p: V134<br>`d-as-body-c` (c) → 1v+0p: V133<br>`a11y-d-label-c` (c) → 2v+0p: V008, V140 | `d-as-shape-drop-b` (b), `d-as-reset-c` (c) |
| 13 | `PageRow` `web/src/console/Dispatch.tsx:640` | `d-pr-stale-a` (a) → 1v+0p: V125<br>`d-pr-subject-c` (c) → 3v+0p: V124, V126, V139<br>`d-pr-contact-c` (c) → 1v+0p: V124 | `d-pr-age-d` (d) |
| 14 | `AssignmentRow` `web/src/console/Dispatch.tsx:674` | `d-ar-reassign-gate-b` (b) → 3v+0p: V123, V125, V126<br>`d-ar-card-c` (c) → 1v+0p: V124 | — |
| 15 | `Dispatch` `web/src/console/Dispatch.tsx:702` | `d-loading-c` (c) → 1v+0p: V117<br>`d-401-b` (b) → 1v+0p: V121<br>`d-contract-b` (b) → 1v+0p: V120<br>`d-calm-a` (a) → 1v+0p: V123<br>`d-typeof-a` (a) → 1v+0p: V141 · W-1b guard red<br>`d-narrow-c` (c) → 2v+0p: V118, V142 · W-1b guard red<br>… | — |
| 16 | `clock` `web/src/console/CaseRoom.tsx:109` | **nothing red** | `cr-clock-c` (c), `cr-clock-null-c` (c) |
| 17 | `Kicker` `web/src/console/CaseRoom.tsx:134` | `cr-kicker-attn-a` (a) → 1v+0p: V034<br>`cr-kicker-state-d` (d) → 11v+1p: P28, V024–V034<br>`cr-kicker-urgency-d` (d) → 2v+1p: P28, V024, V034 | `cr-kicker-harm-d` (d) |
| 18 | `Triad` `web/src/console/CaseRoom.tsx:154` | `cr-triad-approver-c` (c) → 1v+0p: V016<br>`cr-triad-reason-d` (d) → 1v+0p: V016<br>`cr-triad-unsigned-d` (d) → 1v+3p: P41, P43, P46, V017<br>`cr-triad-expiry-c` (c) → 1v+3p: P41, P43, P46, V018 | — |
| 19 | `chan` `web/src/console/CaseRoom.tsx:211` | `cr-chan-d` (d) → 3v+1p: P28, V019, V022, V023 | — |
| 20 | `Delivery` `web/src/console/CaseRoom.tsx:217` | `cr-delivery-variant-c` (c) → 2v+0p: V019, V020<br>`cr-delivery-tier-a` (a) → 1v+0p: V020<br>`cr-delivery-fates-d` (d) → 2v+0p: V022, V023<br>`cr-delivery-heldmark-a` (a) → 2v+2p: P41, P43, V022, V023<br>`cr-delivery-fallback-c` (c) → 1v+2p: P28, P46, V023<br>`cr-delivery-prose-c` (c) → 1v+2p: P28, P46, V023<br>`a11y-cr-ariahidden-c` (c) → 3v+≥2p (ids in the lost scratch)<br>… | `cr-delivery-none-d` (d) |
| 21 | `ConfessionLine` `web/src/console/CaseRoom.tsx:336` | `cr-confession-sentence-d` (d) → 1v+4p: P28, P41, P43, P46, V035<br>`cr-confession-unreadable-c` (c) → 1v+3p: P41, P43, P46, V037<br>`cr-confession-id-d` (d) → 1v+3p: P41, P43, P46, V035<br>`cr-confession-rawfallback-c` (c) → 1v+≥4p (ids in the lost scratch) | — |
| 22 | `SignPanel` `web/src/console/CaseRoom.tsx:395` | `sp-ready-a` (a) → 1v+0p: V048 · also O3<br>`sp-early-release-d` (d) → 1v+0p: V049<br>`sp-enter-a` (a) → 1v+0p: V051<br>`sp-body-c` (c) → 1v+0p: V050<br>`sp-typeof-a` (a) → 1v+0p: V080 · W-1b guard red<br>`sp-narrow-c` (c) → 2v+1p · W-1b guard red<br>`sp-swallow-e` (e) → 3v<br>`sp-people-gate-a` (b) → 2v<br>`sp-seat-gate-a` (a) → 19v<br>`sp-wnote-count-c` (c) → 1v+≥1p<br>`sp-terms-plural-a` (a) → 1v+≥1p<br>`sp-well-quotes-d` (d) → 2v<br>`sp-well-refusal-d` (d) → 1v<br>`sp-well-gate-a` (a) → 6v<br>`sp-kicker-c` (c) → 1v+≥1p<br>`sp-small-c` (c) → 1v+≥1p<br>… (the ids after `sp-typeof-a`, and the remaining SignPanel σ, in the lost scratch) | `sp-onsigned-d` (d) |
| 23 | `start` (nested in SignPanel) `web/src/console/CaseRoom.tsx:444` | `sp-settimeout-literal-c` (c) → 0v+1p: P14 | `sp-start-guard-b` (b) |
| 24 | `RefusePanel` `web/src/console/CaseRoom.tsx:689` | `rp-ready-a` (a) → 2v+0p: V060, V061 · also O3<br>`rp-early-release-d` (d) → 1v+0p: V062<br>`rp-enter-a` (a) → 1v+0p: V064<br>`rp-body-c` (c) → 1v+0p: V063<br>`rp-typeof-a` (a) → 1v+0p: V082 · W-1b guard red<br>`rp-narrow-c` (c) · W-1b guard red<br>… | `rp-onrefused-d` (d) |
| 25 | `start` (nested in RefusePanel) `web/src/console/CaseRoom.tsx:739` | `rp-settimeout-literal-c` (c) → 0v+1p: P14 *(added last; the only σ that reddened anything here)* | `rp-start-guard-b` (b) |
| 26 | `CaseRoom` `web/src/console/CaseRoom.tsx:845` | `cm-loading-c` (c) → 1v+1p: P46, V015<br>`cm-falsy-a` (b) → 1v+0p: V039<br>`cm-typeof-a` (a) → 1v+0p: V078 · W-1b guard red<br>`cm-narrow-c` (c) → 2v+1p: P46, V038, V079 · W-1b guard red<br>`cm-swallow-e` (e) → 3v+0p: V038, V078, V079<br>`cm-approvable-c` (c) → 1v: V045<br>`cm-approvable-narrow-c` (c) → 3v: V056, V061, V070<br>`cm-approvable-active-c` (c) → 2v: V045, V077<br>… | `cm-nonotice-d` (d), `cm-reload-d` (d) |
| 27 | `seatLabel` `web/src/console/ConsoleShell.tsx:69` | `cs-seatlabel-in-c` (c) → 1v+0p: V086<br>`cs-seatlabel-out-c` (c) → 1v+0p: V087<br>`cs-seatlabel-error-c` (c) → 1v+0p: V089 | — |
| 28 | `useSeat` `web/src/console/ConsoleShell.tsx:82` | `cs-useseat-401-b` (b) → 2v+0p: V087, V088<br>`cs-useseat-catch-e` (e) → 1v+0p: V089<br>`cs-useseat-in-a` (d) → 17v+0p: V086, V100–V107, V109, V110, V111, V112, V113, … | — |
| 29 | `SignIn` `web/src/console/ConsoleShell.tsx:128` | `cs-signin-410-b` (b) → 1v+0p: V088 | `cs-signin-401-b` (b), `cs-signin-onsignedin-d` (d), `cs-signin-disabled-a` (b) |
| 30 | `body` (nested in SignIn) `web/src/console/ConsoleShell.tsx:151` | `cs-signin-detail-c` (c) → 1v+0p: V088 · W-1b guard red | — |
| 31 | `since` `web/src/console/ConsoleShell.tsx:262` | `cs-since-mins-c` (c) → 1v+0p: V097<br>`cs-since-hours-c` (c) → 1v+0p: V112<br>`cs-since-null-c` (c) → 1v+0p: V098 | — |
| 32 | `FreezeSwitch` `web/src/console/ConsoleShell.tsx:317` | `fz-throwing-a` (a) → 1v+0p: V110<br>`fz-hold-c` (c) → 1v+1p: P15, V106 · also O1<br>`fz-ready-a` (a) → 1v+0p: V102 · also O3<br>`fz-early-release-d` (d) → 1v+0p: V103<br>`fz-enter-a` (a) → 1v+0p: V105<br>`fz-typeof-a`, `fz-narrow-c` · W-1b guard red<br>… | — |
| 33 | `start` (nested in FreezeSwitch) `web/src/console/ConsoleShell.tsx:378` | `fz-settimeout-literal-c` (c) → 0v+1p: P14 | `fz-start-guard-b` (b) |
| 34 | `ThisSeat` `web/src/console/ConsoleShell.tsx:503` | `ts-falsy-a` (b) → 1v+0p: V095<br>`ts-catch-e` (e) → 1v+0p: V094<br>`ts-seal-a` (a) → 2v+0p: V091, V092<br>`ts-noepisode-c` (c) → 1v+1p: P46, V093<br>`ts-thrownby-gate-b` (b) → 1v+0p: V093<br>`ts-loading-row-c` (c) → 1v<br>… | `ts-reason-gate-b` (b), `ts-since-gate-b` (b) |
| 35 | `askedCard` `web/src/console/ConsoleShell.tsx:704` | `cs-askedcard-c` (c) → 1v+0p: V213 | — |
| 36 | `ConsoleShell` `web/src/console/ConsoleShell.tsx:708` | `cs-sandbox-c` (c) → 1v+1p: P46, V084<br>`cs-signin-gate-a` (a) → 3v+1p: P46, V087, V088, V089<br>`cs-ledger-gate-b` (b) → 31v+1p: P28, V008, V084, V085, V086, V087, V088, V091, V092, V093, V096, …<br>… | `cs-esc-seat-d` (d), `cs-dispatch-seat-d` (d), `cs-holds-gate-d` (d), `cs-storm-d` (d), `cs-quarantine-d` (d), `cs-escalations-d` (d) |
| 37 | `clock` `web/src/console/Ledger.tsx:84` | **nothing red** | `l-clock-c` (c) |
| 38 | `Who` `web/src/console/Ledger.tsx:99` | `l-who-a` (a) → 1v+0p: V203<br>`l-who-mono-a` (a) → 1v+0p: V203<br>`l-who-kind-c` (c) → 1v+0p: V203 | — |
| 39 | `Headline` `web/src/console/Ledger.tsx:118` | `l-headline-a` (a) → 5v+0p: V205, V206, V207, V215, V216<br>`l-headline-d` (d) → 3v+0p: V206, V207, V216 | — |
| 40 | `ChainHead` `web/src/console/Ledger.tsx:127` | `l-chain-ge0-a` (a) → 2v+0p: V200, V213<br>`l-chain-gt2-c` (c) → 1v+0p: V202<br>`l-chain-unchecked-d` (d) → 1v+0p: V201<br>`l-chain-firstbreak-d` (d) → 1v+0p: V202<br>`l-chain-count-c` (c) → 1v+0p: V200<br>`a11y-l-heading-c` (c) → 1v<br>… | — |
| 41 | `Ledger` `web/src/console/Ledger.tsx:184` | `l-loading-c` (c) → 1v+0p: V199<br>`l-falsy-b` (b) → 1v+0p: V209<br>`l-typeof-a` (a) → 1v+0p: V218 · W-1b guard red<br>`l-narrow-c` (c) → 2v+0p: V208, V219 · W-1b guard red<br>`l-export-gate-a` (a) → 2v+0p: V210, V211<br>`l-export-href-c` (c) …<br>… | `l-empty-d` (d) |
| 42 | `sentence` `web/src/console/lexicon.ts:388` | `lex-sentence-a` (a) → 1v+0p: V217<br>`lex-sentence-d` (d) → 21v+0p: V019, V022–V035, V148, V149, V206, V207, V216, V217 | — |
| 43 | `age` `web/src/console/Escalations.tsx:98` | `e-age-c` (c) → 1v+0p: V154 | — |
| 44 | `ResolveAct` `web/src/console/Escalations.tsx:145` | `e-ready-a` (a) → 8v+0p: V157, V273–V279 · also O3<br>`e-early-d` (d) → 1v+0p: V158<br>`e-enter-a` (a) → 1v+0p: V160<br>`e-hold-c` (c) → 1v+1p: P15, V161<br>`e-typeof-a`, `e-narrow-c` · W-1b guard red<br>`e-onresolved-d` (d) → 1v<br>… | — |
| 45 | `start` (nested in ResolveAct) `web/src/console/Escalations.tsx:200` | `e-settimeout-literal-c` (c) → 0v+1p: P14 | `e-start-b` (b) |
| 46 | `EscRow` `web/src/console/Escalations.tsx:310` | `e-loud-a` (a) → 2v+0p: V144, V145<br>`e-why-d` (d) → 2v+1p: P28, V148, V149<br>`e-who-c` (c) → 5v+0p: V144, V145, V146, V156, V163<br>`e-owner-c` (c) → 1v+3p: P41, P43, P46, V148<br>`e-harm-d` (d) → 0v+3p …<br>… | — |
| 47 | `Escalations` `web/src/console/Escalations.tsx:377` | `e-loading-c` (c) → 1v+1p: P46, V143<br>`e-401-b` (b) → 1v+0p: V153<br>`e-contract-b` (b) → 1v+0p: V213<br>`e-main-typeof-a` (a) → 1v+0p: V166 · W-1b guard red<br>`e-main-narrow-c` (c) → 2v+1p: P46, V151, V167 · W-1b guard red<br>`a11y-esc-role-c` (c) → 1v<br>… | — |
| 48 | `age` `web/src/console/Holds.tsx:140` | **nothing red** | `h-age-c` (c) |
| 49 | `HoldToSign` `web/src/console/Holds.tsx:175` | `h-hts-early-d` (d) → 1v+0p: V192<br>`h-hts-enter-a` (a) → 1v+0p: V193<br>`h-hts-space-b` (b) → 1v+0p: V193<br>`h-hts-ring-d` (d) → 1v+0p: V194<br>`h-hold-c` (c) → 1v+1p: P15, V194<br>`h-hts-disabled-b` (b) → 0v+0p · also O3 *(caught only by the ARMS gate on main)* | — |
| 50 | `commit` (nested in HoldToSign) `web/src/console/Holds.tsx:188` | `h-hts-commit-d` (d) → 7v+0p: V186, V187, V188, V189, V190, V193, V195 | — |
| 51 | `start` (nested in HoldToSign) `web/src/console/Holds.tsx:192` | `h-hts-start-b` (b) → 1v+0p: V191<br>`h-hts-settimeout-literal-c` (c) → 0v+1p: P14 | — |
| 52 | `Unsigned` `web/src/console/Holds.tsx:254` | `h-unsigned-class-c` (c) → 1v+0p: V184 | — |
| 53 | `ReleaseAct` `web/src/console/Holds.tsx:268` | `h-ra-ready-a` (a) → 1v+0p: V191 · also O3<br>`h-ra-trim-c` (c) → 1v+0p: V190 · also O3, O4, O5<br>`h-ra-name-c` (c) → 4v+0p: V186, V187, V188, V189<br>`h-ra-small-c` (c) → 1v+0p: V185<br>`h-ra-swallow-e` (e) → 1v+0p: V195<br>`a11y-h-label-c` (c) → 1v<br>… | `h-ra-onacted-d` (d) |
| 54 | `OverlayRow` `web/src/console/Holds.tsx:332` | `h-or-releasable-a` (a) → 7v+0p: V177, V183, V184, V185, V186, V192, V194<br>`h-or-text-c` (c) → 1v+0p: V183<br>`h-or-seat-b` (b) → 1v+0p: V184<br>`h-or-high-c` (c) → 1v+0p: V175 | — |
| 55 | `AudienceRow` `web/src/console/Holds.tsx:407` | `h-aud-live-a` (a) → 3v+0p: V180, V181, V187<br>`h-aud-text-c` (c) → 1v+0p: V180 | `h-aud-url-c` (c) |
| 56 | `NoticeRow` `web/src/console/Holds.tsx:460` | `h-nr-resolvable-a` (a) → 8v+0p: V178, V179, V180, V184, V185, V188, V193, V194<br>`h-nr-text-c` (c) → 1v+0p: V179 | — |
| 57 | `TaskRow` `web/src/console/Holds.tsx:509` | `h-tr-url-c` (c) → 1v+0p: V189<br>`h-tr-meta-c` (c) → 1v+0p: V182<br>`h-tr-seat-b` (b) → 1v+0p: V184 | — |
| 58 | `Holds` `web/src/console/Holds.tsx:549` | `h-401-b` (b) → 1v+0p: V173<br>`h-contract-b` (b) → 2v+0p: V174, V213<br>`h-overlay-copy-c` (c) → 1v+0p: V176<br>`h-typeof-a` (a) → 1v+0p: V197 · W-1b guard red<br>`h-narrow-c` (c) → 1v+0p: V198 · W-1b guard red<br>`h-swallow-e` (e) → 4v<br>`h-loading-section-c` (c) → 1v<br>`h-clear-false-c` (c) → 2v<br>… | `h-loading-c` (c), `h-clear-a` (a), `h-reread-d` (d), `h-count-c` (c) |
| 59 | `EmergencyHelp` `web/src/EmergencyHelp.tsx:5` | `emergency-h1-c` (c) → 1v+0p: V002<br>`a11y-emergency-linkname-d` (d) → 1v+0p: V009 | `emergency-911-c` (c) |
| 60 | `age` `web/src/console/Storm.tsx:94` | **nothing red** | `s-age-c` (c) |
| 61 | `words` `web/src/console/Storm.tsx:109` | `s-words-order-a` (a) → 1v+0p: V255<br>`s-words-withheld-d` (d) → 1v+0p: V255 | — |
| 62 | `Row` `web/src/console/Storm.tsx:123` | `s-row-floored-a` (a) → 1v+0p: V256<br>`s-row-kick-d` (d) → 1v+0p: V256<br>`s-row-count-c` (c) → 1v+0p: V256<br>`s-row-overlay-d` (d) → 1v+0p: V256<br>`s-row-stale-d` (d) → 1v+0p: V256 | `s-row-age-d` (d) |
| 63 | `Brief` `web/src/console/Storm.tsx:176` | `s-brief-shown-a` (a) → 1v+0p: V257<br>`s-brief-held-d` (d) → 1v+0p: V257<br>`s-brief-trip-d` (d) → 1v+0p: V257<br>`s-brief-plural-a` (a) → 2v+0p: V257, V258<br>`s-brief-total-c` (c) → 1v+0p: V257 | — |
| 64 | `Storm` `web/src/console/Storm.tsx:202` | `s-contract-b` (b) → 1v+0p: V252<br>`s-falsy-b` (b) → 1v+0p: V251<br>`s-calm-a` (a) → 1v+0p: V258<br>`s-banner-d` (d) → 1v+0p: V257<br>`s-order-a` (a) → 1v+0p: V254<br>`s-typeof-a` (a) → 1v+0p: V261 · W-1b guard red<br>`s-narrow-c` · W-1b guard red<br>`s-calm-text-c` (c) → 1v<br>`a11y-s-aria-c` (c) → 1v<br>… | — |
| 65 | `age` `web/src/console/Quarantine.tsx:121` | `q-age-c` (c) → 1v+0p: V227 | — |
| 66 | `ReadmitAct` `web/src/console/Quarantine.tsx:155` | `q-ready-a` (a) → 1v+0p: V235 · also O3<br>`q-early-d` (d) → 1v+0p: V236<br>`q-enter-a` (a) → 1v+0p: V238<br>`q-hold-c` (c) → 1v+1p: P15, V239<br>`q-body-c` (c) → 1v+0p: V237<br>`q-typeof-a` (a) → 1v+0p: V248 · W-1b guard red<br>`q-usestate-paren-c` (c) → 0v+1p: P08 · also O3<br>`q-marker-key-c` (c) → 0v+≥4p<br>`a11y-q-label-c` (c) → 1v<br>… | `q-usestate-marker-c` (c) (ineffective by construction — the marker regex still matched), `q-rat-date-c` (c) |
| 67 | `start` (nested in ReadmitAct) `web/src/console/Quarantine.tsx:217` | `q-settimeout-literal-c` (c) → 0v+1p: P14 | `q-start-b` (b) |
| 68 | `QRow` `web/src/console/Quarantine.tsx:309` | `q-loud-a` (a) → 2v+0p: V223, V224<br>`q-reason-mono-c` (c) → 1v+1p: P16, V221<br>`q-reason-lexicon-c` (c) → 3v+2p: P16, P46, V221, V233, V241<br>`q-nochannel-c` (c) → 1v+3p: P41, P43, P46, V226<br>… | — |
| 69 | `Quarantine` `web/src/console/Quarantine.tsx:372` | `q-loading-c` (c) → 1v+1p: P46, V220<br>`q-queued-a` (a) → 2v+0p: V242, V243<br>`q-401-b` (b) → 1v+0p: V231<br>`q-contract-b` (b) → 1v+0p: V213<br>`q-main-typeof-a` (a) → 1v+0p: V246 · W-1b guard red<br>`q-main-narrow-c` · W-1b guard red<br>… | — |
| 70 | `hasVisibleCharacter` `web/src/console/reason.ts:46` | `reason-vis-a` (a) → 68v+0p: V048, V049, V050, V053, V060, V061, V062, V063, V069, V080, V081, V082, V083, V102, V103, V104, V109, V110, V112, V113, V115, V116, V131, V132, V133, V157, V158, V159, …<br>`reason-vis-c1` (c) → 11v: V131, V191, V263, V264, V265, V268, …<br>`reason-vis-c2` (c) → 9v: V131, V191, V263, V264, V268, V272, … | — |
| 71 | `SafetyLine` `web/src/SafetyLine.tsx:8` | `safety-link-d` (d) → 1v+0p: V012<br>`safety-number-c` (c) → 3v+1p: P57, V001, V011, V085<br>`safety-role-c` (c) → 1v+0p: V085<br>`safety-911-c` (c) → 4v+1p: P57, V001, V002, V011, V085 | — |
| 72 | `Stranded` `web/src/router.tsx:40` | `router-stranded-line-d` (d) → 1v+1p: P56, V011<br>`router-stranded-h1-c` (c) → 1v+0p: V011 | — |
| 73 | `ReportPage` `web/src/ReportPage.tsx:24` | `report-focus-d` (d) → 1v+0p: V003<br>`report-live-c` (c) → 1v+0p: V004<br>`report-received-d` (d) → 1v+0p: V004<br>`report-redirect-a` (a) → 2v+0p: V003, V004<br>`report-3rd-long-c` (c) → 0v+1p: P61<br>`report-cure-long-c` (c) → 0v+1p: P61<br>`report-fk-dense-c` (c) → 0v+2p: P59, P61<br>`a11y-report-label-c` (c) → 1v | `report-disabled-a` (b), `report-longsentence-c` (c), `report-grade-c` (c) |
| 74 | `Deflection` `web/src/ReportPage.tsx:141` | **nothing red** | `deflection-seal-d` (d), `deflection-queued-a` (a) |

**σ outside the 74 grep entries** (product bytes the tests or guards read: the `post()` helpers, route config, `LEXICON` data, CSS tokens, the shared `HOLD_MS` of `CaseRoom.tsx`, a new or removed file, the drawing). Rows whose ids are held in context. **A "≥ Np" count comes from the run log, whose guard-test counter under-counted (it missed a FAIL line printed after a docstring); the analysis re-parsed every log, and those exact counts are in the lost scratch.**

| σ (class) | file:line | owner | what went red |
|---|---|---|---|
| `lex-data-word-c` (c) | `web/src/console/lexicon.ts:292` | LEXICON (data) | 2v+0p: V025, V026 |
| `lex-data-null-c` (c) | `web/src/console/lexicon.ts:345` | LEXICON (data) | 3v+4p: P30, P31, P33, P35, V019, V022, V023 |
| `lex-data-dropkey-d` (d) | `web/src/console/lexicon.ts:337` | LEXICON (data) | 0v+3p: P27, P30, P31 |
| `lex-data-drawnraw-add-c`, `lex-data-ruledraw-add-c` (c) | `web/src/console/lexicon.ts:342` | LEXICON (data) | 0v+≥4p each (ids in the lost scratch) |
| `lex-data-cite-drop-d`, `lex-data-lcite-c`, `lex-data-drawn-word-c` | `web/src/console/lexicon.ts:199`, `:250`, `:250` | LEXICON (data) | 0v+≥2p each (ids in the lost scratch) |
| `lex-data-buildauthored-c` (c) | `web/src/console/lexicon.ts:342` | LEXICON (data) | 0v+1p: P37 |
| `router-root-line-d` (d) | `web/src/router.tsx:65` | rootRoute (component) | 4v+1p: P55, V001, V002, V012, V085 |
| `router-root-landmark-c` (c) | `web/src/router.tsx:65` | rootRoute (component) | 1v+0p: V001 |
| `router-emergency-path-c` (c) | `web/src/router.tsx:83` | emergencyRoute | 1v+0p: V002 |
| `router-default404-d` (d) | `web/src/router.tsx:107` | router (config) | 0v+1p: P56 |
| `router-root404-d` (d) | `web/src/router.tsx:71` | rootRoute (config) | 0v+1p: P56 |
| `router-console-parent-c` (c) | `web/src/router.tsx:94` | consoleRoute | 35v+≥1p (P54 by inference; ids in the lost scratch) |
| `a11y-census-console-d` (d) | `web/src/router.tsx:100` | router (config) | 37v+0p (ids in the lost scratch) |
| `sp-hold-c` (c) | `web/src/console/CaseRoom.tsx:367` | SignPanel/RefusePanel (`HOLD_MS`) | 2v+1p: P15, 2 vitest (ids in the lost scratch) |
| `report-submit-ok-b` (b) | `web/src/ReportPage.tsx:46` | ReportPage.submit | **nothing red** |
| `report-failed-d` (e) | `web/src/ReportPage.tsx:50` | ReportPage.submit | **nothing red** |
| `d-post-typeof-a` (a) | `web/src/console/Dispatch.tsx:223` | `post` | **nothing red** · W-1b guard red |
| `h-post-typeof-a` (a) | `web/src/console/Holds.tsx:247` | `post` | **nothing red** · W-1b guard red |
| `d-post-narrow-c`, `h-post-narrow-c` (c); `d-post-ok-b` (b) | `Dispatch.tsx:224`, `Holds.tsx:248`; `Dispatch.tsx:218` | `post` | the two `-narrow-c`: W-1b guard red; vitest ids in the lost scratch |
| `css-warn-contrast-c` (c) | `web/src/console/console-tokens.css:97` | `--warn-text` (dark) | 0v+1p: P02 |
| `css-pair-drop-d` (d) | `console-tokens.css` (the ledger comment) | contrast ledger | 0v+2p: P03, P06 |
| `css-tightest-c` (c) | `console-tokens.css:92` | `--on-seal-soft` | 0v+1p: P05 |
| `css-light-scope-c` (c) | `console-tokens.css:171` | the light theme | 0v+2p: P01, P05 |
| `css-light-onaccsoft-c` (c) | `console-tokens.css:193` | `--on-acc-soft` (light) | 0v+2p: P02, P04 |
| `css-dur-hold-c`, `css-dur-freeze-c`, `css-reduced-motion-a`, `css-literal-c`, `css-font-c`, `css-size-c`, `css-esc-alarm-c` | `console-tokens.css` / `console-shell.css` | durations, reduced motion, literals, fonts, ladder, `.esc.high` | each reddened ≥ 1 test (`css-size-c` 0v+≥1p, `css-esc-alarm-c` 0v+≥1p; the others' counts and ids in the lost scratch) |
| `css-lentry-h4mono-d` (d) | `web/src/console/console-shell.css:192` | `.lentry h4.mono` | 1v+0p (V215 by the test's subject; id in the lost scratch) |
| `storm-reasonstate-c` (c) | `web/src/console/Storm.tsx:204` | a reason-state marker on an undeclared panel | 0v+≥1p (P09 by inference) |
| `cr-refuse-marker-far-c` (c) | `web/src/console/CaseRoom.tsx:747` | a marker moved off its sentence | 0v+≥1p (id in the lost scratch) |
| `new-surface-appeals-c` (c) | `web/src/console/Appeals.tsx:1` (new) | a new console surface | 0v+2p: P45, P46 |
| `file-quarantine-delete-d` (d) | `web/src/console/Quarantine.tsx` (removed) | the whole file | 0v+11p: P07, P08, P14, P16, P38, P39, P42, P43, P46, P51, P52 · also O2, O3, O5 · W-1b guard red · load-red 98 (not signal) |
| `design-candidate-l331-c` (c) | `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:331` | the drawing (outside `web/src`) | 0v+1p: P21 |

Other witnesses (on main, outside the five guards; run per σ): **O1** = `test_console_freeze.FreezeRoute.test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms` (1 σ: `fz-hold-c`, a DB run); **O2** = `test_reason_visible.ConsoleGateIsShared.test_every_acting_panel_imports_the_shared_gate` (1 σ); **O3** = `…test_every_control_that_ARMS_an_act_routes_through_the_gate` (13 σ: the eight `*-ready-a`, `d-hts-disabled-b`, `h-hts-disabled-b`, `h-ra-trim-c`, `q-usestate-paren-c`, the file removal); **O4** = `…test_no_panel_gates_on_trim` (1 σ: `h-ra-trim-c`); **O5** = `…test_the_REASON_is_never_TESTED_except_through_the_predicate` (2 σ). "W-1b guard red" = `test_console_lexicon::NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule` (4ba676ce, now on main as 90d1591e) went red on that σ — 30 σ in all (every `*-typeof-a` and `*-narrow-c`, `cs-signin-detail-c`, the file removal).


### 2c. Per test — every vitest test and every guard test

**What survives the loss:** each test's disposition and its basis (they follow from the rules of §2a, §4 and §5 applied to the recorded facts: which tests no σ reddened, which are carved, which are undecided). **What does not:** the per-test list of σ that reddened it, the per-test "sole σ" count, the "subsumed by" peers and the per-test rule-3 class — **(in the lost scratch; not re-derived)**, except where the note column quotes them. §2b's per-function table carries, for most σ, the test ids it reddened.

**Vitest (281).**

| ID | test (file › describe > title) | disposition | basis / note |
|---|---|---|---|
| V001 | a11y › §5.1a leg (i) — the standing safety line > renders inside the BANNER landmark on a matched route | KEEP (§5) | AC-7 (the line inside the banner LANDMARK); 4 σ; sole 1 |
| V002 | a11y › §5.1a leg (i) — the standing safety line > reaches a MATCHED route, not only the failure paths | KEEP (§5) | AC-7 (the line on a MATCHED route); 4 σ; sole 2 |
| V003 | a11y › AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands | KEEP (§5) | AC-7 named failure: focus move; 2 σ; sole 1 |
| V004 | a11y › AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES | KEEP (§5) | AC-7 named failure: live region announces; 3 σ; sole 2 |
| V005 | a11y › axe — the necessary layer, never the sufficient one > scans EVERY route the router declares — the census, not a list | KEEP (§5) | AC-7 route-census axe (census reader); rule 3: names nothing beyond its title (classifier) |
| V006 | a11y › axe — the necessary layer, never the sufficient one > reaches a GRANDCHILD route, which the retired census could not | KEEP (§5) | AC-7 census reader control (never reddened; carved); no σ reddened it |
| V007 | a11y › axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge | KEEP (§5) | AC-7 route-census axe; rule 3: names nothing beyond its title (classifier) |
| V008 | a11y › axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge | KEEP (§5) | AC-7 route-census axe; rule 3: names nothing beyond its title (classifier) |
| V009 | a11y › axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge | KEEP (§5) | AC-7 route-census axe; rule 3: names nothing beyond its title (classifier) |
| V010 | a11y › axe — the necessary layer, never the sufficient one > scans the console DEGRADED state too, which is what it used to scan | KEEP (§5) | AC-7 route-census axe (degraded state) |
| V011 | a11y › the FAILURE paths — never rendered by any test until now > the stranded page carries the line IN ITS OWN SUBTREE | KEEP (§5) | AC-7 (the stranded page carries its own line) |
| V012 | a11y › §5.1a leg (ii) — the affirmative emergency control > is a real LINK, reachable by keyboard | KEEP (§5) | AC-7 keyboard + AC-14 affirmative-control leg |
| V013 | a11y › what this harness CANNOT do > proves jsdom cannot measure layout, so REFLOW is owed | UNDECIDED | §5 (AC-7 leg pin) vs ruling 110 — see §5 |
| V014 | a11y › what this harness CANNOT do > records the SCREEN-READER half as a HUMAN duty | UNDECIDED | §5 (AC-7 leg pin) vs ruling 110 — see §5 |
| V015 | CaseRoom › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V016 | CaseRoom › §5.6 — the triad, and the named human (DON'T 11) > shows owner · the NAMED approver + reason + time · expiry | KEEP (§3 row 1) | — |
| V017 | CaseRoom › §5.6 — the triad, and the named human (DON'T 11) > a DRAFT says no human has signed — never an anonymous gravity | KEEP (§3 row 1) | — |
| V018 | CaseRoom › §5.6 — the triad, and the named human (DON'T 11) > never renders "valid until None" for a notice with no expiry | KEEP (§3 row 1) | — |
| V019 | CaseRoom › §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders a gateway_accepted rung with ALL THREE presumption signals | KEEP (§3 row 1) | — |
| V020 | CaseRoom › §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > a gateway_accepted rung NEVER claims a read; confirmed_read does | KEEP (§3 row 1) | — |
| V021 | CaseRoom › §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders the withheld variant — the audience's people, not shown | KEEP (§3 row 1) | — |
| V022 | CaseRoom › §7.3 — the fates that did not go carry their reason > shows a suppression (◦, held) and a failure (✕, gone), each with why | KEEP (§3 row 1) | — |
| V023 | CaseRoom › §7.3 — the fates that did not go carry their reason > renders a fate with NO sentence as the wire's own word, never prose | KEEP (§3 row 1) | — |
| V024 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > reads "awaiting signature", not the column's word | KEEP (§3 row 1) | — |
| V025 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > the ACT card asks the SAME home — one state, one sentence | KEEP (§3 row 1) | — |
| V026 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for draft | KEEP (§3 row 1) | — |
| V027 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for approved | KEEP (§3 row 1) | — |
| V028 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for dispatching | KEEP (§3 row 1) | — |
| V029 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_active | KEEP (§3 row 1) | — |
| V030 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_resolved | KEEP (§3 row 1) | — |
| V031 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for expired | KEEP (§3 row 1) | — |
| V032 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for withdrawn | KEEP (§3 row 1) | — |
| V033 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for rejected | KEEP (§3 row 1) | — |
| V034 | CaseRoom › §5.3 — the kicker speaks his sentence for the state (R8) > keeps the URGENCY raw — the axis he ruled, not a gap | KEEP (§3 row 1) | — |
| V035 | CaseRoom › §5.6/§5.7 — the confession linkage points back > names the corrected event and its same-audience reach | KEEP (§3 row 1) | — |
| V036 | CaseRoom › §5.6/§5.7 — the confession linkage points back > keeps a literal he never drew RAW, rather than inventing one | KEEP (§3 row 1) | — |
| V037 | CaseRoom › §5.6/§5.7 — the confession linkage points back > says so honestly when the corrected event is not readable | KEEP (§3 row 1) | — |
| V038 | CaseRoom › §7.3 — a refusal is quiet, and it carries its reason > shows the API's FLAT refusal without narrowing it | KEEP (§3 row 1) | — |
| V039 | CaseRoom › §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank | KEEP (§3 row 1) | — |
| V040 | CaseRoom › §5.2 — the consequence is stated IN PEOPLE, beside the button > says how many phones will ring, from the WIRE's count | KEEP (§3 row 1) | — |
| V041 | CaseRoom › §5.2 — the consequence is stated IN PEOPLE, beside the button > follows the count the read carries — never a number of its own | KEEP (§3 row 1) | — |
| V042 | CaseRoom › §5.2 — the consequence is stated IN PEOPLE, beside the button > is a TO-BE-REACHED count and never claims a delivery (DON'T 4) | KEEP (§3 row 1) | — |
| V043 | CaseRoom › §5.2 — the consequence is stated IN PEOPLE, beside the button > offers NO signature when the lineage has no assessed count | KEEP (§3 row 1) | — |
| V044 | CaseRoom › §5.6 — only a DRAFT is offered a signature > shows the act on a draft and on a re-touched pending_approval | DELETE | nothing caught (ruling 110) — see §6 |
| V045 | CaseRoom › §5.6 — only a DRAFT is offered a signature > shows NO signature on a notice already in flight or ended | KEEP (§3 row 1) | — |
| V046 | CaseRoom › DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on the button itself | KEEP (§3 row 1) | — |
| V047 | CaseRoom › DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat | KEEP (§3 row 1) | — |
| V048 | CaseRoom › §7.5 — the hold IS the ceremony > refuses to arm without a typed reason | KEEP (§3 row 1) | — |
| V049 | CaseRoom › §7.5 — the hold IS the ceremony > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V050 | CaseRoom › §7.5 — the hold IS the ceremony > a full hold POSTS a reason and NOTHING that names an approver | KEEP (§3 row 1) | — |
| V051 | CaseRoom › §7.5 — the hold IS the ceremony > never signs on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V052 | CaseRoom › §7.5 — the hold IS the ceremony > keeps its SAFETY DURATION and marks itself for reduced motion | KEEP (§3 row 1) | — |
| V053 | CaseRoom › §7.5 — the hold IS the ceremony > shows the server's refusal, quietly, and stays unsigned | KEEP (§3 row 1) | — |
| V054 | CaseRoom › axe — the necessary layer, never the sufficient one > finds no violation on the act panel | KEEP (§5) | AC-7: this surface state's only automated WCAG scan; rule 3: names nothing beyond its title (classifier) |
| V055 | CaseRoom › axe — the necessary layer, never the sufficient one > finds no violation on the case-room | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V056 | CaseRoom › D-078 — the refusal is offered only where the schema accepts it > offers the refusal on pending_approval | KEEP (§3 row 1) | — |
| V057 | CaseRoom › D-078 — the refusal is offered only where the schema accepts it > offers the refusal on a DRAFT — D-081, the state a beat really makes | KEEP (§3 row 1) | — |
| V058 | CaseRoom › D-078 — the refusal is offered only where the schema accepts it > offers NO refusal on any state the schema refuses — approved and after | KEEP (§3 row 1) | — |
| V059 | CaseRoom › D-078 — the refusal is offered only where the schema accepts it > offers the refusal even when the consequence CANNOT be counted | KEEP (§3 row 1) | — |
| V060 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > refuses to arm without a typed reason | KEEP (§3 row 1) | — |
| V061 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > keeps its own reason — the signature's words never become the NO's | KEEP (§3 row 1) | — |
| V062 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V063 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > a full hold POSTS a reason and NOTHING that names a refuser | KEEP (§3 row 1) | — |
| V064 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > never refuses on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V065 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > carries the SAME safety ring and the SAME 900ms clock | KEEP (§3 row 1) | — |
| V066 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > names the human who will refuse, on the button itself | KEEP (§3 row 1) | — |
| V067 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > offers NO refusal at all when no one is at the seat | KEEP (§3 row 1) | — |
| V068 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > CLAIMS NO DELIVERY — the record carries the reason, not the drafter | KEEP (§3 row 1) | — |
| V069 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > shows the server's refusal, quietly, and the notice stays | KEEP (§3 row 1) | — |
| V070 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > gives the second act its OWN ids — one label, one input | KEEP (§3 row 1) | — |
| V071 | CaseRoom › D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > finds no axe violation with BOTH exits on the panel | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V072 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > renders the notice's own body in `.well.draftwell`, in typographic quotes | KEEP (§3 row 1) | — |
| V073 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > shows whatever the WIRE says — nothing in this file is the body | KEEP (§3 row 1) | — |
| V074 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > sits in §5.3's fixed order — kicker → title → draft well → terms | KEEP (§3 row 1) | — |
| V075 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > carries the operator's typed line inside the words it shows | KEEP (§3 row 1) | — |
| V076 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > shows the SERVER's reason, never a blank well, when there are no lawful words | KEEP (§3 row 1) | — |
| V077 | CaseRoom › §5.3 — the draft well shows the words, and composes none of them > FLAGGED, NOT RULED — a SIGNED notice is shown no well at all | KEEP (§3 row 1) | — |
| V078 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V079 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V080 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V081 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V082 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V083 | CaseRoom › W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V084 | ConsoleShell › §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before | KEEP (§3 row 1) | — |
| V085 | ConsoleShell › §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console | KEEP (§3 row 1) | — |
| V086 | ConsoleShell › §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant | KEEP (§3 row 1) | — |
| V087 | ConsoleShell › §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent | KEEP (§3 row 1) | — |
| V088 | ConsoleShell › §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it | KEEP (§3 row 1) | — |
| V089 | ConsoleShell › §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name | KEEP (§3 row 1) | — |
| V090 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V091 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register | KEEP (§3 row 1) | — |
| V092 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason | KEEP (§3 row 1) | — |
| V093 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody | KEEP (§3 row 1) | — |
| V094 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state | KEEP (§3 row 1) | — |
| V095 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY | KEEP (§3 row 1) | — |
| V096 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them | KEEP (§3 row 1) | — |
| V097 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock | KEEP (§3 row 1) | — |
| V098 | ConsoleShell › §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank | KEEP (§3 row 1) | — |
| V099 | ConsoleShell › axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V100 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted | KEEP (§3 row 1) | — |
| V101 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen | KEEP (§3 row 1) | — |
| V102 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason | KEEP (§3 row 1) | — |
| V103 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V104 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower | KEEP (§3 row 1) | — |
| V105 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V106 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion | KEEP (§3 row 1) | — |
| V107 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself | KEEP (§3 row 1) | — |
| V108 | ConsoleShell › §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat | KEEP (§3 row 1) | — |
| V109 | ConsoleShell › §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register | KEEP (§3 row 1) | — |
| V110 | ConsoleShell › §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own | KEEP (§3 row 1) | — |
| V111 | ConsoleShell › §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there | KEEP (§3 row 1) | — |
| V112 | ConsoleShell › §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer | KEEP (§3 row 1) | — |
| V113 | ConsoleShell › §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS | KEEP (§3 row 1) | — |
| V114 | ConsoleShell › axe — the freeze switch > finds no violation on the throw face | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V115 | ConsoleShell › W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V116 | ConsoleShell › W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V117 | Dispatch › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V118 | Dispatch › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure with the bold LEAD and the server sentence | KEEP (§3 row 1) | — |
| V119 | Dispatch › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than sitting blank | KEEP (§3 row 1) | — |
| V120 | Dispatch › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing half the contract (pages without assignments) | KEEP (§3 row 1) | — |
| V121 | Dispatch › §7.3 — a FAILED read is an amber admission, NEVER the calm > 401 admits the SEAT is needed, never the calm and never blank | KEEP (§3 row 1) | — |
| V122 | Dispatch › §7.1 — the calm speaks only on a wholly empty success > renders the calm sentence when BOTH lists are empty | KEEP (§3 row 1) | — |
| V123 | Dispatch › §7.1 — the calm speaks only on a wholly empty success > one open assignment forbids the calm even with zero pages | KEEP (§3 row 1) | — |
| V124 | Dispatch › the lane, drawn whole in the ceremony's grammar > renders both organs from the full contract — the page's subject in the mono voice, its card, its contact; the assignment's card and seat | KEEP (§3 row 1) | — |
| V125 | Dispatch › the lane, drawn whole in the ceremony's grammar > marks a STALE page loud — and ordinary rows stay quiet | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V126 | Dispatch › DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat — on all three | KEEP (§3 row 1) | — |
| V127 | Dispatch › DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on each button itself | KEEP (§3 row 1) | — |
| V128 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the page row POSTS to the page's own path with an EMPTY body naming nobody | KEEP (§3 row 1) | — |
| V129 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the assignment row POSTS to the assignment's own path — offered only to the assignee's OWN seat | KEEP (§3 row 1) | — |
| V130 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > a seat that is NOT the assignee gets the ON-BEHALF ceremony, never the plain ack — the lead clause still names whose act an ack is | KEEP (§3 row 1) | — |
| V131 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > the on-behalf hold arms only on a visible reason, POSTS it to its own path, and names nobody in the body | KEEP (§3 row 1) | — |
| V132 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > the REASSIGN act renders on the row, arms on all three facts, and POSTS exactly them to its own path | KEEP (§3 row 1) | — |
| V133 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > the assign form refuses to arm until all three facts are typed, then POSTS exactly them | KEEP (§3 row 1) | — |
| V134 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > the ack clock MOUNTS at the ratified default and RETURNS to it after a successful assign | KEEP (§3 row 1) | — |
| V135 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V136 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > never commits on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V137 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > keeps its SAFETY DURATION and marks itself for reduced motion | KEEP (§3 row 1) | — |
| V138 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > re-READS after an act — the lane is the record's answer | KEEP (§3 row 1) | — |
| V139 | Dispatch › §7.5 — the hold IS the ceremony, on every act of this lane > shows the server's refusal quietly and leaves the row STANDING | KEEP (§3 row 1) | — |
| V140 | Dispatch › axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed | KEEP (§5) | AC-7: this surface state's only automated WCAG scan; advisory: every σ that reddens it also reddens render-root V008 |
| V141 | Dispatch › W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V142 | Dispatch › W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V143 | Escalations › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V144 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > flags the high-need row with the amber attention register | KEEP (§3 row 1) | — |
| V145 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > does NOT flag an ordinary unreached row — loud is EARNED | KEEP (§3 row 1) | — |
| V146 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NAMES the person — the §11-A26 departure, the machine voice | KEEP (§3 row 1) | — |
| V147 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NEVER takes the alarm register — a person unreached is not breakage | KEEP (§3 row 1) | — |
| V148 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > carries the reason in words (DON'T 5) and the notice context | KEEP (§3 row 1) | — |
| V149 | Escalations › the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > speaks the THIRD reason in HIS words — the bare token is gone (A35) | KEEP (§3 row 1) | — |
| V150 | Escalations › §7.1 — no one unreached is the calm best-state > renders a calm sentence, no card, no alarm | KEEP (§3 row 1) | — |
| V151 | Escalations › §7.3 — a FAILED read is an amber admission, never the calm > admits the failure and does NOT show "no one unreached" | KEEP (§3 row 1) | — |
| V152 | Escalations › §7.3 — a FAILED read is an amber admission, never the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank | KEEP (§3 row 1) | — |
| V153 | Escalations › §7.3 — a FAILED read is an amber admission, never the calm > R3 — a 401 admits the SEAT is needed, never the calm and never blank | KEEP (§3 row 1) | — |
| V154 | Escalations › F4 — opened_at renders the ELAPSED AGE, never a wall clock > renders a days-old task as its age ("3d"), not a HH:MM time | KEEP (§3 row 1) | — |
| V155 | Escalations › DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will close it, on the button itself | KEEP (§3 row 1) | — |
| V156 | Escalations › DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat | KEEP (§3 row 1) | — |
| V157 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > refuses to arm without a typed reason | KEEP (§3 row 1) | — |
| V158 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V159 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > a full hold POSTS a reason and NOTHING that names a resolver | KEEP (§3 row 1) | — |
| V160 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > never closes on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V161 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > keeps its SAFETY DURATION and marks itself for reduced motion | KEEP (§3 row 1) | — |
| V162 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > re-READS after a close — the queue is the record's answer | KEEP (§3 row 1) | — |
| V163 | Escalations › §7.5 — the hold IS the ceremony, on the last inch too > shows the server's refusal quietly and leaves the person STANDING | KEEP (§3 row 1) | — |
| V164 | Escalations › axe — the necessary layer, never the sufficient one > finds no violation on the act on a queue row | KEEP (§5) | AC-7: this surface state's only automated WCAG scan; rule 3: names nothing beyond its title (classifier) |
| V165 | Escalations › axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V166 | Escalations › W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V167 | Escalations › W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V168 | Escalations › W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V169 | Escalations › W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V170 | Holds › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V171 | Holds › §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > speaks the calm only when all four clauses are clear | KEEP (§3 row 1) | — |
| V172 | Holds › §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a FAILED read is an amber admission and never the calm | KEEP (§3 row 1) | — |
| V173 | Holds › §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > the gated read's ORDINARY 401 rides the amber branch, and the sentence says what to do | KEEP (§3 row 1) | — |
| V174 | Holds › §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a 200 that is NOT the contract is admitted, never read as calm | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root V213 |
| V175 | Holds › the four clauses, each named as its own standing card > renders every hold from the full contract | KEEP (§3 row 1) | — |
| V176 | Holds › the four clauses, each named as its own standing card > THE OVERLAY IS A HOLD ONLY WHEN THE READ SAYS SO — this surface keeps no copy of OVERLAY_LIVE | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V177 | Holds › the four clauses, each named as its own standing card > an ENGAGED overlay says why there is no act, and offers none | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V178 | Holds › the four clauses, each named as its own standing card > an APPROVED notice says which act owns it, and offers none | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V179 | Holds › the four clauses, each named as its own standing card > the live notice row says its DISPATCH is live — never that a person is reading it | KEEP (§3 row 1) | — |
| V180 | Holds › the four clauses, each named as its own standing card > an audience whose slot carries a LIVE NOTICE offers NO discharge and points at the resolve | KEEP (§3 row 1) | — |
| V181 | Holds › the four clauses, each named as its own standing card > the audience row is PER-SLOT — a live notice on one slot says nothing about another | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V182 | Holds › the four clauses, each named as its own standing card > the clock act PROMISES NOTHING about the card closing | KEEP (§3 row 1) | — |
| V183 | Holds › the four clauses, each named as its own standing card > an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears | KEEP (§3 row 1) | — |
| V184 | Holds › DON'T 11 — asking is free; acting signs your name > offers no ceremony at all when nobody is at the seat | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V185 | Holds › DON'T 11 — asking is free; acting signs your name > names the human who will sign, on each button itself | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V186 | Holds › §7.5 — the hold IS the ceremony, on all four acts > a full hold on "confirm the handoff" POSTS to its own path with the reason and NOBODY'S NAME | KEEP (§3 row 1) | — |
| V187 | Holds › §7.5 — the hold IS the ceremony, on all four acts > a full hold on "discharge the obligation" POSTS to its own path with the reason and NOBODY'S NAME | KEEP (§3 row 1) | — |
| V188 | Holds › §7.5 — the hold IS the ceremony, on all four acts > a full hold on "resolve the notice" POSTS to its own path with the reason and NOBODY'S NAME | KEEP (§3 row 1) | — |
| V189 | Holds › §7.5 — the hold IS the ceremony, on all four acts > a full hold on "answer the clock" POSTS to its own path with the reason and NOBODY'S NAME | KEEP (§3 row 1) | — |
| V190 | Holds › §7.5 — the hold IS the ceremony, on all four acts > the reason travels AS TYPED — never a cleaned copy | KEEP (§3 row 1) | — |
| V191 | Holds › §7.5 — the hold IS the ceremony, on all four acts > a button with NO VISIBLE reason never arms — a ZWSP is not a reason | KEEP (§3 row 1) | — |
| V192 | Holds › §7.5 — the hold IS the ceremony, on all four acts > an EARLY RELEASE commits nothing | KEEP (§3 row 1) | — |
| V193 | Holds › §7.5 — the hold IS the ceremony, on all four acts > ENTER never commits — only a pointer-hold or a Space-hold does | KEEP (§3 row 1) | — |
| V194 | Holds › §7.5 — the hold IS the ceremony, on all four acts > the ring is EXEMPT from reduced motion — deliberation is not decoration | KEEP (§3 row 1) | — |
| V195 | Holds › §7.3 — a refused act shows the SERVER's sentence and the hold STAYS > renders the refusal whole and leaves the row standing | KEEP (§3 row 1) | — |
| V196 | Holds › axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V197 | Holds › W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V198 | Holds › W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V199 | Ledger › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V200 | Ledger › §5.7 — the header states the chain's condition > shows entries AND breaks, in the seal register, when clean | KEEP (§3 row 1) | — |
| V201 | Ledger › §5.7 — the header states the chain's condition > names WHAT IT DID NOT CHECK, so "verified" is not a soft claim | KEEP (§3 row 1) | — |
| V202 | Ledger › §2.3 — alarm-red is truth-of-breakage, and here it is true > renders a BREAK as breakage, and REFUSES the sealed mark | KEEP (§3 row 1) | — |
| V203 | Ledger › §5.7 — every entry is attributed, in the voice its kind earns > reads a human's act as `act of` and a machine's as `by` | KEEP (§3 row 1) | — |
| V204 | Ledger › §5.7 — every entry is attributed, in the voice its kind earns > carries the seal chip with the event id and its sealed time | KEEP (§3 row 1) | — |
| V205 | Ledger › §5.7 — every entry is attributed, in the voice its kind earns > renders a literal HE HAS NOT RULED ON as the machine wrote it, in mono | KEEP (§3 row 1) | — |
| V206 | Ledger › §5.7 — every entry is attributed, in the voice its kind earns > renders a RATIFIED headline in his words, and drops the machine voice | KEEP (§3 row 1) | — |
| V207 | Ledger › §5.7 — every entry is attributed, in the voice its kind earns > renders HIS SENTENCE where he drew one, and drops the machine voice | KEEP (§3 row 1) | — |
| V208 | Ledger › §7.3 — a refusal is quiet, and it carries its reason > shows the API’s FLAT refusal without narrowing it | KEEP (§3 row 1) | — |
| V209 | Ledger › §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank | KEEP (§3 row 1) | — |
| V210 | Ledger › §5.7 — the export is the one act that is only asking > points at the export route and downloads a file | KEEP (§3 row 1) | — |
| V211 | Ledger › §5.7 — the export is the one act that is only asking > WITHHOLDS the link with a reason when nobody is signed in | KEEP (§3 row 1) | — |
| V212 | Ledger › the shell mounts it, and only when a card was asked for > renders no ledger on a bare /console | KEEP (§3 row 1) | — |
| V213 | Ledger › the shell mounts it, and only when a card was asked for > renders it when `?card=` names one | KEEP (§3 row 1) | — |
| V214 | Ledger › axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V215 | Ledger › §5.7 — the VOICE moves with the answer, in the cascade > an UNMAPPED headline really renders mono, not merely asks to | KEEP (§3 row 1) | — |
| V216 | Ledger › §5.7 — the VOICE moves with the answer, in the cascade > a MAPPED headline really renders Switzer — the law's other half | KEEP (§3 row 1) | — |
| V217 | Ledger › the lexicon answers only what it holds > does not walk Object.prototype for a key the map never had | KEEP (§3 row 1) | — |
| V218 | Ledger › W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V219 | Ledger › W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V220 | Quarantine › §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight | KEEP (§3 row 1) | — |
| V221 | Quarantine › THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders the reason VERBATIM in the mono slot — never re-worded | KEEP (§3 row 1) | — |
| V222 | Quarantine › THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders an UNKNOWN reason exactly as well — the domain is unbounded | KEEP (§3 row 1) | — |
| V223 | Quarantine › a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > flags the tripwire-lane row with the amber classification | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V224 | Quarantine › a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > does NOT flag an ordinary destroyed row — loud is EARNED | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V225 | Quarantine › a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > NEVER takes the alarm register — §2.3 reserves it for breakage | KEEP (§3 row 1) | — |
| V226 | Quarantine › a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > shows the payload's CLAIMS as claims, and SAYS a missing one | KEEP (§3 row 1) | — |
| V227 | Quarantine › a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > renders the destruction as an ELAPSED AGE, never a wall clock | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V228 | Quarantine › §7.1 — an empty dead-letter is the calm best-state > renders a calm sentence, no card, no alarm | KEEP (§3 row 1) | — |
| V229 | Quarantine › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say the machine destroyed nothing | KEEP (§3 row 1) | — |
| V230 | Quarantine › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank | KEEP (§3 row 1) | — |
| V231 | Quarantine › §7.3 — a FAILED read is an amber admission, NEVER the calm > a 401 admits the SEAT is needed, never the calm and never blank | KEEP (§3 row 1) | — |
| V232 | Quarantine › DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will be recorded, on the button itself | KEEP (§3 row 1) | — |
| V233 | Quarantine › DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat | KEEP (§3 row 1) | — |
| V234 | Quarantine › DON'T 11 / §5.9 — asking is free; acting signs your name > shows a row the act REFUSES, and offers no button on it | KEEP (§3 row 1) | — |
| V235 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > refuses to arm without a typed reason | KEEP (§3 row 1) | — |
| V236 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > commits NOTHING on an early release | KEEP (§3 row 1) | — |
| V237 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > a full hold POSTS a reason and NOTHING that names an operator | KEEP (§3 row 1) | — |
| V238 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > never commits on Enter — pointer-hold or Space-hold only | KEEP (§3 row 1) | — |
| V239 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > keeps its SAFETY DURATION and marks itself for reduced motion | KEEP (§3 row 1) | — |
| V240 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > re-READS after the act — the list is the record's answer | KEEP (§3 row 1) | — |
| V241 | Quarantine › §7.5 — the hold IS the ceremony, on this queue row too > shows the server's refusal quietly and leaves the row STANDING | KEEP (§3 row 1) | — |
| V242 | Quarantine › OVERFLOWED is not smoothed into success (§5.6a, one law over) > says the report went back into the QUEUE, not onto the desk | KEEP (§3 row 1) | — |
| V243 | Quarantine › OVERFLOWED is not smoothed into success (§5.6a, one law over) > says NOTHING of the kind when the report ADMITTED | KEEP (§3 row 1) | — |
| V244 | Quarantine › axe — the necessary layer, never the sufficient one > finds no violation on the act on a destroyed row | KEEP (§5) | AC-7: this surface state's only automated WCAG scan; rule 3: names nothing beyond its title (classifier) |
| V245 | Quarantine › axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V246 | Quarantine › W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V247 | Quarantine › W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V248 | Quarantine › W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V249 | Quarantine › W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V250 | Storm › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say "no cards waiting" | KEEP (§3 row 1) | — |
| V251 | Storm › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than a blank storm | KEEP (§3 row 1) | — |
| V252 | Storm › §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing the contract (rows without total/backlog) | KEEP (§3 row 1) | — |
| V253 | Storm › §7.3 — a FAILED read is an amber admission, NEVER the calm > LOADING IS NOTHING (§7.2, DON'T 10) — never a spinner sentence | KEEP (§3 row 1) | — |
| V254 | Storm › the queue, drawn whole in the ceremony's grammar > keeps the SERVED order (the ascending-rank re-sort would flip it) | KEEP (§3 row 1) | — |
| V255 | Storm › the queue, drawn whole in the ceremony's grammar > renders the three content states as DIFFERENT FACTS — and the member's own act outranks the shield | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V256 | Storm › the queue, drawn whole in the ceremony's grammar > says WHY the floor lifted a card (the warn kicker), the holds, and the pattern count | KEEP (§3 row 1) | — |
| V257 | Storm › the queue, drawn whole in the ceremony's grammar > the BANNER rides verbatim and the BRIEF tells the whole arithmetic — shown, total, and the backlog behind the page | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V258 | Storm › the queue, drawn whole in the ceremony's grammar > a non-empty BACKLOG forbids the calm even with zero rows | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V259 | Storm › the queue, drawn whole in the ceremony's grammar > the TRUE calm: only a successful, WHOLLY empty read says it | KEEP (§3 row 1) | rule 3: names nothing beyond its title (classifier) |
| V260 | Storm › the queue, drawn whole in the ceremony's grammar > has no serious axe violations | KEEP (§5) | AC-7: this surface state's only automated WCAG scan |
| V261 | Storm › W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a LIST detail earns the existing fallback | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V262 | Storm › W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a STRING detail is still the server's own words | KEEP (§3 row 1) | W-1 leg (door 4480) |
| V263 | reason › hasVisibleCharacter — the shared gate > refuses zero-width space U+200B | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V264 | reason › hasVisibleCharacter — the shared gate > refuses zero-width joiner U+200D | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V265 | reason › hasVisibleCharacter — the shared gate > refuses byte-order mark U+FEFF | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V266 | reason › hasVisibleCharacter — the shared gate > refuses ideographic space U+3000 | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root freeze legs V102, V103, V104, V109, V110, V112, V113, V115, V116; inventory carve not confirmed (§4) |
| V267 | reason › hasVisibleCharacter — the shared gate > refuses two ASCII spaces | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |
| V268 | reason › hasVisibleCharacter — the shared gate > refuses mixed invisibles | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V269 | reason › hasVisibleCharacter — the shared gate > refuses empty | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |
| V270 | reason › hasVisibleCharacter — the shared gate > passes a real reason | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |
| V271 | reason › hasVisibleCharacter — the shared gate > passes a real reason carrying an invisible, and never edits it | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |
| V272 | reason › hasVisibleCharacter — the shared gate > pins what the old spelling would have done | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V273 | reason › the button cannot arm on a reason nobody can see > stays disabled for zero-width space U+200B | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V274 | reason › the button cannot arm on a reason nobody can see > stays disabled for zero-width joiner U+200D | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V275 | reason › the button cannot arm on a reason nobody can see > stays disabled for byte-order mark U+FEFF | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V276 | reason › the button cannot arm on a reason nobody can see > stays disabled for ideographic space U+3000 | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V277 | reason › the button cannot arm on a reason nobody can see > stays disabled for two ASCII spaces | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V278 | reason › the button cannot arm on a reason nobody can see > stays disabled for mixed invisibles | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V279 | reason › the button cannot arm on a reason nobody can see > stays disabled for empty | KEEP (§3 row 1) | inventory carve not confirmed (§4) |
| V280 | reason › the button cannot arm on a reason nobody can see > arms for a real reason — the cure shut no lawful door | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |
| V281 | reason › the button cannot arm on a reason nobody can see > arms for a real reason carrying an invisible | KEEP (§3 row 1) | advisory: every σ that reddens it also reddens render-root the same freeze legs; inventory carve not confirmed (§4) |

**The five guards (62 at my tip).**

| ID | test | disposition | basis / σ known (from context) to redden it |
|---|---|---|---|
| P01 | `test_console_design.ConsoleContrastLedgerTest.test_both_themes_actually_redeclare_tokens` | KEEP (§5) | AC-7 contrast (new carve); σ: css-light-scope-c |
| P02 | `test_console_design.ConsoleContrastLedgerTest.test_every_declared_pair_meets_its_floor` | KEEP (§5) | AC-7 contrast (new carve); σ: css-warn-contrast-c, css-light-onaccsoft-c |
| P03 | `test_console_design.ConsoleContrastLedgerTest.test_every_light_pair_is_mirrored_in_dark` | KEEP (§5) | AC-7 contrast (new carve); σ: css-pair-drop-d |
| P04 | `test_console_design.ConsoleContrastLedgerTest.test_the_THREE_CURED_defects_are_still_CATCHABLE` | KEEP (§5) | AC-7 contrast (new carve); σ: css-light-onaccsoft-c |
| P05 | `test_console_design.ConsoleContrastLedgerTest.test_the_TIGHTEST_translucent_pair_is_pinned_to_its_VALUE` | KEEP (§5) | AC-7 contrast (new carve); σ: css-tightest-c, css-light-scope-c |
| P06 | `test_console_design.ConsoleContrastLedgerTest.test_the_ledger_is_wired_at_all` | KEEP (§5) | AC-7 contrast (new carve); σ: css-pair-drop-d |
| P07 | `test_console_design.ConsoleTokenDisciplineTest.test_ACT_PANELS_names_only_files_the_console_HAS` | KEEP (§3 row 1) | σ: file-quarantine-delete-d (only) |
| P08 | `test_console_design.ConsoleTokenDisciplineTest.test_NO_DECLARED_PANEL_HAS_STOPPED_MATCHING_THE_MARKER` | KEEP (§3 row 1) | σ: q-usestate-paren-c, file-quarantine-delete-d |
| P09 | `test_console_design.ConsoleTokenDisciplineTest.test_NO_PANEL_COLLECTS_A_TYPED_REASON_WITHOUT_BEING_DECLARED` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P10 | `test_console_design.ConsoleTokenDisciplineTest.test_a_console_COMPONENT_never_carries_an_inline_style` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P11 | `test_console_design.ConsoleTokenDisciplineTest.test_colour_literals_live_ONLY_in_the_token_sheet` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P12 | `test_console_design.ConsoleTokenDisciplineTest.test_every_font_size_comes_from_the_closed_ladder` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P13 | `test_console_design.ConsoleTokenDisciplineTest.test_font_family_is_only_ever_one_of_the_two_voices` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P14 | `test_console_design.ConsoleTokenDisciplineTest.test_no_console_act_commits_on_an_INLINED_setTimeout_literal` | KEEP (§3 row 1) | σ: the seven `*-settimeout-literal-c` |
| P15 | `test_console_design.ConsoleTokenDisciplineTest.test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws` | KEEP (§3 row 1) | σ: every `*-hold-c` (HOLD_MS/FREEZE_HOLD_MS) |
| P16 | `test_console_design.ConsoleTokenDisciplineTest.test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE` | KEEP (§3 row 1) | σ: q-reason-mono-c, q-reason-lexicon-c |
| P17 | `test_console_design.ConsoleTokenDisciplineTest.test_the_UNREACHED_row_is_amber_attention_NEVER_alarm` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P18 | `test_console_design.ConsoleTokenDisciplineTest.test_the_font_guards_CATCH_the_three_sneaks_they_now_claim_to` | DELETE | nothing caught (ruling 110) — see §6 |
| P19 | `test_console_design.ConsoleTokenDisciplineTest.test_the_literal_guard_CATCHES_every_form_it_claims_to` | DELETE | nothing caught (ruling 110) — see §6 |
| P20 | `test_console_design.ConsoleTokenDisciplineTest.test_the_two_SAFETY_durations_survive_REDUCED_MOTION` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P21 | `test_console_lexicon.TheLexiconIsTotal.test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites` | KEEP (§3 row 1) | σ: design-candidate-l331-c (only) |
| P22 | `test_console_lexicon.TheLexiconIsTotal.test_the_DELIBERATELY_RAW_set_is_PINNED_to_these_three` | DELETE | nothing caught (ruling 110) — see §6 |
| P23 | `test_console_lexicon.TheLexiconIsTotal.test_the_DELIBERATELY_RAW_words_are_real_and_are_NOT_in_the_map` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P24 | `test_console_lexicon.TheLexiconIsTotal.test_the_RULED_RAW_set_is_PINNED_to_these_two` | DELETE | nothing caught (ruling 110) — see §6 |
| P25 | `test_console_lexicon.TheLexiconIsTotal.test_the_RULED_RAW_words_are_real_and_are_NOT_in_the_map` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P26 | `test_console_lexicon.TheLexiconIsTotal.test_the_derivation_SEES_every_shape_a_migration_may_seed` | UNDECIDED | C(T) is db/migrations + in-memory probes — see §5 |
| P27 | `test_console_lexicon.TheLexiconIsTotal.test_the_map_is_TOTAL_over_every_registry_a_surface_reads` | KEEP (§3 row 1) | σ: lex-data-dropkey-d |
| P28 | `test_console_lexicon.TheMapIsTheOnlyHome.test_no_surface_composes_prose_where_the_map_answers_null` | KEEP (§3 row 1) | σ: cr-kicker-state-d, cr-chan-d, e-why-d, cr-delivery-fallback-c, … |
| P29 | `test_console_lexicon.TheMapIsTheOnlyHome.test_no_surface_renders_a_CHANNEL_without_asking_the_map` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P30 | `test_console_lexicon.TheRegisterAgreesWithTheMap.test_A20_carries_the_DERIVED_counts_and_not_last_months` | KEEP (§3 row 1) | σ: lex-data-null-c, lex-data-dropkey-d |
| P31 | `test_console_lexicon.TheRegisterAgreesWithTheMap.test_A35_carries_exactly_the_unmapped_words` | KEEP (§3 row 1) | σ: lex-data-null-c, lex-data-dropkey-d |
| P32 | `test_console_lexicon.TheRegisterAgreesWithTheMap.test_every_RATIFIED_sentence_is_recorded_in_the_register` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P33 | `test_console_lexicon.TheSentencesAreHis.test_every_cited_line_really_carries_those_words` | KEEP (§3 row 1) | σ: lex-data-null-c |
| P34 | `test_console_lexicon.TheSentencesAreHis.test_every_sentence_cites_a_drawing_line_or_declares_itself_mine` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P35 | `test_console_lexicon.TheSentencesAreHis.test_the_DRAWN_sentences_are_HIS_EXACT_WORDS_and_no_other` | KEEP (§3 row 1) | σ: lex-data-null-c |
| P36 | `test_console_lexicon.TheSentencesAreHis.test_the_authority_check_REFUSES_a_fragment_of_the_cited_line` | DELETE | nothing caught (ruling 110) — see §6 |
| P37 | `test_console_lexicon.TheSentencesAreHis.test_the_sentences_that_are_NOT_his_are_named_as_such` | KEEP (§3 row 1) | σ: lex-data-buildauthored-c |
| P38 | `test_console_panel_sentences.TheAuthoritiesAreREAD.test_every_L_cite_is_REALLY_ON_that_line_of_the_drawing` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P39 | `test_console_panel_sentences.TheAuthoritiesAreREAD.test_every_RATIFIED_cite_is_RECORDED_IN_HIS_REGISTER` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P40 | `test_console_panel_sentences.TheCitesHaveAShapeAndNothingElse.test_every_marker_carries_a_cite_of_ONE_OF_TWO_SHAPES` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P41 | `test_console_panel_sentences.TheRatifiedSentencesAreReallyThere.test_every_marker_SITS_AT_the_sentence_it_cites` | KEEP (§3 row 1) | σ: cr-triad-unsigned-d, cr-delivery-heldmark-a, … |
| P42 | `test_console_panel_sentences.TheRatifiedSentencesAreReallyThere.test_every_ratified_sentence_carries_ITS_MARKER_in_that_file` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P43 | `test_console_panel_sentences.TheRatifiedSentencesAreReallyThere.test_every_ratified_sentence_is_IN_ITS_FILE` | KEEP (§3 row 1) | σ: cr-triad-unsigned-d, … |
| P44 | `test_console_panel_sentences.TheRatifiedSentencesAreReallyThere.test_no_marker_names_a_sentence_THIS_TABLE_NEVER_HEARD_OF` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P45 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW` | KEEP (§3 row 1) | σ: new-surface-appeals-c |
| P46 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` | KEEP (§3 row 1) | σ: new-surface-appeals-c, cm-loading-c, cs-sandbox-c, … |
| P47 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ` | DELETE | nothing caught (ruling 110) — see §6 |
| P48 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED` | DELETE | nothing caught (ruling 110) — see §6 |
| P49 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_a_THIRD_AUTHORITY_HIDING_BEHIND_A_STAR_is_READ` | DELETE | nothing caught (ruling 110) — see §6 |
| P50 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_every_UNRULED_SURFACE_carries_its_REASON` | DELETE | nothing caught (ruling 110) — see §6 |
| P51 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_the_SCAN_would_SEE_a_sentence_in_an_ARROW_COMPONENT` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P52 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_the_SCAN_would_SEE_a_sentence_nobody_ratified` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P53 | `test_console_panel_sentences.TheRuledSurfacesHaveNoOTHERSentences.test_the_SCAN_would_SEE_a_sentence_planted_in_a_JSX_ATTRIBUTE` | DELETE | nothing caught (ruling 110) — see §6 |
| P54 | `test_member_surface_floor.MemberSurfaceFloorTest.test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line` | KEEP (§3 row 1) | reddened by ≥ 1 σ (ids in the lost scratch) |
| P55 | `test_member_surface_floor.MemberSurfaceFloorTest.test_the_ROOT_ROUTE_itself_renders_the_standing_line` | KEEP (§3 row 1) | σ: router-root-line-d |
| P56 | `test_member_surface_floor.MemberSurfaceFloorTest.test_the_router_covers_the_UNMATCHED_and_CRASHED_paths` | KEEP (§3 row 1) | σ: router-stranded-line-d, router-default404-d, router-root404-d |
| P57 | `test_member_surface_floor.MemberSurfaceFloorTest.test_the_safety_line_component_exists_and_carries_911` | KEEP (§3 row 1) | σ: safety-number-c, safety-911-c |
| P58 | `test_member_surface_floor.MemberSurfaceFloorTest.test_this_guard_DISCLOSES_its_own_limit` | DELETE | nothing caught (ruling 110) — see §6 |
| P59 | `test_readability_floor.ReadabilityFloorTest.test_BOTH_surfaces_meet_AC7s_READING_GRADE_floor` | KEEP (§5) | AC-7 readability; σ: report-fk-dense-c |
| P60 | `test_readability_floor.ReadabilityFloorTest.test_BOTH_surfaces_meet_AC7s_SENTENCE_LENGTH_floor` | KEEP (§5) | AC-7 readability; no σ reddened it (carved regardless) |
| P61 | `test_readability_floor.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor` | KEEP (§5) | AC-7 readability; σ: report-3rd-long-c, report-cure-long-c, report-fk-dense-c |
| P62 | `test_readability_floor.ReadabilityFloorTest.test_this_guard_can_actually_SEE_the_copy_on_BOTH_surfaces` | KEEP (§5) | AC-7 readability; no σ reddened it (carved regardless) |

### 2d. What the tables say, counted

Definitions: a test is *reddened* when at least one σ turned it red while its file loaded (load-red excluded); *sole witness* of a σ = the only test on main (the ten vitest files, the five guards, `O1`–`O5`) that went red on that σ. Counts over the 281 vitest tests and the 62 guard tests at my tip, as computed before the loss.

- **Vitest (281):** 277 reddened by at least one σ; 4 by none (V006, V013, V014, V044). Dispositions: **KEEP 278** (253 by §3 row 1; 25 by §5, AC-7), **DELETE 1** (V044, nothing caught), **UNDECIDED 2** (V013, V014). **135** vitest tests are the sole witness of at least one σ.
- **The five guards (62):** 48 reddened; 14 by none (P18, P19, P22, P24, P26, P36, P47, P48, P49, P50, P53, P58, P60, P62). Dispositions: **KEEP 50** (40 by §3 row 1; 10 by §5 — P59–P62 readability, P01–P06 contrast), **DELETE 11** (nothing caught), **UNDECIDED 1** (P26). **16** guard tests are the sole witness of at least one σ.
- **σ (432):** 252 reddened only vitest tests; 49 only guard/other tests; 77 both; **54 reddened nothing on main** (2 of those 54 — `d-post-typeof-a`, `h-post-typeof-a` — are caught by W-1b's guard, now on main; §2e). No σ reddened any E\* test (§2a).
- **The render-root reading (advisory):** only **9** tests are subsumed, on every σ that reddens them, by a render-root test: V140 (Dispatch axe — carved, AC-7), V174 (Holds "a 200 that is NOT the contract…", subsumed by V213 only because a contract-less body throws inside `Holds` and the console route's error page replaces the console — the failure dump showed the root banner and no `.ledgrid`), and seven `reason.test.tsx` legs (V266, V267, V269, V270, V271, V280, V281), each subsumed by the freeze-switch legs of `ConsoleShell.test.tsx` because every σ of `hasVisibleCharacter` I ran also arms or disarms the freeze button. **Even if the render-root tests were admitted to E\*, the batch this would open is at most these 8 non-carved tests**, and I do not recommend it: the `reason.test.tsx` predicate legs name the exact code points of a driven defect (`reason.test.tsx:1-15`), which the freeze legs never name.
- **Rule 3 (advisory, never a deletion by itself).** Each vitest test's own block, the comment above it and its `describe` header were read by a classifier (`S/rule3.py`, lost) and classed by the failure mode the text names: **door/defect 84** (a door finding, a driven sabotage or a cured defect is named — including all 24 W-1 legs, which door 4480 names by count, `w1-refusal-readers-DOOR-4480.md` §3 "All 24 … legs are green"), **ruling 61** (a founder ruling, council or `A4x-RAT` sitting), **law 115** (a DESIGN.md clause, a DON'T, an AC floor), **none 21** (V005, V007, V008, V009, V054, V125, V164, V176, V177, V178, V181, V184, V185, V223, V224, V227, V244, V255, V257, V258, V259 — the classifier found nothing written beyond the title; V184/V185 sit under a `DON'T 11` header the regex missed because the source escapes its apostrophe, so the true "none" count is at most 19). Of the doors under `…/scratchpad/doors/`, only 4480 (W-1) and 4514 (W-1b) name vitest tests; the U2g (4472) and N2b (4457) doors name none (`grep -n '\.test\.tsx'` → nothing). Door 4514's A7 ("No committed test drives ReportPage's non-OK path") is confirmed by σ `report-submit-ok-b` and `report-failed-d`, which redden nothing. **"Written before the code" is not established** for any test: the test and the code it witnesses were read at one tree, not through their history. Per-test rule-3 classes other than the 21 and the 24 W-1 legs: (in the lost scratch; not re-derived).

### 2e. W-1b's two tests (landed on main as `90d1591e` during the run)

Run on every σ from the byte-identical branch file:

| test (on current main) | σ that redden it | disposition |
|---|---|---|
| `test_console_lexicon::NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule` | 30 (every `*-typeof-a` and `*-narrow-c` σ, `cs-signin-detail-c`, and the file removal); **sole witness** of `d-post-typeof-a` and `h-post-typeof-a` — the two `post()` helpers' typeof rule, which no vitest test reaches (no W-1 leg drives a Dispatch or Holds *act* with a list `detail`) | **KEEP (§3 row 1)** |
| `test_console_lexicon::NoReaderRendersARawDetail.test_the_scan_reads_code_not_comments_or_strings` | 0 — it plants its probes in memory (a can-it-fail control of the scanner, inventory §7c-2) | **DELETE (nothing caught; ruling 110)** — see the flag in §6 |

The 24 W-1 vitest legs remain KEEP by the letter; W-1b's guard now reddens on the same σ as each LIST leg, but it is not E\*.

## 3. Unwitnessed functions

**Wholly unwitnessed — every σ given the function reddened nothing on main** (six of the 74):

| function | σ tried (all green everywhere) | what that means |
|---|---|---|
| `age` `web/src/console/Dispatch.tsx:115` | `d-age-c` (hours lose their unit) | no test asserts a page's or assignment's elapsed age (`d-pr-age-d`, the raw ISO string rendered instead, is also green) |
| `clock` `web/src/console/CaseRoom.tsx:109` | `cr-clock-c` (ISO instead of HH:MM), `cr-clock-null-c` (`None` for a missing time) | the triad's approval time and the confession's sealed time are never asserted; "never says None" is witnessed only for `expiry` |
| `clock` `web/src/console/Ledger.tsx:84` | `l-clock-c` (seconds dropped) | the seal chip's time is asserted only to contain "sealed" |
| `age` `web/src/console/Holds.tsx:140` | `h-age-c` | a task's `open` age is not asserted |
| `age` `web/src/console/Storm.tsx:94` | `s-age-c` (`s-row-age-d`, raw ISO, also green) | a queue row's age is not asserted |
| `Deflection` `web/src/ReportPage.tsx:141` | `deflection-seal-d` (the `deflection-rendered` POST never fires), `deflection-queued-a` (queued and admitted copy swapped) | **no test renders the emergency deflection screen at all.** Its effect — the member surface's half of the deflection seal (`POST /api/reports/{id}/deflection-rendered`) — is AC-4's "seal the deflection" leg on the client side; the server half is witnessed in `test_api` (E\*), the client half by nothing |

`web/src/main.tsx` (the mount, 11 lines) holds none of the 74 and is imported by no test (inventory §2b); a σ there is unwitnessed by construction, so none was run.

**Partly unwitnessed — the function is witnessed, but a named behaviour of it is not** (the σ below reddened nothing on main; the full list is the right-hand column of §2b). Grouped by what goes unseen:

- **The console's composition.** `ConsoleShell` can lose `<Escalations/>`, `<Quarantine/>`, `<Storm/>` or `<Holds/>`, or hand `seat={null}` to Escalations or Dispatch, and nothing reddens (`cs-escalations-d`, `cs-quarantine-d`, `cs-storm-d`, `cs-holds-gate-d`, `cs-esc-seat-d`, `cs-dispatch-seat-d`). The ordering the shell's comments rule on (the last inch FIRST, the quarantine SECOND, `ConsoleShell.tsx:783-869`) has no witness. The a11y census's `/console` leg only requires *some* button and no admission (`a11y.test.tsx:121-129`).
- **The re-read after an act** in CaseRoom (`sp-onsigned-d`, `rp-onrefused-d`, `cm-reload-d`) and Holds (`h-ra-onacted-d`, `h-reread-d`); Dispatch, Escalations and Quarantine each have a "re-READS after …" test and these two surfaces do not.
- **The hold panels' `start()` guard** (`if (!ready …) return`) in the hold ceremonies (`sp-start-guard-b`, `rp-start-guard-b`, `fz-start-guard-b`, `e-start-b`, `q-start-b`, `d-hts-start-b`): unreachable through the UI because the button is `disabled={!ready}` and a disabled button fires no pointer handler. Defence in depth that no test can see; in Holds the pair is witnessed only through the `disabled` half's static gate (`h-hts-disabled-b` → O3 only; `h-hts-start-b` → V191), in Dispatch the `disabled` half is witnessed (`d-hts-disabled-b` → V131–V133).
- **The member report.** `ReportPage`'s non-OK path (`report-submit-ok-b`, `report-failed-d`) and its empty-text disable (`report-disabled-a`) — door 4514 A7's finding, confirmed. `EmergencyHelp`'s "Call 911 now." body (`emergency-911-c`; only its `<h1>` is asserted).
- **Sign-in.** `SignIn`'s 401 refusal sentence, its `onSignedIn` refresh and its empty-field disable (`cs-signin-401-b`, `cs-signin-onsignedin-d`, `cs-signin-disabled-a`); only the 410 branch is witnessed.
- **Smaller legs.** `Entry`'s `withheld ·` prefix (`entry-withheld-d`; the assertion `toContain('withheld')` is satisfied by the `said` text); the kicker's `harm correction` (`cr-kicker-harm-d`); "Nothing has been dispatched…" (`cr-delivery-none-d`); "No notice has been drafted…" (`cm-nonotice-d`); `ThisSeat`'s `reason`/`since` rows shown while sends are open (`ts-reason-gate-b`, `ts-since-gate-b`); Dispatch's `ackState` on an unparseable deadline (`d-ackstate-nan-c`), `AssignAct`'s UUID-shape gate (`d-as-shape-drop-b`) and its reset to 30 after an assign (`d-as-reset-c` — **V134's name claims "RETURNS to it after a successful assign" and its body asserts only the mount value**, `Dispatch.test.tsx:417-425`); Holds' loading (`h-loading-c` renders a `<p>`, and the test looks only for `section`), its calm with a notice still in flight (`h-clear-a`), its count (`h-count-c`) and the discharge URL's slot index (`h-aud-url-c`); the Ledger's empty-ledger sentence (`l-empty-d`); a queue row's age (`s-row-age-d`) and a page's (`d-pr-age-d`).
- **Guards with a measured ceiling (not unwitnessed code, but σ they cannot see):** the readability extractor skips a JSX text node that holds an expression container — a 40-word sentence added to `ReportPage.tsx:76` ("Reporting as {DEV_MEMBER} …") is invisible to `test_readability_floor` (`report-longsentence-c`); the FK leg is a corpus mean, so one dense label moves nothing (`report-grade-c`; its docstring says so, `test_readability_floor.py:650-661`); an A43 marker whose `A43-RAT` date is changed to `2026-08-16` passes every guard (`q-rat-date-c`). Two σ were ineffective by construction and are superseded: `q-usestate-marker-c` (the marker regex still matched) → `q-usestate-paren-c` (caught: P08 and O3).

## 4. The carve-out, confirmed

**Rule applied:** doctrine §5 as narrowed for this surface by ruling 112 — a test is carved if it is the only witness of a ratified floor leg (`exchange/MERGED_FLOORS_PROPOSAL.md`; for this surface AC-7, and AC-14's affirmative-control leg) or witnesses a privacy boundary.

**First sight (inventory §4e, §4d): 46 vitest tests + 4 guard tests carved; 3 guard tests firm/candidate.** My reading:

- **Confirmed, 25 vitest:** 12 of `a11y.test.tsx`'s 14 (V001–V012: the route-census axe scan, the two named AC-7 failures, the banner landmark and the stranded page's own line, the census's grandchild control, and the affirmative control — AC-7 keyboard + AC-14's "30/30 affirmative-control with the model UNAVAILABLE" leg) and the 13 per-surface axe scans (V054, V055, V071, V099, V114, V140, V164, V165, V196, V214, V244, V245, V260 — each is the only automated WCAG scan of that surface state: the a11y census scans `/console` only in the calm, card-less state).
- **Not carved, AC-7 disclosure pins, 2 vitest:** V013 (`a11y › proves jsdom cannot measure layout, so REFLOW is owed`) and V014 (`a11y › records the SCREEN-READER half as a HUMAN duty`). They assert no product byte (no σ can redden them; ruling 110 reads DELETE) and they are the only thing in code that records two unmet AC-7 legs (reflow; 16/16 AT completions) — inventory §7c-1's "gap pin" class. **UNDECIDED (§5).**
- **Not confirmed, 19 vitest — `reason.test.tsx` (V263–V281):** the visible-reason gate is an honesty/integrity law, neither an accessibility/readability floor nor a privacy boundary. **Their disposition does not change:** all 19 are KEEP by §3 row 1 (σ `reason-vis-a` reddens 68 tests; `reason-vis-c1`/`-c2` redden 11 and 9).
- **Confirmed, 4 guard tests:** all of `test_readability_floor` (P59–P62; AC-7 readability — FK ≤ 8, ≥ 95 % of sentences ≤ 20 words; the only witness). Two of the four are reddened by σ (`report-3rd-long-c`, `report-cure-long-c` → P61; `report-fk-dense-c` → P59, P61); the pooled leg (P60) and the vacuity control (P62) by none — carved regardless.
- **Added, 6 guard tests (not in the inventory; they join the carve-out only by a dated append):** all of `test_console_design::ConsoleContrastLedgerTest` (P01–P06) — the only witness of AC-7's WCAG 2.1 AA contrast leg (1.4.3): axe under jsdom returns `color-contrast` as INCOMPLETE (`a11y.test.tsx:315-318`). Reddened by `css-warn-contrast-c`, `css-pair-drop-d`, `css-tightest-c`, `css-light-scope-c`, `css-light-onaccsoft-c`.
- **Not confirmed, 3 guard tests:** P47 `panel_sentences › test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ` (inventory FIRM by the keyword "forg"; it plants a forged sentence cite in memory — a founder-authority law, not a proof/tamper, security or privacy boundary), P48 `… test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED` and P36 `lexicon › test_the_authority_check_REFUSES_a_fragment_of_the_cited_line` (generic "refus" candidates; in-memory can-it-fail controls). All three: DELETE (nothing caught) by the letter — §6's flag.
- **Privacy boundaries on this surface: none found in the tests.** Each candidate is a client rendering of a boundary the server holds: the withheld audience (V021 `CaseRoom › renders the withheld variant`; the boundary is `console/notice_read.py`'s aggregation), the export link withheld from a signed-out seat (V211 `Ledger › WITHHOLDS the link`; the boundary is `require_operator`), the act bodies that carry no name (`… POSTS a reason and NOTHING that names …`; the boundary is `extra=forbid` server-side), the shield in the queue (V255 `Storm › renders the three content states`; the server sends `content_text: null`). The `??` pin (P28 `lexicon › test_no_surface_composes_prose_where_the_map_answers_null`) is the one-home lexicon law, not a privacy boundary; it is KEEP by §3 (σ `cr-delivery-fallback-c`, `cr-delivery-prose-c`, `cr-confession-sentence-d` among others redden it). W-1's LIST legs and W-1b's guard are about a validation list rendering as `[object Object]`; after U2f the list carries no caller input (door 4480 §1c), so they are not privacy witnesses either — both KEEP by §3.

The whole list (59 rows: the inventory's 46 + 4 + 3, and my 6):

| ID(s) | test(s) | inventory | my status | floor / boundary, or why not |
|---|---|---|---|---|
| V001–V012 | `a11y.test.tsx` — all but the two harness pins (names in §2c) | §4e carved | **KEEP** | AC-7 (census axe; focus; live region; banner landmark; stranded line; census control) · V012 also AC-14's affirmative-control leg |
| V013, V014 | `a11y › what this harness CANNOT do` (2) | §4e carved | **UNDECIDED** | AC-7 leg pins (disclosures of owed legs; assert no product byte) — §5 |
| V054, V055, V071 | CaseRoom axe (act panel; case-room; both exits) | §4e carved | **KEEP** | AC-7 automated WCAG scan of the surface state |
| V099, V114 | ConsoleShell axe (/console; the throw face) | §4e carved | **KEEP** | the same |
| V140 | Dispatch axe | §4e carved | **KEEP** | the same |
| V164, V165 | Escalations axe (act on a row; last-inch surface) | §4e carved | **KEEP** | the same |
| V196 | Holds axe | §4e carved | **KEEP** | the same |
| V214 | Ledger axe (clean or broken) | §4e carved | **KEEP** | the same |
| V244, V245 | Quarantine axe (act on a row; dead-letter surface) | §4e carved | **KEEP** | the same |
| V260 | Storm "has no serious axe violations" | §4e carved | **KEEP** | the same |
| V263–V281 | `reason.test.tsx` (19) | §4e carved | **NOT CONFIRMED** (KEEP by §3) | visible-reason gate: honesty/integrity law, not an a11y/readability floor or privacy boundary (ruling 112) |
| P59–P62 | `test_readability_floor` (4) | §4d F (floor) | **KEEP** | AC-7 readability: the only witness |
| P01–P06 | `test_console_design::ConsoleContrastLedgerTest` (6) | not listed | **KEEP (new; by dated append)** | AC-7 WCAG 2.1 AA contrast (1.4.3): the only contrast witness |
| P47 | `panel_sentences › test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ` | §4d firm ("forg") | **NOT CONFIRMED** | a founder-authority law, not a proof/tamper/security/privacy boundary |
| P48 | `panel_sentences › test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED` | §4d candidate | **NOT CONFIRMED** | a sentence-census can-it-fail control, not a security refusal |
| P36 | `lexicon › test_the_authority_check_REFUSES_a_fragment_of_the_cited_line` | §4d candidate | **NOT CONFIRMED** | the cite-authority check refusing an in-memory plant, not a security refusal |

## 5. UNDECIDED, with reasons

| ID | test | why it is not decided here | recommendation |
|---|---|---|---|
| V013 | `a11y › what this harness CANNOT do › proves jsdom cannot measure layout, so REFLOW is owed` | Asserts only that jsdom measures a box as 0 px — no product byte, so no σ can redden it and ruling 110 reads DELETE; but it is the only record in code of AC-7's owed reflow/degraded-profile legs, and it goes red the day the harness can measure layout (inventory §7c-1: a gap pin — deleting it erases a recorded debt). §5's carve and ruling 110 collide. | KEEP as an AC-7 leg pin, by a dated carve-out append — the orchestrator's call. |
| V014 | `a11y › what this harness CANNOT do › records the SCREEN-READER half as a HUMAN duty` | Asserts an array literal of eight task names — no product byte. Same collision: it is the only in-code record that AC-7's 16/16 AT completions are owed. | Same as V013. |
| P26 | `test_console_lexicon::TheLexiconIsTotal.test_the_derivation_SEES_every_shape_a_migration_may_seed` | Its C(T) is `db/migrations/*.sql` (read through `event_literals()`) and two in-memory SQL probes; no `web/src` σ can reach it, and its third assertion goes red only on a migration that seeds a probe word — a σ that belongs to G6's ledger, which I do not hold. "No sabotage reddens it" is not established. | Decide from G6's ledger (a migration σ seeding `freeze.thrown` or `card.v2_merged` reddens its third assertion by construction). |

**Two further questions for the orchestrator (not dispositions):**
1. **Render-root tests as E\*.** If `a11y.test.tsx`'s census and `ConsoleShell.test.tsx` were admitted to E\* by a dated append, §2d shows the effect is at most 8 non-carved tests FOLD/DELETE-able (V174 and seven `reason.test.tsx` legs). I recommend not admitting them: they end in no verifiable artifact (§2), and the reddening they share with the subsumed tests is incidental (a crash; a shared gate).
2. **The §7c-2 can-it-fail controls under ruling 110.** Nine guard tests (and W-1b's scanner control) are DELETE by the letter because they plant their probes in memory. Each certifies that a guard G8 keeps can fail. See §6.

## 6. What a batch would remove

**By the letter (ruling 110, "nothing caught"), 12 tests at my tip + 1 from W-1b, all in unsealed modules** (none is a module `evals/statespec_shards.py:155-156` or `evals/run_evals.py:124-145` names, so removing tests — not modules — needs no sealed edit; inventory §6b rule 7):

| ID | test | what it is | flag |
|---|---|---|---|
| V044 | `CaseRoom › §5.6 — only a DRAFT is offered a signature › shows the act on a draft and on a re-touched pending_approval` | asserts `.signhold` exists; since D-078 the **refusal** panel carries a `.signhold` on both states, so narrowing `APPROVABLE` to `['draft']` (`cm-approvable-narrow-c`) leaves it green while V056, V061 and V070 go red | none — its pending_approval leg is held by V056 (`.theact:not(.refuseact) .signhold` on a pending notice, red under that σ); its draft leg is asserted by V057 (`CaseRoom.test.tsx:772-785`) |
| P18 | `test_console_design › test_the_font_guards_CATCH_the_three_sneaks_they_now_claim_to` | in-memory can-it-fail control of the font guards | §7c-2 |
| P19 | `test_console_design › test_the_literal_guard_CATCHES_every_form_it_claims_to` | in-memory can-it-fail control of the colour-literal guard | §7c-2 |
| P22 | `test_console_lexicon › test_the_DELIBERATELY_RAW_set_is_PINNED_to_these_three` | pins a constant defined in the test module itself | test-side pin |
| P24 | `test_console_lexicon › test_the_RULED_RAW_set_is_PINNED_to_these_two` | the same, for the second exclusion set | test-side pin |
| P36 | `test_console_lexicon › test_the_authority_check_REFUSES_a_fragment_of_the_cited_line` | in-memory plant against the cite-authority check | §7c-2 |
| P47 | `test_console_panel_sentences › test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ` | in-memory plant | §7c-2 |
| P48 | `test_console_panel_sentences › test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED` | in-memory plant | §7c-2 |
| P49 | `test_console_panel_sentences › test_a_THIRD_AUTHORITY_HIDING_BEHIND_A_STAR_is_READ` | in-memory plant | §7c-2 |
| P50 | `test_console_panel_sentences › test_every_UNRULED_SURFACE_carries_its_REASON` | iterates the test's own `UNRULED_SURFACES` dict | test-side pin |
| P53 | `test_console_panel_sentences › test_the_SCAN_would_SEE_a_sentence_planted_in_a_JSX_ATTRIBUTE` | in-memory plant | §7c-2 |
| P58 | `test_member_surface_floor › test_this_guard_DISCLOSES_its_own_limit` | asserts a sentence in its own module's header | disclosure pin (§7c-1) |
| (W-1b) | `test_console_lexicon › NoReaderRendersARawDetail.test_the_scan_reads_code_not_comments_or_strings` | in-memory control of W-1b's scanner | §7c-2 |

**What it buys:** nothing measurable. V044 took 10 ms of a 31.7 s vitest run; the five guard modules run in 0.6 s together (§1). None of these runs in the oracle shards' long pole (they are DB-free). **What it costs:** the nine §7c-2 controls are the only proof that four guards (fonts/colours, the cite authority, the sentence census, W-1b's reader scan) can still fail — the inventory's §7c-2 warned that §3 would read them "DELETE". My recommendation: batch V044 now (its claim is held by named siblings); hold the other twelve until the orchestrator rules on §7c-2 controls and test-side pins.

**Not removable by the letter:** every other test (KEEP 328 of 343 at my tip): no E\* test renders the console, so §3's row 1 keeps every test that a σ reddens.

## Could not measure

- **The loss.** Every per-σ artifact (the 432 diffs, their vitest JSON and Python logs, `results.jsonl`, `extra.jsonl`, `analysis.json`) was in `S/` and is gone; this file was re-emitted from context without re-running a σ. What was not held in context is marked **(in the lost scratch; not re-derived)**: the per-test σ lists, "sole σ" counts, "subsumed by" peers and rule-3 classes for most tests; the cut ends of 21 of the 74 per-function rows (marked "…"); the test ids behind the σ counts in §2b that say "ids in the lost scratch" or give a count without ids (those guard counts are lower bounds where marked "≥"). The dispositions, the counts in §2d and every finding in §3–§6 were fixed before the loss and are copied, not re-derived. A stranger can rebuild the σ ledger from §0's method; the σ ids and their one-line intents are in §2b and §3.
- **No end-to-end test exists for this surface** by the doctrine's §2 (inventory §3; confirmed in §2a by running). Every KEEP above is therefore "KEEP because nothing broader exists", not "KEEP because unique among broader tests"; the sole-witness count is the stronger measure (151 tests — 135 vitest, 16 guards — are the only witness of at least one σ).
- **jsdom, not a browser.** Layout, colour contrast and real focus behaviour are outside what these runs can see (`vitest.config.ts:5-15`; `a11y.test.tsx:315-318`). The a11y σ show axe *does* see labels, roles, attribute values and heading order.
- **"At least one σ per assertion class" is met per function, not proven per test.** Every one of the 74 has ≥ 1 σ (most have 3–8); I did not write a σ for every individual assertion in every test. A KEEP needs one reddening σ, which every KEEP by §3 has; a DELETE needs *no* σ to redden it, and for those 13 tests I state what their C(T) is (in-memory plants or test-side constants) rather than claiming an exhaustive search.
- **`test_console_freeze`'s web-reading test was run under one σ only** (`fz-hold-c`); it reads only `const FREEZE_HOLD_MS = <n>` in `web/src/console/*.tsx` (`test_console_freeze.py:542-545`), which no other σ changes. `test_reason_visible`'s DB classes (`Acts`, `Routes`) were not run per σ: they read no `web/src` byte (grep, §2a).
- **Rule 3's "written before the code"** is not established for any test (§2d); the column is a reading of the text, advisory.
- **The inventory's 46 carve-outs were read against ruling 112 as relayed**; I did not read the ruling's text, nor §8.2/§8.3 or ruling 110, in the repository.
- **Main moved** during the run (W-1b landed); §0 lists exactly what that changes (one σ's anchor; two tests added).

Cost: this worker only, about 650,000 tokens (context consumed across the whole session — both halves of the interrupted run and this re-emission — including tool output). Agents spawned: 0. Containers: one (`spine-intake-test-pg-4521`, for the two DB modules in §2a), removed. Machine time: ≈ 3.9 h of sequential vitest runs (432 σ + 8 re-runs + 2 baselines). Nothing was re-run for this re-emission.
