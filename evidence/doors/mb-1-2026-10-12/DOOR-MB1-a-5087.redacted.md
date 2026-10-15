*Labelled copy made by maker 5092 at 17:47:51 IST, 2026-10-15, for MB-1's landing: the original is `exchange/session-2026-10-11-claude/journeys/DOOR-MB1-a-5087.md` in the orchestrating hand's checkout, committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed), sha256 8decc157c99763fef30ce1cb2565f030355ce6bf1d3f7b69dc2b0c7836451982. On the hand's instruction on the account name, this copy replaces this machine's home path by the token `<HOME>`, exactly 1 time as a path; nothing else differs.*

*Saved verbatim by the orchestrating hand from worker 5087's SubagentHandback message (DOOR-MB1-a, the ordinary door over MB-1's re-cut, claude/mb1-recut-5080 at 98d3f142b; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:07 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5087: the ordinary door on MB-1's re-cut (`claude/mb1-recut-5080` at `98d3f142b`)

Worker 5087. Report-only. I built nothing, edited nothing in any worktree, committed, pushed and fetched nothing, ran no `gh` and spawned no agent. Everything I wrote is under `<scratchpad>/5087/` (`logs/`, `scripts/`).

**Verdict: SAFE.** I found no blocking finding. The product does what the record says, both refusals' cures are real, and every drafted ledger sentence is true of the code. Advisory A1 is a landing condition: the drafted matrix row M has to ride the landing, and nothing enforces that.

## Opening, measured
- **Clock** (`date`, IST): started Mon Oct 12 06:19:18; closed 07:01:30.
- **W** = `<HOME>/Work/.libration-platform-worktrees/mb1-recut-5080`:
  - HEAD `98d3f142b09674b487f5176daaf3cfbb2903492c`, branch `claude/mb1-recut-5080`, porcelain 0 lines;
  - `git log --oneline a2eed0dfb..98d3f142b` lists 15 commits (`aa3d4f281` … `98d3f142b`).
