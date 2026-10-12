# INV-E — the OP-2 plan: a page's answer bound to the seat it was addressed to (worker 4853)

*Disclosure by the hand: the investigator returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

---

# INV-E · OP-2 plan: binding a page's answer to the seat it was addressed to (worker 4853, 2026-10-11, report only)

**What I read and ran.** Main is `/Users/deepankerseth/Work/Libration AI Platform` at `a2eed0dfb`. I read it through `git show a2eed0dfb:<path>`, and bare `path:line` below means main. **C:** means the continuation worktree at `e884b36e9`. **Q:** means the QG-1 tip `a7777620`. I ran no test, no container, nothing on the network and not `session.py`. I opened no walled path: 0120:267 and 0121:47 cite `sheets/PAGE_LANE.md`, and I did not open it.

**The prior scope map (4840), checked.**
- `contact_ref` at 0120:112 and `acked_by` at 0120:117: confirmed.
- "QG-1 also touches `console_api.py`": true of the file, but not of the ack route (see D).
- "Migration need not established": now partly established. Changes (1) and (3) need no migration. Change (2) needs one under every reading I found.

## A. What happens today

1. **How a page is addressed.**
   - There is one on-call contact per campus: `spine.oncall_contacts` is keyed on tenant_id alone (0120:86-91). The comment at 0120:30-31 says "ONE ON-CALL HUMAN: the ruling's own words".
   - `contact_ref` has no shape CHECK (0120:88) and no foreign key to `spine.operators`.
   - `sweep_pages` reads the contact (paging.py:155-163). `_page` writes it into the row and into the `page.sent` payload as `contact` (paging.py:259-280).
   - Which arms page, and when:
     - high-need, at any hour: paging.py:178-199;
     - escalation tasks and quarantine rows, after hours only: paging.py:203-244;
     - emergency handoffs, in their own sweep: triage/handoff.py:1540-1549. 0127's guard requires the page's contact to equal the on-call row (0127:1460-1463).
   - No production code writes `oncall_contacts` (journey 2 :250-251, "which no organ writes").

2. **Who may acknowledge: any witnessed seat on the campus.**
   - The route (console_api.py:2859-2909) checks only that the page exists (`SELECT 1`, :2896-2900), then calls the store as `operator.handle` (:2902-2904).
   - The store (paging.py:297-337) refuses an invisible name (:305-308) and a second answer (:313-323). It never compares the answering seat to `contact_ref`.
   - Every test on main that acknowledges a page through the route or the store uses a seat other than the one the page was addressed to:
     - journey 2 :481-487 (contact `loop-oncall` at :187 and :300-301; the answer comes from `dean-rivera`, sealed at :768 and :776);
     - test_console_dispatch.py :296, :327 and :346-350 (contact `oncall-night` at :167, HANDLE at :77);
     - test_overlay_release.py :352-353 and :406-407;
     - test_governed_handoff.py :1446 and :2422 (direct store calls with `actor_ref='dean-rivera'`).
   - Only test_paging.py:175-177 acknowledges with the addressed seat.
   - **This contradicts what the word was ratified to mean.** 0120:14 defines `page.acknowledged` as "a NAMED HUMAN's act — the on-call answered", and the literal's note says "the on-call human answered the page, by name" (0120:51-54). So the export a stranger verifies in journey 2 carries a `page.acknowledged` sealed under the dispatcher's name.
   - The assignment ack is already bound. A seat other than the assignee gets 403 "an acknowledgment is the assignee's own act — this assignment belongs to another seat" (console_api.py:3078-3083). The other seat has a separate on-behalf route (:3026-3032).

3. **What an unanswered page does.**
   - A sweep that ignores the campus window seals the page stale exactly once: it sets `stale_sealed_at` and stages `page.stale_escalated` with `cascade: "none_configured"` (paging.py:109-151; 0120:15-17 and :55-58). handoff.py:1377-1396 does the same for emergency pages, and 0127's `eh_page_fact` requires exactly that payload for them (0127:1479-1483).
   - Nothing re-pages anyone. `page_one_per_subject`, UNIQUE(tenant, subject_kind, subject_id) at 0120:121-122, means a second page for the same subject silently returns 0 (`ON CONFLICT DO NOTHING`, paging.py:264-270).
   - The addressed seat can still answer after the page goes stale (paging.py:315; 0127:1444-1451).

4. **There is no backup for the on-call.**
   - The routing graph does have `backup_to` chains for routed duty seats (route/resolve.py:205 and :243-303), and `route.resolved` seals `backups` (route/apply.py:528).
   - But those are graph seats, not operator handles, and nothing maps a seat to a human (route/resolve.py:51-54). Journey 2 says so: "nothing assigns or pages the backups `route.resolved` seals" (:69).
   - Quarantine pages carry no card, so they have no route at all (paging.py:142-145).

