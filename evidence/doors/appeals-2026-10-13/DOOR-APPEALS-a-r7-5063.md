*Saved verbatim by the orchestrating hand from door 5063's round-7 SubagentHandback message (DOOR-APPEALS-a round 7 under §4.8b over the appeals' round 8, `82fb510fa..f96b80351`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:24 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 7 under §4.8b: ordinary door over the appeals' round 8 (`82fb510fa..f96b80351`, branch `claude/appeals-recut-4976`)

Worker 5063, report-only. I built none of this. I edited, committed, pushed and fetched nothing, ran no `gh` and no gate, and touched neither H nor another worker's container. All writes went under `<scratchpad>/5063/r7/`. Times are IST from `date`: I started at 12:59:24 and closed at 13:23:22 on Tue Oct 13 2026.

**Verdict: SAFE. My round-6 B1 is cured.**
- **The fix:** an emergency written on her receipt page now gets the §5.8 deflection page. When the contest holds her card, the render is sealed once, the card moves to `contact_attempted`, and the next sweep takes it.
- **A queued emergency** is told plainly that it waits in line.
- **The witnesses bite,** and my two extra probes hold.
- **One advisory worth fixing before landing:** a database fault exactly between the contest and its seal answers a bare 500 (A1).

## Measured opening and close

- **W:** HEAD `f96b803518c8f537255e6c7faa03723453ac3af2` at 12:59:24 and at 13:23:22. `status --porcelain --ignored` printed 0 lines at both times.
- **The delta:**
  - `82fb510fa` is an ancestor, and `rev-list --count` gives 3.
  - `7 files changed, 291 insertions(+), 9 deletions(-)`. Each commit's numstat equals the maker's table.
  - Walled paths: 0.
  - Journey 1 and `tools/stranger_sources.json` are unchanged (`git diff --quiet` rc=0). Journey 1's sha256 is still `754072608c3c…`, and `check_source` on the indexed tip gives PASS.