- **Docker** server 29.8.2. Containers named 5087: 0.
- **The export:** `git -C W archive … 98d3f142b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf`.
  - `ls` of the three walled directories inside it: "No such file or directory" for each.
  - `find` for `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, `sheets`, `founder-lane` and `sealed-lane` → `0`.
- **The indexed copy** (`git init` + `git add -A` of the same tar): `ls-files` → 1776. The tip's tree has 1819 names, and 43 of them sit under the walled paths. I counted those names and did not print or open them.

## 1. The product, read whole
I read `packages/spine/api/receipt_door.py` whole (299 lines) and the `app.py` diff (+53 −67).

**What the code does:**
- `GET /r/{receipt}` (`app.py:505–540`, still named `report_read`) takes no session.
- It calls `receipt_door.read(receipt, tenant_id)` before any connection opens. `read` requires 43 characters, strict base64url that re-encodes exactly, 32 bytes, and `compare_digest` on a 16-byte HMAC over `b"libration.receipt\x00" + tenant.bytes + report`. The key is `session._secret()`, i.e. `SPINE_SESSION_SECRET` (`receipt_door.py:153–158`, `session.py:278–295`).
- `ReportReadOut`, the old `REENTERED_TRIAGE` in `app.py` and `GET /api/reports/{report_id}` are deleted.
  - A grep of the export, excluding `evidence/`, `exchange/` and `node_modules`, finds no `ReportReadOut`, `api.REENTERED_TRIAGE` or `reentered_triage`.
  - The retired route survives only in two comments (journey 1 `:211`, `test_member_door.py:27`) and in `design/ACCESSIBILITY_MATRIX.md:29` (A1).
- `create_report` (`app.py:631–646`) runs `SELECT c.overlay, t.synthetic FROM spine.cards c JOIN spine.tenants t …` and mints `receipt_door.token` only `if synthetic`.
- `_STATUS` joins `spine.tenants t ON … AND t.synthetic` (`receipt_door.py:205–206`).
- `_role` (`:210–221`) returns the label only for a node typed `duty_seat`, `response_team` or `org_unit` in the release in force, `and not non_fictional_pii(row[0])`.

**The drive.** Script: `<scratchpad>/5087/scripts/drive.py`, run on a fresh database (`db_util.start_db()`, container `spine-intake-test-pg-5087`) over `living.prepare_living_campus`. It exited 0 and printed `FAILURES: []`. Each state below is one fresh web report, with its tuple written directly as M5 does. For each I checked: 200, no fixture value in the raw body (card id, report id, receipt, reporter, her words, tenant, SEAT, DESK, HALL, ANNEX), nothing written to staging, exactly one "DRAFT, not locked", and the three page headers. What each page says, between the title and the final mark:

| state | what the page says |
|---|---|
| received (fresh POST) | the drafted received sentence · D11 · D12, each "DRAFT — not seated" |
| routing_exception | the drafted unrouted sentence · D11 · D12 |
| active/owner_assigned, duty_seat owner, one place | **his seated** "Your report about Loop Hall has been given to Loop Facilities." · D11 · D12 |
| owner is a person ref (SEAT) | the drafted routed sentence "Your report has been given to the people responsible for it." |
| owner is a `space` node | the drafted routed sentence (the role filter holds) |
| in_progress with two places reached | the drafted routed sentence (no lawful place) |
| work_done / verified_resolved, with place | **seated** "The work you reported at Loop Hall has been recorded as done." · D12 (D-6) |
| closed_unverified with place / without | **seated** closed_unverified with Loop Hall / its draft |
| closed_not_campus | **seated** first sentence · drafted second · D12 |
| reopened_for_correction | the drafted reopened sentence · D11 · D12 |
| triaged + `verdict_error` (returned) | `REENTERED_TRIAGE` · D12 |
| triaged, no verdict error | the drafted received sentence |
| merged / active-none | the drafted "unknown": "…this page cannot say where it is now." · D12 |

- **`resolved`:** my direct fixture was refused by the tuple CHECK (`CheckViolation`). The closed_verified page is witnessed by M1's real walk, which I ran green.

**One flat refusal page.**
- 12 bad links all gave **1 distinct (status, body)**, `404` with body sha256 `039407fa2d7f1be9…`, and the same header set. The 12: 43×"A", "x", her **report id**, her card id, flipped first and last characters, another campus's token, another key, padding, an email-stop token, an operator session token, and a link signed over no report.
- The refusal page reads `[SAFETY, "Report status", REFUSED, "DRAFT, not locked"]`.

**A campus that is not fictional** (flag set off, restored after):
- `POST /api/reports` is admitted with `receipt` = `None`.
- All 16 receipts minted earlier (the returned one among them) get the refusal bytes.
- With the database down, a validly signed receipt gets `503` and the outage page (A5).

**The outage page:** `503`, reading `[SAFETY, TITLE, UNAVAILABLE, mark]`. The only log line is `'receipt door: the status read failed (OperationalError)'`, which names no id.

**`_role` and PII-1:**
- A `duty_seat` labelled with a fictional person's name prints: "Your report about Loop Hall has been given to Dana Example." This is the ceiling: the guard checks no names (A8).
- With `door.non_fictional_pii` forced to report a hit, the page falls back to the drafted routed sentence and drops the place, as `:221` says.

**The real walk:** M1 (POST → the beats → routed → done → attested → resolved, read as `spine_app`) and journey 1 ①–⑧ are both green (item 7).

## 2. The two refusals' cures
- **4818 B1** (`evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md:237`): "`REENTERED_TRIAGE` is said to be shown on any campus". At the tip, `receipt_door.py:29–31` and the comment at `:66` say `TITLE`/`REFUSED`/`UNAVAILABLE` show on any campus and `REENTERED_TRIAGE` only on a fictional campus's status page.
  - My drive confirms it: the returned receipt is refused on a non-fictional campus.
  - A docstring-stripped AST dump of `receipt_door.py` is equal at `c9d9b1cc2` and at the tip (`True`), so the cure moved no executable code.
  - **The cure is real.**
- **4819 B1** (`BYPASS-4819.md:208`): `shown` compared only `<p>`/`<h1>` text.
  - The Codex commit `474625022` (author Codex, 2026-10-02 20:01:33 +0530) moves the raw loop into `shown`: `OKAFOR, SEAT, "boiler", "smoke", fire, HALL, smoke["report_id"], smoke["receipt"]`, at all five calls.
  - It adds a seven-value raw loop at ④.
  - It makes `_says` require `self._page_absent[receipt]`.
  - The three file sha256 equal the Codex verdict's `:85–87` (`6289ae207c958d59…`, `d7fee6f1287b7f35…`, `674e49cb9a0845fd…`).

**The four reds, re-driven in my export.** Each was restored, and then `git show 98d3f142b:<f> | cmp - <export f>` exited 0 for all four touched files.

| σ | journey 1 | `test_member_door` |
|---|---|---|
| σ3: `<span>{card_id}</span>` on the reopened page | `FAILED (failures=1)` at `:820` via `shown` `:738` | `FAILED (failures=1)`, M5 at `:499` via `_says` `:190` |
| σ3b: the same on the not_campus page | `FAILED (failures=1)` at `:810` via `:738` | `FAILED (failures=1)`, M5 at `:489` |
| `<span hidden>{report_id}</span>` on every status page (`app.py` route) | `FAILED (failures=1)` at ④ `:573` | `FAILED (failures=2)`: M1 `:248` (via `:246`, `:190`) and M5 `:463` |
| the missing-registration control: M5's second-campus `_page_absent` registration removed | n/a | `FAILED (failures=1)` at the `_says` call (`:561`, because I removed the 3-line statement; the maker cites `:562`), assertion at `_says` `:187`: "'<receipt>' not found in {…}" |

- Under the every-page report-id leak, `test_deflection_channel` (`Ran 12 … OK`) and `test_disposition_preflight` (`Ran 6 … OK`) stay green. That is the narrowing (item 3).

**Does any leak shape survive all four witnesses? Yes. Two of mine, each shown live by a probe** (`scripts/probe.py`):
- **`shex`:** the report id spelled as `uuid.hex` (no hyphens) in a hidden span on every status page. Probe: "hex report id in body: True … in _page_texts: False". All four modules stay green: journey 1 `Ran 1 … OK`, member_door `Ran 6 … OK`, deflection `Ran 12 … OK`, preflight `Ran 6 … OK`.
- **`shdr`:** the card id in a response header (`X-Card`). Probe: "card id in any header: True". Journey 1 `OK` and member_door `OK`. Deflection and preflight read no headers (by reading, not run).
- The product emits neither shape today. This is a witness ceiling, not a defect (A2).

## 3. The two narrowings (32c, 32d): what is witnessed
- **Preflight.** Main's `test_reporter_read_keeps_its_existing_triage_only_scope` asserted **status codes only**: 200 at the return, 200 again after the console's `late-disposition` read, and 404 at `active` and at `closed_not_campus`. It never read a body.
  - The tip's replacement asserts 200 plus the `<p>`/`<h1>` text at the return, after the console read, at active/owner_assigned and at closed_not_campus, plus the refusal for `/r/{report_id}`.
  - So nothing main witnessed here is lost. The triage-only scope is retired by ruling 144, and "a console read does not change her read" is still asserted (`:170`, `:172`).
- **Deflection.** Main's channel-neutral test asserted, for an **SMS** report at the return, `response.json() == {"state": "reentered_triage", "words": REENTERED_TRIAGE}`. That is whole-answer equality, so any extra content was refused.
  - The tip compares `<p>`/`<h1>` text only (`:289–290`).
  - **The returned page's raw non-disclosure is witnessed at the tip only by journey 1's `shown` at `:833`, for a web report and for known values.**
  - My returned-page-only report-id leak: journey 1 `FAILED` at `:833` via `:738`; `test_member_door` `Ran 6 … OK` (no M-test drives the returned state).
  - `status()`'s SQL reads no `source_channel`, so the page is channel-blind by construction. A channel-keyed leak would therefore need a change to the SQL, and the tip witnesses no "nothing else" property for a non-web report.
  - Whether this is a weakening is door 5088's to judge (A3).

## 4. The ledger, red by design, and the drafted sentences
- **From the indexed copy:** `Ran 3 tests in 0.686s` · `FAILED (failures=1)`. The single refusal is "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes".
- **The drafted file:** its sha256 is `cf5b2beb23bc56298d57…`, matching the prefix. `diff` against the tip's ledger (which `cmp`s equal to main's) shows 5 changed lines: counts AMBER 60→61, RED 63→62, and rows J-1, J-1.interrupted and J-1.outsider.
- **Applied in the copy:** `Ran 3 tests in 0.690s` · `OK`.

**Each sentence against the code:**
- **J-1, "On a fictional campus the web receipt carries a link that opens that one report's status to whoever holds it":** true.
  - `ReportPage.tsx:197` renders `<a href={`/r/${receipt}`}>` when `receipt` is non-null (W1 and W1b green).
  - Minting happens only if `synthetic`.
- **"a texter is given no link yet":** true. `receipt_door.token` has one caller, `create_report` (grep of `packages` and `web/src`).
- **J-1.interrupted, the AMBER clauses:**
  - "returning with the link, on any device or day": true. There is no session, and the token has no time field.
  - "on a fictional campus and while the operator-session secret is unrotated": true, but incomplete (A4).
  - "④ opens her receipt on another client": true (`:565–571`).
  - "her report id at the door is refused exactly as a link that opens nothing": true. `(status, text)` equality at `:576–579`, and my drive found 1 distinct body.
  - "the route census … finds no read on the member surface (`/api/reports`)": true. ④'s exact list at `:556` is the two POSTs.
- **J-1.outsider:**
  - "keyed by the capability her web receipt carries and never by the report id": true (drive and M2).
  - "at every other state it says that state, or says it cannot say, in his seated sentences where their slots fill and in the hand's marked drafts otherwise, on a fictional campus only": true (the state table above).
  - **The D-1 sentence:** whitespace-normalised, it is found verbatim in the docstring, in PLAN-V2 and in the drafted ledger (`True`/`True`/`True`), and it matches `_mac`'s key.
  - "every page carries "DRAFT, not locked"": true. `ride_back._html` appends it, and the drive found exactly 1 per page, refusal and outage pages included.
  - "no SMS or email carries the link": true (one caller).
  - **"a campus that is not fictional gets no receipt and the refusal page for every link":** true for every link that can exist on such a campus, as driven. During a database outage, a link that verifies gets the outage page instead (A5). The telling stays fictional-only, so I do not count it false.

**No drafted sentence is false.**

## 5. The EM-1 collision
- **The three inputs:** `git -C W show` of journey 1 at `a2eed0dfb`, at `50385f18f` (EM-1, sha256 `c3284e34…`) and at `98d3f142b` (`d7fee6f1…`). Each `cmp`s equal to the maker's copy.
- **The merge:** `git merge-file -p em1 base mb1` gives conflicts = 1, block `:103`–`:146`.
- **The splice:** the maker's `hunk.txt` spliced into that block is byte-equal to the maker's `resolved.py` (`True`). Its sha256 is **`3da3905f9f98d2b5a77ad0550efb340409e2c111b5e0599e6e2eccd41ba22fe4`** and it is 54,902 bytes.
- **The assert calls (AST):** base 96, EM-1 96, MB-1 98, resolved 98.
  - EM-1 changes no assertion: its code with docstrings stripped equals main's (`True`). The resolved file's code with docstrings stripped equals MB-1's (`True`).
  - The resolved multiset equals the three-way result, base − (removed by either) + (added by either): `True`.
  - The naive union of the two tips' multisets reports 5 assertions not in the resolved file. All 5 are main's assertions that MB-1 strikes (the retired-route ones) and that EM-1 merely inherits (`True`). So nothing either tip *added or kept by choice* is lost.
- **EM-1 has moved** to `a947eb415`, but its journey 1 is unchanged since `50385f18f` (`git diff --quiet` exit 0). The resolution still applies.

## 6. The appeals collision (read only)
At `127cf5edf` (main is an ancestor), appeals extends `report_read`/`ReportReadOut` on the retired route and adds `receipt_token`. The maker's four items are right:
1. `contested`/`answered` become receipt-door rows.
2. The un-anchored appeal's read by appeal id needs its own capability.
3. Two capabilities for one report is the hand's choice, a fork with ruling 252 (door 5050's A7).
4. Journey 1 ⑦ and appeals' re-binding.

The list is incomplete. I would add three more mechanical items:
- **(5)** `test_appeals.py` reads `GET /api/reports/{id}` at 7 sites (`:196, :247, :414, :529, :697, :763, :832`). Its `NotYours` refusal is defined as byte-equal to that route's 404 (door 5011's B1). That anchor disappears.
- **(6)** Both rewrite `create_report`'s tail: MB-1's mint only when `synthetic`, against appeals' `secrets.token_urlsafe(32)` minted on every campus and passed into `submit_report`.
- **(7)** Appeals adds `<Deflection reportId={result.report_id} queued={false} />` (its `ReportPage.tsx:134`) without the `receipt` prop that MB-1 makes required. The composed file would fail `tsc -b` in `npm run build`.

Appeals has moved to `f18b868ee` since the pin (+9 lines in `ReportPage.tsx`). **On the bytes I judge (over `a2eed0dfb`, with no appeals on main), none of this is behaviour MB-1's door must carry.** If appeals lands first, MB-1's re-cut gets new bytes and is owed a fresh door.

## 7. Modules, once each, one per call
Every Python run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5087 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`, on Python 3.14.3.

