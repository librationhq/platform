# DOOR 4587: five stale sentences (maker 4580), branch `claude/stale-docstrings-4580`

Written 2026-09-26 03:32 IST (from `date`). Door 4587 (Opus 5.5). I made nothing in this unit, spawned no agents and wrote nothing in any worktree. My scratch files are in my own session scratchpad under `4587/`.

## The tip and the bytes

- **Branch tip:** `git ls-remote origin refs/heads/claude/stale-docstrings-4580` gives `7b31345f669adc561c0a44c68522e5d7d7ffb7bd`. It is one commit on `12c32372f789ede7bfac8d35fc22a2e88f0478b7`, as the brief says.
- **Worktree:** a detached throwaway at `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4587-docstrings` on `7b31345f`. It was removed at the end (`worktree remove exit=0`, and `ls` now says "No such file or directory").
- **`origin/main` moved while I worked.** At my first fetch it was `12c32372`. When I ran the checker it was `3978695a7583fc5cf4118c0bad045e05fc4ea26a`, three commits later. Those are `d5bc8390`, `6b9448d1` and `3978695a`, the G-J4-d worker-reconnect landing (see A1).
- **What changed:** `git diff --numstat 12c32372 7b31345f` lists seven files:

| file | + | − |
|---|---|---|
| `ARCHITECTURE_MAP.md` | 2 | 2 |
| `packages/spine/api/app.py` | 8 | 5 |
| `packages/spine/api/console_api.py` | 6 | 2 |
| `packages/spine/api/session.py` | 11 | 2 |
| `packages/spine/paging.py` | 6 | 3 |
| `verifier/EXPORT_FORMAT.md` | 8 | 3 |
| `verifier/README.md` | 5 | 1 |

## No executable change

- **AST witness (my own, `4587/ast_eq.py`).** For each `.py` file that `git diff --name-only 12c32372 7b31345f -- '*.py'` lists, it replaces every module, class and function docstring with a placeholder and compares `ast.dump` at the base and at the tip. Output, verbatim:
  - `packages/spine/api/app.py: code-minus-docstrings equal=True; full-ast equal=False`
  - `packages/spine/api/console_api.py: code-minus-docstrings equal=True; full-ast equal=False`
  - `packages/spine/api/session.py: code-minus-docstrings equal=True; full-ast equal=False`
  - `packages/spine/paging.py: code-minus-docstrings equal=True; full-ast equal=False`
  - `files compared: 4`, `ast_eq exit=0`
  - `full-ast equal=False` shows the docstrings did change. `equal=True` shows nothing else did.
- **The witness bites.**
  - One statement added to the tip's `session.py` gives `sabotage (one added statement) equal: False`.
  - `return 1` changed to `return 2` gives `sabotage (return 1 -> 2) equal: False`.
  - A docstring-only change gives `sanity (docstring-only change) equal: True`.
- **No test file changed.** `git diff --name-only 12c32372 7b31345f -- packages/spine/tests web evals` prints nothing.
- **The map is byte-equal to its regeneration.** `python3 tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` with `archmap-check exit=0`. `archmap.py:43` resolves the repository from `__file__`, not from the working directory.
- **No ⌁ or ⚑ line was touched.**
  - `git diff 12c32372 7b31345f | grep -e '⌁' -e '⚑'` printed nothing (exit 1).
  - For each of the seven files, I compared the count and sha256 of the mark-carrying lines at the base and at the tip. They are identical: `console_api.py` has 5 at base and tip (`a1ebbcc0a9f00563`), `paging.py` has 2 at both (`f41daea009399085`), and the other five files have 0.

## Each sentence against the bytes

| # | new sentence (file) | what I drove | holds? |
|---|---|---|---|
| 1 | `session.py:78-84`: the queue serves every field `QueueRow` names, never an `actor_ref`; it carries a member's words to a caller with no session (J-all.privacy, Q-13) | See the note under this table. | **Yes.** The dash-list is not exhaustive (A2). |
| 2 | `paging.py:1-6`: the law runs and records; no page reaches anyone yet; a page is a row, a seal and an ack clock; ledger rows I-10 and J-2.unavailable carry that state | See the note under this table. | **Yes** (A8 is a nuance). |
| 3 | `app.py:1222-1229`: the route is for the surface to read; nothing under `web/` names this path or `elevate_safety_line` | See the note under this table. | **Yes.** The map headline is cut at "; no" (A5). |
| 4a | `verifier/README.md:3-9`: the tokens come from the authority that signed them; each token carries its signing certificate; today's only signer is a LOCAL test authority, named in the exports; a production signer is not built and waits on the founder's grant | See the note under this table. | **Yes.** "The founder's grant" is inexact against ruling 111 (A3). |
| 4b | `verifier/EXPORT_FORMAT.md:14-22`: GREEN shown on macOS with OpenSSL 3.6.3 and on Linux with OpenSSL 3.5.7; stock macOS LibreSSL is UNUSABLE (exit 2); CI's OpenSSL 3.0.x has not been verified | See the note under this table. | **Yes at the tip.** The one-line change owed is in A4. |
| 5 | `console_api.py:20-26`: the open posture governs `/send-posture` and the card notices; the card ledger left it on 2026-08-27 and sits behind `require_operator` | See the note under this table. | **Yes.** |