5. **What the operator screen shows.**
   - `/dispatch` lists only unanswered pages, stale ones first (dispatch_read.py:49-55). Each row shows `seam → contact_ref` (Dispatch.tsx:660-662) and turns amber when stale (:644-649).
   - The hold to answer a page is offered to any signed-in seat (Dispatch.tsx:265-282). The assignment hold, by contrast, is offered only when the assignee is the signed-in seat (:496-498).
   - Who answered is returned by the POST (`acknowledged_by`, console_api.py:2909). The answered page then drops off the read (test_console_dispatch.py:320-323). The card's ledger keeps the seal.

6. **What the person who reported sees meanwhile: nothing changes.**
   - Her receipt already told her "A named person owns what happens next" (ReportPage.tsx:163-166). The settlement and the words file list that sentence as false (C:`SETTLEMENT-2026-10-01.md`:30; C:`WORDS-TO-SEAT-2026-10-01.md`:9).
   - Her status read answers the same way it answers an id that names no report (CAPABILITY_LEDGER.md:230).
   - The problem under the page keeps its own open row and its own act (console_api.py:2870-2875). For a high-need person, the open task on the escalations surface is the only "human anyway" (0121:38-51).

7. **The ledger row, quoted** (CAPABILITY_LEDGER.md:232, state AMBER): "Failure path, unavailable staff (J2, J3). Stale clocks open escalation tasks. The after-hours page is a seam with no pager wire. The shield officer's backup seat is missing (G-A16-b). Stale clocks open escalation tasks (the routed-unassigned arm is walked by rehearsal; the assignment-ack arm needs a real minute and is not). The after-hours page is a seam with no pager wire, and any witnessed seat may answer a page addressed to the on-call contact (no seat binding). A named dispatcher redirects an unanswered hand-off". It cites G-A16-b, which is row :204 (WAITS-FOUNDER). Row J-2.interrupted (:231) is OP-1's.

## B. The smallest change

**(1) Bind the answer to the addressed seat. Code only; no migration.** Both columns already exist (0120:112, :117).
- **Route.** Change the existence SELECT (console_api.py:2896) to return `contact_ref`. Refuse in this order, mirroring the assignment route (:3058-3089):
  - a page this campus cannot see: 404 `_FLAT_MISS_PAGE`, unchanged (this keeps the cross-tenant test at test_console_dispatch.py:605-625 flat);
  - `contact_ref` not equal to `operator.handle`: 403, before the store is called;
  - already answered: the store's 409, unchanged.
- **Store backstop.** Add `AND contact_ref = <actor_ref>` to the UPDATE at paging.py:313-317, so every caller meets the rule. That includes the direct callers in the handoff tests and the pages EM-3 and DM-1b will add.
- **The refusal sentence.** Canon has no page sentence: the only 403 in console_api.py is the assignment's (:3080), and the words file has no page-answer entry. The nearest precedent is :3081-3082. Any new console sentence is the founder's to seat (ruling 151's reading, C:`RULINGS_2026-09-30.md`:230; ruling 201, :468). Until then it renders under the DRAFT mark on the fictional campus.
- **A stronger alternative costs a migration slot:** a CHECK on `spine.pages` that `acked_by` is either empty or equal to `contact_ref`. It would also cover 0127's trigger path.
- **Consequences a maker must disclose:**
  - **No exit.** Without an on-behalf act or a backup, a page addressed to an absent seat never leaves the lane, because dispatch_read.py:53 keeps every unanswered row. The assignment lane cured the same "403 with no exit" with a founder-ruled word and migration 0122 (:3026-3032). An on-behalf page act would be a new word, which needs a migration: an event_literals row, the card_scope arm restated as 0120:68-83 does, fold.py:126-127, and statespec/model.py:715.
  - **Unanswerable pages.** If `contact_ref` names no active operator, every page becomes unanswerable. A code-only guard: the sweep reports it as unconfigured, the way paging.py:160-162 reports a missing contact. A foreign key would do it as a migration (`UNIQUE(tenant_id, handle)` already exists at 0092:58).
  - **The binding is only as strong as the session.** A copied token outlives logout (ledger :231). That is OP-1's gap, not OP-2's.

**(2) A stale page re-pages the next seat. This needs a migration and the founder's word.** I found no code-only path:
- the on-call has no backup (A4);
- the one-page-per-subject rule blocks a second page, and `_page` would silently return 0;
- for emergency pages, 0127 pins the contact (:1461), the `cascade` payload (:1481) and one page per episode by foreign key (:1903-1904).

It also widens a ruled shape: 0120:30-31 calls one on-call human "the ruling's own words". That makes it a decision for him.

**Next migration number.** The highest on main is 0128 (`git ls-tree -r --name-only a2eed0dfb -- db/migrations`). 0129 is already claimed by four unlanded branches: OV-1, RA-1, TH-1 and the ACT-1 store (found with a `for-each-ref` loop over `ls-tree`). Lane S numbers are "assigned at integration" (C:SETTLEMENT:124). So it would be 0129 on today's main, with the final number set at integration.

**What the migration would contain, in words:**
- **a)** A nullable `backup_contact_ref` on `oncall_contacts`: printable ASCII, different from `contact_ref`, ideally with a composite foreign key to `operators(tenant_id, handle)`.
- **b)** `page_one_per_subject` replaced by "one original page per subject, plus at most one escalation page per page". This means a nullable `escalated_from` column with a composite foreign key through 0127's `UNIQUE(tenant_id, page_id)` (:1902), entered in the weakenings ledger as in test_migrations.py:1435-1447.
- **c)** A `cascade` value in the stale payload that names the backup's page, restating 0127's `eh_page_fact` and `eh_page_guard` if emergency pages are included.