| module | result |
|---|---|
| `test_member_door` | `Ran 6 tests in 22.373s` · `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 25.182s` · `OK` |
| `test_deflection_channel` | `Ran 12 tests in 22.204s` · `OK` |
| `test_disposition_preflight` | `Ran 6 tests in 18.784s` · `OK` |
| `test_console` | `Ran 54 tests in 17.844s` · `OK` |
| `test_api` | `Ran 23 tests in 40.936s` · `OK` |
| `test_migrations` | `Ran 10 tests in 0.449s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 37.318s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 19.094s` · `OK` |
| `test_stranger` | `Ran 34 tests in 4.819s` · `OK` (the contract binds `d7fee6f1…`) |
| `test_pii` | `Ran 18 tests in 18.263s` · `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.963s` · `OK` |
| `test_capability_ledger` (indexed copy) | `FAILED (failures=1)`, the one by-design J-1.outsider refusal; `OK` with the drafted rows |

- **Web:** `npm --prefix <export>/web ci` exited 0 ("added 167 packages … 6 vulnerabilities (2 moderate, 3 high, 1 critical)"; I changed nothing). `npm … test` exited 0: `Test Files 11 passed (11)` · `Tests 375 passed (375)`, W1/W1b ✓.
- **Map:** `tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard** over `git diff -U0 a2eed0dfb 98d3f142b` (walls excluded): 30 files, 5,448 added lines, checked per line and per file joined.
  - The 15 non-carried files (1,575 lines): **no hits**.
  - The 15 carried records (3,873 lines): **no hits**.
- **Other checks:**
  - The 17 carried-evidence sha256 prefixes equal the READMEs' tables.
  - `d3c31be4c` is not an ancestor of main (exit 1).
  - `web/src` is byte-equal from `c9d9b1cc2` to the tip, and main's `web/` and `design/` equal r17's (both exit 0).
  - The register's assertion counts re-derive exactly: journey 1 96/97/98; preflight 47→50, its method 4→7; deflection 43, its method 5→5; member_door 51→52.
  - The 13 journey-1 line citations I spot-checked in 32a/32b are correct.

## 8. The partition
I ran `evals/statespec_shards.py`'s own `discover`/`partition(mods, 6)`/`check_complete`, with `SPINE_TESTS_ROOT` set to each tree.
- **Main:** 154 modules, `[26, 26, 26, 26, 25, 25]`, `[]`.
- **Tip:** **155** modules, **`[26, 26, 26, 26, 26, 25]`**, problems `[]`. `test_member_door` is in **shard 5**, with `test_damper` beside it. 78 of main's 154 modules change shard.
- **Local "Ran … in" times for five of shard 5's 26 modules:** `test_route` 56.091 s, `test_notice_page` 39.992, `test_suite_integrity` 37.318, `test_damper` 22.419, `test_member_door` 22.373. Sum **178.193 s**; the other 21 are unmeasured.
- MB-1 adds one module of about 22 s locally. I see no local sign of risk against the workflow's stated 1800 s cap (`ai-code-gates.yml:21–22`), but **I cannot measure CI's per-shard wall**.

## 9. Close
- **W:** HEAD `98d3f142b09674b487f5176daaf3cfbb2903492c`, porcelain 0, branch unchanged.
- **H:** its porcelain shows exactly the hand's five entries.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5087` → `0`.
- **Deleted:** the export, the indexed copy, the main archive, the pristine copies, the count copies, the merge copies and `tip.tar`.