What I drove for each row:

1. **The queue (`session.py`).**
   - `app.py:481-505`: `console_queue()` takes no parameters and no `Depends`, and returns `read_queue(...)`. `app.py` has no middleware and no router-level `dependencies=` (grep).
   - `QueuePage` (`console/queue.py:234`) carries `rows`, `total`, `backlog` and `assist_banner`.
   - `QueueRow` (`console/queue.py:121-182`) declares 20 fields, counted by AST: card_id, base, resolve, protect, overlay, stale_pending, report_id, source_channel, verification_tier, intake_priority, intake_rank, received_at, occurred_at, content_withheld, content_text, assist_state, floored, card_created_at, content_shredded, report_count. None of them is `actor_ref` or `reporter_ref`.
   - The latest view is `0038_…sql:98-160`, and no later migration re-creates it (`git grep 'VIEW console\.queue' -- db/`). Its lines 108-109 read `CASE WHEN r.shield_level = 'elevated' THEN NULL ELSE r.content_text END`. It selects no `actor_ref`.
   - Ledger `:230` J-all.privacy reads "only the open queue serves her words (it serves every card's `report_id` and `content_text`, Q-13)".
2. **The page lane (`paging.py`).**
   - I read the whole of `paging.py` (337 lines). Its imports are `json`, `datetime`, `reasons` and `tenancy`. `_page` (`:248-291`) only runs INSERT into `spine.pages`, INSERT of `page.sent` into `spine.event_staging`, and UPDATE of `paged_at`. There is no network or provider call.
   - `git grep 'spine\.pages\b|page.sent|sweep_pages'` outside the tests finds only `paging.py`, `console/dispatch_read.py`, `console_api.py:2816`, `statespec/model.py:704` (a literal list) and the worker organ (`worker.py:1602`, which calls `sweep_pages` only). No sender exists.
   - Ledger `:243` I-10 reads "[seam] … A page row therefore claims only that the LAW ran" (AMBER). Ledger `:227` J-2.unavailable reads "The after-hours page is a seam with no pager wire" (AMBER).
3. **The safety posture (`app.py`).**
   - `git grep -n -i -e 'safety-posture' -e 'safety_posture' -e 'elevate_safety_line' -e 'safetyPosture' -e 'elevateSafety' -e 'intake/safety' -- web` printed nothing (`web-grep exit=1`). `git ls-files web` gives 36 files, 29 of them under `web/src`.
   - The intake surface is `web/src/ReportPage.tsx`. It posts to `/api/reports` and types only `emergency_redirect`. `git grep -i 'safety_line|elevat|911' -- web/src` shows no read of either elevation signal.
4. **The README (4a).** I ran the `test_third_party_verifier` fixture walk once (`4587/token_issuer.py`, `SPINE_TEST_WORKER=4587`). Then I read the export's one checkpoint token (`tsa1_ref`) with `openssl ts -reply -token_out -text` and `openssl pkcs7 -print_certs`. The output, verbatim:
   - `TSA: DirName:/CN=Export TSA`
   - the embedded certificates: `subject=CN=Export TSA` / `issuer=CN=Export TSA CA`, then `subject=CN=Export TSA CA` / `issuer=CN=Export TSA CA`
   - The fixture's authority is made by `tests/local_tsa.py::_generate_local_tsa`, whose default name is "Export TSA".
   - `store/anchor.py:62-74`: `make_query` passes `-cert`. `local_tsa_signer` (`:135`) is the only signer. `worker.py::assemble_signer` returns unconfigured when `SPINE_LOCAL_TSA_DIR` is unset (`:1999-2003`) and otherwise wraps `local_tsa_signer` (`:2020`).
   - `proof/tsa.py`'s chartered act (`:224-253`) stamps a repository file into `evals/records/tsa`, never an export checkpoint.
   - Ledger `:211` G-I-6g reads "[absent] A production signer … waits on the TSA pair (F-7), and on the ceiling and the authority's name under ruling 111", WAITS-FOUNDER.