- **Containers named 5063:** 0 at the start and 0 at the close. I removed my own after the runs.
- **The export:**
  - `git archive f96b80351` excluding `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: 0 walled names, 1,781 files, plus an indexed copy.
  - The manifest at the close shows 0 non-OK files and 0 `__pycache__` directories.
  - Every sabotage was restored from `git show f96b80351:<path>`, and `cmp` gave rc=0 each time.
  - Both copies and the tar are deleted. The logs stay in `s/`.
- **No receipt printed:** 0 receipt-shaped strings across my 21 logs. No walled path was opened.

## Mandate, item by item

**1. B1's cure (`01e50ae6c`).** I read `_contest_from_page` whole.
- **The order:** the receipt is read with no database. Then `ReportIn`, then the contest in one connection, then `status`. Only then, if the words trip the wire, `deflection_page(queued=…)`. When the contest was not queued, the route calls the member page's own callback `deflection_rendered`. That is the same function served at `POST /api/reports/{report_id}/deflection-rendered` (`app.py:456`). It swallows only `HTTPException`.

Driven through `TestClient(app)` on a fresh 5063 database (`drive.py`):

| case | answer | `redirect.deflection_sealed` | card |
|---|---|---|---|
| (a) emergency, live card | 200, title = the deflection heading; safety line, heading, both sentences, "We received…", the mark | 1 | `contact_attempted`; a sweep gives `[('waiting_proof', None, 'callback_stage')]` |
| (b) the same emergency POSTed again (mine) | 200, deflection again; 1 appeal (collapse) | **still 1** | still one episode after another sweep |
| (b′) a different emergency, same page | 200; 2 appeals | still 1 | unchanged |
| (c) emergency on a `closed_not_campus` card | 200, deflection | 0 (the 409 is swallowed) | unchanged `none` |
| (d) calm contest | her status page | 0 | unchanged |
| (e) her own emergency report never rendered (`engaged`), then a contest | 200 | 0 → 1 | `contact_attempted` (heals) |
| (f) emergency on a full window | 200, last line "We saved what you said, but it is still waiting in line. Do not wait for it." | 0 | `none`; 1 queued row |

- **Bites,** each restored with `cmp` 0:
  - **Seal removed** (the maker's): RED `Lists differ: [(0,)] != [(1,)]`.
  - **Queued alarm told "received"** (the maker's): RED `…p>We received what you said… != …p>We saved what you said…`.
  - **Deflection without the safety line** (mine): (h) and (i) both RED, `…<h1>If someone may be in danger… != …<p>If this is an emergency, call 911…`.
  - **Second identical POST** (mine): one seal, as shown in row (b) above.
- **Is it the member page's deflection byte for byte?**
  - **No, and it does not claim to be.** The words are reused; the HTML is not. The member page's JSX puts both sentences in one `<p>` with `<strong>`, then adds two more paragraphs and the receipt link. The server page gives each sentence its own drafted `<p>`, and its last line is new.
  - **Text against text:** the heading is equal (True). The two sentences equal the member page's first paragraph with JSX whitespace collapsed (True; em dash included).
  - **The rest is new:** the server page's last sentences are new words, under the DRAFT mark.

**2. 5064's A1/A2 as witnessed** (`test_the_RECEIPT_PAGE_route_s_own_REFUSALS_store_NOTHING`).
- **F1 re-driven** (refused words filed anyway): RED `Tuples differ: (200, b"<!doctype html>…[1032 chars]ml>") != (422, …[930 chars]ml>")`.
- **The unsigned-receipt bite re-driven** (a connection opened before the receipt is read): RED `AssertionError: a connection opened for an unsigned receipt`.
- The witness also pins:
  - a 25,000-character, a blank and a NUL `why` each answer 422 with her page unchanged, and the counts are unchanged;
  - a mixed-MAC receipt and an appeal's own receipt are each refused byte for byte;
  - `read("A"*43)` returns None.

**3. My A1.** `appeal.py` is unchanged (`git diff --quiet` rc=0), so `WHY_NOT`'s four sentences are as I read them in round 6. The register sends them to his weekly lock under ruling 259 class 3, naming both sentences and pointing to my wording.

**4. The DRAFT words and the record.**
- **`SHEET-DRAFTS.md`** is +12/−0 (its first 42 lines `cmp` equal).
  - **The reused heading and two sentences** equal the member page's text (above).
  - **The two new sentences** are 12 and 17 words by `split()`.
  - **The other counts:** 9 for the heading, 8 and 13 for the two sentences.
  - **The fictional number:** `555-0199 (demo)` is in the fiction range.
- `test_readability_floor`: Ran 4, OK.
- **The register's round-8 note** is append-only (+68/−0, its first 1,465 lines `cmp` equal).
  - It quotes my "**Verdict: REFUSED, on one blocking finding.**" and my signing sentence, and 5064's "**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**". Each is exact against `DOOR-APPEALS-a-r6-5063.md` and `DOOR-APPEALS-b-r6-5064.md` (`grep -F` gives 1 each).
- **The "drafted 12:37" disclosure is true:** `8e83f662e`'s commit time is 12:36:32.
- **The revert line** (this round's three, then round 7's ten) matches `rev-list`.

**5. The multisets, by my own AST walk.**
- test_appeals: 176 → 193, with 0 removed and 17 added.
- test_member_door: 55 → 55. Only M6's word list grows, by the five strings (one added `said +=` line).

**6. Modules,** one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export or indexed copy> python3 -P -m unittest …`:

| module | result | wall (IST) |
|---|---|---|
| test_governed_handoff | Ran 91, OK (647.9 s); 1-min load 8.43 at start, 7.87 at end | 13:05:29–13:16:17 |
| test_readability_floor | Ran 4, OK | 13:05:46 |
| test_fictional_register (indexed) | Ran 13, OK | 13:05:47–13:06:00 |
| test_stranger (indexed) | Ran 34, OK | 13:06:00–13:06:06 |
| test_capability_ledger (indexed) | Ran 3, FAILED (failures=1): the one extra element is "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes" | 13:06:06 |
| test_appeals | Ran 41, OK | 13:17:00–13:17:40 |
| test_member_door | Ran 6, OK | 13:17:50–13:18:12 |
| test_journey_1_member_reports | Ran 1, OK | 13:18:23–13:18:49 |
| test_journey_5_verifier_establishes | Ran 1, OK | 13:18:59–13:19:23 |
| test_deflection_channel | Ran 12, OK | 13:19:32–13:19:52 |
| test_disposition_preflight | Ran 6, OK | 13:20:00–13:20:22 |
| test_human_act_actor | Ran 10, OK | 13:20:30–13:20:51 |
| test_console | Ran 54, OK | 13:20:59–13:21:19 |
| test_api | Ran 23, OK | 13:21:27–13:22:10 |
| test_suite_integrity | Ran 6, OK | 13:22:18–13:23:01 |

- **Totals:** 15 modules and 305 tests. 14 modules OK, plus MB-1's one by-design refusal and nothing else.
- **Concurrency:** the four no-database modules ran while `test_governed_handoff` was running. None of them starts a container.
- **The map:** `archmap --check` printed "byte-equal to regeneration".
- **Person-data:** one `git diff --no-renames --text -U0` per path gives 7 paths and **291 added lines** (2 / 68 / 12 / 21 / 33 / 152 / 3), with 0 line hits and `joined []`.

**Ruling 123:** journey 1's bytes did not move, so my signature at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` stands on this tip.

## BLOCKING

**None.**

## Advisory

- **A1. A database fault between the contest and its seal answers a bare 500, with no 911 on it.**
  - Driven: I made the route's second connection, the one `deflection_rendered` opens, fail with `psycopg.OperationalError`.
  - She got `500 Internal Server Error`, with no 911 on the page. The appeal was filed (1 row) and her card was left `engaged` with no seal.
  - Everywhere else on this route a database failure answers MB-1's outage page, which leads with the safety line.
  - The window is narrow: the fault has to land between two calls in one request. A one-line catch (`except (HTTPException, psycopg.Error)`) that still answers the deflection page would close it.
  - The same window inside the first block (after the commit, during `status`) answers the outage page, but leaves the card unsealed. That is a lesser case of the same thing.
- **A2. The seal on this route is the server's, made as the page is composed.**
  - It attests that the deflection was sent, not that she saw it.
  - `deflection_rendered`'s own text speaks of "the surface" confirming the render. MB-1 already says the callback proves no viewing.
  - No record should read this seal as "she saw the guidance".
- **A3. A queued emergency contest's card still engages at the drain with no render.** This matches a queued emergency report (ruling 246's lane, as I accepted in round 4). The page now says honestly that it waits. Noted only.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards.
- **A real browser:** the receipt-page route was driven only through `TestClient` posts. No web file moved, so I ran no web suite.
- **The A1 fault:** simulated by failing the route's second connection in-process. A real database fault at that instant was not reproduced.
- **Door 5064's read:** not observed. W's bytes did not change.

SAFE
