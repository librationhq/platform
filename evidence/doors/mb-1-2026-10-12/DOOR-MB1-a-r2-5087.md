*Saved verbatim by the orchestrating hand from worker 5087's round-2 SubagentHandback message (DOOR-MB1-a round 2, the ordinary door over MB-1's round 2 and ruling 123's condition 1 on journey 1, 98d3f142b..db89321a7; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:58 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5087, round 2: the ordinary door on MB-1's round-2 delta (`98d3f142b..db89321a7`, `claude/mb1-recut-5080`)

Worker 5087. I ran report-only: nothing edited, committed, pushed or fetched, no `gh`, no agents spawned. I wrote only under `<scratchpad>/5087/` (`logs/r2-*`, `scripts/drive2.py`, `scripts/sab.py`, `scripts/probe.py`, `scripts/mfcheck.py`).

**Verdict: SAFE, with no blocking finding.** Every cure I asked for is real: the four shapes red, the M5 returned case red first, the words true. I sign journey 1's round-2 bytes (item 4). One new advisory: the A8 sentence says "addresses" where the guard checks only email addresses (A1).

## Opening, measured
- **Clock** (`date`, IST): started Mon Oct 12 11:42:56, closed 11:56:53.
- **W:** HEAD `db89321a77e298cbfa467c5c88e9bcd054e9a361`, branch `claude/mb1-recut-5080`, porcelain 0 lines. Containers named 5087: 0. H's porcelain: the hand's 5 entries.
- **The delta:** `git log --oneline 98d3f142b..db89321a7` lists 8 commits (`cc0f717eb` … `db89321a7`). Numstat: register +75; `receipt_door.py` +8 −1; deflection +13 −1; preflight +7 −1; journey 1 +55 −0; member_door +27 −1; `stranger_sources.json` +1 −1.
- **No product code moved:**
  - `app.py` and `web/` are unchanged (`git diff --quiet` exit 0).
  - `receipt_door.py`'s executable AST with docstrings stripped is equal at round 1 and round 2 (`True`).
  - The map is unchanged.
