*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): measured at `origin/main` `96a6c051` (25 September 2026) unless a branch is named inside; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# JP-5 — What is said about Libration, and what the platform supports

Investigator JP-5 (Opus 5.5, xhigh). Report only: I made nothing, landed nothing, and spawned no agents. I wrote this one file. My throwaway worktree was `~/Work/.libration-platform-worktrees/JP-5`, detached at `96a6c051`, and I removed it at the end (`git worktree remove`, exit 0). I also made a shallow clone of the public verifier mirror, in my scratchpad only.

## 0 · What I read, and how I graded

**The tips.**

| repository | tip | how I read it |
|---|---|---|
| Platform `origin/main` | `96a6c05129f70a03cc4f224ec58ea096cd113305` | The brief's `96a6c051`, unmoved. `git fetch -q origin` exited 0, then `rev-parse origin/main`. |
| Libration Website | `556d9bcc`, committed Thu Aug 20 13:56 2026 +0530 | Local `main` equals remote `main` (`git ls-remote`). |
| Libration Continuity AI Demo | `aa202488`, Thu Aug 20 13:55 2026 +0530 | Local equals remote. |
| Libration Design System | `e0742e33`, Thu Aug 20 13:56 2026 +0530 | Local equals remote. |

All three sister repositories were last changed on 2026-08-20, 36 days before this reading.

**The live site.** `WebFetch https://libration.ai/` returned the same headlines as the repository: the hero, the gap, the card, the pilot, the console, the trust gates, the call to action and the footer. That fetch returns a summary of headlines, so it is not a byte comparison.

**The walls.** I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*` or any `.env`, and nothing in the vault. Every search either named its paths or excluded the three walled lanes, and no search printed a line from a walled path. Migration 0104's own comment names a vault path. I cite the migration and did not open that path. On the public site's console preview, a real person's full name and initials appear as the signed-in operator (`src/ui/scenes/ConsolePreview.tsx:105`, `:126-127`). That is a person-data class; I name only the class and the location.

**How I graded.**
- **The ledger at `96a6c051`.** It has 204 rows. I re-ran its checker:
  - `PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` printed `Ran 3 tests in 0.919s` / `OK`, exit 0.
  - `python3 -m packages.spine.tests.test_capability_ledger` printed GREEN 54 · AMBER 58 · RED 62 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 1. That sums to 204 and equals the file's own block (`exchange/CAPABILITY_LEDGER.md:99-115`).
- **The grades.**
  - **SUPPORTED, PROVEN** means a GREEN row: a door on `main` cites the witness.
  - An AMBER row is **SUPPORTED, BUILT NOT PROVEN**. That holds even where a rehearsal door drove the witness and signed SAFE. This is the conservative reading, and I chose it on purpose.
  - Where a document and the code disagree, I grade by the code and cite both.
- **What I did not run.** No database-backed test. Platform facts rest on the ledger, the code as read, the route table and door reports on `main`.

### The eight facts that frame every grade below

1. **Nothing has ever reached a real person.** `packages/spine/notify/sms.py:6-8` says: "NOTHING in this repo can reach a phone: there is no provider, no credential, no network". The ledger agrees: I-1 and I-3 are AMBER, and the Twilio and SES adapters (G-I-1g, G-I-3g) are WAITS-FOUNDER (`exchange/CAPABILITY_LEDGER.md:207`, `:209`, `:234`, `:236`).
2. **No running process has a model.** I-7 (AMBER, `:240`) quotes `understand/router.py:24`: "The mind stays unconfigured, by name". The last real-provider record is `evals/records/the-62-final.json`. Its fields, read with `json.load`, are `ran_at` 2026-08-26T20:23:54Z, `cases_run` 59 and `passed` 12. I did not read the definition of `passed`.
3. **No deployment exists, and Phase 1 permits none.**
   - Platform `README.md:13-14`: "Synthetic campus only: no real campus data, no real sends, no production deploys in Phase 1."
   - Cloud is I-12, SCOPE-PHASE-2 (`:245`).
   - Ruling 85 (`exchange/RULINGS_2026-09-24.md:847-850`): "Twilio waits for the conversation to become a pilot; AWS/ECS stays Phase 2."
4. **There is no perception.** `perception_self_report` exists only as a word in the channel vocabulary (`packages/spine/intake/intake.py:14-16`; `db/migrations/0004_intake_and_cures.sql:70`). No route, organ or caller produces it. SC-P5.perception is SCOPE-PHASE-5 (`:323`).
5. **No timing figure has ever been measured.** All 69 `ac` rows read `UNMEASURED` in the floor column; I tallied the column with a Python parse. `evidence/floors/` does not exist.
6. **The proof is real, but in any run it is anchored only by a local test authority.**
   - L-S8 is AMBER (`:131`). The production signer, G-I-6g, is WAITS-FOUNDER (`:211`).
   - The public verifier mirror lags `main`. The mirror `https://github.com/librationhq/libration-export-verifier` is at HEAD `fd8f5900` (2026-08-29). Its `verify_libration_export.py` has 328 lines and sha256 `ec323f1f…`; `main`'s has 539 lines and sha256 `1be52029…`.
   - This is G-J5-c, RED (`:206`).
7. **A member cannot follow up, see her record, or appeal.** J-1 is AMBER, J-1.interrupted RED, J-1.appeals RED, AC-13 RED, SC-standing RED and G-A13-a WAITS-FOUNDER (`:217`, `:225`, `:231`, `:144`, `:308`, `:184`).
8. **Ten console acts have an API route and no screen.** I classified the console's POST routes against the paths `web/src` calls. The ten are:
   - ratify
   - manual route
   - not-campus
   - notice withdraw
   - the typed instruction line
   - corrections
   - confessions
   - reopen
   - attest-verification
   - work-order close

   The ledger's own count is also ten (AC-7 `:138`, J-2 `:218`).

The platform's own "honest account" (`START_HERE.md` → the docstrings of `packages/spine/tests/test_walk_join.py` and `packages/spine/walk.py`; `exchange/THE_HANDOFF.md` §0.4) is right about exclusions 1 and 2: the stubbed model, and the send stopping at authorized-but-unsent.