No new word is needed: the backup's page is an ordinary `page.sent`.

I recommend folding this into EM-3's migration, which already has to rewrite the one-page-per-subject rule under ruling 129 (C:RULINGS:55-59), or landing it right after EM-3.

**(3) The screen shows who was paged and who answered. Code only.**
- **Who was paged** is already shown (dispatch_read.py:50 and :110-111; Dispatch.tsx:662).
- **Who answered:** under (1), the answerer is the addressed seat by construction, and the ledger's seal names them.
- **The screen change:** mirror :496, offering the page hold only when `p.contact_ref === seat.handle`. That is a screen change, so it needs a design door and the DRAFT mark (ruling 147), and any new line falls under ruling 201.
- **If (2) lands later:** the read gains the backup seat. `DispatchPage` forbids extra fields (dispatch_read.py:95), so the field must be declared.

## C. Tests, red first

**The primary end-to-end witness is journey 2, a bound file, and it must change.** Under (1) it goes red at :485-487, which expects 200 with `acknowledged_by: DISPATCHER`. The maker would:
- seed an operator row for ONCALL in `setUpClass`, the same way LEFT is seeded (:302-306);
- assert the dispatcher's answer gets 403 and writes nothing (the row stays unanswered and nothing is staged);
- sign in as ONCALL and assert 200;
- change the sealed-act list at :776 to `("A","page.acknowledged","human",ONCALL)`;
- update the legs table at :40 and the red-first list at :111-114.

That forces a re-binding of the journey-2 digest at `tools/stranger_sources.json` line 18. The file binds **14** files (`python3 -c "…len(d['files'])"` on `git show a2eed0dfb:tools/stranger_sources.json`). Of the 14, only journey 2 acknowledges a page (the `git grep acknowledge_page|/pages/` listing).

**Isolation witnesses, each only where no end-to-end test refuses the sabotage.** Both go in test_paging, using its fixture: tenant `…f7` and ONCALL `night-warden-imani` (:35-36, :57-60).
- **The store backstop:** `acknowledge_page` called with a name that is not the addressed seat raises and writes nothing. No end-to-end test calls the store directly.
- **An on-call that is not a seat:** a contact that names no active operator is reported by the sweep, and the page is still sent.

**Keep:** test_console_dispatch.py:605-625 (a cross-tenant miss stays 404, never 403).

**Fixtures that must be repaired** (these are repairs, not decoration):
- test_console_dispatch.py:167 (`oncall-night`): use HANDLE for the success paths;
- test_overlay_release.py:352-353;
- test_governed_handoff.py:1446 and :2422 (make the actor the contact);
- Dispatch.test.tsx:34 against :26.

**Sabotages a door would drive, and what turns red:**

| # | sabotage | what turns red |
|---|---|---|
| S1 | delete the route's comparison | journey 2: the dispatcher's 403 |
| S2 | compare against the route owner or `acked_by` instead of `contact_ref` | journey 2: the on-call's 200 |
| S3 | run the check after the store writes | journey 2: "writes nothing" |
| S4 | run the seat check before the existence read | test_console_dispatch.py:624 |
| S5 | remove the store backstop | the store witness |
| S6 | compare case-insensitively | handles that differ only in case are distinct seats (0092:58); this needs a witness only if kept as a named failure mode |
| S7 | seal the answer under the dispatcher's name | journey 2 :776 and the verifier |

## D. Sequencing

