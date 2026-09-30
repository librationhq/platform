*Saved by the orchestrator from investigator 4762 (LK-1 and LK-2 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — LK-1 (an approval bound to an authenticated reviewed artifact: G-1 + the D10 copy cure, re-cut onto the stack) and LK-2 (the approval token loaded on the wire path; ruling 163's refusal of an approval without a token). Investigator 4762, report-only.

## Basis

- **Clock (machine, `date`):** started Wed Sep 30 22:45:39 IST 2026; handed back after 23:17:46 IST.
- **Effort:** my definition pins extra-high. The founder asked for high. I ran as defined.
- **The tips I read:**
  - r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read and measured it only in my detached worktree `<S>/4762/wt`, which is now removed. I did not run the oracle, so "r17 is green" is the brief's claim and I have not verified it.
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e` (in W2's store). W2's local `main` ref is `cc207fd5…`; it is stale and I did not use it.
  - The old LK-1 branch is `origin/claude/g1-d10-on-main-4432` = `0c304ea0c299160e9f1b495c2d212e1acee55f60`. Its base is `555d21e45d93a373c92f6ebf99b384982c6759fc`.
  - **Prior art for LK-2 that the brief does not name:** the local W2 branch `codex/send-type-authority-r2` = `ee64eed10b929eb0dd4154276876b1540dee39ed`, base `ac26388c…`, built by maker 4648 and reviewed by core door 4649. I found no `refs/remotes/origin/…` for it in W2's store.
  - C = `8ff58c8c322ce10aa33f127626a0be5ce087da26` when I read it.
- **Where the brief (or the program it cites) is wrong against the bytes:**
  1. **"227 commits behind `main`" does not reproduce.**
     - `git rev-list --count 555d21e4..aec4670b` → **394**. Against r17 → **410**.
     - At W2's earlier tips `99b3b45b` and `8e9a12da` → 375 and 379.
  2. **The program's LK-1 entry ("edits `test_living_loop.py` (bound)") is incomplete.** At r17, three more bound files POST the approve route. They landed after the old base:
     - `test_journey_2_operator_accepts.py:553,619`
     - `test_journey_3_recipient_guided.py:277`
     - `test_journey_4_maintainer_recovers.py:389`
     
     So LK-1 re-binds **four** bound files under ruling 123, not one.
  3. **The program's LK-2 entry ("Touches: `notify/dispatch.py`, `notify/token.py`, `test_notify_dispatch.py`") is incomplete.**
     - At r17 no product code issues a token. `issue_token` has no caller outside tests, and `record_approval` (`compose.py:573-897`) writes no `approval_tokens` row. So the mint must go in `compose.py`.
     - Seven test modules mint or insert case tokens that collide with 0064's one-live-token index once the product mints (§4).
  4. **"LK-1 carries a migration, so both units are built in the stack's queue."** LK-2 as planned here carries no migration. It is still built on the stack, because it depends on LK-1 and on IF-2, but it takes no migration slot.
  5. **The hand's reading of 163, "nothing takes a database-wide lock".** LK-1's migration runs `ALTER TABLE spine.approvals ADD COLUMN … CHECK`. That takes a table-level ACCESS EXCLUSIVE lock on one table at deploy, as ALTERs in the migrations 0001–0128 routinely do. It is not database-wide and not a runtime lock. I state this so no door conflates it with the refused tool.
  6. **"The lexicon's fallback census" is two instruments in `test_console_lexicon.py`:**
     - `TheMapIsTheOnlyHome.FALLBACK_SITES` (the `??` sites, `:952`);
     - `NoReaderRendersARawDetail.READER_SITES` (W-1b, `:1233`).
     
     G-1 and D10 collide with the second (§0.2, §1.3).
- **My slips, disclosed:**
  - **Two `cd`s in command chains:**
    - `cd /;` before a `wc`;
    - `cd "$WT" &&` before the seed measurement (§0.5).
  - **One run in the wrong tree.** One `python3 -m unittest` of the two word guards ran with its working directory in the primary checkout (at `ac26388c`), not in my worktree. It gave `Ran 32 tests … OK`, which is **not an r17 measurement** and is discarded. I re-ran it with an explicit path into my worktree (§0.2). Nothing was written there: `git status --porcelain` in that checkout printed 0 lines.
  - **A walled path name was printed.** A `git ls-files | grep -i seed` without the walled-path exclusions printed one path name under `sheets/`. It printed the name only; I opened no content.
  - **A sealed file was imported read-only.** I imported `evals/statespec_shards.py` to call `discover()`/`partition()`, as investigator 4681 did. I called no `main()`.

---

## §0 What exists (at r17 unless marked)

### 0.1 The approval today — LK-1's subject

- **The approve route.**
  - `packages/spine/api/console_api.py::ApproveIn:1757`: "The approve body — a REASON, and only a reason."
  - `console_approve_notice:1776` passes `operator.handle` and `body.reason` to `record_approval` (`:1843-1845`), and turns every `ValueError` into a 409 (`:1846-1847`).
  - **There is no review route.** The string `approval-review` is NOT FOUND in `console_api.py`.
- **`packages/spine/notify/compose.py::record_approval:573`** — "A named human's approval, and the notice's only lawful way to fly." In order, it:
  1. validates the approver and the reason;
  2. reads the notice unlocked (`:629-640`);
  3. refuses a confession under a live freeze (`:668-674`);
  4. derives the lineage's newest snapshot through `NEWEST_SNAPSHOT` (`:739`) and renders the artifact (`:760-762`), **both outside any lock**;
  5. then opens one short transaction (`:774`) that:
     - takes `lock_notice_parent` (`:788`);
     - re-checks card, audience, lineage, state and approval_id (`:791-800`);
     - refuses OFF_SPAN, reopened-ordinary, protect-complete and discharged-slot (`:802-849`);
     - inserts `spine.approvals` (`:850-857`);
     - compare-and-swaps the notice to `approved` (`:859-883`);
     - stages `notice.approved` with a human `_actor` (`:891-896`).
  
  Its own words: "PR-38 corrects that historical notice-first order: these writers takes the parent before the notice. Derivation stays outside this short transaction; its identity and ceremony are rechecked here." (`:784-786`).
- **The race G-1 closes, as read at r17.** A snapshot sealed, or an instruction typed, between the derive/render (`:739`, `:760`) and the lock (`:774`) passes the recheck, because the recheck compares only identity, state and approval_id. The approval then binds an artifact that is not the newest, or not the notice's current words. The second case is refused later, at the wire, by `_drive_queued`'s content belt (`send.py:907-915`): a notice approved that can never send. No test witnesses this window at r17.
- **The lock helper.** `packages/spine/notify/locking.py::lock_notice_parent:17`: "Locate, lock the readable parent, then lock and validate its child."
  - It takes the card `FOR NO KEY UPDATE` (`:30-31`), then the notice `FOR NO KEY UPDATE` (`:35-37`).
  - Its callers are `compose.py:788`, `lifecycle.py:236` and `reassess.py:310`.
- **`packages/spine/criteria/people.py::seal_assessment:950`.** Its transaction (`:1190`) asserts the card is active and inserts the snapshot (`:1201-1222`). It takes no lineage lock. The file is byte-unchanged since the old base (`git diff --stat 555d21e4 d3c31be4 -- packages/spine/criteria/people.py` prints nothing).
- **The schema.**
  - `spine.approvals` is defined at `0006:18-29`. The `approvals_insert_only` ENABLE ALWAYS trigger (`0006:190-193`, statement-level BEFORE UPDATE OR DELETE OR TRUNCATE) makes every column immutable.
  - `spine.approval_tokens` is defined at `0006:49-70`. It has **no mutation guard**.
  - `0064:26-28` adds a partial unique index `(tenant_id, approval_id, kind) WHERE revoked_at IS NULL`.
- **Canon.** `ARCHITECTURE.md:566-573`, the schema lock: the approval carries "the hash of the evidence view as approved — which is a canonical rendering artifact: the exact summary document the console displayed".

### 0.2 The console word instruments at r17 — D10's subject

- **`packages/spine/tests/test_console_panel_sentences.py`** (1,396 lines):
  - **Tooth 4 is a regex census.** It runs over `ruled_surfaces()` (`:316`): the 10 non-test `web/src/console/*.tsx` minus `UNRULED_SURFACES` (`:175`, whose 6 entries are Entry, Ledger, Storm, Dispatch, LateDisposition and Holds). That leaves **4 ruled surfaces**: CaseRoom, ConsoleShell, Escalations and Quarantine.
  - It has a count control of `110` (`:1261-1264`) and `SHELL_DOCKET` (`:980`).
  - `LATE_DISPOSITION_PENDING` (`:212`, PR-35) is an exact docket of **regex output**. It contains the regex's own false positive: `'if (!read || read.card !== cardId || read.identity !== identity) return null const data = read.data return'` (`:215`).
  - Its equality test is at `:1304-1310`.
- **`packages/spine/tests/test_console_lexicon.py`:**
  - `FALLBACK_SITES` (`:952`) pins 8 `??` sites.
  - `NoReaderRendersARawDetail` (`:1208`) is default-deny: every `detail` token in code outside `_GUARDED_THROW` (`:1175-1178`) is refused. `_GUARDED_THROW` requires `const detail = typeof X?.detail === 'string' ? X.detail : null` **immediately** followed by `throw new Error(detail || \`…\`)`, with a **backtick** fallback.
  - It also pins `READER_SITES` (`:1233-1251`), including `("console/CaseRoom.tsx", "the approval was refused (${r.status})")` and `("console/ConsoleShell.tsx", "the switch was refused (${r.status})")`.
- **Measured in my worktree.** Both modules together: `Ran 33 tests in 0.550s` / `OK`.
- **None of the four ruled surfaces still matches its old catalog pin.** Surface sha256 at r17 (16 hex): CaseRoom `7697c8ae21ca4ea6`, ConsoleShell `b75f2ca3972c514a`, Escalations `46c55d85ae9fb042`, Quarantine `25f0d355fc31cd47`. The old catalog's pins were `0d876978…`, `3354a0b9…`, `ba641301…` and `6fed48f1…` (door 4436 §3).
- **The founder's act 10 is on r17.** `.github/workflows/ai-code-gates.yml:64-73` gives every oracle shard Node 22 and `npm ci` in `web/` ("D10 keeps the copy tooth in the standalone Python oracle and gives its single syntax extractor the same locked toolchain … no skip or second copy definition"). The register records it as entry 2 (`bd1f50a9`).

### 0.3 The old LK-1 branch, commit by commit

**Method.** I simulated each commit onto r17 with `git merge-tree --write-tree --merge-base=<parent> d3c31be4 <commit>`. Nothing was written to any worktree.

| Commit | What it carries | Onto r17 |
|---|---|---|
| `9e5d39cb` G-1 (16 files, +1088/−70) | `db/migrations/0125_the_review_opening_stays_private.sql` (adds `review_opening bytea CHECK (NULL or 32 bytes)` to `spine.approvals`); `packages/spine/approval_lock.py` (new: `lock_lineage`, `locked_notice`, `NoticeNotFound`); `notify/approval_review.py` (new: `safe_view`, `opened_commitment`, `review_for_artifact`, `read_approval_review`); `compose.py`; `criteria/people.py` (the lineage lock in `seal_assessment`); `console_api.py` (`GET /notices/{id}/approval-review`; `ApproveIn.review_commitment` required, `^[0-9a-f]{64}$`); `CaseRoom.tsx`; `ApprovalReview.test.tsx`; `CaseRoom.test.tsx`; `test_approval_review.py` (15 tests); edits to `test_console_approve`, `test_console_reject`, `test_full_loop_rehearsal`, `test_living_loop`, `test_notify_compose` and `test_reason_visible` | **3 conflicts:** `console_api.py` (imports: r17 added `ride_back`, `storable_text`); `compose.py` (the `record_approval` docstring; r17's function grew U11f/U11h/U11j/PR-38); `CaseRoom.tsx` (the approve refusal: r17 has W-1's typeof reader). Auto-merged: `people.py` and the tests — but auto-merge updates only the 5 living-loop posts G-1 knew; r17 has **8** lines matching `/approve` in that file (`git grep -c`) |
| `e18e76f1` D10 v3 guard (9 files, +4339/−335) | `test_console_panel_sentences.py` v3; `tools/console_strings.cjs` (new); `design/console/COPY_CATALOG.json` (new, 80,576 bytes); the A43 addendum (+89) and A44 pointer (+13); two 2026-09-14 reader files; the ConsoleShell seat and switch cure; `ConsoleShell.test.tsx` | **3 conflicts:** the guard's header (`:1-141`; r17 edited `:80-83` and added the LateDisposition docket); `ConsoleShell.tsx` (the switch fallback against r17's typeof reader); `ConsoleShell.test.tsx` (both appended at end of file). A43/A44 are byte-unchanged since the old base, so the addenda apply clean |
| `1cc8f97d` CaseRoom W1–W6 (+9/−3) | the six adopted strings and their `COPY … · D10-RAT 2026-09-14` markers | **1 conflict:** `CaseRoom.tsx` |
| `0c304ea0` | the maker 4432 report only | records; not product |

**Sizes:** old joint unit `555d21e4..1cc8f97d` = 267,114 bytes; send-type branch `ac26388c..ee64eed1` = 69,310 bytes (`git diff … | wc -c`). The CI door's cap is 800,000 bytes (ruling 155).

### 0.4 The D10 v3 guard — its mechanism, read from `e18e76f1`

- **The extractor.** `tools/console_strings.cjs` parses TSX with the locked TypeScript from `web/node_modules`. It emits a record for:
  - every string or no-substitution-template literal;
  - every template expression;
  - every regex literal;
  - every JSX child run carrying static words.
  
  It excludes type nodes, imports/exports, comments and interface heritage. Invalid TSX throws.
- **The census.** The guard's `human_records` keeps any record containing a Unicode letter. Tooth 4 becomes per-surface equality over the ruled surfaces. The count control becomes `LEGACY_SOURCE_UNITS` (175 at the old base) + the sum of the catalog's `scan_units`.
- **The catalog.** `COPY_CATALOG.json` v2 entries each bind the surface's whole `source_sha256` and exact `instances`. There are three authorities:
  - **founder-adopted:** exactly `_FOUNDER_D10` = W1–W6, hard-coded. Each fragment must be a row of A43's D10 table, on CaseRoom, with one occurrence and `reviews: []`.
  - **reviewed-routine:** five classes. Each needs two review files under `evidence/doors/` carrying `D10-REVIEWER <name>` and `D10-COPY-REVIEW <key> <entry_digest> APPROVE <purpose>`, by two identities that are not the maker, in two physical files.
  - **reviewed-machine:** one `machine:<surface>` entry per ruled surface, with two reviews.
- **The markers.** A `COPY <key> · D10-RAT 2026-09-14 | D10-REVIEW` marker must sit within 12 lines of each founder or routine instance.
- **Without Node or TypeScript it fails closed.** The named `AssertionError` is at the old guard's `:576-587`.
- **The consequence (bypass door 4437 §0).** "each ruled surface is bound to its whole SHA-256. Any byte change to a ruled surface reds the guard. It stays red until the catalog is re-bound and two scoped review approvals are recorded for the new digest."
- **Its stated ceilings:**
  - reviewer identity is self-declared, so review authenticity is held by ceremony (4436 A5; 4437 §2(e));
  - nothing pins the extractor's digest (4437 §2(f));
  - a same-basename `.ts`/`.js` shadow module escapes, before and after (4437 §4; docketed at C `exchange/DOCKET-2026-09-24.md:16`). At r17 the only non-`.tsx` files in `web/src/console/` are `lexicon.ts` and `reason.ts`.

### 0.5 The token today — LK-2's subject

- **`packages/spine/notify/token.py`:**
  - `ApprovalToken:62` "exists only because a persisted row was read";
  - `issue_token:243` persists a token from the approval row's own digest;
  - `load_token:333` is "THE ONLY LAWFUL PRODUCER OF AN `ApprovalToken`". It joins the immutable approval and refuses a case digest that differs from the one sealed (`:361-366`) or a revoked token (`:367-379`).
  - **No production caller of `issue_token` or `load_token` exists** (`git grep` outside `packages/spine/tests`: definitions only; `db/apply_harness.py:1054` is a negative-shape probe).
- **`packages/spine/notify/dispatch.py`:**
  - `current_epoch:244` pins `live_tokens` (`:362-366`, `:443`).
  - The fence compares that live list inside the UPDATE (`:853-860`). **An approval with no token pins `[]` at the claim and matches `[]` at the wire, so it proceeds.**
  - `verify_hold_epoch:455` refuses only "a revoked token exists and no live one does" (`:580-594`). Its reason: "an approval that never had a token issued is not a revoked one … every witness notice — none of which issues tokens on its walk — was refused" (`:563-570`).
  - `_release:1037` returns an item to `pending` with `attempt_count + 1`.
- **`packages/spine/notify/send.py`:**
  - `run_send:522` goes claim (`:545`) → fence (`:547`) → dispatch transaction (`:650`) → `_drive_queued:803`, whose artifact belts are at `:884-915`.
  - `resume_send:1070` → `verify_hold_epoch` (`:1096`).
  - `release_deferred:1119` → `verify_hold_epoch` (`:1191`), with each refusal recorded per notice (`:1198` onward).
  - `NO_SIGNED_WORDS:771` is the precedent for a legacy approval that "does not send — re-approval through the fresh gate is the lawful path". It is shown on the console read through `console/notice_read.py:341`.
- **`packages/spine/worker.py::_dispatch:847`.** A fence refusal is appended to `refused` with its sentence (`:865-870`), and the item retries every beat. **Send-crash recovery (IF-2) is not on r17**: `git grep 'dead_letter_refused\|REFUSED_AFTER_ATTEMPTS\|reap_stale_claims\|send_ended' -- packages db` prints nothing.
- **Canon lock 1** (`ARCHITECTURE.md:535-542`): "`claim_for_send` and `proceed_to_wire` … pin and re-verify §5.7's authorization epoch before any send, and an `ApprovalToken` is constructible solely by `load_token` from a persisted approval row".
- **The rows:**
  - `G-A2-b` (`CAPABILITY_LEDGER.md:161`): "The type check on the send path: `load_token` on the wire path (ruling 77)", RED.
  - `G-A2-a` (`:160`): RED.
  - `J-3.stale-approval` (`:233`): AMBER, "… The fence is witnessed in isolation. G-1 is not on `main` …".
- **What witnesses the wire today:**
  - `test_notify_dispatch.py::AuthorizationEpoch` (a revocation between claim and wire, `:133-155`);
  - `test_epoch_hold.py` (a revocation or a lowered cap mid-hold);
  - `test_notify_token.py` (`load_token`'s properties).
- **Test fixtures that mint or insert a case token after `record_approval`:**
  - `test_confession.py:434`, `test_console_approve.py:375`, `test_notify_dispatch.py:91`, `test_walk_join.py:290`, `test_walking_skeleton.py:192`;
  - raw inserts at `test_epoch_hold.py:171,392,588`, with a fake digest `b"q33-witness-digest"`;
  - `test_q34_q35.py:113`.
- **Raw `INSERT INTO spine.approvals` fixtures:** 10 lines in 8 modules — `test_console_holds:297`, `test_console_notices:373`, `test_disposition_preflight:51`, `test_notify_token:77`, `test_send_worker:762`, `test_store_terminal_holds:82`, `test_terminal_organ:270,751,1420`, `test_verification:1611`. **Which of these reach the wire is NOT ESTABLISHED.**
- **Direct `_drive_queued` calls in tests:** `test_send_worker.py:790,822,865`.
- **Outside LK-2's reach:**
  - Ride-back asks insert their own approvals with no `snapshot_digest` (`ride_back.py:541-548`) and send by `send_due:569`, never the notice wire.
  - The emergency handoff uses no `spine.approvals` rows: `git grep 'spine.approvals\|claim_for_send\|proceed_to_wire' -- packages/spine/triage` finds only a comment.

### 0.6 The fictional seed, measured

- **The measurement.** `SPINE_TEST_WORKER=4762`, `db_util.start_db()` from my r17 worktree, then `stop_db()`:
  - `migrations_applied 128 max 0128`
  - `tenants 1`, `approvals 0`, `approval_tokens 0`, `notices 0`, `outbox 0`
  - `approvals_without_live_case_token 0`
  - Container `spine-intake-test-pg-4762` was confirmed absent afterwards.
- **No migration seeds an approval.** `git grep 'INSERT INTO spine.(approvals|notices|outbox|approval_tokens|tenants|cards)' -- db/migrations` hits only `0001:61`, the tenant.
- **So a legacy approval can arise in only two ways:** a database that outlives LK-2's deploy while holding approvals, or a raw-SQL fixture.

### 0.7 Prior art and what it is still worth

**Send-type lock (maker 4648; C `…/makers/send-type-lock-PLAN-4648.md`, `…-MAKER-4648.md`; core door 4649).** It:
- minted one case token in `record_approval`'s transaction;
- added `load_case_token` and `case_witness` to `token.py`;
- required and pinned a case token in the epoch;
- validated it per item under a `FOR NO KEY UPDATE` token lock in `_move`.

Its legacy helper was refused. Onto r17 by merge-tree it conflicts only on `ARCHITECTURE_MAP.md`; `compose.py` and `send.py` auto-merge. Door 4649 found "No new core blocker" but gave no SAFE for the full unit.

**What it is worth now:** its mint line and `load_case_token` carry as prior art. Its per-item lock (§6 D-3) and its assumption of a materialiser do not carry: ruling 163 forbids the materialiser.

**Old doors 4436 (SAFE) and 4437 (NO).** They judged base `555d21e4` and bytes that the re-cut necessarily changes: the lock order, W-1's reader shapes, all four surface pins, the catalog's instances, and the reviewer records.

**What carries:**
- their checklists:
  - 4436 §1 (a)–(d): witnessed identity; no approval without a review; the migration opens no path; no leak;
  - 4437 §1, the before/after table of the guard's checks;
- advisories A2 (the 409 sentence misstates the cause), A3 (key reuse), A5 (reviewer identity is ceremony) and A6 (the landing's register, digest and bypass).

**What does not carry:** their verdicts, and every measured number in them (hashes; 110/175/498/323; 16→28 methods; 37 shell pieces).

**The refused tool** (C `exchange/DOCKET-2026-09-26.md:350`): "Adds a persistent maintenance API that can mint dispatch-authorizing case tokens for legacy approvals and takes database-wide EXCLUSIVE locks". Its proposed files — `packages/spine/notify/legacy_cases.py`, `tools/LEGACY_CASE_AUTHORITY.md` and `test_send_type_authority.py` — are all absent at r17. Its helper witnesses (on the codex branch) are not carried. Nothing of it is rebuilt here.

---

## §1 The design

### 1.1 LK-1 — the approval binds the review the operator actually received

**Carry G-1's mechanism** (door 4436's (a)–(d)). Change it only where r17 requires.

**(a) The migration, `01NN`.**
- The file is `db/migrations/01NN_the_review_opening_stays_private.sql`, byte-identical to the old 0125 except the `'0125'` in its own `schema_migrations` INSERT.
- Test_migrations' own regexes, applied to its text: `_WEAKENING` `[]`, ENABLE ALWAYS TRIGGER 0, ENABLE ROW LEVEL SECURITY 0, CREATE shapes 0, `_COLUMN_VOCABULARY` `[]`. So the anchors 106 and 64 (`test_migrations.py:1729-1739`) do not move, and no `ALLOWED_WEAKENINGS` or `KNOWN_WIDENINGS` entry is owed.
- `approvals_insert_only` already makes the column immutable.

**(b) Locks.**
- **Do not create `approval_lock.py`. Add to `packages/spine/notify/locking.py`:**
  - `lock_lineage(cur, *, tenant_id, card_id, harm_correction)`: G-1's `pg_advisory_xact_lock(hashtextextended('approval-lineage:v1:<tenant>:<card>:<0|1>', 0))`.
  - `locked_review_terms(conn, *, tenant_id, notice_id)`, a context manager whose one transaction:
    1. does an unlocked locator read of `(card_id, harm_correction)`;
    2. calls `lock_lineage`;
    3. calls `lock_notice_parent` (card, then notice, `FOR NO KEY UPDATE`);
    4. refuses, with G-1's `ValueError`, if the locked card or lineage differs from the key it locked;
    5. reads the review terms (`owner_ref, urgency, expiry, correction_event_id, safety_adjacent, state, audience_idx`) from the notice it now holds;
    6. yields G-1's terms dict.
  
  A missing notice raises `LookupError`: G-1's flat 404 on the GET, and `record_approval`'s existing `ValueError`.
- **Why the re-cut changes the lock order.** G-1 locked the notice `FOR UPDATE` without the card. Under r17's `record_approval`, that would take the notice before `lock_notice_parent` takes the card. That is the notice-first order PR-38 retired, and it can deadlock against every card-first writer (`lifecycle.py:236`, `reassess.py:310`).
- `criteria/people.py::seal_assessment` gains G-1's `lock_lineage` call first in its transaction, imported from `notify/locking.py`.

**(c) `notify/approval_review.py` (new).**
- G-1's module, carried: `safe_view` (a nine-key allowlist), `opened_commitment`, `review_for_artifact` (a blinded opening, HMAC-SHA256 under `session._secret()` with its own domain), and `read_approval_review` (under `locked_review_terms`; refuses states other than `draft`/`pending_approval`; refuses a lineage with no snapshot).
- Its imports change to `notify/locking.py`.

**(d) `compose.py::record_approval`** — one transaction instead of r17's derive-outside-then-lock.
- Validate the approver and the reason.
- `with locked_review_terms(...) as terms:` (lineage → card → notice), then, under those locks:
  - r17's confession freeze refusal;
  - `NEWEST_SNAPSHOT` for the lineage;
  - the state check;
  - `rendering_artifact`;
  - **if a `review_commitment` is given:** `review_for_artifact` and `hmac.compare_digest`, raising G-1's refusal (§3, words) **before any write**;
  - r17's OFF_SPAN, reopened, protect-complete and discharged-slot refusals, reading `base`/`protect` from the parent row just locked;
  - INSERT `approvals` (+ `review_opening` or NULL);
  - the notice compare-and-swap;
  - stage `notice.approved`, adding `review_commitment` and `review_terms` only when a review was given (G-1 `compose.py:824-846`).
- `review_commitment` stays optional in the function. The confession path (`confession.py:588`) passes none and records no review claim (4436 (b)). Only the console route requires it.
- Update the PR-38 comment at `:784-786` with a dated line: derivation moves inside the locks (G-1; the race in §0.1).

**(e) `console_api.py`.**
- Add G-1's `GET /notices/{notice_id}/approval-review` behind `Depends(require_operator)`.
- `ApproveIn.review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")` becomes required.
- The approve route passes `review_commitment` and `review_key=_session_secret()`.
- Keep r17's flat-404 pre-read (`:1835-1841`).

**(f) `web/src/console/CaseRoom.tsx`.**
- Carry G-1's `SignPanel` → `ReviewSignPanel` split. It fetches one authenticated review, builds the acting panel wholly from it, keys the panel by commitment, and on a 409 shows the server's sentence, loads a fresh review, clears the reason and never auto-retries.
- W1–W6 are written directly as the adopted fragments, with their six `COPY review:* · D10-RAT 2026-09-14` markers, one occurrence each.
- **The two readers are rewritten into W-1's guarded shape.** Otherwise `NoReaderRendersARawDetail` refuses them: G-1's lines `body?.detail || 'The review is unavailable.'` and `const message = body?.detail || …`.
  - The review fetch: `if (!response.ok) { const body = await response.json().catch(() => null)` / `const detail = typeof body?.detail === 'string' ? body.detail : null` / the `COPY review:unavailable` marker / `throw new Error(detail || \`The review is unavailable.\`) }`. W6's words are unchanged; only the quote style changes.
  - The approve: set a local `stale = r.status === 409` **before** the guarded `const detail … throw new Error(detail || \`the approval was refused (${r.status})\`)` pair, and in `catch` call `onStale(message)` when `stale`, else `setRefused(message)`. The pinned fallback text is unchanged.

**(g) Fixtures that POST the approve route** now GET the review first and send its `commitment`. Where the GET is refused (a notice not awaiting approval), they send `"0"*64` — G-1's own pattern (`test_console_approve.py` hunk: "A well-shaped dummy precondition lets existing … negatives reach the guard they test; it cannot authorize an existing draft").
- The callers, by `git grep -c '/approve'` line counts:
  - `test_console_approve` 1, `test_console_reject` 1, `test_full_loop_rehearsal` 5, `test_lifecycle` 3 (`:1164,1201,1350`), `test_reason_visible` 1, `test_store_hold_api` 1 (`:80`), `test_verification` 1 (`:1536`), `test_walked_reach` 1 (`:113`);
  - the bound files `test_living_loop` 8, `test_journey_2` 2, `test_journey_3` 1, `test_journey_4` 1.
- Plus `test_notify_compose.py`'s race witness, rewritten per G-1 (the approval now waits on the winning writer's lock; the proof is `pg_blocking_pids`).

### 1.2 LK-1 — transactions, locks, and each failure

- **The GET review:** one transaction — advisory → card `NO KEY UPDATE` → notice `NO KEY UPDATE` → reads — then commit. No business row is written.
- **The approve:** one transaction — advisory → card → notice → reads → compare → INSERT approvals → UPDATE notice → INSERT event_staging (LK-2 adds INSERT approval_tokens before the event).
- **The seal (`seal_assessment`):** advisory → INSERT snapshot. The FK takes `KEY SHARE` on the card, which does not conflict with `NO KEY UPDATE`.
- **Why there is no cycle, as read:**
  - The advisory lock is taken only by the approval, the review and the seal, and always first.
  - Every card lock taken before it in any transaction is `KEY SHARE` (FK checks: `compose_notice`'s INSERT inside confession C1b), which is compatible with `NO KEY UPDATE`.
  - No transaction that holds a card `FOR UPDATE` calls `seal_assessment` or `record_approval`. Callers read: `worker.py:665,1087` at top level; `reassess.py:273` outside the parent lock; `confession.py:1363,1366`, each in its own transaction.
  - This rests on reading statements. Witness W-L1-16 pins the card-before-notice half.
- **Failure cases:**
  - A worker or process dies mid-approval: the transaction rolls back, nothing is written.
  - The database refuses (a check or FK): rollback, 409 with its sentence.
  - The review's key rotates (`SPINE_SESSION_SECRET` changes): open reviews go stale, the approval is 409 and a fresh GET works. **The ceiling:** with the variable unset, each process signs with its own ephemeral key, so reviews and sessions both break across processes (`session.py:278-294`).
  - Two operators race: whoever takes the locks second re-derives. A changed artifact is a 409 with nothing written.
  - A human edits the instruction mid-approval: the edit waits on the notice lock and then applies. The approval sealed the pre-edit words, which are the words reviewed.
  - A newer assessment is sealed mid-approval: the seal waits on the advisory lock. If it wins first, the approval's re-derived artifact differs and it is a 409.
  - Session interrupted: no writes before the compare.
  - A stale approval (the review from before a change): 409, nothing written, the UI shows a fresh review.

### 1.3 LK-1 — the D10 v3 guard re-cut, and how it meets every console word instrument

- **Carry verbatim:** `tools/console_strings.cjs` (from `e18e76f1`), the A43 addendum (+89 lines) and the A44 pointer (+13). I did not edit the founder-adopted text. Its line "Initial authority/guard enactment and merge remain reserved" is historical since ruling 70 (4436 A6). The register entry says so; the text is not edited.
- **Rebuild `test_console_panel_sentences.py`** as v3's mechanism merged with r17's additions:
  - keep the `LateDisposition.tsx` entry;
  - keep the docket test, with `LATE_DISPOSITION_PENDING` **re-derived under the parser census** (D-6), because v3 redefines `human_strings`;
  - `LEGACY_SOURCE_UNITS` is re-measured on the built surfaces (`found` − Σ `scan_units`), a pin move.
  
  **Every exact pending docket present at LK-1's base is re-derived the same way.** The operator-screens units (SC-1, SC-2; PR-188 (7)) may land dockets of the same shape on `main` first.
- **Re-derive `design/console/COPY_CATALOG.json` on the built bytes:**
  - the six founder-adopted entries (`reviews: []`);
  - the seven ConsoleShell routine entries (`seat:out`, `seat:unavailable`, `posture:minutes`, `posture:hours`, `posture:days`, `posture:error`, `signin:retired`);
  - four `machine:*` entries.
  
  Each `instances` and `scan_units` is generated by the guard's own `actual_instances()`, and the guard re-checks them. `reviews` are empty until the doors' records exist (§8).
- **The ConsoleShell cure** (the seat read's `isWhoAmI`; the switch fallback): the switch fallback text becomes `The switch returned an error response (${r.status}).` inside W-1's guarded shape, with its `COPY posture:error · D10-REVIEW` marker, and `READER_SITES` changes that row (a pin move).
- **`READER_SITES` gains** `("console/CaseRoom.tsx", "The review is unavailable.")`.
- **The interactions, each stated:**
  - **Seated words are not refused.** A43/A44's `TABLE` (86 keys), `SITTINGS` and teeth 1–3 are unchanged in v3 (4437 §1.1). Rows the regex could not see become visible and match their own `TABLE` pieces. Lexicon words live in `lexicon.ts`, which is not scanned; their `sentence(\`key\`)` call sites become `machine:*` instances; lexicon ownership stays with `test_console_lexicon.py`.
  - **Nothing the other instruments refuse is exempted.**
    - The `??` census (`FALLBACK_SITES`) is untouched: G-1 and D10 add no `??` (grep of the added lines).
    - The W-1b reader census stays default-deny: every new reader is in its guarded shape and pinned.
    - `SHELL_DOCKET`'s 26 strings stay the founder's queue.
    - `UNRULED_SURFACES` (6 whole-file entries) is unchanged: v3 adds no file-wide exemption and refuses a catalog entry on an unruled surface (`validate_entry`: "catalog does not widen surface exemptions").
    - The risk the doors must check is a user-visible string cataloged as `machine`. The brief for the two review doors repeats 4437's test: no `machine` instance of kind `jsx`; every machine template is a className, id, endpoint, lexicon key or an `age()` unit.
  - **The screens' dockets to come.** Each new operator surface after LK-1 (SC-1…SC-4) either takes an exact pending docket (now a parser docket), becomes ruled with catalog entries, or… **Every later byte change to a ruled surface pays a catalog re-bind with two fresh scoped reviews.** That is the D10 route the founder adopted (rulings 70, 92). I name it as a standing cost for later units (SC-3, and anything touching CaseRoom, ConsoleShell, Escalations or Quarantine).

### 1.4 LK-2 — the case token is minted with the approval and loaded on the wire

**(a) The mint.** Inside `record_approval`'s transaction, after the successful compare-and-swap and before staging the event, add one line: `issue_token(conn, tenant_id=tenant_id, approval_id=approval_id, kind="case")`. This is 4648's line (`compose.py:868-874` at `ee64eed1`).
- The digest comes from the approval row just inserted (`token.py:285`); `snapshot_digest` is always written by `record_approval`.
- Its failure rolls back the approval, the notice move and the event together.
- The confession C1b path gets it through `record_approval`.
- **No other writer of `approval_tokens` is added. No backfill. No helper. No tool.**

**(b) `token.py::load_case_token(conn, *, tenant_id, approval_id) -> ApprovalToken`.** This is 4648's helper without its `lock` and `token_id` parameters (D-3). It:
- selects the approval's live `kind='case'` rows;
- requires exactly one;
- calls `load_token`, which checks the digest against the immutable approval and checks revocation;
- verifies the tenant, the approval and the kind.

Every failure raises `ValueError` whose sentence says which case applies:
- **no case token row has ever existed** → `NO_CASE_TOKEN`;
- **revoked, none live**;
- **re-keyed digest** → `load_token`'s own sentence.

**(c) `dispatch.current_epoch`** additionally pins `approval.case_token_id`: the one live case row's id, or `null`. It does not refuse at the claim (D-1). Refusing at the claim would never be counted by IF-2 (v5 §1.4, "Not counted: every refusal inside `claim_for_send`") and would strand a legacy item for ever — the "Road 2" failure v5 names at §1.13.

**(d) `dispatch.proceed_to_wire`,** after its existing recompute and compare:
- calls `load_case_token`. On any refusal it calls `_release` — counted by IF-2's rule — and raises `EpochStale` carrying the sentence. **This is `load_token` on the wire path.**
- Its fence UPDATE gains one leg:

```sql
AND EXISTS (SELECT 1 FROM spine.approval_tokens ct
              JOIN spine.approvals ca ON ca.tenant_id = ct.tenant_id AND ca.approval_id = ct.approval_id
             WHERE ct.tenant_id = o.tenant_id
               AND ct.token_id::text = o.claimed_epoch->'approval'->>'case_token_id'
               AND ct.approval_id::text = o.claimed_epoch->'approval'->>'approval_id'
               AND ct.kind = 'case' AND ct.revoked_at IS NULL AND ct.digest = ca.snapshot_digest)
```

- A `null` pin never matches. The Python call is the courtesy that names the cause; the SQL leg is the lock against a change between the recompute and the UPDATE. Say so in the module's convention (compare `:764-772`).

**(e) `dispatch.verify_hold_epoch`** replaces the "revoked and none live" leg with `load_case_token`. Any refusal becomes `EpochStale`, and `release_deferred` records it per notice as today (`send.py:1198` onward). Correct the `:563-570` paragraph with a dated line: ruling 163 makes never-tokenized a refusal, and the walk now issues tokens.

**(f) Unchanged:** `send.py`, the worker, the API, the migrations and the ride-back path. `run_send` and `_drive_queued` are reached only through the fence or the hold check, and each now loads the token (D-2).

**(g) Header corrections in `dispatch.py`.** Add a dated bullet beside "THE ARTIFACT CHANGE IS A COMPATIBILITY BREAK" (`:127-131`): approvals made before LK-2 carry no token and are refused at the wire (ruling 163). Correct `token.py`'s stale "unbuilt" line (`:372-376`) with a dated sentence.

### 1.5 LK-2 — ruling 163's case exactly: a notice whose approval has no token

Ruling 163: "A legacy approval without a token is refused at the wire and needs a fresh human approval: the principle of your ruling 130 … No minting tool is built."

1. **Every beat:**
   - the drain claims the item (`current_epoch` pins `case_token_id: null`);
   - `proceed_to_wire` refuses and `_release` counts it;
   - the beat reports `dispatch.refused[i].refused` with the `NO_CASE_TOKEN` sentence;
   - zero wire calls, no delivery row, and the notice stays `approved`.
2. **IF-2 ends it** (v5 §1.5, ruling 130; unchanged here) once it has 3 counted refusals (`REFUSED_AFTER_ATTEMPTS`, provisional) and its approval is at least 1,800 s old (`DEAD_LETTER_MIN_AGE_SECONDS`, provisional). A legacy approval predates the deploy, so the age condition is normally already met.
   - **An ordinary notice:** the item goes to `dead_letter`, the notice goes `approved → pending_approval` with `approval_id` cleared, `notice.send_ended` is sealed, and the on-call is paged (kind `send_dead_letter`, facts only).
   - **A confession:** it stays `approved`, a new correction is needed, and a last-inch task opens per harmed person (rulings 131 and 154).
3. **A named human re-approves by the product's own route:** in the case room, the ordinary notice reads `pending_approval` with Sign. G-1's review → hold-to-sign → `record_approval` mints the case token. IF-2's `_rearm_dead_letters` admits it only because `approved_at > dead_lettered_at` (v5 §1.7). The next beat sends.
4. **Held rows of a notice already `dispatching`/`notice_active` under a pre-token approval** are refused at release (§1.4 (e); F-2). The rows stay `queued` and each refusal is sealed `delivery.release_refused` (existing). Their end is the notice's own expiry sweep. **Count on the fictional seed: 0.**
5. **What is not built:** a mint for an old approval; a machine re-approval; a special early ending (D-1).

### 1.6 LK-2 — lock order on the wire path, and IF-2 in the queue

- **The claim** (`claim_for_send`): reads only, then one autocommit UPDATE of the outbox item.
- **The wire** (`proceed_to_wire`):
  - reads only — `current_epoch`, and the `load_case_token` SELECT, which is a join without FOR;
  - one autocommit fence UPDATE of the item. Its subqueries — the new `approval_tokens ⋈ approvals` leg included — are plain reads at READ COMMITTED and take no row locks;
  - on refusal, `_release` (one autocommit UPDATE of the item).
- **The approval:** advisory → card → notice → INSERT approvals → UPDATE notice → **INSERT approval_tokens** (new) → INSERT event_staging. The new INSERT's only possible waits are the FK `KEY SHARE` on the approval row this transaction inserted, and the 0064 unique entry for an approval_id no other transaction can see. **It cannot wait.**
- **Against IF-2's orders** (v5 §1.3, §1.5): card → notice → item → task rows; item `FOR UPDATE SKIP LOCKED` first in `run_send`'s dispatch transaction. **LK-2 adds no row lock on the send path, and one non-waiting INSERT to the approval's transaction. So it adds no edge to any wait graph IF-2 has.**
- **"Nothing takes a database-wide lock"** is true of LK-2: no `LOCK TABLE`, no `ACCESS EXCLUSIVE`, no migration.

---

## §2 What the machine may not do

**LK-1:**
- It never records a console approval without the exact review that operator received. A missing or malformed commitment is 422. A review for another notice, another operator, another server key, or content or an audience changed since the review is 409. Nothing is written on either.
- It never shows restricted audience evidence — declarations, needs, traces, samples, dependency references — through the review.
- It never exposes the private opening or the snapshot digest through the review, the approve response, the ledger, the notices read or the export (G-1's private-opening witness).
- It never treats the commitment as a credential. Identity stays the signed session's.
- It never gives a machine path approval authority. The confession path keeps its own named human and records no review claim.
- The guard never admits an unratified string on a ruled surface, never passes without its toolchain, and never accepts a catalog entry reviewed by its maker.

**LK-2:**
- Nothing reaches the wire — first send or held release — unless `load_token` produces this approval's live, unrevoked case token whose digest is the approval's sealed digest.
- It never mints a token for an existing approval. The only writer is `record_approval`, for the approval it just inserted, in the same transaction. There is no tool, helper, backfill or maintenance API.
- It never takes a table-wide or database-wide lock.
- It never re-approves or re-arms anything itself.
- It never ends a send except through IF-2's ruled ending.
- It never touches ride-back asks or the emergency handoff.

---

## §3 What a person sees

**Operator (LK-1, the case room's sign panel on a draft or pending_approval notice):**
- **The panel.** The words, the count ("… phones will ring", existing A44) and the terms, all from one authenticated review. Under them, a `<details>` "Audience summary" (W1), with "Notice owner: {owner}. Criteria version: {version}." (W2) and "This view does not show restricted audience details." (W3).
- **When the review cannot be read:** the server's sentence, or "The review is unavailable." (W6), with a "Reload review" button (W4).
- **When the review's shape is wrong:** "The review could not be verified. Reload it before approving." (W5).
- **A stale approve:** the server's 409 sentence shows in a status line, a fresh review renders, the reason clears, and nothing retries.
- **Unchanged:** the hold-to-sign gesture, the refusal panel, and the signed-out view.

**ConsoleShell:**
- A 200 with a malformed seat body reads "the seat could not be read" (existing words; now also for this case).
- The switch's non-detail error reads "The switch returned an error response (N)." It no longer claims a refusal.

**Maintainer:**
- migration `01NN`;
- the guard needs `npm --prefix web ci` locally (CI already has it);
- `dispatch.refused` carries LK-2's sentence;
- IF-2's `recovered` counts the ending.

**Operator (LK-2):**
- The lawful path is unchanged.
- A pre-token approval stays `approved` with nothing dispatched until IF-2 ends it. Then it reads `pending_approval` ("awaiting signature", the existing lexicon word) with Sign and Refuse; the on-call page and IF-2's rail and Holds surfaces show the ending.
- LK-2 renders no new sentence (drafts in §7).

**Recipient:**
- Unchanged on the lawful path: the phone carries the signed body. After LK-1 that is exactly the body the operator reviewed.
- On a pre-token approval, nothing is sent. The ordinary audience stays owed and in front of a human (the page; the re-touched draft's SLA escalation, v5 §1.13) until a fresh approval sends the notice. A confession's harmed people get a named human through last-inch tasks (IF-2, rulings 131 and 154).
- **Is anyone owed a last inch?** For a confession, yes (IF-2). For an ordinary notice, no: the person is owed the notice itself, and re-approval delivers it.

**Verifier:**
- The export's `notice.approved` carries `review_commitment` and `review_terms`; no opening or digest.
- The chain for a pre-token approval reads `notice.approved` (A) → `notice.send_ended` → `notice.approved` (B) → `notice.dispatched`.
- **Tokens are not in the chain; no event is minted.** That is a stated limit, not a claim.

**Member and reporter:** unchanged.

**Words, and whether each is seated:**
- W1–W6 are adopted by the founder (answer 31, enacted by ruling 70), as exact rows in A43's D10 table, cite `D10-RAT 2026-09-14`.
- The seven ConsoleShell entries are in the delegated routine lane (ruling 70). They are accepted only by two scoped reviews; they are not his words.
- The server's refusal sentences are not seated (§7, F-3).

**Screens (ruling 147).** The CaseRoom and ConsoleShell changes are changed operator screens. A design door that built neither judges them. Whether the "DRAFT, not locked" mark is owed on the CaseRoom review panel is that door's call (precedents PR-181, PR-186); if it says yes, F-1 applies.

---

## §4 The paths

**LK-1a — witness maker (not the builder):** the new classes in `packages/spine/tests/test_console_approve.py` (D-9), `web/src/console/ApprovalReview.test.tsx` (new), and the `CaseRoom.test.tsx` and `ConsoleShell.test.tsx` deltas.

**LK-1b — G-1 builder:**
- `db/migrations/01NN_the_review_opening_stays_private.sql` (new)
- `packages/spine/notify/locking.py`
- `packages/spine/notify/approval_review.py` (new)
- `packages/spine/notify/compose.py`
- `packages/spine/criteria/people.py`
- `packages/spine/api/console_api.py`
- `web/src/console/CaseRoom.tsx`
- fixture edits in `test_console_reject`, `test_full_loop_rehearsal`, `test_reason_visible`, `test_notify_compose`, `test_lifecycle`, `test_store_hold_api`, `test_verification` and `test_walked_reach`
- **bound** files, as their own commit: `test_living_loop.py`, `test_journey_2_operator_accepts.py`, `test_journey_3_recipient_guided.py`, `test_journey_4_maintainer_recovers.py`
- `ARCHITECTURE_MAP.md`, regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`: a new route (the map reads 63 routes at r17, `ARCHITECTURE_MAP.md:1340`), new symbols, a migration.

**LK-1c — D10 maker (instrument):**
- `packages/spine/tests/test_console_panel_sentences.py`
- `tools/console_strings.cjs` (new)
- `design/console/COPY_CATALOG.json` (new)
- `A43_PANEL_SENTENCES.md`, `A44_PANEL_SENTENCES_2.md` (verbatim appends)
- `web/src/console/ConsoleShell.tsx`, `ConsoleShell.test.tsx`
- `packages/spine/tests/test_console_lexicon.py` (`READER_SITES`)
- `tools/stranger_sources.json`: four digests, **after** the refusal is recorded.
- The old `evidence/doors/d10-source-review-*-2026-09-14.md` files are **not** carried: they approve the old digests only, and are cited by path in the register.

**LK-2 — builder:**
- `packages/spine/notify/token.py`
- `packages/spine/notify/compose.py`
- `packages/spine/notify/dispatch.py`
- fixture repairs: `test_notify_dispatch.py` (`_approved_notice:53-100` reads the minted token), `test_console_approve.py` (`:375-382` reads the minted token; keeps both assertions), `test_confession.py` (`_outbox_for:425-440`), `test_walk_join.py:290`, `test_walking_skeleton.py:192`, `test_epoch_hold.py:171,392,588` (drop the fake-digest inserts; read the minted token), `test_q34_q35.py:113`
- any raw-approval fixture from §0.5 that the maker's runs show reaches the wire gets `issue_token` in its own setup, with assertions unchanged
- `ARCHITECTURE_MAP.md` if a public symbol or first docstring line changes

**Migration.** LK-1 needs one (`01NN`, numbered at integration). LK-2 needs none.

**The incumbent instruments, and the lawful move for each:**

| Instrument | LK-1 | LK-2 |
|---|---|---|
| `test_migrations` (anchors 106 and 64 at `:1729-1739`; `ALLOWED_WEAKENINGS`; `KNOWN_WIDENINGS`; `GLOBAL_TABLES`) | none owed (text measured, §1.1 (a)); `test_each_migration_records_itself` needs the file's version literal to be `01NN` | none |
| `test_tenant_coherence` | no FK or RI trigger added | none |
| `test_rls_probe` | no RLS change | none |
| `test_access_matrix` / `test_assignment_words` | a column, not a surface; expected unmoved (4432 measured 76→76 at the old base); the maker re-runs | none |
| `test_console_route_guard` | derives routes; the new route is gated; no pin (`DOCKETED_OPEN` unchanged) | none |
| `test_console_lexicon` | `READER_SITES`: one row changes, one row added — **a pin move** | none |
| `test_console_panel_sentences` / `DESIGN.md` §11 | **replaced** (instrument; ruling 64/89 register + bypass door); no new event word | none |
| `test_human_act_actor` | `notice.approved` keeps its human `_actor` | the mint seals nothing |
| `test_notice_templates` | none | none |
| `test_statespec` | no state, transition or literal | none (IF-2 owns `notice.send_ended`) |
| `test_living_loop` (bound) | edited; re-bound | not touched |
| `test_archmap` | regenerate | regenerate if needed |
| `test_suite_integrity` | each new DB class calls `start_db` in its own `setUpClass` (PR-31), or borrows LivingLoop's `setUpClass` whole (journey 3's pattern) | same |
| `db/apply_harness.py` | applies `01NN`; no named probe owed (no weakening) | none |
| `test_capability_ledger` | rows move only on landing (125) | same |

**Bound files.** LK-1 changes four: `test_living_loop.py` and journeys 2, 3 and 4. Ruling 123 applies to each: a door-judged re-binding, one digest per changed file, the refusal recorded first, a bypass door answering NO, the register, the revert, the digest. The precedent is register entry 23, `CHECKER_CHANGES.md:398-411`. PR-189 (5) puts one re-binding per journey in this landing. LK-2 changes no bound file (to be confirmed by the builder's runs).

**Sealed paths.** None on either list.

**Canon.** None on either list.

---

## §5 The witnesses, red first

**Shared rules.**
- No skip. No clock override. No trigger disablement. No `session_replication_role`.
- Real waits only: `_wait_for_blocker` polls `pg_blocking_pids` for at most 5 s, and a miss fails naming the blockers (G-1's helper).
- Every bound is a failure that says so.
- New product symbols are imported **inside** the test that needs them. Each test then reds on its own first assertion, never as a module-wide ImportError.
- `mock.patch.object` on a provisional module constant, or `patch.dict(os.environ)` for the session key, is a setting, not a clock.

**LK-1 — the end-to-end witness, first.**

**E-L1 · `test_console_approve.py::ReviewedApprovalWalk.test_the_SEAT_SIGNS_ONLY_WHAT_IT_REVIEWED_and_a_STRANGER_VERIFIES_it`**
- **Failure mode:** an operator's signature binds words or an audience other than the ones the console showed them.
- **Construction:** borrow whole, never subclass, from `test_living_loop.py::LivingLoop`: `setUpClass:503`, `tearDownClass:508`, `_report:702`, `_beat:558`, `_notice_of:639`, `_sign_in:696`, `_authority:2491`, `_skeptic:2597`, plus `FakeWire:139`. This is journey 3's pattern (`test_journey_3_recipient_guided.py:212-229`). A second `TestClient` signs in as `OTHER_SEAT` (`test_living_loop.py:116`).
- **Steps:**
  1. report → beat → a draft;
  2. `GET …/approval-review` → 200, commitment C1, and the view shows the words;
  3. the other seat posts a changed line to `POST …/instruction` (`console_api.py:2003`);
  4. `POST …/approve` with C1 → 409; `GET …/ledger` has no `notice.approved`; `GET …/notices` shows `draft`;
  5. GET again → C2 ≠ C1 and the view shows the new line;
  6. approve with C2 → 200;
  7. beat → `FakeWire` got the new line;
  8. `_skeptic(card, ca)` → the published CLI is GREEN, and the exported `notice.approved` carries `review_commitment == C2` and no opening.
- **First assertion to fail at the base:** step 2's `assertEqual(200, …)` receives 404. The route does not exist at r17, and steps 1 and 2's sign-in pass at r17 (journey 3 walks them).
- **σ:** in `record_approval`, drop the `compare_digest` refusal. Step 4 then returns 200.
- **Finite:** 3 beats and one CLI run under `_skeptic`'s own timeout.
- **Cost:** about 30–45 s (one container + migrations ≈ 18–20 s, beats, TSA, CLI). **NOT MEASURED.**

**LK-1 — isolated witnesses.** Class `ApprovalReview` in the same module. Its construction is `test_console_instruction.py::InstructionRoute.setUp:139`, `_drafted:145`, `_sign_in:163` and `_type:168`, as G-1's.

For the carried 15, **the first failure at the base is the review GET's 404**, except where stated:

| # | Test (carried unless marked) | Failure mode | σ |
|---|---|---|---|
| 1 | `review_withholds_restricted_data_for_small_and_larger_audiences` | identity treated as a grant to read dependency evidence | `safe_view` returns the whole artifact |
| 2 | `reason_only_cannot_approve_unreviewed_replacement` | a reason-only body approves unseen words. **First fail:** `assertEqual(422)` gets 200 at r17 | `review_commitment` optional in `ApproveIn` |
| 3 | `review_requires_a_session_and_missing_notice_is_flat` | the review leaks to no session, or enumerates ids. **First fail:** 404 where 401 is expected | drop `require_operator` on the GET |
| 4 | `second_operator_cannot_replace_the_first_operators_review` | a colleague's edit is approved under my name | skip the compare |
| 5 | `unchanged_review_seals_the_exact_artifact_and_witnessed_actor` | the sealed artifact is not the reviewed view, or the event lacks the commitment | omit `review_evidence` |
| 6 | `review_from_another_notice_is_not_transferable` | a review is reused across notices | drop `notice_id` from the terms |
| 7 | `hidden_rendering_change_requires_a_new_review` | an artifact change invisible in the projection passes (patches `compose.K_THRESHOLD`) | commit over `safe_view` only |
| 8 | `key_rotation_stales_review_without_changing_visible_content` | a review survives key rotation | a constant opening key |
| 9 | `opening_is_private_immutable_and_reconstructs_without_live_key` | the opening leaks, is mutable, or cannot be reconstructed from retained values. **The migration check derives the version from the file `*_the_review_opening_stays_private.sql`, never `'0125'`** | put `opening` in the event payload |
| 10 | `existing_internal_approval_has_no_review_opening` | the internal path claims a review | a default opening |
| 11 | `session_change_requires_the_new_operator_to_review` | the review is not bound to its operator | drop `approver_ref` from the review |
| 12 | `concurrent_snapshot_winner_refuses_old_same_count_review` | a newer assessment committed mid-approval is bound | remove `lock_lineage` from `seal_assessment` |
| 13 | `approval_winner_serializes_snapshot_insert_until_commit` | a seal slips into the approval | remove the approval's lineage lock |
| 14 | `approval_winner_blocks_instruction_change_and_seals_coherent_words` | mixed words are sealed. **This is r17's own derive-outside-lock shape** | render before taking the locks |
| 15 | `failed_event_write_rolls_back_approval_and_notice_together` | a partial approval | the event in its own transaction |
| 16 | **NEW** `the_APPROVAL_takes_the_CARD_before_the_NOTICE` | the approval locks the notice first and deadlocks with a card-first writer (PR-38) | take `locked_review_terms`' notice lock before the card |

**Witness 16's construction:**
- Connection A opens a transaction, locks the card `FOR NO KEY UPDATE` (a card-first writer, as `lock_notice_parent` does).
- B calls `record_approval` and blocks on the card; `_wait_for_blocker(B, A)` proves it.
- A then locks the notice `FOR NO KEY UPDATE`, which must succeed without waiting on B, then commits.
- B completes.
- **First fail at the base:** B does not block on A's card, because r17 derives outside the lock; `_wait_for_blocker` times out at 5 s naming the blockers.
- **Under σ:** A waits on B while B waits on A, and PostgreSQL raises 40P01 in one of them, which the test asserts never happens.

**Web witnesses:**
- `ApprovalReview.test.tsx`, 2 tests (G-1's):
  - the panel is built from public text plus a new digest;
  - a stale refusal re-fires the old gesture.
- `CaseRoom.test.tsx`: the approve body carries `review_commitment`; the 409 renders in `.approval-review-status`.
- `ConsoleShell.test.tsx`, D10's two describes:
  - a malformed 200 seat is read as signed in or out;
  - a 503 claims a refusal.
- **The first red on each:** its first `expect` over the new element or body. The maker commits them and records the lines.

**The guard's own tests** (v3's `TheD10CatalogHasAuthority`, `TheSyntaxBoundaryIsHeld`, `TheSourceAndReviewBindingsAreHeld`) come with the instrument in LK-1c. They are its can-it-fail controls, KEEP under PR-17. They are not witness-maker work.

**Cost:**
- `ApprovalReview`: about 18–20 s (measured 18.016 s and 19.902 s for 15 tests at the old base by doors and makers);
- the guard module: from 0.55 s (both word guards at r17) to about 13–16 s (12.669 / 13.766 / 16.450 s measured at the old base, with the Node subprocess).

**LK-2 — the end-to-end witness, first.**

**E-L2 · `test_notify_dispatch.py::PreTokenApprovalAtTheWire.test_an_approval_WITHOUT_A_TOKEN_never_flies_and_a_NAMED_HUMAN_signs_it_again`**
- **Failure mode:** an approval with no token reaches the wire; or it strands with no human told; or anything but a named human's fresh approval releases it.
- **Construction:** the same LivingLoop borrowing, plus the review GET.
- **Steps:**
  1. report → beat → draft → review → approve (200);
  2. `DELETE FROM spine.approval_tokens WHERE tenant_id=… AND approval_id=<the notice's approval>`; assert **1 row deleted** (the table has no guard, `0006:49-70`). This reproduces an approval made before LK-2;
  3. beat ×3: each time `FakeWire.sent == []`; `GET …/notices` shows `approved` with no deliveries; the beat's `dispatch.refused` carries the `NO_CASE_TOKEN` sentence;
  4. `mock.patch.object(dispatch, "DEAD_LETTER_MIN_AGE_SECONDS", 0)` — IF-2's provisional constant, read at call time (v5 §1.5);
  5. beat → `GET …/notices` shows `pending_approval`; `GET …/ledger` has `notice.send_ended`;
  6. review → approve (200) → beat → `FakeWire.sent` carries the reviewed body;
  7. `_skeptic` → the CLI is GREEN, and the chain order is `notice.approved`, `notice.send_ended`, `notice.approved`, `notice.dispatched`.
- **First assertion to fail at LK-2's base** (LK-1 and IF-2 integrated): the deleted-rows count, 0 ≠ 1. The base mints no token; `compose.py` at r17 has no `approval_tokens` INSERT. The next would be step 3's `FakeWire.sent == []`: at r17 the live list `[]` matches `[]`, so the fence proceeds, as read at `dispatch.py:853-860`.
- **σ:** `record_approval` stops minting. The deleted-rows count and step 6 (the fresh approval is then refused for ever) go red. The σ that drops the Python courtesy in `proceed_to_wire` reddens step 3's sentence check. The fence leg alone is witnessed by W-L2c.
- **Finite:** 5 beats; one CLI run.
- **Cost:** about 30–45 s. **NOT MEASURED.** It depends on IF-2's integrated names; verify them at the base.

**LK-2 — isolated witnesses:**
- **W-L2a** (`test_notify_compose.py`, existing class):
  - *Failure mode:* the token commits apart from its approval, so a fresh approval strands.
  - *Construction:* G-1's `BrokenCursor` pattern, failing the `INSERT INTO spine.approval_tokens` statement.
  - *Assertions:* no approval, the notice still a draft, no event, no token.
  - *First fail at base:* the `assertRaisesRegex(RuntimeError, "injected")` is not raised, because no such INSERT exists.
  - *σ:* mint after the transaction.
- **W-L2b** (`AuthorizationEpoch`, repaired `_approved_notice`):
  - *Failure mode:* the wire accepts a live case row whose digest is not the approval's.
  - *Steps:* `UPDATE approval_tokens SET digest = <other 32 bytes>` → claim → `proceed_to_wire` raises `EpochStale` naming "not the one approval … sealed"; the item is `pending` with `attempt_count` 1; zero delivery rows.
  - *First fail at base:* the `assertRaises(EpochStale)` does not trigger, because the base's fence reads ids, not digests.
  - *σ:* replace `load_case_token` with an existence check.
- **W-L2c** (same class, the existing `_race` helper at `:208`):
  - *Failure mode:* a token re-keyed between the recompute and the UPDATE still passes.
  - *Mutation:* `UPDATE … SET digest = …` in the race window.
  - *First fail at base:* proceeds to `executed`.
  - *σ:* drop the `ct.digest = ca.snapshot_digest` predicate.
- **W-L2d** (`test_epoch_hold.py::EpochHold`, repaired fixture):
  - *Failure mode:* the hold release drives rows whose approval has no token.
  - *Steps:* delete the case token → `release_deferred` → refusal naming `NO_CASE_TOKEN`; `delivery.release_refused` staged; the adapter sent nothing.
  - *First fail at base:* the adapter sent, because "never-tokenized is not revoked" (`dispatch.py:563-594`).
  - *σ:* restore the `any_revoked and not any_live` leg.

No new lock-order witness is owed. LK-2's only new lock-taking statement runs inside the approval transaction, which W-L1-12 through W-L1-16 exercise.

**Modules and shards.** Measured with r17's own `discover()` and `partition(…, 6)`: 153 modules, shards of 26/26/26/25/25/25, and `check_complete` → `[]`.

| Module | Shard at r17 |
|---|---|
| `test_console_approve` | S1 |
| `test_notify_dispatch` | S1 |
| `test_epoch_hold` | S1 |
| `test_governed_handoff_races` | S1 |
| `test_notify_compose` | S6 |
| `test_governed_handoff` | S6 |
| `test_console_panel_sentences` | S5 |
| `test_console_lexicon` | S3 |
| `test_living_loop` | S4 |
| journeys 2, 3, 4 | S2, S3, S4 |

- **No new module is proposed (D-9).**
- The alternative, G-1's own new module name `test_approval_review`, would land in S4 at r17 and move **144 of 153** existing modules by one shard: `test_governed_handoff` S6→S1 and its races module S1→S2.
- The two end-to-end classes add an estimated 60–90 s to S1, which already holds the races giant. **NOT MEASURED.** The maker re-runs `partition()` at its base, because IF-2, IF-6, EM-1, EM-3 and IF-6b add modules first.

---

## §6 Decisions for the orchestrator

- **D-1 — where LK-2 refuses.**
  - *(a) At the wire, counted, so IF-2 ends it* (§1.4 (c)–(d)). First.
  - (b) At the claim: never counted, a strand for ever (v5 §1.13 "Road 2").
  - (c) A special due-disjunct in IF-2 ending pre-token items at once: faster, but it edits IF-2's payload and its note, which is its migration's row, and it waits nothing it needs to.
  - Evidence: v5 §1.4, §1.13; ruling 163's "principle of your ruling 130". **First (a). Second (c).**
- **D-2 — the typed object past the fence.**
  - *(a) Load at the fence and the hold check only; `send.py` untouched.* Both roads into `_drive_queued` pass one of the two (`send.py:545-547`, `:1096`, `:1191`). First.
  - (b) 4648's `_drive_queued(…, authority)`. Costs a parameter, three direct-call fixture edits (`test_send_worker.py:790,822,865`), and a check no end-to-end test refuses under σ.
  - **First (a). Second (b).**
- **D-3 — per-item re-validation under a token lock** (4648's `_move`).
  - *(a) Not built:* no production writer of `revoked_at` exists (`dispatch.py:482-484`), and LK-3 owns the matrices. First.
  - (b) Carry 4648's. Second.
- **D-4 — where the lineage lock lives.**
  - *(a) `notify/locking.py`, beside `lock_notice_parent`.* First.
  - (b) G-1's `approval_lock.py`, rewritten card-first. Second.
- **D-5 — the review GET's locks.**
  - *(a) As doored: lineage + card + notice.* First.
  - (b) A lock-free REPEATABLE READ read-only snapshot. Lighter; changes a judged shape. Second.
- **D-6 — the pending dockets under v3.**
  - *(a) Re-derive every exact pending docket under the parser.* One definition of copy, which is what the founder's sealed workflow comment says: "no skip or second copy definition" (`ai-code-gates.yml:64-66`). It is stricter, and noisier: every literal with a letter. First.
  - (b) Keep the regex scanner for dockets. That is a second definition → F-4.
- **D-7 — LK-2's doors.**
  - *(a) An ordinary door plus a second door charged only with "can any ordinary production route reach the wire without `load_token` producing this approval's case token?"* (PR-28: "Shared delivery changes require separate ordinary and bypass reviews"). First.
  - (b) Ordinary only. Second.
- **D-8 — G-1's 409 sentence.**
  - *(a) Carry the unapplied, cause-neutral candidate* "This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming." (C `exchange/approval-refusal-wording-2026-09-14/README.md`; door 4436 A2: G-1's sentence "can misstate the cause"). First.
  - (b) Carry G-1's sentence. Second.
  - Either way it is listed for his striking (F-3).
- **D-9 — witness placement.**
  - *(a) Existing modules* (`test_console_approve`, `test_notify_dispatch`, `test_notify_compose`, `test_epoch_hold`): no re-deal. First.
  - (b) G-1's `test_approval_review.py`: 144 modules move. Second.
- **D-10 — LK-1's makers.**
  - *(a) Three makers on one branch* (witness maker; G-1 builder; D10 instrument maker), one landing (ruling 92). First.
  - (b) One builder plus the witness maker. Second.

---

## §7 Forks for the founder

None collides with a ruling as planned. What follows is conditional, or is words.

- **F-1 (conditional) — his "DRAFT, not locked" mark on a ruled surface.** Ruling 147 marks changed operator screens. D10 v3's founder-adopted set is closed at W1–W6 (`_FOUNDER_D10`), and the mark's words fit no routine class honestly. **Only if the design door rules the mark owed on CaseRoom's review panel** are the options:
  - catalog it as routine (`existing-implementation-limit`), which misstates its authority;
  - widen `_FOUNDER_D10` with his ruling-147 words, which is an instrument change and a row he adopts in A43;
  - render it off the ruled surface.
  
  *Can be built without waiting:* everything. The default is the design door's no-mark call (precedents PR-181, PR-186).
- **F-2 — held rows of a notice dispatched before tokens existed.** The first recommendation is to refuse them at release, the letter of 163. The second is to let an already-flying send finish, since his question was about when a notice "comes to be sent". The fictional seed has 0 such rows (measured). *Build the first.*
- **F-3 — words to seat (SR-5; ruling 69).** Server sentences an operator reads raw; each is the hand's under the refusal-sentence precedent (PR-187 (7)) and listed for his striking:
  - G-1's, or D-8's cure: "This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming."
  - "The notice changed while its review was opening. Review it again before approving."
  - "This notice is no longer awaiting approval."
  - "No sealed assessment exists in this notice's lineage. No approval review is available."
  - LK-2's `NO_CASE_TOKEN`, a draft: "notice {id}'s approval was recorded before approvals carried a token: it does not send — a named human's fresh approval is the only way on (ruling 163)".
  - **A case-room sentence, drafted and not rendered (null)**, for an ended pre-token approval: "DRAFT — not seated: This approval was made before approvals carried a token, so it could not send. Review it and sign again to send it."
- **F-4 (conditional on D-6 (b)) — two definitions of "copy".** They contradict his sealed workflow's stated design.
- **Canon.** No cell is needed. Optionally, an AS BUILT note under `ARCHITECTURE.md` §5.6 lock 1 once LK-2 lands, drafted for his ratification by digest (ruling 95): "The epoch fence loads the approval's case token through `load_token` at `proceed_to_wire` and at every held release; an approval without one is refused at the wire (ruling 163)."
- **Provisional numbers:** none new. IF-2's `3` and `1800 s` (ruling 72) govern when a pre-token send is ended.

---

## §8 The cut

**Order in the stack's queue** (PR-180 (2), PR-188; program Part C, "W9: LK-1 (then LK-2)"): IF-2 → IF-6 → EM-1 → EM-3 → IF-6b → **LK-1** → **LK-2** (no migration slot) → SH-1 ….

**LK-1 — one branch, one landing (ruling 92):**
1. **LK-1a witness maker:** commits E-L1, W-L1-1…16 and the web witnesses, red. The first-fail lines are recorded.
2. **LK-1b G-1 builder:** the product and fixtures, then **a separate commit** for the four bound files.
3. **LK-1c D10 maker:** the guard, extractor, catalog (reviews empty), addenda, ConsoleShell cure and `READER_SITES`. The docket re-derivations. Then it records the refusal (`check_source` REFUSED on the four files; the RED guard naming the empty reviews), then the `stranger_sources.json` commit.
4. **The ordinary door and the design door (ruling 147)** each return a D10 review record: `D10-REVIEWER`, then `D10-COPY-REVIEW <key> <entry_digest> APPROVE <purpose>` per routine and machine entry, checking no `jsx` machine instance. The orchestrator saves each verbatim under `evidence/doors/lk1-approval-review-<date>/`. **The path must avoid** "dossier", ".env", "answers", "vault", "sheets", "-lane": the guard's own refusal list.
5. **LK-1c** fills `reviews` (path + sha256). That field is excluded from `entry_digest`.
6. **The bypass door** (rulings 64, 89, 123), charged: "enumerate every check before and after — the guard, `READER_SITES`, the re-derived dockets, `LEGACY_SOURCE_UNITS`, the four re-bindings — does any weaken, skip, or acquire a bypass?"
7. **Records:** the register entry, the digest line, E\* admissions (ruling 159) and row moves (125). These are the hand's.

**File owners:**
- `compose.py`: LK-1b, then LK-2.
- `test_console_approve.py`: LK-1a, then LK-1b (fixtures), then LK-2 (`:375`).
- `CaseRoom.tsx`: LK-1b. LK-1c only adds markers if W1–W6 need them moved.

**Done for LK-1** — each an expected result line, run with a unique `SPINE_TEST_WORKER`:
- `python3 -m unittest -v packages.spine.tests.test_console_approve` → `OK`
- the same for `test_notify_compose`, `test_console_reject`, `test_full_loop_rehearsal`, `test_reason_visible`, `test_lifecycle`, `test_store_hold_api`, `test_verification`, `test_walked_reach`, `test_living_loop`, the three journeys, `test_migrations`, `test_access_matrix`, `test_tenant_coherence`, `test_console_route_guard` → each `OK`
- `npm --prefix web ci`, then `python3 -m unittest packages.spine.tests.test_console_panel_sentences packages.spine.tests.test_console_lexicon` → `OK`
- `npm --prefix web test` → `Test Files … passed` with 0 failed; `npm --prefix web run build` → exit 0
- `python3 -B tools/archmap.py --check` → exit 0
- `python3 -c "import sys; sys.path.insert(0,'tools'); import stranger; stranger.check_source()"` → no refusal, 14 files bound. **The form of this command is mine and not run; the register's own words are "`check_source()` passes".**
- the diff under 800,000 bytes (ruling 155; the old joint unit was 267,114)
- then the full oracle and CI (the hand's).

**LK-2 — one branch after LK-1 and IF-2 are integrated:**
1. **Witness maker:** E-L2 and W-L2a–d, red.
2. **Builder:** `token.py`, `compose.py`, `dispatch.py`, and the fixture repairs.
3. **Ordinary door and the D-7 second door.**

LK-2's witness-writing can run while LK-1 is with its doors. Its build waits for LK-1's integration.

**Done for LK-2:** `OK` on each of `test_notify_dispatch`, `test_notify_compose`, `test_epoch_hold`, `test_console_approve`, `test_confession`, `test_walk_join`, `test_walking_skeleton`, `test_q34_q35`, `test_notify_token`, `test_send_worker`, `test_send_deferral`, `test_revoked_during_hold`, `test_cascade_wire`, `test_consent_carveout`, the eight raw-approval fixture modules of §0.5, the five journeys and `test_living_loop`; `git diff --name-only` shows no bound file; the fixture diff keeps every prior assertion (4648's AST-comparison method).

---

## §9 What I could not establish

1. **Every seconds figure** except the two measured guard runs and the old base's module runs. The one CI factor too.
2. **The D10 parser's census on r17's surfaces.** Not measured: I had no `web/node_modules` (`npm ci` needs the network) and would not borrow another tree's. So `LEGACY_SOURCE_UNITS`, the machine instance counts, and the re-derived pending dockets' size and noise are unknown. *The measurement:* `npm --prefix web ci`, then the v3 guard's `human_records()` per surface.
3. **Deadlock freedom** across every card `FOR UPDATE` holder. This is reasoned from the statements I read, not driven. It is witnessed only by W-L1-12…16.
4. **Which of the 10 raw-approval fixture lines reach the wire** under LK-2.
5. **IF-2's final names and payload** (`dead_letter_refused`, `REFUSED_AFTER_ATTEMPTS`, `DEAD_LETTER_MIN_AGE_SECONDS`, `_rearm_dead_letters`, `notice.send_ended`). I read them in plan v5 only; they are unbuilt at r17. Whether IF-2's own witnesses patch the minimum-age constant the way E-L2 does is also not established.
6. **Whether any test pins `notice.approved`'s payload keys**, which G-1 extends. The maker's runs of `test_statespec`, `test_human_act_actor` and `test_console` settle it.
7. **Whether the codex send-type branch was ever pushed.** No origin ref exists in W2's store.
8. **Where the "227" figure came from.**
9. **LK-1's final diff size.**
10. **Whether the design door will rule the ruling-147 mark owed on the review panel** (F-1).

---

## Closure

- **My worktree** `<S>/4762/wt` was created twice (`--detach d3c31be4`) and removed twice with `worktree remove --force`. `git worktree list` shows no `4762/wt`.
- **My container** `spine-intake-test-pg-4762` was used once (the seed count) and stopped by `db_util.stop_db()`. `docker ps -a --filter name=^/spine-intake-test-pg-4762$` prints 0 lines.
- **I wrote only under `<S>/4762/`:**
  - `c-*.diff` and `c-*.stat.txt` (the old commits);
  - `guard-small.diff`, `guard-test.diff`;
  - `conf-*.txt`, `conf2-*.txt` and `mt-g1.txt` (merge-tree conflicts);
  - `st-compose-token.diff`;
  - `g1-mig.sql`, `migcheck.py`;
  - `seed_count.py`, `seed_count.out`;
  - `part.py`, `part2.py`;
  - `guards-r17.txt`, `wt-add2.txt`.
- **Nothing was edited** in W2, C, the primary checkout or any branch. I made no commit, push, PR or `gh` call, used no network, and opened no walled path. The slips are disclosed in the Basis.