## BLOCKING
**None.**

## Advisory
- **A1. `design/ACCESSIBILITY_MATRIX.md:29` (row M) is false at the tip, and nothing enforces it.** It still says "The narrow GET `/api/reports/{report_id}` exists for a wrong not-campus verdict returned to triage".
  - The ledger rows are enforced: their test is red until they move. The matrix row is not: "no test reads it".
  - The maker's drafted row M, and its 3.1.1 correction, are true of the code. `app.py:1281` and `:1415` emit `<html lang=en>`, and so does `ride_back._html`.
  - They must ride this landing, or main carries a false matrix row.
- **A2. Two leak shapes survive all four witnesses**, each shown live by a probe: the report id spelled as `uuid.hex` in a hidden span on every status page, and the card id in a response header.
  - Cheapest cure: compare `r.text` byte for byte with the expected page (4819's alternative cure), and compare the full header set, not only the three `_PAGE_HEADERS` keys.
  - For door 5088: the hex shape is in 4819 B1's class, because main's whole-answer equality at ⑥/⑥b would have refused any added content. The header shape is not, because main compared no headers.
- **A3. The returned page's raw non-disclosure has a single witness:** journey 1 `:833`, for a web report.
  - `test_member_door` drives no returned state.
  - The deflection tooth (the non-web return) compares `<p>`/`<h1>` only.
  - Cheap cure: an M5 returned case (an unbound file).
- **A4. J-1.interrupted's "while the operator-session secret is unrotated" omits "and set".**
  - With `SPINE_SESSION_SECRET` unset, each process signs with an ephemeral key (`session.py:285–295`), so a receipt fails after a restart and across workers.
  - Door 4818's A5 (this, and that receipts never expire) is still not named in `receipt_door.py`'s docstring.
- **A5. Precision only: J-1.outsider's "the refusal page for every link".** A validly signed link on a non-fictional campus gets the 503 outage page while the database is down (driven). The fictional-only telling it supports holds.
- **A6. J-1.interrupted's evidence cell names only `DOOR-4818.md`,** a REFUSED report on the old bytes. The landing should add this door's report (the maker says so too).
- **A7. Rule 36 (`STANDING_AUTHORITY.md:143`):** entries 32a–32e cite ruling 235 in `exchange/RULINGS_2026-10-11.md`, which is absent at the landing's base (`git show 98d3f142b:exchange/RULINGS_2026-10-11.md` → exit 128).
  - A records landing must carry it first, or the citation must change. This is the analogue of door 4818's A1.
  - The brief placed ruling 125 in that file. It is at `exchange/RULINGS_2026-09-30.md:27`.
- **A8. `_role`'s ceiling, measured:** a role-typed node labelled with a person's name prints ("given to Dana Example").
  - The docstring's "never shows … an operator's name" therefore rests on graph labels being role names.
  - Door 4818's U2 (the role filter) and U1/U3/U4 are still unwitnessed (A2/A3 there).
- **A9. Appeals re-homing: add items (5)–(7) of §6 to the maker's four.** Both neighbours have moved since their pins: appeals is now `f18b868ee`, EM-1 `a947eb415`.
- **A10. Carried, disclosed:** the two picked map commits' messages say "153 → 154", which is false on this base. History is append-only; the regeneration `1eb503ebb` is correct.

## Could not verify
- **CI:** CI's per-shard wall times, and CI's Python 3.12. Every run here was 3.14.3 on this machine.
- **Not run:** `npm run build` (not in my brief). The web bytes equal those door 4818 built at `c9d9b1cc`.
- **Never-line:** the full oracle and an actual `tools/stranger.py` replay.
- **Outside a test process:** a real browser or assistive technology, and the deploy's access log, which records the receipt in the path (PLAN-V2 §1.8, disclosed).
- **The `resolved` base by direct fixture** (refused by the CHECK). It is covered only through M1's real walk.
- **The S:50 place-filled received branch** (no lawful path).
- **Witness maker 4766's claimed unique σ for the deflection tooth.** Not re-driven.
- **The two git-ls-files modules saw a reduced tree.** They ran on a copy without the 43 walled files, which CI has.

**My slips, disclosed:**
- I issued the first `test_deflection_channel` and `test_disposition_preflight` runs in one tool block, which may have run concurrently on the same container name. Both said `OK`. I re-ran each alone (both `OK`), and the table uses the re-runs.
- One `grep` printed `exchange/RULINGS_2026-10-11.md:73`, which holds ruling 252's selection text, into my context. I do not reproduce it.
- No walled path was opened.

SAFE
