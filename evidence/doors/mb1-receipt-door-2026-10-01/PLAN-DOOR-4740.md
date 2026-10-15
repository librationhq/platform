*Saved by the orchestrator from door 4740 (the plan door on the receipt's door and the notice page)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4740: plan door on MB-1 (the receipt's door) and NP-1 (the notice page carries its guidance)

## Basis
- **Who I am.** I am door 4740, a plan door, running as Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined.
  - I wrote none of what I judge. I did not write the plan (investigator 4732's) or its brief. No witness or build exists yet.
  - I spawned no agents, pushed nothing and edited no tree except my own scratch directory.
- **What is judged.** C:`exchange/session-prepared-2026-09-25/investigations/member-receipt-door-PLAN-INV-4732/PLAN.md` (C at `822cd0bb`). I judged it as the hand amended it:
  - D-1 is taken, with its obligation recorded.
  - D-11 is reversed: the ride-back pair lands first, and MB-1 is built on top of it.
- **Tips.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, read in my own detached worktree of W2.
  - r17 = `fc7782e36257ec80994bf163e0258a5015ae37c5`, read through `git diff` and `git show`.
  - The plan read r17 at `8255e63d`. `git diff --stat 8255e63d fc7782e3 -- packages/spine/ride_back.py packages/spine/api/app.py` printed nothing, so the plan's r17 citations still hold at the tip.
  - `git diff --name-status aec4670b fc7782e3 -- packages/spine/tests/` gives eight `M` lines and no `A` line: r17 adds no test module.
- **What I read whole:**
  - both of my briefs, the plan, and the investigator's brief with `STANDING-PLAN-BRIEF-r17`;
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8, and `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 20–38;
  - `CHECKER_CHANGES.md` entries 1–4, 23 and 24, and the headings of the rest;
  - `RULINGS_2026-09-30.md` at `main`, and rulings 150–156 in C;
  - ruling 69 (`RULINGS_2026-09-24.md:305-320`) and ruling 100 (`RULINGS_2026-09-25.md:5-6`);
  - `SEATED_SENTENCES_2026-09-24.md`;
  - the program's MB-1, MB-2, MB-D, NP-1, VR-3, A1-2, EM-2 and AD-2 entries, and PR-171, PR-175 and PR-181.
- **Product bytes I read, at the lines the plan cites and beyond:**
  - `app.py` from the imports to `mount_console`;
  - `session._secret`, `_b64d`, `_sign` and `_verify_token`;
  - `send.signed_words`, the wire body and the email-stop token;
  - `templates._place`, `graph_release_in_force` and `NAMEABLE`;
  - `ROUTING_LITERALS`, `pii.non_fictional_pii` and `tenancy.assert_session_tenant`;
  - `route/apply.py`'s payloads and `override`, and `route/resolve.py`'s `reached`;
  - the statespec model, `correction.py` and `console_api`'s correction body;
  - extracts of migrations 0001, 0002, 0003, 0006, 0106 and 0116;
  - journey 1 whole, and journey 3 ②–③;
  - the cited tests in `test_notice_page`, `test_deflection_channel`, `test_disposition_preflight`, `test_tenancy_guard`, `test_readability_floor`, `test_capability_ledger`, `test_console_route_guard`, `test_api`, `test_health_seam` and `a11y.test.tsx`;
  - `ReportPage.tsx`, the ledger rows J-1, J-1.interrupted, J-1.outsider and J-3, the cited rows of the accessibility matrix, and the floors' AC-7 row;
  - r17's `ride_back.py` at `:100-125`, `:315-335` and `:780-815`, and r17's diffs of `app.py`, journey 1, the model and `stranger_sources.json`.
- **What I ran.** No database, no container and no npm. The runs were:
  - `partition()` by import (never `main()`);
  - the floor's own extractor, at `main` and over a scratch copy of `web/src`;
  - a pure-Python drive of §1.2's token.
  - The outputs are quoted below.
- **Clock** (`date`): Wed Sep 30 17:49:47 IST 2026 at the start; 18:16:14 IST at closure.

## Findings

### P. The standing plan-door charge: the plan against the bytes it names
- **What is true.** Every `app.py`, `send.py`, `session.py`, `templates.py`, migration, correction and confession anchor I checked is true at `main`.
  - I printed 24 of the journey-1 anchors the plan cites (`:178`, `:190`, `:192`, `:229`, `:231`, `:406`, `:410`, `:441`, `:454`, `:512`, `:516-519`, `:535`, `:542`, `:545`, `:601`, `:610`, `:660`, `:676`, `:684`, `:696`, `:702`, `:720`). Each is the line the plan says it is.
- **With D-11 reversed, the anchors move.** The pair's hunk headers give the moves:
  - `app.py`: +1 after `:31` (the `ride_back` import), +19 inside `notice_page`'s miss branch, and +46 after `_notice_html`;
  - journey 1: +18 after `SESSIONLESS` (+2, +2 and +14).
  - Makers need the anchors on the `main` that carries the pair (A10).
- **What is wrong or incomplete against the bytes, each with its advisory:**
  - M3's sabotage (σ) claim (A3);
  - the preflight rewrite's "active → D4" (A2);
  - the first reds of M3, M4, M5 and M7 (A4);
  - `_place`'s signature, a name collision, and the refusal's response type (A5);
  - F-4's reading of canon (A1);
  - D10 for a merged card (A12);
  - the post-commit failure of `create_report` missing from §1.7 (A20).
- **Design completeness.** The design is complete otherwise:
  - it is reads only, with no locks and autocommit statements;
  - opening the page is idempotent (a pure read, `no-store`);
  - there is a failure row for every event on the standing list.

### 1. The capability (§1.2)
- **My drive of the plan's `token()` and `read()`, exactly as written** (`<S>/4740/py/receipt_drive.py`, Python 3.14.3), verbatim:
  ```
  len 43 reads True
  x -> None · minus one -> None · plus one -> None · other campus -> None · raw report_id -> None
  zeroed MAC -> None · trailing '=' -> None · non-ascii -> None · surrogate -> None · space -> None
  last char g siblings that open the same report: ['h', 'i', 'j']
  std-alphabet spelling at 4 '-' -> '+' opens: True
  single-char flips (43 x 63) that still open her report: 3
  after rotation reads: None
  ```
- **Malformed, over-long, truncated, another campus's, unset or rotated key:** each is refused. Two spelling problems remain (A6):
  - the last character has four spellings, because its two low bits are ignored;
  - `+` and `/` stand in for `-` and `_`.
  - Neither is a forgery: each needs a genuine receipt. But M2's "one character flipped" can land on one of them.
- **Timing.**
  - Every branch before `compare_digest` depends only on the input's shape: its length, its base64 validity and its 32 bytes.
  - `compare_digest` compares equal-length 16-byte values.
  - Nothing tells a forger anything about the key.
- **Reusing `session._secret()` with a domain prefix is sound.**
  - A session MAC is taken over ASCII base64 text (`session.py:307`), which holds no NUL.
  - Email-stop's input is `b"libration.email-stop\x00"` + 32 bytes = 53 bytes (`send.py:1321-1324`). The receipt's input is `b"libration.receipt\x00"` + 32 bytes = 50 bytes.
  - Neither prefix is a prefix of the other, so the three input sets are disjoint.
- **The report id inside the token.**
  - Today it gives an outsider nothing the open queue does not: `QUEUE_ROW` carries `report_id` (journey 1 `:192-196`).
  - Once Q-13 closes, it keys the session-less render-seal route (`POST /api/reports/{report_id}/deflection-rendered`). That is the concrete reason D-1's upgrade trigger is right.
- **Connections and answers.**
  - Malformed and forged receipts are refused before `_conn()` (§1.3 step 1).
  - An unknown report reaches the database only behind a valid MAC, and it gets the same bytes.
  - The 503 is reachable only behind a valid MAC too, so a forger cannot tell the causes apart.

### 2. Ruling 144: "opens that one report's status and nothing else"
- **What each state's page shows.** Per §3's key table:
  - the seated safety sentence;
  - one state sentence: seated, the hand's (`returned`) or a draft;
  - D11 at received, unrouted, routed and reopened;
  - D12, and the mark.
- **Slots.** The only slots are `{place}` (through `_place`'s `NAMEABLE` gate and the person-data check) and `{owner role}` (a `graph.nodes` label for `duty_seat`, `response_team` or `org_unit`, with the raw `owner_ref` never printed).
- **Who sees it.** Whoever holds the link: the reporter, or anyone she forwards it to (D12 says so).
- **My attempts to make it disclose more:**
  - *Another report.* The SQL is keyed by `r.report_id` and `r.tenant_id`. A card with several reports shows the card's status, which is hers, and names no other report.
  - *Another person, or an operator's name or note.* No `reporter_ref`, approver, reopen reason, not-campus reason or override reason is selected. `manual_route`'s free-text `owner_ref` (`route/apply.py:617-624`) resolves to a role node or falls back to D4.
  - *An audience, a recipient or an internal literal.* None is selected, and the base literal is never printed.
  - *A card she did not file.* No.
  - One inaccuracy remains: D10 for a merged card (A12).
- **The refusal page is byte-identical for every refused case by design.** What it carries on a campus that is not fictional is B1.

### 3. The words
- **The seated words are byte-equal and used for their seated states.**
  - `:50`–`:55` match the register; `:52`–`:55` are used for their own dispositions.
  - `:53` ("is closed. The fix held.") is kept for `resolved` only. The plan honestly gives S:52 to `active`/`verified_resolved`, which is not yet closed (D-6).
  - The emergency sentence (`:12`, `:40`) is byte-equal to `SMS_SAFETY_LINE` (`app.py:233-234`), and r17's `SAFETY` is the precedent.
  - Reading "received (queued)" as the store's pre-routing states is the hand's reading, and it belongs in F-1.
  - Every unseated sentence is marked.
- **F-2 (b) is true and promises nothing the system cannot keep.** A not-campus verdict is always a named human's act (`early_not_campus` and `late_not_campus` are operator-ratified; `model.py`), so "report it again and say why" reaches a person. The choice is rightly his:
  - ruling 100: "any change to what a member … is promised or refused";
  - canon `ARCHITECTURE.md:1125-1126`.
  - F-2 leaves out two closing pages (A13).

### 4. One bar of signal, interrupted, returning, another device, a screen reader
- **The page itself.**
  - It is a server page with no script, fit for the floor's "one-bar network profile (400kbps/400ms/1%)" (`MERGED_FLOORS_PROPOSAL.md:59`).
  - It has no expiry and no session.
  - It gives byte-equal answers on a second fetch and on a fresh client.
  - The matrix rows the plan cites (`:58`, `:59`, `:65`, `:66`, `:68`, `:72`, `:76-77`, `:79`, `:81`, `:89`, `:101`) are the rows it quotes.
- **What remains:**
  - What a lost link means is not said to the person (A16).
  - No instrument reaches the new page's sentences (A14).

### 5. NP-1
- **The page's words are the wire's bytes before the link.**
  - `signed_words(artifact)` returns `artifact.get("rendered_body")`, the wire's `rendered` (`send.py:916`, `:1008`). The email stop lines come after the link.
  - Approvals are INSERT-only (`0006:189-192`).
  - A signed notice's `approval_id` cannot be re-pointed (`0106:206-216`).
  - The model has no edge from `notice_active` back to `pending_approval`.
  - So the words shown are the words that recipient was sent.
- **Notice states.**
  - `withdrawn` and `rejected` cannot follow a send: they come only from draft, pending_approval or approved (model; `app.py`'s `OVER_STATES` comment).
  - Resolved, expired and unknown-state notices show the words under their banner.
- **Paths F-3's default misses:**
  - the named unlinked correction, which the product route can make (`console_api.py:2524`: `corrects_notice_id: uuid.UUID | None = None`);
  - the time before any correction is issued, which is inherent.
- **No other path found.**
  - A correction is always on the notice's card (`correction.py:73-81`).
  - The route canonicalizes the id (`console_api.py:2613`), so the plan's text comparison matches.
- **F-4.** Canon's words are "Every notice carries the triad as NOT-NULL schema: **owner · approval · expiry/next-update**" (`ARCHITECTURE.md:529-530`). That is a law about the schema. I found no canon sentence on what the recipient's page prints. The plan's reading is wrong (A1). The fork itself is rightly his.

### 6. The instruments and the bound files
- **Ruling 123's five conditions** are all named in §4, as entry 23's precedent has them.
- **The moved privacy-boundary teeth** are each weaker as worded, or inconsistent:
  - deflection (A8 i);
  - preflight (A2);
  - journey 1's ⑥b and "told" legs (A8 ii, A9).
- **The census.** On r17 the swap in `SESSIONLESS` keeps its count at 23. ④'s census list loses its read. Both are census moves for the register (A21).
- **`test_tenancy_guard`.**
  - Tooth two reads each string constant (`_unscoped_statements`). Adjacent literals parse as one constant, and every statement in §1.3 carries `r.tenant_id = %s` or a join leg, so it passes.
  - Tooth one looks for the literal `assert_session_tenant(cur, tenant_id)`, which is the spelling the plan uses.
  - Its known blind spot (door 4722's A1, PR-175) is uncovered by the plan's witnesses (A7).
- **`ReportOut` gaining a field.** No test pins the whole POST body: my greps found only field reads (`test_intake_interstitial.py:92`, `test_journey_4…:350`).
- **Other instruments:**
  - `test_console_route_guard` takes a census of console routes only;
  - `test_access_matrix` counts database surfaces (none are added);
  - `test_api`'s OpenAPI legs read `ReportIn` and the 422 shapes (A22).

### 7. First reds, sabotages (σs), shard, seconds
- **The shard, by `partition()`** (`<S>/4740/py/shards.py`), verbatim:
  ```
  modules 153 new in shard 5 · moved 77 of 153
  sizes before [26, 26, 26, 25, 25, 25] after [26, 26, 26, 26, 25, 25] · check_complete []
  test_notice_page 4 -> 5 · test_stranger 1 -> 2 · test_readability_floor 6 -> 1 · test_tenancy_guard 6 -> 1
  journey 1 1 -> 1 · journey 3 3 -> 3 · test_deflection_channel 1 -> 1 · test_disposition_preflight 3 -> 3
  ```
  - This is the plan's figure exactly. It holds at r17, which adds no module.
- **First reds that read plausibly:** J1 ①, W1, N1, N2 and N4.
- **First reds and σs that do not hold as written:**
  - M2's order (A4);
  - M3, M4, M5 and M7 (A4);
  - M3's σ (A3);
  - M6's subject (A19).
- **Seconds** were not measured (Could not verify).

### 8. The cut
- **Maker and checker.** The witness maker is not the builder for MB-1 or NP-1.
- **`sms_inbound`** is untouched; MB-1s waits for the reserved-word unit (EM-2).
- **The pair's answer route** now lands first. MB-1 should reuse its `_PAGE_HEADERS` (A10).
- **AD-2** also touches `app.py`, but the program names no overlap with MB-1's functions.
- **Two shared files are unnamed in the owner table** (A21):
  - `test_disposition_preflight.py` is also A1-2's (program `:421`);
  - EM-2 may re-bind journey 1.

## What a person sees
- **A web reporter on a fictional campus** sees "Received." and D15, with a link, "Your report's status". The link opens a light page with:
  - the safety sentence first, then the status of her one report, with its place and the owner's role once it is routed;
  - one line saying anyone with the link can see it, and the mark.
  - It works days later, twice, and on another device.
  - If she closed the tab before keeping the link, it is gone. Nothing tells her so (A16).
- **A queued web reporter** gets no receipt at all.
- **A texter** gets nothing new until MB-1s.
- **Someone holding her forwarded link** sees her report's status and nothing about any person.
- **A guessed link** gets one flat page. On a campus that is not fictional, that page carries draft words (B1).
- **A recipient (NP-1)** sees the words they were sent, under the h1, even after the notice ends. A notice a correction names keeps today's page without its words until the founder rules (F-3).

## BLOCKING
**B1. The refusal page puts draft words in front of anyone, on any campus. That breaches ruling 69 and falsifies the plan's own enclosure claim.**
- **Ruling 69 (SR-5)** says builds "proceed on drafts marked 'DRAFT — not seated', never reachable by a real person" (`RULINGS_2026-09-24.md:305-320`).
- **The plan claims its door honours this:**
  - "It opens only on a fictional campus (SR-5)" (§1.1, plan line 170);
  - it never "renders a draft on a non-fictional campus" (§2, line 334).
- **But its first step refuses before any connection:** "If `None`: `REFUSED` (404), and no connection is opened" (§1.3, line 214). So the route cannot know the campus when it refuses.
- **The refusal page it serves** is "the safety sentence, D1, then D13" (§3, line 372). D1 ("Your report") and D13 are marked drafts.
- **So on any tenant whose `synthetic` is false,** `GET /r/<anything>` shows unseated draft words to whoever asks. The outage page D14 does the same for a holder of a receipt minted before a campus was flipped.
- **M2 pins those drafts into every refusal** ("the safety sentence and D13 in the body", line 515). The witnesses would lock the breach in.
- **It is latent today.** `0001:61-65` seeds the only tenant with `synthetic = true`. But it is in the design, and the cure changes M2 and the word list, so it must be settled before the witness maker is briefed.
- **To cure, the orchestrator picks one of three and the plan's §2, §3 and M2 follow it:**
  - **(a)** Record the refusal page's words and the outage page's words as the hand's own under ruling 100 ("wording seatings that change no promise"). The precedent is `REENTERED_TRIAGE` (`app.py:382-394`), which today is served on any campus. They would be marked as the hand's and put to him to strike, not marked "DRAFT — not seated". Note that the hand's reading of 144 says every word at the door is his to seat, so the choice must be recorded as a presumed ruling.
  - **(b)** Make the refusal draft-free: only the seated safety sentence and the mark.
  - **(c)** Read the campus flag in order to refuse. That costs a connection per forged link and gives up §1.3's no-connection property.
  - I would take (a) first, then (b).

## Advisory
- **A1. F-4 misstates canon to the founder.**
  - Canon `:529-530` is a schema law, and the approver's identity is a fact of the approval row (`ARCHITECTURE.md:567`). No canon text I found says what the recipient's page prints.
  - The page's own docstring and `test_notice_page.py:606-616` hold the build's reading ("it may name the STAFF accountable").
  - So "keep (canon)" and "a role, which would be his amendment of canon" are both wrong. Both options conform to canon.
  - Cure: reword F-4 before it reaches him. It stays his under ruling 100.
- **A2. The preflight rewrite contradicts the plan's own state table.**
  - Its card is made by `POST` (resolve defaults to `none`, per 0003), and only `base` is updated. So `active` + `none` gives `unknown` and D10, not the D4 the plan says (plan line 580 against lines 250 and 256).
  - Cure: set `resolve='owner_assigned'` (the effect of `routing_success`) or expect D10, and say which.
- **A3. M3's σ is refused by M1.**
  - `assert_session_tenant` raises `ValueError` whenever `app.tenant_id` is unset, on every role (`tenancy.py:78-115`). The route catches only `psycopg.Error`. So deleting `set_config` errors M1 as well.
  - "The superuser tests stay green under this σ" is false of the plan's own design.
  - Cure: run M1's GETs with `_conn` patched to `SET ROLE spine_app` (the pattern at `test_deflection_channel.py:276-292`) and drop M3, or name a σ that only M3 refuses.
- **A4. Several predicted first reds would be ERRORs, not the named assertions.**
  - M5 builds every case with `receipt.token`, so it fails at import.
  - M7 needs a valid token.
  - M3 and M4 read `created.json()["receipt"]`, which raises KeyError at the base.
  - M2's case list calls `receipt.token`.
  - Cure: M2 asserts on `/r/x` first; M3 and M4 use `.get("receipt")`; M5 and M7 are disclosed as red by ERROR (as M6 is) or restructured.
- **A5. Names and signatures a literal maker would get wrong.**
  - The route parameter `receipt: str` shadows the imported module `receipt`, so `receipt.read(receipt, …)` raises AttributeError and every request 500s.
  - Journey 1's ① already binds `receipt = self._report(...)` (a dict), so "⑥b … `receipt.REENTERED_TRIAGE`" reads a dict.
  - `templates._place` is `(conn, *, tenant_id, entities)` (`templates.py:289`); the plan omits `tenant_id`.
  - An `HTTPException` under `response_class=HTMLResponse` answers JSON, so the refusal must be returned as `HTMLResponse(status_code=404)`.
  - Cure: import the module under another name and say so in §1.3 and §5.
- **A6. The receipt has more than one spelling.**
  - The evidence is my drive in §1.
  - Cure (one line): before comparing, re-encode the 32 decoded bytes and require equality with the input. That makes every flip in M2 a refusal.
- **A7. There is no two-tenant witness for the status SQL.**
  - Tooth two's `_SCOPING` accepts the join leg `\w+\.tenant_id = \w+\.tenant_id` (`test_tenancy_guard.py:199-210`). A tautology in place of `r.tenant_id = %s` stays green, which is door 4722's A1 lesson.
  - Cure: add to M5 a receipt `receipt.token(T1, <a second campus's report>)`, expected to get the refusal bytes; σ: `r.tenant_id = %s` → `true`.
- **A8. The rewritten teeth must refuse at least what the old ones refused.**
  - **(i) Deflection.** The old test asserts `self._snapshot(report) == before` around the read and refuses an unknown id (`test_deflection_channel.py:264-270`). The rewrite names neither. Keep the snapshot, and add a case with a valid MAC over no report, `receipt.token(self.tenant, uuid4())`.
  - **(ii) Journey 1's ⑥b.** It compared the whole answer (`:697-699`). "A 200 page containing REENTERED_TRIAGE" is only containment. Compare the whole page, or its extracted sentences exactly, and do the same for each `told(...)`.
  - **(iii) N5.** It should add a leg with `email=True, people=2`, never replace the `people=3` leg.
- **A9. Journey 1 would pin draft words as literals in a bound file.**
  - Every weekly seating would then force another ruling-123 re-binding.
  - Cure: reference the words through the module's constants, as ⑥b already does.
- **A10. Consequences of reversing D-11.**
  - The anchors move (see P).
  - Reuse r17's `_PAGE_HEADERS`.
  - The plan's own trigger for its third page-shell copy ("fold them into one when r17 lands") fires before MB-1 is built. Reuse `ride_back._html` (the same `(title, *parts)`, and it appends the mark), or say why not.
  - Re-measure the shard at the build's base.
- **A11. The D-1 obligation is not yet in the plan's words.**
  - It is missing from §1.2's bullets and `ponytail:` mark (plan lines 201-205) and from §8's ledger moves.
  - The maker's brief, the module's docstring and the ledger line must say it: before any real campus, a dedicated receipt key held as current plus previous, or option (b)'s stored token, is owed.
  - Also say that the 503 log line carries neither the receipt nor the report id. And say that the capability rides in the access-log path, as `/n/{token}` does.
- **A12. D10 is false for a merged card.**
  - "Could not be read" is untrue there: the state was read. It is latent, because merge has no product caller (`worker.py:435`: "needs §5.2's card merge, which is unbuilt").
  - Cure: reword D10 so it is true in every case it covers, or give `merged` its own draft.
- **A13. F-2 and F-1 are incomplete.**
  - The seated appeal link sits "on every closing sentence" (`SEATED_SENTENCES…:57`). The closed-verified and closed-unverified pages (S:53, S:54) also omit it until MB-4. F-2 should list them.
  - F-1 should ask him how D9 reads during a harm-correction reopen, in light of the confession guard (`ARCHITECTURE.md:1148-1152`).
- **A14. No instrument reaches the new page's sentences.**
  - `_surface_sentences()` reads only `web/src/**/*.tsx`.
  - At `main` I measured "member 40 short 38 pct 95.0000", the plan's figure. With a plausible D15 banner in a scratch copy I measured "member 44 short 42 pct 95.4545".
  - The server page's D1–D14 and seated sentences are outside every check.
  - Cure: M6 asserts each sentence of the words table is 20 words or fewer, or the plan names the gap.
- **A15. The changed SPA page owes the page mark.**
  - By the reading landing door 4716 gave for L8 (PR-181 (1): no element added or moved, no mark), MB-1 adds an element to `ReportPage`: a link and words. D-9 adds one to the deflection.
  - So "DRAFT, not locked" is owed once on each. §1.5 has only the per-sentence "DRAFT — not seated".
  - W1 should witness the mark. This is the orchestrator's reading to confirm.
- **A16. What a lost link means, and the ledger's words.**
  - The ledger row J-1.interrupted is about a member who "lost the page before reading her receipt" (journey 1 ④). MB-1 does not change that path, so the move RED→AMBER must say which half moved.
  - D15 should say the link cannot be recovered yet (the queued banner's W2-A1 precedent).
  - §3 should say a queued web reporter gets no receipt at all.
  - The rows J-1, J-1.interrupted and J-1.outsider (`CAPABILITY_LEDGER.md:222`, `:230`, `:238`) and the matrix's row M (`:29`) name `GET /api/reports/{report_id}`. They must change in the same landing as the route.
- **A17. Escaping is not named.**
  - §1.4 does not say that `{place}` and `{owner role}` are escaped, and graph labels are data.
  - Cure: name `html.escape` for every slot, and give M5 a case whose label contains `<` or `&`.
- **A18. F-3's ceiling can be narrowed in SQL.**
  - Also match a correction whose `corrects_event_id` names an event of this notice.
  - Offer it to the orchestrator. F-3 stays his.
- **A19. M6's subject is underspecified.**
  - "`{b.value for b in model.Base}` equals the map's keys" does not fit a table where `active` maps to several keys.
  - Cure: name the structure M6 reads.
- **A20. `create_report` can 500 after the report is saved.**
  - Minting adds a statement after the report has committed (autocommit, `app.py:149-155`). If it fails, the member reads "Not received" (`ReportPage.tsx:153-158`) and reports twice.
  - Cure: read `t.synthetic` in the same statement as the overlay read (one JOIN), let a failed mint answer `receipt: null`, and add the case to §1.7.
- **A21. The owner table and the register are incomplete.**
  - Name `test_disposition_preflight.py` as A1-2's too (program `:421`).
  - EM-2 may re-bind journey 1: land one at a time.
  - By PR-175 (8)'s precedent, name the census moves (`SESSIONLESS` and ④'s list) and the preflight REPLACE as their own register entries.
- **A22. Small items.**
  - The vite dev server proxies only `/api` (`web/vite.config.ts`), so in development `/r/…` serves the SPA.
  - `/r/{receipt}` advertises a 422 it never answers; the SMS route removes its own (`app.py:86-93`).
  - §1.6's "the signed body labels itself" is not true of `ordinary.critical`, which opens with `{instruction}` (`0106:122-128`).

## Could not verify
- The seconds that M1–M7, J1 and N1–N5 add, and the shard times after the 77-module re-deal. I ran no database test.
- CI's Python 3.12 behaviour for the sibling last characters and the `+`/`/` spellings. I drove 3.14.3 only.
- Whether the `html.parser` extraction equals a multi-line signed body. The templates are one line, but `{instruction}` is a human's text.
- The builder's banner bytes. My floor simulation is one plausible rendering.
- Whether EM-2's plan re-binds journey 1. I read only its brief's owner line.
- The page on a real one-bar network, or with a screen reader. No page exists yet.

## Closure
- **Container:** I created none. `docker ps -a --format '{{.Names}}' | grep -c 4740` → `0`. No volume and no process of mine is running.
- **Scratch worktree:** removed. `git -C <W2> worktree list | grep -c 4740` → `0`.
- **What I wrote,** only under `<S>/4740/`:
  - `py/` (`shards.py`, `floor.py`, `banner.py`, `receipt_drive.py`);
  - `ride_back_fc77.py` (a `git show` extract);
  - `websim/src` (a copy of `web/src` for the simulation; no tree was edited).
- **Harness refusals:** none.

REFUSED