**Its exclusion 3 is stale.** It says the assignment seals are "NOT in the ratified vocabulary — that ratification is founder-parked Q-18" (`test_walk_join.py:18-24`; `THE_HANDOFF.md:159-162`). The code disagrees:
- `db/migrations/0084_the_assignment_learns_its_words.sql:1` reads "Q-18 ratified: the assignment vocabulary lands". It was committed 2026-08-09.
- L-S5 (assign, acknowledge, reassign) is GREEN (`:126`, door 4522).
- Door 4552 captured a sealed `assign.acknowledged` in a GREEN export (`evidence/doors/m4-j2-2026-09-25/DOOR-4552.md:109`).

Anyone quoting the exclusions as `START_HERE.md` asks should say this one is out of date. Who amends the docstring and §0.4 is the hand's decision, carried out by a maker.

---

## 1 · CLAIMED, NOT SUPPORTED — ranked by how likely a campus customer meets it

Each entry reads: the claim (short, verbatim) · where · what the platform does today · the evidence. Website paths are relative to `~/Work/Libration Website`, demo paths to `~/Work/Libration Continuity AI Demo`, and platform paths to the repository at `96a6c051`.

**Exposure tiers.**
- **T1:** the first screens and link previews of libration.ai. Every prospect meets these.
- **T2:** deeper on libration.ai, where a buyer or reviewer reads.
- **T3:** demo.libration.ai, which is shown in sales and is `noindex`.
- **T4:** what a technical reviewer or auditor reads.
- **T5:** what a person meets once a pilot runs. Their exposure today is zero, because nothing sends.

### 1. [T1] "Routed, fixed, the people affected told, and proven — by first light."
- **Where:** `src/ui/scenes/Hero.tsx:141`, the second frame of the homepage.
- **Today:**
  - Routing: built (L-S3, AMBER).
  - "Fixed": a work order is drafted in the platform's own store. The CMMS stub "can never return `Created`" (I-8, `:241`).
  - "Told": nothing has ever been sent (fact 1).
  - "Proven": the export is anchored only by the local test authority (fact 6).
  - "By first light": no floor has been measured (fact 5).
- **The unsupported core** is "the people affected told". No provider exists.

### 2. [T1] "Or the building finds the fault first."
- **Where:** `src/ui/scenes/Hero.tsx:139`, the homepage's promise. The same idea appears in "One loop — whether a person reports it or the space does." (`src/ui/scenes/CardWalkthrough.tsx:229`).
- **Today:** there is no sensor intake of any kind (fact 4).
- **The other half is built:** "Report anything wrong." (`Hero.tsx:138`); see §3.