- **Export:** `git archive db89321a7 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. A `find` for walled or hold-close names returns `0`. The indexed copy holds 1,776 files.
- **Read whole:** the maker's round-2 report and door 5088's refusal.

## 1. My A2 and A3 as built
**What I read.**
- **Journey 1:**
  - `_page_html` (`:295`) builds the expected bytes from the *expected* sentences through `ride_back._html`'s shell. It does not call `render`.
  - `_page_headers` (`:323`) is the three `_PAGE_HEADERS` plus content-length and content-type, nothing else.
  - Both are asserted at ④ (`:615`, `:617`) and in `shown` (`:788`, `:792`), so at all five calls.
- **`test_member_door`:** `_says` asserts the same at `:197`, `:200`, so every M-case.
- **Deflection and preflight:** they assert `text == _page_html(_page_texts(text))` and the header set. That expectation is derived from the page itself. Combined with their callers' exact word lists, it covers the whole page, because an extra `<p>` fails the words, and anything outside `<p>`/`<h1>` (a `<title>`, a span, an attribute, a header) fails the bytes.

**My two surviving shapes, re-driven.** Each was restored afterwards, and `cmp` against the `db89321a7` blobs exited 0 for all four touched files.

| shape | journey 1 | `test_member_door` | also |
|---|---|---|---|
| `shex`: report id as `uuid.hex` in a hidden span, every page | `FAILED` at `:615` (`"…</p><span hidden>f51b…" != "…</p></body></html>"`) | `FAILED (failures=2)`: M1 `:260`, M5 `:475`, both via `_says :197` | deflection `FAILED` at `read :282` (called `:292`); preflight `FAILED` at `status :170` (called `:176`) |
| `shdr`: card id in an `X-Card` header | `FAILED` at `:617` (`Lists differ: … ('x-card', …)`) | `FAILED (failures=2)`: M1 `:260`, M5 `:475`, both via `_says :200` | not run in deflection or preflight (both now compare the header set, by reading) |

**M5's returned case, red first.**
- My returned-page-only report-id leak was `OK` in `test_member_door` at `98d3f142b` (my round 1, the hole).
- At `db89321a7` it is `FAILED` at M5 `:525` (the case at `:514–526`), via `_says :191`, the raw loop, which runs before the byte compare.

**The builder judged against the live product** (`scripts/drive2.py`, fresh DB, exit 0, `FAILURES: []`). For 15 states I checked each of these:
- 200, nothing staged, exactly one mark;
- `_page_texts` equals my expected list, which I built from the door's constants by hand;
- `r.text == _page_html(expected)` **and** `r.text ==` a literal shell I wrote in the script, independent of `ride_back._html`;
- the whole header set equals `_page_headers`.

The 15 states: received, routing_exception, routed role+place, routed with the markup label `Loop <Wing> & Annex` (escaped), routed to a person-ref owner, work_done ±place, closed_unverified ±place, closed_not_campus, reopened, returned, triaged with no verdict error, merged, active/none.

- The refusal page (404) and the outage page (503) equal both builders too.
- A control: an out-of-`<p>` addition keeps `_page_texts` unchanged and changes the bytes.
- **Two different reports at the same state give byte-identical pages.** received = triaged-without-error, sha256 `fa459993fe8b…`; merged = active/none, `042898242013…`. The page carries nothing specific to a report.
- **The shared-shell ceiling** (`_page_html`'s `ponytail:`) cannot hide a leak specific to one report. `ride_back._html(title, *parts)` takes no report input, and today the page equals the literal shell.

## 2. My A4 and door 4818's A5
- **The docstring** (`3738c2061`, `receipt_door.py:47–51`) names both ceilings:
  - "a receipt never expires (PLAN-V2 F-6, his to set)". PLAN-V2 `:621` is F-6 "no expiry", and `read()` has no time check.
  - With `SPINE_SESSION_SECRET` unset, "each process signs with its own ephemeral key (`session._secret`)". This is true (`session.py:285–295`).
- **The drafted ledger** (`…/scratchpad/5080/ledger/CAPABILITY_LEDGER.drafted.md`, sha256 `4c1673778ab28a3f…`) differs from round 1's (`cf5b2beb23bc5629…`, kept as `.r1.md`) only on line 230. J-1.interrupted now reads "while the operator-session secret is set and unrotated (J-1.outsider's D-1; unset, each process signs with an ephemeral key, so a receipt fails after a restart and across workers)". That is true.
- **The ledger test, from the indexed copy:**
  - At the tip: `FAILED (failures=1)`, the one by-design refusal ("J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes").
  - With the drafted file in place: count lines `state AMBER: 61` / `state RED: 62`, and `Ran 3 tests in 0.672s` · `OK`. Its truth test asserts that the refusals from `check()` and `_id_refusals()` are `[]`.

## 3. My A8 (`b1dea6292`): is the sentence exact? Not quite
- The sentence (`receipt_door.py:25–27`): "The register checks addresses and telephone numbers, not names, so a role-typed node labelled with a person's name prints that name: only the graph's labels keep a person off this page."
- `pii.non_fictional_pii` (`pii.py:170–182`) checks only **email** addresses outside the registered domain, and **phone** numbers outside the allowed fiction range.
- The conclusion is exact; I drove it in round 1 ("given to Dana Example").
- But "addresses" unqualified can be read as postal addresses, which nothing checks. So the sentence understates the ceiling. Words-only cure, in A1.

## 4. Ruling 123, condition 1
- **The digest:** `shasum -a 256` of the exported journey 1 gives `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` (56,994 bytes).
- **The contract against main's:**
  - keys, `reviewed_base`, `required_ids` and file order are all equal;
  - only journey 1's digest differs;
  - all 14 bound files hash to the contract's values.
- **What I read:** journey 1's whole change from main, i.e. round 1's diff (read in round 1) plus round 2's +55. The new assertions are the four byte and header sites (`:615`, `:617`, `:788`, `:792`, the last two running at every `shown` call). The raw loops are kept: 7 values at ④, 8 at `shown`.
- **What I drove:** the product, in which every page `shown` and ④ expect equals `_page_html(texts)` and the literal shell, with the exact header set (item 1).
- **The new comments and docstrings are true of the bytes:**
  - `_page_html`: "not by `receipt_door.render`", "refuses anything the page adds beyond its words, in any element or attribute", "None for fewer than three texts".
  - `_page_headers`: "nothing else".
  - ④: "no id in any spelling, element or header".
  - `shown`: "what main's whole-answer `untold` and `told` refused, refused again". This holds and is a superset: main compared no headers.
- Assertion calls: 98 → 102. Still one test.

**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` on this base.**

- I do **not** sign the bytes resolved with EM-1 (`74bcd2e4…`). They carry EM-1's J-1.distress words, which describe EM-1's product. That needs its own door at landing.

## 5. The note (`a8fb39ad1` +6, `db89321a7` +69)
- **Append-only:** one hunk `@@ -851,3 +851,78 @@` at the file's end (853 lines before). No line removed.
- **Both verdicts quoted with paths:** each verbatim quote matches its source (`grep -c -F` → 1 each):
  - my "**Verdict: SAFE.** I found no blocking finding.", my BLOCKING "**None.**" and my last line `SAFE`;
  - 5088's B1 and B2 headings, its "## RULING 123 ANSWER" / "YES" (`:137–138`) and its last line `REFUSED`.