- **QG-1's edits to `console_api.py` sit far from the ack route.** QG-1 changes four hunks at main lines 2-7, 396-406, 407-413 and 970-976 (14 insertions, 3 deletions by `git diff --stat`). The ack route is at :2859-2909 on main and at Q:2870 on the QG-1 tip (grep).
- **QG-1 touches none of OP-2's other files.** It leaves `paging.py`, `dispatch_read.py`, journey 2, `Dispatch.tsx` and `stranger_sources.json` alone (`git diff --quiet` exit 0). Main has not changed those files since QG-1's merge base `f05c1bc6b` (exit 0).
- **So OP-2 can land before QG-1 with no conflict in `console_api.py`.** I reasoned that from hunk positions; I did not try a merge.
- **The real collision is `stranger_sources.json`.** QG-1 edits journeys 1 and 3, both bound (its `--stat` shows 54 and 14 lines changed), yet its tip carries main's file unchanged. So its re-binding of lines 17 and 19 is still owed, and OP-2's is line 18. Edits to adjacent lines from one base should conflict when merged (reasoned, not measured). Land one, then re-cut the other on top. Never open the two side by side (errors-ledger E-7).
- **Both wait on act 1**, the permission rule (C:SETTLEMENT:195; ruling 194 at C:RULINGS:442-444). `grep stranger_sources` over `~/.claude/settings.json` and main's `.claude/settings.json` prints nothing, and `settings.local.json` is absent.
- **The ledger edit at :232 does not overlap QG-1's ledger hunks** (105, 108, 114 and 338), provided the row stays AMBER.
- **EM-3 and ruling 202.**
  - EM-3 also touches `paging.py` and needs a migration (C:PROGRAM:348-357).
  - Ruling 128 coalesces emergency pages into one page naming the count (C:RULINGS:49-53).
  - Ruling 129 makes it one page per transfer of responsibility (:55-59).
  - Ruling 202 builds DM-1b after EM-3, with an outage page and per-beat count pages (:472).
  - So that nothing is redone: OP-2 should key the binding on the page row (`contact_ref` against the session), never on `subject_kind`, and place it in `acknowledge_page`. Then the count page, the transfer pages and DM-1b's incident page all inherit it. OP-2 should leave (2) to EM-3's migration, and EM-3 must not add an unbound answer path.
- The program puts OP-2 among the database agents of wave W4 (C:PROGRAM:781-783).

## E. Walls and holds

- **The settlement does not name OP-2 or OP-1** (`grep "OP-"` prints nothing). "Lane M" is my inference: the program lists no migration for OP-2 (C:PROGRAM:720-722), and the settlement defines M as "no migration" (C:SETTLEMENT:124). If (2), the CHECK or an on-behalf act joins, OP-2 moves to lane S, behind that queue (:169).
- **It needs a plan and a plan door first** (C:PROGRAM:801).
- **The bound-file change falls under ruling 194 and ruling 123's conditions.**
- **Fictional seats only.** The existing fixture handles are fictional. Ruling 140's fictional shield officer and named backup (C:RULINGS:127-131) belong to SH-1's row G-A16-b (C:PROGRAM:124; ledger :204), not to the on-call. OP-2 should not claim that row, and J-2.unavailable's sentence about the shield backup is already stale against ruling 140 (C:PROGRAM:218).
- **Words.** The 403 sentence and any new screen line go to the words file and render under DRAFT (ruling 201; WS-1 at C:SETTLEMENT:132).
- **Decision for the founder (START_HERE law 3).** Binding corrects the seal toward its ratified meaning (0120:14) and narrows no promise to a person. But the no-exit consequence and the "one on-call human" sentence (0120:30-31) make the backup question his. The options:
  - **A.** Bind only, now, in lane M. Stale pages to an absent seat stay amber on the lane, the problem underneath is closed by its own act, and the ledger row says so.
  - **B.** A, plus an on-behalf page act: a new word, a migration, lane S.
  - **C.** A, plus a backup on-call re-page, built inside EM-3's migration.

  My first recommendation is A now and C inside EM-3. My second is A with B.

## F. What I could not establish

- Whether `stranger_sources.json` actually conflicts on lines 17, 18 and 19. I did not try a merge.
- When QG-1's re-binding lands.
- Whether any real (non-test) database holds pages answered by a seat other than the addressed one. That matters only for the CHECK, and I read no database.
- The founder's 2026-08-28 ruling text. I have only 0120's quotation of it (0120:4-7, :30-31). Its likely home is walled, and `git grep` over the non-walled rulings files found nothing.
- EM-3's design: it has no plan yet (C:PROGRAM:354).
- Who the backup should be.
- Seconds and token cost: not estimated.

**Report file:** NOT saved to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-E-op2-plan.md`. I have no Write tool, and this harness's instructions forbid a sub-agent from writing report `.md` files. I did not get around that through the shell. This message is the report, for the root to save verbatim.