5. **The platforms (4b).** On this Mac, `openssl` is `/opt/homebrew/bin/openssl` = `OpenSSL 3.6.3 9 Jun 2026`. Three verifier runs on the fixture's export:
   - against the fixture CA: `exit=0`, `GREEN: 1 anchored card(s); all 3 events covered …`
   - with `--openssl /usr/bin/openssl`: `exit=2`, `UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH`
   - `verify_libration_export.py:519` gates on `re.match(r"OpenSSL 3\.", ver)`.
   - **Linux 3.5.7 is a relay, and it is honest.** `evidence/doors/m4-j4-2026-09-25/DOOR-4568.md` is on main at `12c32372`. It reads `Python 3.12.14` / `Linux 7.0.12-linuxkit aarch64` / `OpenSSL 3.5.7` (:25-28), and "At `755d8797` (the tip), Linux, journey 4 alone (exit 0): `Ran 1 test in 33.632s` / `OK`" (:44).
   - Journey 4 calls `_skeptic` (`test_journey_4_maintainer_recovers.py:510`). `_skeptic` asserts `returncode == 0` and `startswith("GREEN:")` (`test_living_loop.py:2546-2548`).
   - `git diff --stat 755d8797 7b31345f -- verifier/verify_libration_export.py` is empty, so that is the same verifier.
   - The sentence says "has been shown" and does not say by whom or on CI's machine, so it claims no more than the record holds. The door's own hedge ("not CI's kernel or architecture", :30) is not contradicted.
6. **The card ledger (`console_api.py`).**
   - My AST census of the router (`4587/routes_gate.py`) gives `routes=35 without any Depends=2`: `GET /send-posture` and `GET /cards/{card_id}/notices`. `GET /cards/{card_id}/ledger` carries `Depends(require_operator)` (`:868-871`). The router has no router-level dependencies (`:240`).
   - **The commit:** `2d67face 2026-08-27 10:08:51 +0530 H3: gate the reporter-shield ledger — a witnessed seat, or nobody (#47)`. Its diff adds `operator: WitnessedOperator = Depends(require_operator)` to `console_card_ledger`, and its body reads "Founder ruled "gate the ledger only"".
   - The file's own count at `:166-170` ("The gated READS are … EIGHT") agrees with my census: 8 gated GETs.

## The siblings (the maker's list, all still false at `7b31345f`), and more I found

**The maker's five:**
- `app.py:157-158` (`_safety_line_elevated`): "under an OPEN provider breaker the intake surface elevates the standing 911 line". Still false: no web file reads either signal.
- `app.py:360-361` (`ReportOut`): "the surface keeps the 911 line ELEVATED". Still false: `ReportPage.tsx` types only `emergency_redirect`.
- `app.py:371-372` (`SafetyPostureOut`): "True → the surface elevates the standing 911 line". Still false.
- `tests/test_paging.py:1`: "after hours, a breach reaches one on-call human". Still false (paging.py has no sender).
- `verifier/README.md:20-21` ("What you need"): "e.g. your OS's bundle, or the authority's published roots". **Measured false for today's exports:** `--ca /etc/ssl/cert.pem` on the fixture export gave `exit=1` and `RED [timestamp]: … the RFC-3161 token does not verify …`.