- **Every added assertion is quoted:** 98→102, 52→54, 43→45, 50→52. All four re-derive by AST.
- **The EM-1 resolution, recomputed by me:**
  - EM-1 is now `a947eb415`, and its journey 1 is unchanged since `50385f18f` (exit 0).
  - `git merge-file` gives 1 conflict (`:103–146`).
  - The round-1 `hunk.txt` spliced in equals the maker's `…/scratchpad/5080/mf2/resolved.py` (`True`): sha256 **`74bcd2e4f9b8b4c52507e3ba5a1d5d015e156d08493ef50d4e3c24c7707fe697`**, 57,830 bytes.
  - The assert multiset equals the exact three-way result (`True`): base 96, EM-1 96, MB-1 102, resolved 102.
  - With docstrings stripped, the resolved code equals MB-1's (`True`).
  - The 5 assertions in the naive union but not in the resolved file are main's assertions that MB-1 strikes.
- **The maker's report gives the scratch path as `…/5080/r2/` and `mf2/resolved.py`;** the file is at `…/5080/mf2/resolved.py`. A trivial slip.

## 6. Modules, once each, one per call (export; `SPINE_TEST_WORKER=5087`; Python 3.14.3)
| module | result |
|---|---|
| `test_member_door` | `Ran 6 tests in 20.744s` · `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 20.271s` · `OK` |
| `test_deflection_channel` | `Ran 12 tests in 19.122s` · `OK` |
| `test_disposition_preflight` | `Ran 6 tests in 17.378s` · `OK` |
| `test_console` | `Ran 54 tests in 16.583s` · `OK` |
| `test_api` | `Ran 23 tests in 39.359s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 39.581s` · `OK` |
| `test_fictional_register` (indexed) | `Ran 13 tests in 12.554s` · `OK` |
| `test_capability_ledger` (indexed) | `FAILED (failures=1)`, the by-design J-1.outsider refusal; `OK` with the drafted rows |

- **Web:** `npm --prefix <export>/web ci` exit 0 ("added 167 packages … 6 vulnerabilities (2 moderate, 3 high, 1 critical)"). `npm … test` exit 0: `Test Files 11 passed (11)` · `Tests 375 passed (375)`.
- **Map:** `tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Person-data guard** over `git diff -U0 98d3f142b db89321a7` (walls excluded): 7 files, **186** added lines (75/8/13/7/55/27/1), checked per line and per file joined. Hits: **none**.

## 7. Close
- W: HEAD `db89321a77e298cbfa467c5c88e9bcd054e9a361`, porcelain 0, both unchanged.
- `docker ps -a --format '{{.Names}}' | grep -c 5087` → `0`.
- The export, the indexed copy, the pristine and merge copies and the tar are deleted.

## BLOCKING
**None.**

## Advisory
- **A1. The A8 sentence (`receipt_door.py:25`) is not exact.** "The register checks addresses and telephone numbers" should name **email** addresses (and, strictly, only non-fictional ones). Postal addresses are unchecked too, so the ceiling is wider than the sentence says.
  - Words-only cure, for example: "The register checks email addresses and telephone numbers, not names or street addresses, …".
  - It touches no bound file, so it needs no re-binding.
- **A2. Round 1's landing conditions still stand,** untouched by design and left to the hand:
  - A1: the drafted matrix row M and the 3.1.1 correction ride the landing; nothing enforces them.
  - A6: this door's report goes into J-1.interrupted's evidence cell.
  - A7: ruling 235 in `exchange/RULINGS_2026-10-11.md` is absent at the base, so the records landing comes first (rule 36).
  - A9: appeals items (5)–(7).
- **A3. My signature on `3daaecf5…` is valid on this base only.** Whichever of MB-1 and EM-1 lands second owes an ordinary door on the resolved bytes (`74bcd2e4…` today) and a re-binding (door 5088's A5).
- **A4. The kept raw loops in journey 1 and `test_member_door` now add no refusal** beyond the byte compare; they constrain only the expectation itself. Removing them is a checker change, the hand's to weigh. No action is owed.

## Could not verify
- **Ruling 123's condition 2** is door 5088's to answer again. I re-drove only my own shapes and the returned case, not 5088's other-report and channel-keyed shapes; for those I read the maker's measured reds in the note.
- **CI** (shard walls, Python 3.12), the full oracle and an actual `tools/stranger.py` replay (never-line).
- **Not run:** `npm run build` and `test_stranger` (neither is in this brief). The contract binding I checked by hashing all 14 bound files against `stranger_sources.json`.
- **A real browser or assistive technology.**
- **The two ls-files modules saw a reduced tree.** They ran on a copy without the 43 walled files (I counted those names; I did not print or open them).
- **No walled path was opened.**

SAFE