### 3. [T1/T2] The pilot section presents stories as a record
- **The claims:**
  - "Campus pilot evidence — five frames" (`src/ui/scenes/Pilot.tsx:101`, the tab list's label).
  - "And around the clock, the same loop" / "five more from the sealed record" (`Pilot.tsx:169-170`), each row chipped "Sealed" (`:177`).
  - Two of those rows are "Perceived" (`:38-39`).
- **Today:**
  - No pilot has run, and no real campus card has ever been sealed (platform `README.md:13-14`).
  - The five photographs are generated images. The website's own `CLAUDE.md:147` says "generated hyper-real from the founder-approved board briefs".
  - A reader can take this section as reported outcomes.

### 4. [T1/T2] The console preview credits the AI with routing and sending guidance
- **The claims:**
  - "AI · Routed → Facilities (cooling) + Residence Life (assist)" with the note "Parallel owners" (`src/ui/scenes/ConsolePreview.tsx:58`).
  - "AI · Recipient-safe guidance to the resident" at 3:13 a.m., four minutes after the report (`:60`).
  - The banner "Resident reached and moved to safety · targeted guidance to exactly the person it concerns" (`:186`).
- **Today, the bytes do the opposite:**
  - Routing: "**AI never routes** — it classified; the graph routes" (`packages/spine/route/resolve.py:12`). The router returns one duty seat plus backups, not parallel owners: "`owner_ref` is a DUTY SEAT, never a person" (`resolve.py:51-55`).
  - Sending: no notice leaves without a named human's signature. R-S7.approve and R-S7.reject are GREEN (§3).
  - Words: the machine "never authors member-facing prose". That is ruling D-086, quoted in `A45_NOTICE_TEMPLATES.md:3-8` and enacted by `db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql`.
  - Delivery: nothing can be sent at all (fact 1).
- **Also:** the card's "Facilities on the cooling, Residence Life to reach her" (`CardWalkthrough.tsx:56`, `:62`) claims two parallel owners, which the router does not produce.

### 5. [T2] "Workflows respected — Libration routes into the systems and owners you already use, under your policy — it does not replace them."
- **Where:** `src/ui/scenes/Trust.tsx:76-77`.
- **Today, no campus system is connected:**
  - CMMS: a stub (I-8).
  - Operator SSO: Phase 2 (I-9, `:242`).
  - SIS: Phase 2 (I-13, `:246`).
  - Pager: a seam with no wire (I-10, `:243`).
  - SMS and email: no provider (fact 1).
- **Onboarding a campus's ownership graph has no pipeline.** SC-P2.graph-pipeline is SCOPE-PHASE-2 (`:317`). I found no graph-authoring or onboarding module under `packages/spine` or `tools/`.

### 6. [T2] "Its judgment is bounded and appealable" — and every gate stamped "Sealed"
- **Where:** `Trust.tsx:45`. All five gates render "Sealed" (`Trust.tsx:49`, `:81`, `:116`, `:155`, `:189`). The page's own "Pending" form for an unmet covenant is written and unused (`Trust.tsx:196-203`).
- **Today:**
  - Nothing produces an appeal: AC-13 RED, J-1.appeals RED, G-A13-b RED (`:144`, `:231`, `:185`).
  - A human can override the machine's classification (ratify or route) only by API. Neither act has a screen (J-1.ambiguity, AMBER, `:223`).
- **The "bounded" half is built** (see §3).

### 7. [T2] "Asked to point it at people … it declines, and logs the refusal, no matter the contract."
- **Where:** `Trust.tsx:184-185`.
- **Today:**
  - There is no people-sensing capability to decline, and no mechanism that receives such a request or logs such a refusal.
  - I searched with `git grep -i "surveillance|attendance|dwell|who-is-where|watch (people|persons)"` over `packages`, `db/migrations` and `web/src`. It found only unrelated fixture words.
- **The restraint holds only because the capability is absent.** "Logs the refusal" has no code behind it.

### 8. [T2] The night-gap scene: the building senses, and the owner is paged
- **The claims:**
  - "Air · CO₂ rising · room sealed … 1180 ppm" (`src/ui/scenes/NightGap.tsx:57-60`).
  - "Caught 3:11 a.m. · owner paged 3:12 a.m. · Laboratory Operations · routed to a human" (`:68`).
  - "Water · riser pressure falling · basement line … Caught 1:58 a.m." (`:74-75`).
  - "It augments your CO and smoke alarms, never replaces them" (`:69`).
  - "the building should catch itself" (`:47`).
- **Today:**
  - There is no sensing (fact 4) and no alarm integration.
  - The pager is a seam. `packages/spine/paging.py:34` reads "THE CHANNEL IS THE SEAM". J-2.unavailable (`:227`) says "The after-hours page is a seam with no pager wire".
- **Supported:** the second half of `:69`, "a true emergency still goes to 911" (see §3).

### 9. [T2] The building door: corroboration and a vendor escalation chain
- **The claims:**
  - "3 signals — temperature + power + coolant pressure → routed to a human" (`CardWalkthrough.tsx:85`).
  - "a second opinion before it ever bothers a person" (`:92`).
  - "Lab Ops → Refrigeration → Vendor, escalated until resolved" (`:86`, `:93`).
- **Today:**
  - There is no perception and no corroboration of signals.
  - The vendor leg is the CMMS stub.
  - Escalation means stale clocks opening tasks for humans (J-2.unavailable). There is no chain to a vendor.

### 10. [T2] "she's told who's coming and when"
- **Where:** `CardWalkthrough.tsx:57`, `:63`; `ConsolePreview.tsx:60` ("Targeted: who's coming and when — not a broadcast").
- **Today:**
  - The ratified member-facing bodies carry no who and no when (`db/migrations/0104…sql:60-111`; the v2 bodies at `0106_the_signed_words_cannot_move.sql:122-160`).
  - An operator can add a typed instruction line, but only by API: `POST /notices/{id}/instruction` is not called from `web/src`.
  - The reporter's own return sentences are seated but not built (see §2).
  - Nothing sends.

### 11. [T2] Measured-looking figures with no "illustrative" label
- **The figures:**
  - "owner reached in 4 min" (`CardWalkthrough.tsx:70`, `:101`, rendered at `:311`).
  - "Sealed · 6 events logged · she was reached and safe in time" (`:58`).
  - "zero stale notices" (`:88`).
- **Today:** no floor has been measured (fact 5).
- **The design system's own rule asks for the label.** It says (`~/Work/Libration Design System/README.md:289-291`): "Proof figures are illustrative — labelled 'a single worked example, not an aggregate metric.' Before launch, either replace with verified numbers … or keep the explicit labelling."
- **The site does not carry it.** `git grep -i "illustrative|worked example|not an aggregate|simulated|fictional"` over the website's `src`, `public` and `index.html` finds only a CSS comment (`src/styles/console-preview.css:14`). The console preview does carry a "Preview" pill (`ConsolePreview.tsx:97`).

### 12. [T1] "From signal to resolution at AI speed."
- **Where:** `src/ui/SiteFooter/index.tsx:11`.
- **Today:**
  - No running process has a model (fact 2; G-I-7g WAITS-FOUNDER, `:212`).
  - Every notice waits for a named human's signature (§3).
  - No timing floor exists (fact 5).

### 13. [T2] Console features the real console does not have
- **Shown in the preview:**
  - "Search incidents, buildings, owners… ⌘K" (`ConsolePreview.tsx:104`).
  - The queues "Inbox / Active / Drafts / Archive" and the views "My incidents / By building / By owner" (`:113-122`).
  - A "Mark resolved" button (`:187`).
- **Today:**
  - `git grep -i "search|by building|by owner|my incidents|mark resolved|archive|inbox"` over non-test `web/src` returns one line only, a URL-parameter read (`web/src/console/ConsoleShell.tsx:705`).
  - The route table has no search route.
  - Closing a work order has no screen (fact 8).

### 14. [T2] The privacy page: "private raw reports … and data minimization"
- **Where:** `public/privacy.html:221-222`. The page frames these as "the product vision".
- **Today:**
  - The operator queue `GET /api/console/queue` answers without a session (`packages/spine/api/app.py:481-506`). It is declared open in `packages/spine/tests/test_console_route_guard.py:105-108`.
  - The queue serves every open card's `content_text`, that is, the reporter's own words (`packages/spine/console/queue.py:152`).
  - The ledger records the same: "the open queue answers anyone, with no ids, with every card's words beside its card and report ids" (J-1.interrupted, `:225`; the founder question Q-13).
  - Nothing sets `shield_level = 'elevated'` (AC-16, AMBER, `:147`).
  - Door 4550 measured that the gated export carries each reporter's contact, the SMS `endpoint_matched` flag and `tripwire.hit` to any operator seat (`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md:157-166`).
- **The page's other three items are supported:** role-scoped access, audit events and approved recipient notices (§3).

### 15. [T3] The demo's promise: "sensed, routed, sent, proven"
- **The claims:**
  - "Watch the whole governed response — sensed, routed, sent, proven — run on one real record you can re-verify yourself" (demo `index.html:9`, `:19`, `:29`).
  - "Watch Libration run the whole response loop" (`src/pulse/continuity/ColdOpen.tsx:85`).
  - The lane "reported in seconds · understood · owned by name · watched live · everyone affected told · sealed into proof" (`ColdOpen.tsx:7`).
  - "A person reports it — or the broken object reports itself." (`ColdOpen.tsx:236`).
  - "A building reported itself" (`src/pulse/continuity/Chooser.tsx:82`).
  - "Here the freezer reports itself … Two independent sensors on separate circuits agree" (`src/pulse/SecondDoor.tsx:151`, `:175`).
- **What the demo says about itself:** "A pure frontend, no backend, simulated data" (demo `README.md:4-5`). These are depictions, but the platform does not run them:
  - sensed: no (fact 4);
  - sent / everyone affected told: no (fact 1);
  - reported in seconds: no floor (fact 5);
  - owned by name: yes (L-S5 GREEN, §3).
- **The link previews drop the disclaimer.** The meta description ends "Simulated demo. Not an emergency system." (`index.html:9`). The `og:` and `twitter:` descriptions (`:19`, `:29`), which are what a shared link shows, do not carry it.

### 16. [T3] The demo on proof: "Forgery-resistant — A keyed signature (ECDSA P-256) signs the whole record" and "conditions and owners only, never people"
- **Where:** `src/pulse/continuity/ProofIntro.tsx:63-68`, `:78-79`. The same screen states its own limit honestly (`:70-73`).
- **Today:**
  - The platform signs nothing with an ECDSA key. `git grep -i -E "ecdsa|p-256|prime256v1|ed25519" origin/main -- packages verifier` exited 1: no match.
  - The platform's anchor is an RFC-3161 token from the local test authority, whose key we hold (I-5, AMBER, `:238`). There is no production signer (G-I-6g), and the second-signer writer is RED (G-A12-a, `:182`).
  - The platform's export carries reporters' contacts (door 4550, entry 14), so "never people" does not hold for it.

### 17. [T4] Verifier README: "RFC-3161 timestamp tokens from independent time authorities"
- **Where:** `verifier/README.md:3-5`. The same README links the public mirror (`:118`).
- **Today:**
  - No production path obtains a token from an independent authority (G-I-6g).
  - The two public authorities were "reached by the chartered act, by hand. No production signer posts to either" (I-6, `:239`).
  - A running deployment would anchor to the local test authority (I-5).
- **The public mirror lacks main's 2026-09-24 hardening,** which `verifier/README.md:77-84` describes: the imprint must equal the digest, the hash algorithm is checked, and the default certificate directory is switched off. Counts in the mirror against `main` (`grep -c`):
  - `algorithm`: 0 against 10;
  - `CApath`: 0 against 2;
  - `EQUAL`: 0 against 2.
- A stranger who downloads "our published verifier" from GitHub gets the weaker one (G-J5-c RED).

### 18. [T5] The member's receipt: "A named person owns what happens next; you can ask about this report with that reference."
- **Where:** `web/src/ReportPage.tsx:117-120`.
- **Today:**
  - No member route reads a report back: J-1 (`:217`) says "The member cannot follow up". J-1.interrupted is RED.
  - Routing's owner is "a DUTY SEAT, never a person" (`resolve.py:51`). A named person exists only after a dispatcher assigns one (L-S5).
  - When the sentence renders, the card is only `received`.
- **The page is a development surface:** "Reporting as member-demo@example.edu (local dev session — fictional)" (`ReportPage.tsx:15`, `:76`). There is no member session (G-A13-a WAITS-FOUNDER).

### 19. [T5] The ratified notice bodies: "Open the link in this message for what is known." / "… for what changed."
- **Where:** `db/migrations/0104…sql:63`, `:70`, `:78`, `:86`, `:93`, `:101`, `:108`, and the v2 bodies in `0106…sql:122-160`.
- **Today:** the link opens a page that says "This page carries the record of who authorized this notice. The notice's own content is not published here yet." (`packages/spine/api/app.py:1188-1189`). J-3 (`:219`) records "The page carries no content".
- **Every recipient would meet this** the day sending exists.

### 20. [internal] Present-tense product sentences in the repositories' own front matter
- `ARCHITECTURE.md:20`: "The Libration AI Platform runs the Current Goal's loop for real campuses". Its status header (`:3-4`) still reads "awaiting the founder's §8b lock word", although the lock was given on 2026-07-31 (platform `README.md:10-12`).
- Design System `README.md:3-5`: "a loop that keeps critical campus operations running through routed ownership, targeted guidance, stale-state control, and proof".
- Neither describes a running system (facts 1–3). Both are low exposure: one is an internal specification, the other a private repository.

---

## 2 · IN PROGRESS and AMBIGUOUS

### IN PROGRESS: owned and sequenced, with parts built

- **The campus partner pilot the website sells.**
  - **Where:** "Explore a campus partner pilot" (`src/ui/SiteHeader/index.tsx:28`); "Start with one campus route. Tell us the one route — or fault — you can't afford to miss. We'll map it with you." (`src/ui/scenes/PartnerCTA.tsx:15-16`); the form's reply "We'll reply within two business days with a short access-continuity pilot brief for your campus." (`worker/_lib/partner-interest-core.ts:8-9`).
  - **Done:** the loop's code is built as a skeleton on a fictional campus.
  - **Not done:**
    - deployment (I-12, Phase 2 by ruling 85);
    - SMS (G-I-1g, and ruling 85 says Twilio waits for the pilot);
    - email (G-I-3g);
    - the real model (G-I-7g);
    - the production signer (G-I-6g);
    - member sessions (G-A13-a), all four of these WAITS-FOUNDER;
    - the campus graph pipeline and SIS (SC-P2.graph-pipeline, SC-P2.sis).
  - **Governance:** the covenant fixes the day plural amendment becomes permanent to "the day Libration is first authorized to hold a real campus's reports … shadow use included" (`1_Vision.md:110`).
  - **The reply promise rests on a person.** The form writes to D1 and nothing in the code notifies anyone (`worker/index.ts:43-51`). The two-business-day reply depends on someone reading that table.
- **The seated person-facing sentences.** `exchange/SEATED_SENTENCES_2026-09-24.md` holds four sets, and none is built:
  - the ride-back (`:9-35`): G-LS-1 RED (`:148`);
  - the affected-sample ask (`:37-44`): no row found built;
  - the reporter's return (`:46-55`), including "This page will say what happens next.": SC-standing RED;
  - the appeal (`:57`), "Thank you. A person will read this.": G-A13-b RED.

  The file's own status line (`:5`): "Nothing here sends; no real person reads any of it until his word under ruling 20."
- **Real reach, and STOP on a real phone.** The seated "Reply STOP to opt out of routine texts." (`SEATED_SENTENCES_2026-09-24.md:12`, `:40`) is honoured in the store (§3). Real SMS waits on the founder's Twilio act (G-I-1g).

### AMBIGUOUS: the claim cannot be pinned to one capability

- **"Continuity AI for Institutions"** (website `index.html:13`, `:37`; `SiteHeader/index.tsx:99`; the demo's headers). This is a category name. See "AI" in §5.
- **"The continuity layer between campus reports, response, affected people, and institutional proof."** (`index.html:40`) and **"Route · Own · Prove — not 911, not CAD."** (`index.html:48`). Positioning, not a capability.
- **"Every routing decision, notice, and refusal is logged as evidence"** (`Trust.tsx:151`). It depends on which refusals are meant:
  - refusals of acts are sealed events: `notice.rejected`, `delivery.release_refused`, `redirect.deflection_sealed` (`web/src/console/lexicon.ts:205`, `:183`, `:237`);
  - refusals of requests write nothing, by design: R-S5.session "refuse without a session (401) and write nothing" (`:269`), and R-S5.body (`:271`).
- **"no autonomous escalation"** (`Trust.tsx:45`). The AI does not escalate. But the stale organ opens escalation tasks, and the page organ pages, on a clock with no human in the loop (organ:stale and organ:page; J-2.unavailable).
- **"Conditions, never identity"** (`Trust.tsx:111-112`). Nothing senses conditions today, and every report records its reporter's contact as `actor_ref` (door 4550, entry 14). So the claim cannot be tested as written.
- **"not a work-order system"** (Design System `README.md:286-287`). The platform drafts and closes work orders in its own store, "the production port" (L-S4, `:124`; I-8).
- **The privacy page's list of what is collected** (`public/privacy.html:211-213`). It omits that the form also stores the submitter's IP address (`worker/index.ts:37`, `:44-48`; `migrations/0001_partner_interest.sql:16`). This is an omission, not a false sentence.
- **`START_HERE.md`'s first paragraph:** "Libration runs the loop its covenant names … and proves afterward that it was handled". It is present tense, and the same paragraph qualifies it as "a walking skeleton of that loop on a fictional campus". Internal.

---

## 3 · SUPPORTED

### 3a · PROVEN: a GREEN row, and a door on `main` that cites its witness

A caveat covers every row that rests on door 4522. Its tree, `64b004d7`, "is not an ancestor of `main`: R-1 landed re-cut as `1ff71846`" (`exchange/CAPABILITY_LEDGER.md:27`). The ledger's checker accepts it, and I did not re-run those witnesses at `96a6c051`.

All four doors named below end with the verdict `SAFE`:
- door 4522: `evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md:19`, "**SAFE: no BEHAVIOUR or SECURITY defect found.**";
- door 4464: `evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md:361`;
- door 4450: `evidence/doors/u11d-protect-complete-2026-09-24/DOOR-4450.md:364`;
- door 4455: `evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md:208`.

| what is said, and where | ledger row | witness (module::Class::test) | door on `main` |
|---|---|---|---|
| A named human signs every notice, and a refused notice never flies. Said by the demo ("presses send in their own name", demo `README.md`) and the privacy page's "approved recipient notices" (`privacy.html:221-222`). AC-2 as a whole stays AMBER: lock 1's type check is not on the send path, G-1 is not on `main`, and the policy floors are not built (`:133`). | R-S7.approve, R-S7.reject GREEN (`:274`, `:278`) | `test_console_approve.py::ApproveRoute::test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS`; `test_console_reject.py::RejectRoute::test_a_REFUSED_notice_can_NEVER_FLY_all_three_doors` | DOOR-4522 (`:112` "test_console_approve \| Ran 12 tests … \| OK"; `:118` "test_console_reject \| Ran 14 tests … \| OK") |
| A send refuses if its authorization changed between claim and wire | R-S7.epoch GREEN (`:275`) | `test_notify_dispatch.py::AuthorizationEpoch::test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED` | DOOR-4464; `evals/records/redoor-d122-2026-08-24.md` |
| STOP stops routine texts, and an emergency still reaches a person. The seated SMS says "Reply STOP to opt out of routine texts." This is proven over the fake wire only. | R-S7.stop, R-S7.emergency, R-S1.sms-stop GREEN (`:279`, `:280`, `:253`) | `test_stop_during_hold.py::StopDuringHold::test_a_STOP_recorded_DURING_the_hold_STOPS_the_send_at_RELEASE`; `test_consent_carveout.py::ConsentCarveout::test_an_URGENT_notice_REACHES_an_opted_out_member`; `test_sms_inbound.py::SmsInbound::test_STOP_supersedes_THEN_inserts_and_the_index_refuses_reversal` | DOOR-4464 (`:190` "test_consent_carveout rc=0 \| Ran 2 tests … \| OK"); DOOR-4522; DOOR-4455 |
| "owned by name" (demo `ColdOpen.tsx:7`): manual assignment, acknowledgement and reassignment, sealed, with the ack clock | L-S5 GREEN (`:126`) | `test_console_dispatch.py::Dispatch::test_the_ASSIGN_act_lands_row_seal_and_the_ack_clock`; `…::test_the_REASSIGN_closes_the_old_row_mints_the_new_and_seals_BOTH` | DOOR-4522 (`:121` "test_console_dispatch \| Ran 23 tests … \| OK") |
| The protect track completes only when every audience is served or discharged by a named human | L-S7b GREEN (`:130`) | `test_console_holds.py::Holds::test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete` | DOOR-4450; DOOR-4522 (`:92` "test_console_holds \| Ran 27 tests … \| OK") |
| "role-scoped access" (`privacy.html:221`): every console route is gated except a named list of exemptions; no application role writes beyond its grant; no statement touches a tenant table unscoped. The exemptions include the open queue (§1, entry 14). | R-OP.census, R-ALL.roles, R-ALL.tenancy GREEN (`:298`, `:305`, `:304`) | `test_console_route_guard.py::TheConsoleAuthorizationCensusIsDerived::test_EVERY_console_route_is_gated_except_the_named_exemptions`; `test_access_matrix.py::AccessMatrixTest::test_NO_application_role_may_WRITE_anywhere`; `test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` | DOOR-4522 (`:100` "test_tenancy_guard \| Ran 11 tests … \| OK"); `evals/records/door-page-lane-2026-08-28.md` |
| "record every reason" (covenant, `1_Vision.md:78`): every console act refuses an invisible reason | R-OP.reason GREEN (`:300`) | `test_reason_visible.py::Routes::test_every_route_refuses_every_invisible_reason` | `evidence/doors/u2g-console-text-2026-09-24/DOOR-4472.md` (`:259` "test_reason_visible Ran 22 tests … OK"; its last line reads `SAFE`) |
| The notice page carries no one else's data; a bogus token gets a flat 404; opening the page records a fetch, never a read | R-S7.page GREEN (`:286`) | `test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING` | DOOR-4464 (`:177` "test_notice_page rc=0 \| Ran 18 tests … \| OK") |
| The model refuses to run without the founder's funded key. This is why "AI" is absent from every running process. | R-S2.funded-key GREEN (`:255`) | `test_living_loop.py::LivingLoop::test_the_MIND_REFUSES_ITSELF_without_the_founders_funded_key` | DOOR-4522 |

**True sentences about the copy itself, not about capabilities:**
- "Public homepage copy does not claim security certifications that have not been obtained." (`privacy.html:222-223`). My `git grep` of the website's `src/ui`, `public/privacy.html` and `index.html` for FERPA, HIPAA, SOC 2 and certification found none.
- The demo's "Demonstration environment · simulated data · not an emergency system" (demo `README.md:7-8`) describes the demo accurately.

### 3b · BUILT, NOT PROVEN: the code exists; a door, a witness or a floor is missing, or a finding is open

- **"Report anything wrong."** (`Hero.tsx:138`)
  - Built: web intake `POST /api/reports` through the damper, and SMS intake `POST /webhooks/sms/inbound`.
  - Rows: L-S1 AMBER (`:121`), J-1 AMBER. The rehearsal door 4550 ends `SAFE`.
  - Missing: the SMS webhook takes JSON, not Twilio's form body (I-2, `:235`); no provider; no member session.
- **"For emergencies, call 911" / "For life-safety emergencies, call 911 — Libration is continuity, not response."** (`SiteHeader/index.tsx:100`; `Trust.tsx:112`; `NightGap.tsx:69`)
  - Built: every intake route renders the standing 911 line by construction (`web/src/router.tsx:62-73`; `web/src/SafetyLine.tsx:11-14`); a tripwire deflection with a sealed render (`web/src/ReportPage.tsx:166-190`); a hold until a named human confirms the handoff.
  - Rows: AC-4 AMBER (`:135`), J-1.distress AMBER (`:222`).
  - Missing:
    - the retry ladder;
    - the SMS deflection seal, so an SMS tripwire card cannot reach any terminal;
    - ten of the twelve language lanes: AC-14 covers "2 of 12 lanes (English and Spanish), 28 of 2,400 utterances" (`:145`).
- **"This screen is shown by a fixed rule, before any AI reads your report" and "This page never waits on AI for an emergency"** (`ReportPage.tsx:187-189`; `SafetyLine.tsx:12-13`; `EmergencyHelp.tsx:15-16`).
  - Built: the tripwire is deterministic and model-free.
  - Witness: `test_intake.py::IntakeSliceTest::test_tripwire_is_multilingual`.
  - Missing: the row's evidence is a map (`evidence/maps/acceptance-2026-09-24.md`), not a door. Coverage is limited to English and Spanish.
- **"The AI acts only inside the routing policy your campus sets"** (`Trust.tsx:45`).
  - Built: "AI never routes" is enforced by the router's signature (`resolve.py:12-25`).
  - Row: L-S3 AMBER (`:123`). Its only E* witness drives the OpenSSL path that doors 4506 and 4510 could not verify on CI.
- **"A notice reaches only the people it concerns, never a broadcast" and "every notice targeted"** (`Trust.tsx:112`; `CardWalkthrough.tsx:87`, `:94`; `ConsolePreview.tsx:85`).
  - Built: the criteria engine assesses the audience.
  - Rows: L-S6 AMBER, which runs 5 of §5.5's 6 steps (`:128`); L-S7 AMBER, fake wires only (`:129`).
  - Missing: no roster import path exists, since SIS is Phase 2.
- **"Every routing decision, notice … is logged as evidence — kept and reviewable" and "Every state change is logged as evidence"** (`Trust.tsx:151`; `CardWalkthrough.tsx:64`, `:95`).
  - Built: a per-tenant hash chain, per-card Merkle roots, anchoring and export.
  - Row: L-S8 AMBER (`:131`).
  - Missing: anchoring by the local test authority only; the CI OpenSSL hedge stands.
- **"A record you can re-verify yourself — without us"** (demo `ProofIntro.tsx:50`; `verifier/README.md:1-8`).
  - Built: the published CLI verifies an exported file in its own process.
  - Rows: J-5 AMBER (`:221`; door 4549 ends `SAFE`, and its verdict line reads "B1 and B2 are both cured"); I-11 AMBER (`:244`).
  - Missing:
    - the as-of question cannot be asked (AC-9 RED, `:140`);
    - CI's OpenSSL 3.0.x is unverified;
    - the public mirror is stale (§1, entry 17).
- **"When a notice turns out wrong", and the covenant's confession** (demo `Chooser.tsx:96`; `1_Vision.md:98`).
  - Built: the routes `POST /cards/{id}/corrections` and `/confessions` (`packages/spine/api/console_api.py:2475`, `:2582`). A correction "is appended — the record is never rewritten" (the docstring beside `:2475`). There are ratified correction bodies (`0104…sql:97-111`).
  - Driven: the J-3 and J-5 rehearsals drove these routes (doors 4551 and 4549, both ending `SAFE`).
  - Missing: no console screen, no send, and no ledger row. `grep -c -i confess` on the ledger returns 0.
- **"it is saved, it is not lost, and it will be picked up"** (`ReportPage.tsx:126-130`).
  - Built: the overflow queue and a standing drain worker (`packages/spine/intake/worker.py`, run as a separate process).
  - Missing: I found no ledger row that names the drain.
- **"nothing left stale"** (`index.html:16`).
  - Built: stale clocks open escalation tasks.
  - Row: J-2.unavailable AMBER (`:227`).
  - Missing: the assignment-ack arm is not walked, and the page has no wire.

### 3c · The repository's own front matter

- **`README.md:13-14`** ("Synthetic campus only …") is accurate.
- **`REHEARSAL.md`** says of itself that it was "MEASURED against what is built at `0f46c56`" (`:8`); that commit is dated 2026-08-13. Its "not proved" list (`:772-791`) now understates in places. The queue has a screen: `web/src/console/Storm.tsx` calls `/api/console/queue`. The confession has a route, though still no screen.
- **`verifier/README.md` "What it does NOT prove"** (`:96-103`) is accurate and should travel with every proof claim: "That the events are TRUE."
- **The CLI `--help`** prints a clipped description, "the third party's own check of a Libration". Cosmetic.
- **`evidence/README.md`** labels its counts as the 2026-09-05 migration's, not live counts. Accurate.

---

## 4 · The covenant's commitments (`1_Vision.md`), and which are met by the ledger's evidence

These are commitments, not claims about what is built. "Met" means the ledger shows the capability; a GREEN row is required for "met and proven".

| # | commitment (line) | state | evidence |
|---|---|---|---|
| 1 | "understands what it is, finds who owns it, gets the right people working to fix it, tells everyone in harm's way exactly what to do, and proves, afterward, that it was handled" (`:36`) | **Not met as a product.** A skeleton walks it, with the exclusions named in §0. | AC-1 AMBER, "One scenario runs once today … There is no real understanding pass and no real wire" (`:132`); facts 1, 2 |
| 2 | "specific, personal guidance to each person we find is most likely affected" (`:38`) | **Not met.** | Audience assessed (L-S6 AMBER). Guidance is a ratified template plus a typed line available by API only, and the page shows no content (J-3) |
| 3 | reach "the absolute truth by the power of discernment", before a malicious actor can use our systems (`:48`) | **In progress** | Tripwire covers 2 of 12 lanes (AC-14); the 1,440-case injection corpus is RED (G-A8-b, `:172`); property suites run at 24 examples against a floor of 2,000 (AC-11, `:142`) |
| 4 | "Our data stays portable … an institution's own memory to that institution" (`:58`) | **Partly** | A per-card export that a stranger can verify (J-5 AMBER); the tenant-exit ceremony is WAITS-FOUNDER (G-A15-e, `:196`); the public verifier mirror is stale (G-J5-c) |
| 5 | the first rung, "the right people learn in time", and "within minutes the right people know" (`:62`, `:64`) | **Not met** | No floor measured (fact 5); nothing sent (fact 1) |
| 6 | "judge it within the authority and bounds we publish, and record every reason; any person our systems judge may appeal to a named, accountable human being" (`:78`) | **Reasons: met and proven. Appeal: not met.** | R-OP.reason GREEN (door 4472); AC-13 RED, J-1.appeals RED, G-A13-b RED |
| 7 | the unwarned may ask "was I covered, and why not?" (`:80`) | **Not met** | No member route (J-1); SC-standing RED |
| 8 | any judgment of who is dangerous must be transparent, accountable and appealable (`:82`) | **Held by absence.** No feature judges a person. | SC-P1.judge-charter AMBER (`:310`); the shield's elevation producer is RED (G-A16-a, `:198`); the shield-officer seat is WAITS-FOUNDER (G-A16-b) |
| 9 | "constant adversarial review … red-team ourselves" (`:84`) | **Partly, as a process** | 56 door reports on `main` (`git ls-files evidence/doors \| grep -c 'DOOR-'` → 56); the red-team corpora are RED (G-A8-b; the 342-fixture tamper corpus G-A12-b, `:183`) |
| 10 | the senses "will know the world's conditions, never its people" (`:94`) | **The senses are not built.** No code senses people. | SC-P5.perception SCOPE-PHASE-5; nothing logs a surveillance refusal (§1, entry 7) |
| 11 | when guidance harms a person, "we tell that person first … our errors enter the record … a named human being answers" (`:98`) | **Built, not proven** | Correction and confession routes (§3b); no screen; nothing sends |
| 12 | "*handled* is measured on the person served, never on the paperwork alone" (`:98`) | **Not met** | The ride-back is RED (G-LS-1); the verification floor is operator attestation only (L-S5.verify AMBER, `:127`) |
| 13 | "Any person about whom our systems hold a record may see what is held about them, contest it, and be answered" (`:100`) | **Not met** | G-A13-a WAITS-FOUNDER; AC-13 RED; SC-standing RED |
| 14 | "The proof log is how we keep faith" (`:106`) | **Built, not proven** | L-S8 AMBER |
| 15 | the refusals register, the keeper, the binding structure, the co-keeper seat and the amendment rules (`:102-110`) | **Governance, not platform.** The ledger does not grade these; I could not verify them. | — |

---

## 5 · Words the copy uses that the platform defines differently from a reader's expectation

| word | where it recurs | what the platform means | what a reader will assume |
|---|---|---|---|
| **proves / proof / sealed** | "proven — by first light" (`Hero.tsx:141`); "every step proven" (`ConsolePreview.tsx:86`); "Sealed" on all five trust gates; "five more from the sealed record" (`Pilot.tsx:170`) | A hash chain, per-card Merkle roots and RFC-3161 timestamp tokens. These prove the record's integrity, not its truth: "What it does NOT prove: That the events are TRUE" (`verifier/README.md:96-97`). The anchor is a local test authority in any run. On the trust ledger, "Sealed" is a design state meaning the covenant is honoured, not a cryptographic seal. | That we proved she was safe and the fix held. The platform's verification of the fix is operator attestation only (L-S5.verify). |
| **routes / owner** | "Routed", "Owner path", "owned in one place" | One duty seat plus backups, resolved deterministically from the campus graph: "`owner_ref` is a DUTY SEAT, never a person" (`resolve.py:51`). A named human appears only when a dispatcher assigns. "AI never routes." | A named person, or several teams in parallel, notified at once |
| **guides / guidance / told / reached** | "targeted guidance", "the people affected told", "everyone affected told" | A ratified template plus an optional line typed by a human through the API. It is signed by a named human and can be sent only over a fake wire. The page it links to carries no content. The console's own rule is that "gateway_accepted is the most this room will claim — never 'read'" (`lexicon.ts:93`). | Specific instructions delivered to and read by each affected person |
| **verifies / verification** | "re-verify yourself"; "Verified: the fix held" (the seated sentences) | Two different things. The CLI checks a file's integrity. An operator attests a fix, and the reporter's ride-back is not built. | That the report, or the fix, was independently confirmed |
| **AI / "at AI speed" / "Continuity AI"** | The category name; the footer; the demo's "Libration AI" voice | A model that classifies only, and "never authors member-facing prose". It is unconfigured in every running process (I-7), and its last real graded run recorded `cases_run` 59, `passed` 12 (2026-08-26). Every send waits for a human signature. | An autonomous system acting at machine speed |
| **around the clock / by first light / in seconds / within minutes / 4 min** | `Pilot.tsx:169`; `Hero.tsx:141`; demo `ColdOpen.tsx:7`; `1_Vision.md:64`; `CardWalkthrough.tsx:70` | No floor has been measured (69 of 69 `ac` rows UNMEASURED). No deployment runs at any hour. | A measured, always-on service level |
| **private / role-scoped** | `privacy.html:221-222` | Writes and most reads are role-gated (proven). The open queue serves every open report's words with no session, and the gated export gives any operator seat every reporter's contact. | Report text visible only to the people who need it |
| **perceive / senses / the building / the space** | Hero, gap, card, demo | Not built. A reserved channel word only (Phase 5). | Live sensor coverage today |
| **appealable** | `Trust.tsx:45` | An appeal table that cannot be dropped (0112), with no producer and no route | A way for a member to contest a decision |
| **pilot / evidence** | `Pilot.tsx:101`; the header's call to action | Generated plates and fictional stories. The platform runs on a fictional campus only. | Evidence from a campus that ran it |

---

## 6 · Could not verify, and who owns resolving each

- **The live demo's rendered copy.** demo.libration.ai is a single-page app, and `WebFetch` returned only the title and h1. I cannot confirm that the deployed build is `aa202488`, nor the README's claim that "An always-legible non-emergency / 911 disclaimer rides every screen". Source search finds "Demo · simulated" in `DecisionGraphView.tsx:179`, `SystemGallery.tsx:78` and `:134`, and `ShieldBeat.tsx:87`. It finds none in `ColdOpen.tsx`, `App.tsx` or `ContinuityExperience.tsx`. **Owner:** a door with a real browser, or the hand.
- **The live website's bytes.** My check of libration.ai covered headlines only, through a summarising fetch. It is not a comparison of the deployed `dist` with `556d9bcc`. **Owner:** the hand.
- **The rows resting on door 4522.** That door's tree is not an ancestor of `main`, and I did not re-run those witnesses at `96a6c051`. The ledger's checker accepts the rows; it does not check E* membership (`exchange/CAPABILITY_LEDGER.md:69`). **Owner:** a door, if the hand wants the PROVEN rows re-driven at the current tip.
- **CI's OpenSSL 3.0.x verifier path.** Doors 4506 and 4510 could not verify it, and neither could I; I did not run it. **Owner:** a door with a Linux / `ubuntu-latest` OpenSSL 3.0.x run on record.
- **The `passed` field in `the-62-final.json`.** I copied the figure; I did not read its definition. **Owner:** the hand, before the number is repeated.
- **"accessibility priority"** (`ConsolePreview.tsx:58`) and the rest of the preview's timeline notes. I did not check them against the understanding pipeline's outputs. **Owner:** a maker or an investigator.
- **Other design-system files.** `Libration - Home.html`, `ui_kits/*/README.md` and `preview/*` may carry further product claims; I read only `README.md`. **Owner:** an investigator.
- **Whether the website and demo GitHub repositories are public.** This decides whether their READMEs and `CLAUDE.md`s are outward statements. I did not check. **Owner:** the founder or the hand.
- **Whether anyone reads the partner-interest D1 table,** which the "two business days" promise depends on. This is outside the repositories. **Owner:** the founder.
- **`CONSOLE_VISION.md`'s "each maps to a BUILT API half".** I did not check it row by row. Low exposure, since it is an internal design brief.

---

## 7 · Cost

- **Tokens.** The session counter read 14,987,851 remaining at my first read and 14,652,130 remaining at my last read before writing this file: 335,721 used. The definition is the difference in the "tokens left" counter.
- **Tool uses:** about 143, counted by hand from my transcript, ±3. That includes this write and the final hand-back.
- **Agents:** none spawned.
- **Wall time:** started 2026-09-25 23:22:52 IST (17:52:52 UTC), from `date`. The end time is appended below by the writing command.
- **Not delegated, and why:** everything. The brief forbids delegation.
- Written at 2026-09-25 23:44:09 IST (from `date` in the writing command).