**Further siblings the maker did not list** (see A6; each was false before this unit too):
- `console_api.py:447-449`: "why every member landing on the intake form is seeing the 911 line elevated right now".
- `REHEARSAL.md:95-97`: "If the understanding provider's breaker were open you would also get the 911 line elevated to a prominent interstitial".
- `tests/test_intake_interstitial.py:3-4` and `:14`: "the intake surface elevates …" and "The elevated interstitial's RENDER lives in `web/`".
- `tests/test_model_routing.py:453`: "the member surface elevates the 911 line".
- `verifier/README.md:26`: the "Run it" example `--ca /etc/ssl/cert.pem` (RED on today's exports, as measured above), and `:29` "(useful when the export anchors to two independent TSAs)".
- `console_api.py:14-16`: the heading of the very paragraph the unit cured, "THE TWO THAT SERVE A PERSON'S REF ARE NOT (R3 …; C2-3 …)". The ledger, gated because its entries carry the reporter's `actor.ref`, is a third such read. This is the §3.15 announcing-sentence shape.
- `infra/README.md:77-78` is borderline: "during a provider outage it elevates the 911 line" describes the route's return value, not a surface.

## The runs

1. **Eleven modules in one process.** They are the ones that read these docstrings or documents, or drive the touched routes:
   - `test_capability_ledger`: `_symbol` reads `module.__doc__` and checks I-10's `[seam]` word against `paging.py`'s docstring.
   - `test_archmap`, and `test_fictional_register` (it scans `git ls-files`, including the two verifier documents).
   - `test_corpus`, and `test_tenancy_guard` (it subtracts docstrings from the SQL scan).
   - `test_paging`, `test_session`, `test_console_ledger`, `test_intake_interstitial`, `test_third_party_verifier` and `test_console_route_guard`.
   - The command was `env -C <worktree> SPINE_TEST_WORKER=4587 python3 -m unittest <the eleven>`. Result: `Ran 164 tests in 172.229s` / `OK`, `modules exit=0`, with no skip lines (`grep -c skipped` gives 0). Python 3.14.3, OpenSSL 3.6.3.
   - This is my representative set, not the maker's 37 modules and 595 tests, which I did not re-run.
2. **The fixture walk, twice** (`4587/token_issuer.py`, `driver exit=0` both times). The first pass matched no token field because the key is `tsa1_ref`. The second read it. Both passes gave the three verifier results quoted above.
3. **`python3 evals/check_landing.py --base origin/main --head HEAD`**, where `origin/main` = `3978695a`: `check_landing exit=1`, "✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given." (A1).
   - Against the unit's own base (`--base 12c32372…`): `check_landing: ✓ all five checks clean`, exit 0. Sealed set ✓ (none of 12). Append-only ✓. Trailers ✓ (1 commit, "unattended · rulings 89 99 100 · exchange/RULINGS_2026-09-25.md at 12c"). Digests ✓ (0 claims). Person-data ✓ (46 added lines in 7 files).
4. **`git status --porcelain | wc -l`** gave `0` after the runs, before the removal.
5. **Container:** `docker rm -f -v spine-intake-test-pg-4587` gave `rm exit=0`. Afterwards `docker ps -a --format '{{.Names}}' | grep -c 4587` gave `0`.

## The walls

- **Sealed paths:** the unit touches none. `check_landing` says "none of the 12 sealed paths touched, no never-open lane touched".
- **Walled paths:** I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env` or the vault. I did not open the cross-check folder under `~/Work/libration-campaign/`.
  - **Disclosed:** three of my repo-wide searches excluded `sheets` and the two lanes by pathspec but not `*DOSSIER*`, `crucible/ANSWERS*` or `.env`. These were the `safety-posture` sweep, the sibling sweep and the `ls-files` listing of HTML and TS files. None of them printed a line from those paths. The paths they printed are all named in this report.
- **Fictional data:** the added lines pass the person-data check. My fixture runs used the test's own fictional tenant (`00000000-0000-4000-8000-0000000000d7`) and generated card ids. I print no key and no person-data here.
- **Rulings:** the new sentences cite rulings by id and date. The README's "the founder's grant" is discussed in A3. No hold-close content enters any line of the unit.

## BLOCKING

**None.**

Every new sentence holds against the bytes I drove. No executable line, test or marked line changed.

## Advisory

- **A1. `check_landing` refuses at the current `origin/main`, so the landing must be a fresh cut.** Main moved from `12c32372` to `3978695a` (G-J4-d: `d5bc8390`, `6b9448d1`, `3978695a`). The checker's refusal (exit 1, "not an ancestor") binds any push of this branch as it stands.
  - The cure is the standing landing-branch rule: cut from current main and cherry-pick `7b31345f`.
  - That cut must run `check_landing --base origin/main --head HEAD` and `tools/archmap.py --check` itself, both exit 0 before push, and move its `Landing-Basis … at <sha>` to the new main.
  - A clean pick is likely. `comm -12` of the two diffs' name lists is empty (disjoint files), and the six ledger rows the sentences cite (I-10, J-2.unavailable, I-5, I-6, G-I-6g, J-all.privacy) are byte-identical at `3978695a`.
- **A2. `session.py`'s dash-list reads as the whole list, and it is not.** "every field `QueueRow` names — the `card_id`, the card's states, the `report_id`, and the report's own words" names four groups. `QueueRow` has 20 fields, and eight fall in none of those groups: source_channel, verification_tier, intake_priority, intake_rank, received_at, occurred_at, card_created_at, report_count.
  - The main claim ("every field `QueueRow` names") is exact and points at the authoritative list, so I judge this advisory.
  - A one-word cure: "— among them the `card_id`, …".
- **A3. "waits on the founder's grant" (README) is inexact against ruling 111.** `exchange/RULINGS_2026-09-25.md:42-43` records the grant as SELECTED on 2026-09-25 ("Standing egress grant with a ceiling (I-6g)"). What it still waits on is "the ceiling N and the authority's name … his to state". G-I-6g adds the TSA pair (F-7).
  - The WAITS-FOUNDER state matches. The object does not: a stranger will read that no grant has been given.
  - Suggested wording: "…is not built; it waits on the founder naming the authority and the ceiling under his standing egress grant (ruling 111)".
- **A4. EXPORT_FORMAT's CI clause: true at the tip, owed a one-line change once door 4579's record lands.**
  - 4579 recorded GREEN from the published CLI at `OpenSSL 3.0.13 30 Jan 2024` (`3.0.13-0ubuntu3.15`) on Ubuntu 24.04.5 (its report, :40-41 and :124).
  - The next docstring unit should replace "and OpenSSL 3.0.x, which this project's CI runs, has not been verified" with: "and Linux with OpenSSL 3.0.13 (Ubuntu 24.04's package, the version CI's runner image lists; shown by door 4579 in an `ubuntu:24.04` amd64 container under emulation, not on CI's runner, and no CI log prints the OpenSSL its tests ran)".
  - That carries 4579's hedges (its A2, emulation; its image difference; its could-not-verify on CI's test-time OpenSSL) verbatim in substance, per §3.17.
  - **Separately, not established by me:** `test_third_party_verifier.py::test_z_the_UNTAMPERED_bundle_is_GREEN` has no skip, and the file's own comment (:243) says it runs on CI. So if CI's `openssl` is 3.0.x, every green CI run has already shown GREEN there. The unobserved link is the version at test time.
  - Both platforms' GREENs would also be easier for a stranger to check if the sentence cited its records (DOOR-4568, and a door on this machine).
- **A5. The map headline for `intake_safety_posture` is cut mid-clause.** `ARCHITECTURE_MAP.md:45` now reads "…the route the intake surface is to read ON LOAD; no". The map copies the first line only, so the fact the cure exists to state ("no surface reads it today") is truncated to "no". Re-wrapping so line 1 ends after "today" would carry it.
- **A6. The owed list is longer than the maker's.** All five of the maker's siblings are still false at the tip. Seven more (one of them borderline, `infra/README.md`) are listed under "The siblings". Three of them deserve the next unit's attention first:
  - `console_api.py:447-449`: a present-tense claim that members "are seeing the 911 line elevated right now".
  - `verifier/README.md:20-21` and `:26`: the OS bundle and `/etc/ssl/cert.pem` measured RED on today's export, directly beneath the new sentence saying today's exports name a local authority.
  - `console_api.py:14-16`: "THE TWO", the announcing heading of the paragraph this unit cured.
  - Three of the siblings are test files (`test_paging.py:1`, `test_intake_interstitial.py`, `test_model_routing.py`). A docstring cure there is a test-file change, which this unit's brief forbade.
- **A7. The subject line's ids are unmapped.** "B9, B11, B12, B15, C7" come from the brief. The maker could not read the cross-check's §B, and neither did I. Which id is which sentence is not established by either of us.
- **A8. "no page reaches anyone yet" is true of delivery, but a page row is visible.** `GET /api/console/dispatch` (behind `require_operator`, `console_api.py:2737`) lists unacknowledged page rows to a signed-in seat. That is pull, not push, and the sentence does not contradict it. A reader who takes "reaches" broadly may be surprised to find pages in the console.

## Could not verify

- CI's OpenSSL at test time. No CI log I read prints it, and I did not read CI logs; the brief did not name them.
- The Linux OpenSSL 3.5.7 GREEN is a relay of door 4568's record. I did not drive Linux.
- The maker's 37-module / 595-test run. I ran eleven modules and 164 tests.
- `archmap --check` and `check_landing` on a cut onto `3978695a`. No such cut exists. In particular, I did not check whether main's own map is current after the G-J4-d landing's `worker.py` docstring changes.
- The mapping of B9/B11/B12/B15/C7 to the five sentences (A7).
- Whether any surface outside this repository (another repo or a deployment) reads `/api/intake/safety-posture`. The sentence's measurement is scoped to `web/`, and so is mine.

## Cost

- **Agents spawned:** 0.
- **Tokens:** by the harness's running counter, from 14,987,341 at my first read to about 14,815,700 at the report's writing: about 172k. That counts everything this session consumed and is not a billed figure.
- **Wall time:** the module run took 172.229 s (its own `Ran` line). There were two fixture walks and two checker runs; the rest was reads and greps.
- **Deliberately not done:** the maker's full 37-module run, since the brief allowed a representative set, and any read of CI logs or the cross-check folder.

SAFE
