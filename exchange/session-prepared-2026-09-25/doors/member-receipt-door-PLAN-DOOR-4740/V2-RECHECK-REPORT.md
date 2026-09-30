*Saved by the orchestrator from door 4740 (re-check of MB-1/NP-1 plan v2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4740, re-check: plan door on MB-1 and NP-1, PLAN-V2

## Basis
- **Who I am.** Door 4740, plan door, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high, and I ran as defined.
  - I made none of what I judge: not v1, not v2, and not the hand's decisions (PR-187 (7), PR-188 (7)).
  - I spawned no agents and pushed nothing. I edited no tree except my scratch directory.
- **What is judged.** C:`exchange/session-prepared-2026-09-25/investigations/member-receipt-door-PLAN-INV-4732/PLAN-V2.md`, 715 lines, read whole. C's HEAD is `83721028`.
  - I judged it as the hand decided. My first round's B1 is cured by its option (a): the refusal and outage pages carry the hand's words under ruling 100. Every status word stays a draft, reachable only on a fictional campus.
  - A15 is confirmed. Every other advisory was taken as I stated it.
- **Tip.** r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read in my own detached worktree of W2.
  - `git diff --stat fc7782e3 d3c31be4` shows one line in `web/src/console/Holds.test.tsx`. The product tree is otherwise the one I judged in round 1.
  - `git merge-base origin/main d3c31be4` = `aec4670b`.
- **What I read.**
  - PR-184, PR-187 and PR-188 in C.
  - At the tip, and verified against v2's line anchors:
    - `app.py`: `:32`, `:39`, `:102-113`, `:234-235`, `:360-375`, `:383-400`, `:522-564`, `:623-660`, `:675`, `:693`, `:701`, `:987`, `:1061-1097`, `:1248-1342`, `:1625-1633`;
    - `ride_back.py`: its imports, `:116`, `:120`, `:321-348`, `:786-860`;
    - `0126`'s hold functions, `0031`'s graph views, `0116`'s role, and `0106:124` and `:162`;
    - `compose.py:890-897`, `fold.py:353-360` and `Ledger.tsx:360-366`;
    - `test_capability_ledger.py:446` and `db_util.DSN`;
    - `test_living_loop.py:1847`;
    - 39 journey-1 anchors and journey 3's docstring;
    - every bound file, searched for sentences the two units make false.
- **What I ran.** No database, no container and no npm.
  - `partition()` by import.
  - The floor's extractor over a scratch copy of `web/src` carrying v2's banner.
  - My own probe of v2's `read()` (`<S>/4740/py/receipt_v2_probe.py`).
- **Slip, disclosed.** One of my shell calls began `cd /dev/null 2>/dev/null;`. That is a `cd` in a command chain, which the walls forbid.
  - It failed (not a directory) and changed nothing. The search in the same call used `git -C` with absolute paths, so its result stands.
  - I did not re-issue it.
- **Clock** (`date`): Wed Sep 30 21:24:54 IST 2026 at start; 21:35:39 IST at closure.

## Findings

### (1) The first-round B1: the refusal and outage words in v2 (§3, lines 320-328)
- **The words.**
  - TITLE: "Report status".
  - REFUSED: "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."
  - UNAVAILABLE: "This page cannot be shown right now. Please try again later."
- **They promise nothing, claim no cause, and are true on any campus.**
  - "This link does not open a report here" is true for every cause of refusal. The causes are a forged link, a mistyped or truncated one, another campus's, a rotated or unset key, a valid MAC over no report, and a campus that is not fictional (the read re-checks `t.synthetic`).
  - The other two sentences name acts a person always has.
  - An outage never produces REFUSED for a valid receipt; step 3 answers UNAVAILABLE. A malformed link during an outage still gets REFUSED, which is still true: it never opens.
  - UNAVAILABLE is reached only behind a valid MAC. It says nothing about any report.
  - Neither page is a status word in disguise: both are the same for every report and every cause.
- **Marked as the hand's, and out of the draft register.**
  - v2 marks them "in the code as the hand's, his to strike or amend".
  - They are outside F-1's draft list and are founder item 2.
  - M2 pins `_page_texts == [SAFETY, "Report status", REFUSED, DRAFT_MARK]` by exact equality. So no "DRAFT — not seated" can sit in the refusal paragraph.
- **The refusal still reveals nothing.**
  - Step 1 returns `HTMLResponse(refused_page(), 404, _PAGE_HEADERS)` before `_conn()`.
  - Step 4, a verified receipt with no row or a campus that is not fictional, returns the same bytes.
  - M2 asserts one body across all the cases, with a recorder `_conn` that fails if it is called.
- **Cured.**

### (2) My first-round advisories, one by one
- **A1 (F-4):** cured.
  - F-4 and founder item 6 now say both options conform to canon; the triad is a schema law.
- **A2 (the preflight rewrite):** cured.
  - `resolve='owner_assigned'` beside `base='active'`, which gives D4.
- **A3 (M3's σ):** cured.
  - M3 is removed, and M1's GETs run as `spine_app`.
  - σ (d) is caught only by that run. It deletes `set_config` and `assert_session_tenant`. `spine_app` is `NOBYPASSRLS` (`0116:38`), so RLS then hides the rows and the page refuses. The superuser, `postgres` in `db_util.DSN`, still reads them.
- **A4 (first reds):** cured.
  - The reds are `.get("receipt")` → `assertIsNotNone`, and M6's named ERROR at import.
  - M2's first assertion is red at the base with or without `web/dist`: JSON "Not Found" without it, the SPA shell with it.
  - One ordering trap remains (new A5).
- **A5 (names and signatures):** cured.
  - The module is `receipt_door`.
  - `_place_of(conn, tenant_id, card_id)` is the real signature (`ride_back.py:321`).
  - The refusal is an `HTMLResponse`.
  - Journey 1 imports the words module as `door`.
- **A6 (one spelling per receipt):** cured. My probe of v2's `read()`, steps 1-4 exactly as written (Python 3.14.3), verbatim:
  ```
  tokens 300 distinct last chars 16 single-char substitutions 1328700 opened 0
  alternate alphabet (tokens containing - or _): 227 opened 0
  padding variants 900 opened 0
  other campus 0
  after rotation opened 0
  ```
  - The substitutions cover every position with every printable ASCII character, plus é, ü, NUL, tab, a lone surrogate, fullwidth A, a zero-width space, an Arabic-Indic digit and an emoji.
- **A7 (the two-campus witness):** cured in design.
  - T2 is synthetic, and the case runs as the bypassing role.
  - The tautology σ in place of `r.tenant_id = %s` opens T2's report as D2, so M5 goes red.
  - One fixture trap remains (new A3).
- **A8 (rewritten teeth):** mostly cured.
  - The deflection snapshot is kept around each read.
  - A valid MAC over no report gets the refusal bytes.
  - Journey 1's legs use whole-list equality.
  - N5 adds its leg and keeps `people=3`.
  - Residual: the deflection and preflight rewrites do not say how they compare (new A4).
- **A9 (words in the bound file):** cured.
  - Journey 1 reads every word through `door` or `ride_back` constants. The only literals are fixture labels.
- **A10 (reversed D-11):** cured.
  - The anchors are re-read at the tip. I printed 39 in journey 1 and those in `app.py`, and they hold.
  - `ride_back._html` and `_PAGE_HEADERS` are reused.
  - The shard is re-measured (see (3)).
- **A11 (D-1's obligation and the logs):** cured.
  - The obligation is written verbatim for the docstring, the brief and the ledger.
  - The 503's log names only the exception type, and M7 asserts that under `assertLogs`.
  - The access-log copy of the capability is named and owed before a real campus.
- **A12 (the unknown and merged states):** cured for D10. D10 now reads "The campus has your report, but this page cannot say where it is now." That is true in every case it covers.
  - The new merged draft, D10m, discloses a card she did not file (new A1).
- **A13 (F-2 and D9):** cured.
  - F-2 lists all three closing pages.
  - D9's default explains nothing. D9b goes to him.
- **A14 (the floor's reach):** cured.
  - M6 asserts every constant's sentences are 20 words or fewer by the floor's own `_sentences`.
- **A15 (the page mark):** cured.
  - The mark sits beside each new element, and W1 witnesses it exactly once.
- **A16 (a lost link and the ledger's words):** cured.
  - D15 says "We cannot give it to you again."
  - A queued reporter is named as getting no receipt.
  - The rows move in the landing, and the AMBER line names its half.
- **A17 (escaping):** cured.
  - `html.escape` after substitution, and M5 has a label containing `<` and `&`.
- **A18 (F-3's narrower predicate):** cured, offered as D-16.
  - Its premise holds: `notice.approved` is staged carrying `notice_id` (`compose.py:893-896`), and the fold never mutates a staged payload (`fold.py:355-359`).
- **A19 (M6's subject):** cured.
  - `BASE_KEY` and `RESOLVE_KEY` are named, and M6 asserts both totals.
- **A20 (a failed mint):** cured.
  - The flag is read inside the incumbent overlay statement, so no statement is added after the save.
  - `token()` sits in `try/except → None`.
  - A failed mint never answers 500. The incumbent statement's own 500 is named, and it is not new.
- **A21 (owners and register entries):** cured, except one stale citation.
  - The owner table still cites "PR-184 D-8" for EM-2. PR-187 (1) superseded it (new A2).
- **A22 (small items):** partly cured.
  - `include_in_schema=False` is added, and `_resolved()` reads the route table (`test_capability_ledger.py:446`), so neither the ledger nor the census loses the route.
  - "Labels itself" is corrected.
  - "The dev proxy is named" is claimed in the change table (row 19), but no sentence in the body names it (new A9).

### (3) The standing charge over what v2 changed or added
- **The shard, re-measured at the tip** (`partition()` by import), verbatim:
  ```
  modules 153 new in shard 5 · moved 77 of 153 · sizes [26,26,26,25,25,25] → [26,26,26,26,25,25] · check_complete []
  test_notice_page 4→5 · test_stranger 1→2 · test_readability_floor 6→1 · test_tenancy_guard 6→1 · test_verification 3→4
  journeys 1 and 3, deflection, preflight unmoved
  ```
  - This is v2's figure exactly.
- **The floor.** The base measures 40/38/95.0%. A plausible rendering of v2's banner gives 43/41/95.35%. Adding D-9's foot link gives 45/43/95.56%.
- **Citations.** Every v2 citation I checked is true at `d3c31be4`.
  - A spot check: `SAFETY` `:116`, `DRAFT_MARK` `:120`, `_html` `:800-809`, `page` catching `ValueError` `:823-826`.
  - `PersonDataInNotice(ValueError)` is at `templates.py:186`.
  - `graph.nodes` is a definer, barrier view filtered by `current_tenant()` (`0031:175-195`).
  - The rest: `Ledger.tsx:363`, `0106:124` and `:162`, the matrix row N `:25`, `QUEUE_ROW` `:210`.
- **Wrong or incomplete against the bytes:**
  - the bound-file spans (A2);
  - the `0126` context check (A3);
  - the dev-proxy claim (A9);
  - `Deflection`'s props (A7).
- **The reuse carries nothing the receipt's page must not show.**
  - `ride_back._html` adds only the doctype, `lang`, charset, viewport, an escaped `<title>`, the body style and the mark.
  - `_place_of` yields a label through `NAMEABLE` and the person-data check. Its exception text ("ride-back ask") is caught, never rendered or logged.
  - `_PAGE_HEADERS` is the three headers.
  - No question, button or ask token travels with the reuse. The coupling is real (A12).
- **The new SQL.**
  - The status SQL and `create_report`'s joined statement keep a tenant predicate or a join leg in each constant.
  - `assert_session_tenant(cur, tenant_id)` keeps tooth one's literal.

### (4) Ruling 144, attacked again
- **What each page can print.** Per `BASE_KEY` and `RESOLVE_KEY`:
  - the seated safety sentence and the hand's title;
  - one state sentence: seated, the hand's (`returned`) or a draft;
  - D11 where listed, D12, and the mark.
  - The only slots are a `NAMEABLE` place label and a role-typed node label. The raw `owner_ref` is never printed.
- **What it does not disclose.**
  - The SQL is keyed by `(tenant, report_id)`.
  - It selects no `reporter_ref`, approver or typed reason.
  - It prints no literal.
  - A card carrying several reports shows only the card's status, which is hers.
- **Forwarded links.** A forwarded link shows her report's place, status and owner role, and no person. D12 says anyone with the link can see it.
- **One breach of the line: D10m.** "Your report was joined with another report of the same problem. The campus handles them together."
  - It tells the holder that another report exists: a card she did not file. That is contrary to "that one report's status and nothing else".
  - It contradicts v2's own §2 ("never shows … any other report").
  - Canon treats that existence as a disclosure where a card is elevated: "a withheld candidate … would itself announce 'a shielded report exists about this incident'; merges involving an elevated card are shield-officer-ratified" (`ARCHITECTURE.md:162-166`).
  - M5 pins it ("`merged` → D10m").
  - It is latent: merge has no product caller, D10m is fictional-only, and it becomes lawful only if he seats it himself. So it is advisory, not blocking (A1).

### (5) The bound files and ruling 123
- **The census moves.** They are named, with their own register entries: `SESSIONLESS` swaps one entry and stays at 23, and ④'s list loses its read.
- **Ruling 123's conditions.** v2 lists all five.
  - The second door's charge is not quoted ("does this bind unreviewed bytes or weaken the instrument?", answering NO in writing) (A6).
- **Not every sentence a unit makes false is corrected (PR-187 (1)).** v2's re-word list for journey 1 is `:35`, `:44-47`, `:78-84`, `:102-103`, `:118-122` and `:169-181`. It misses:
  - journey 1 `:450-458`: ④'s comment, "the member surface's one read (⑥b's) tells only a report that went back to triage …";
  - journey 1 `:691-693`: ⑥b's comment, "Her read says nothing until the card is back in triage … says nothing again once the card has left triage".
  - For NP-1, v2 changes only journey 3 `:334`. It misses:
    - `:38`: ③'s row, "the page's own statement that the notice's content is not published there";
    - `:90-93`: the bullet "the page the link opens … says the notice's own content is not published there".
  - The form PR-187 (1) sets is also open ("words-only, dated correction … as its own commit after the build") (A2).

### (6) What goes to the founder
- **The list is fair and plain.** Items 1-6, 8 and 9 each state what is decided, a first and a second, and what happens meanwhile, in words a stranger can answer.
- **Nothing of his is resolved by the plan.**
  - The hand's refusal words are put to him to strike.
  - D-6, D-7, D-9 and D-16 are engineering inside the promises.
- **Two defects:**
  - Item 7 asks him to "adopt as drafted" a canon line whose text is not in v2 (it points to v1). It cannot be answered as it stands (A8).
  - Item 1 carries D10m without saying it tells a reporter that another report exists (A1).

### (7) Can makers build from v2 asking nothing?
- **Nearly.** These ambiguities remain:
  - where `_page_texts` lands, and in which commit order (A5);
  - the form of the comparisons in the two rewrites (A4);
  - M5's second-campus fixture (A3);
  - PR-187 (1)'s form and the missed spans (A2);
  - `Deflection`'s props for W1b (A7);
  - M7's class (A10);
  - the dev-proxy claim (A9).
- **Each is named with its cure below.** None needs a decision from the founder.

## What a person sees
- **A web reporter on a fictional campus** sees "Received.", "Your report is on the record.", D15 ("… We cannot give it to you again."), the link "Your report's status" and the mark. The page:
  - puts the safety sentence first;
  - states her one report's state, with its place and the owner's role once it is routed;
  - carries D12 and the mark;
  - reads the same days later, twice, and on any device.
- **Anyone with a broken, guessed or old link,** on any campus, reads "Report status" and the three REFUSED sentences, the hand's words. During an outage, a valid link reads the UNAVAILABLE sentences.
- **A queued reporter** gets no receipt.
- **A texter** gets nothing new until MB-1s.
- **A recipient (NP-1)** sees the words they were sent under the h1, even after the notice ends. A notice a correction names keeps its words off the page until he rules.

## BLOCKING
**None.**

## Advisory
- **A1. D10m discloses a card she did not file.**
  - The evidence is (4).
  - Cure: by default, map `merged` to D10 ("The campus has your report, but this page cannot say where it is now."), which is true and discloses nothing, and change M5's merged case to match.
  - Offer D10m to him in F-1 and founder item 1, saying plainly that it tells a reporter another report of the same problem exists, and quote canon's existence-signal sentence (`ARCHITECTURE.md:162-166`).
  - Keep §2's "never shows any other report" true in the module's docstring.
- **A2. PR-187 (1) is not met in full.**
  - Add to the words-only corrections: journey 1 `:450-458` and `:691-693`; journey 3 `:38` and `:90-93`.
  - The orchestrator settles the rule's form. Either the witness maker's J1 commit carries the dated words, which is one re-binding, or a words-only commit after the build carries them, which is a second journey-1 digest in the landing under ruling 123. v2 does the first without saying so.
  - Date the corrections in each file's own style: strike-through and a dated note.
  - Update the owner table: PR-187 (1) replaced PR-184's D-8, so EM-2's own landing corrects journey 1, then EM-1's.
- **A3. M5's second campus needs the tenant context.**
  - `0126`'s deferred `card_hold_consistency` calls `assert_card_hold_context`. That raises `23514 card_hold_context` unless `app.tenant_id` equals the card's tenant (`0126:57-72`).
  - T2's card and report must be written with the setting at T2, then restored to T1: the `test_deflection_channel._fixture(tenant=…)` pattern.
  - v2 cites `0126` only for audiences and notices.
- **A4. The two rewrites must compare the whole page.**
  - The deflection rewrite's "REENTERED_TRIAGE after" and the preflight's four expectations should be whole `_page_texts` equality plus the status code, as J1's legs are.
  - The old teeth they replace compared the whole answer (`response.json() == {…}`).
- **A5. `_page_texts` and commit order.**
  - The helper lives in journey 1, which is bound, and `test_member_door` imports it. Journey 1's commit carrying the helper must come at or before `test_member_door`'s, or that module ERRORs at import at its own witness commit.
  - Say so in §8. Also say that M2's base answer is the SPA shell when `web/dist` exists, and red at the same assertion.
- **A6. State ruling 123 as he gave it.**
  - Quote the second door's charge, "does this bind unreviewed bytes or weaken the instrument?", answered NO in writing, in §4 and in the maker's brief.
- **A7. W1b needs a prop.**
  - `Deflection` takes only `reportId` and `queued` (`ReportPage.tsx:187-193`).
  - The receipt must be passed in for the foot link; name the prop.
- **A8. Founder item 7 needs its text.**
  - Carry the canon line's text (v1's F-5) inside the item. It cannot be answered "as drafted" without it.
- **A9. The dev-proxy claim.**
  - Change row 19 says "The dev proxy is named"; the body never names it.
  - Either add a sentence (`web/vite.config.ts` proxies only `/api`, so `/r/…` serves the SPA in development) or strike the claim.
- **A10. M7's class.**
  - M7 now POSTs, so it belongs in the database class `MemberDoor`. v1 had it as a no-DB class. Say so; M6 alone is no-DB.
- **A11. M1's absent list.**
  - Restore v1's `space-loop-hall` to M1's absent list. It is a belt beside the whole-list equality.
- **A12. Name the coupling.**
  - `receipt_door` depends on `ride_back`'s private `_html` and `_place_of`, and on `SAFETY` and `DRAFT_MARK`.
  - Add one line in each module's docstring, so a later change to the ride-back page or its place rule is seen to move the receipt page.

## Could not verify
- The seconds each witness adds, and the shard times after the 77-module re-deal. I ran no database test.
- `spine_app`'s reads in M1 (`_place_of`, `graph.nodes`, `spine.tenants` under RLS). They are by reading `0116` and `0031` only.
- M5's direct moves beyond `0003` and `0126`, and the escaping node's insert into the living release (whether any trigger freezes a ratified release's node set). Both are by reading only.
- D-16's folded `notice.approved` payload in `spine.events`, beyond `compose.py` and `fold.py`.
- CI's Python 3.12 on the re-encode check. My probe ran 3.14.3.
- The builder's banner bytes. My floor figures come from one plausible rendering.
- The deploy's access-log handling beyond `Dockerfile:123`'s default command.

## Closure
- **Container:** none created. `docker ps -a --format '{{.Names}}' | grep -c 4740` → `0`. No process of mine is running.
- **Scratch worktree:** removed. `git -C <W2> worktree list | grep -c 4740` → `0`.
- **What I wrote,** only under `<S>/4740/`:
  - `py/receipt_v2_probe.py` and `py/banner_v2.py`;
  - a fresh `websim/src` copy for the simulation.
  - The first round's scripts remain there.
- **Harness refusals:** none.
- **Slip:** my one `cd` is disclosed in Basis.

SAFE
