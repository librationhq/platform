*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4692's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis

**Trees read**
- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`). My first command read `276fde735d2e0a0aef960a2f956c703a3ca380c2`. While I was reading, W2 moved forward to `1be34465a26686865a02027b66069b2bfc4de706` (the P-W witness unit). That commit is tests only.
  - `git -C "<W2>" diff --stat 276fde73..HEAD` shows one path, `test_governed_handoff_races.py`, +301 lines. `git diff 276fde73 1be34465 -- <races>` has a single hunk, `@@ -2023,3 +2023,304 @@`, appended after the 2,025-line base.
  - `git diff --quiet 276fde73 1be34465 -- packages/spine/triage/handoff.py db/migrations/0127_governed_emergency_handoff.sql packages/spine/paging.py` exits 0. So every product anchor below is the same at both shas.
  - `git -C "<W2>" rev-list --count origin/main..HEAD` gives 145 ahead; `HEAD..origin/main` gives 0 behind. origin/main is `ac26388c`.
- **C** (records checkout) at `cb8ddb26`.
- **Maker 4691's worktree** (`…/scratchpad/4691/wt`), read-only through `git -C … log/diff`. Its HEAD is `be93f90d`, and `handoff.py` carried an **uncommitted** modification. That unit was in flight, so what I read may not be its final state.

**Anchors**
- I re-grepped every anchor the brief gives, and each matches at the tip. `grep -n "CREATE FUNCTION"` gives `eh_context` :258, `eh_artifact_prepare` :487, `eh_episode_guard` :759, `eh_attempt_guard` :1028, `eh_outbox_guard` :1212, `eh_attempt_mirrors` :1394, `eh_episode_mirrors` :1510. `wc -l` of M is 1,995.
- In `handoff.py`: `_UNDISCOVERED` :837, the pass-1 loop :1493, `_CURRENT` :879, `_RESTORABLE` :881–891, `_restore` :1111 and :1124, `_fictional` :200.
- `paging.py::sweep_pages` is at :86; its stale UPDATE is at :122–127.

**What I read**
- In W2:
  - `exchange/THE_HANDOFF.md`: §2 (:408–573), §3 (:575–995) and §8 with its index (:1932–2111).
  - `exchange/TESTING_DOCTRINE.md` and `exchange/STANDING_AUTHORITY.md`, whole.
  - M, whole.
  - `handoff.py` :1–1521 and `paging.py`, whole.
  - `worker.py`'s organ order.
  - The named test regions.
  - `ARCHITECTURE.md` :1000–1025 and :1346–1372, the only sections that describe this apparatus. My unit changes neither.
  - The parts of `ARCHITECTURE_MAP.md` cited below.
- In C:
  - `PRESUMED_RULINGS.md`: PR-121, PR-123 and PR-125 through PR-132, whole.
  - `HANDOFF-2026-09-29-cut-c-performer.md`, whole.
  - The contract, `TRANSITION-CORRECTION.md` and `GUARD-DESIGN.md`, whole.
  - Door reports:
    - `doors/governed-0127-amendments-DOOR-4670/REPORT.md` :138–307;
    - `doors/governed-cut-c-performer-DOOR-4678/recheck/REPORT.md` :60–89 and :214–288;
    - `doors/governed-cut-c-performer-BYPASS-DOOR-4679/recheck/REPORT.md` :130–198.
  - **Not read:** the first-round `REPORT.md` of doors 4678 and 4679. I read only their rechecks.

**Scratch:** `…/scratchpad/4692/shards.py`. It imports `evals/statespec_shards.py` read-only and calls only `discover()` and `partition()`.

**Effort:** my definition pins extra-high. The founder asked for high. I ran as defined.

---

## §0 What exists

**The store's states.** All from M.
- Episode `phase IN ('waiting_proof','queued','awaiting_human','manual_required','human_confirmed')` (:150).
- Manual reasons: the closed list at :178. The recoverable pair is `adapter_missing`/`backend_unavailable`.
- Outbox `state IN ('pending','claimed','reconcile','observed','cancelled')` (:211).
- Attempt `status IN ('prepared','observed')` (:198), with `UNIQUE(tenant_id,episode_id,contact_index)` (:203). So each index has at most one attempt.
- Attempts are only ever inserted at the episode's current index: `NEW.contact_index IS DISTINCT FROM e.contact_index … eh_refuse('eh_attempt_slot')` (:1051–1055).
- The index only moves by +1, and only past an observed attempt: `OLD.phase<>'awaiting_human' OR OLD.recovery_pending OR attempt.status IS DISTINCT FROM 'observed' OR NEW.contact_index<>OLD.contact_index+1 … OR moment<attempt.entry_at+interval '60 seconds'` (:894–896).
- **Consequence, by reading:** at a seam-manual episode, the latest attempt either is the one at `h.contact_index` or sits at a lower index.

**S2 restoration.** Branch at `M::eh_episode_guard` :921–938.
- Admission (:923–925): `OLD.manual_reason NOT IN ('adapter_missing','backend_unavailable') OR OLD.recovery_pending OR NEW.manual_reason IS NOT NULL OR EXISTS(… outcome='accepted')` refuses.
- **The read in question** (:926–927): `attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id ORDER BY contact_index DESC LIMIT 1);`
- The three arms:
  - no attempt: queued only, `reason:='no_intent'` (:929–930);
  - observed refused: awaiting_human only, `'refused'` (:931–932);
  - otherwise: queued only, requiring `box.state='pending'`, a last lookup of `not_seen` and `observation_xid` equal to this transaction (:934–935).
- Then `PERFORM spine.eh_current_epoch(NEW.tenant_id,NEW.episode_id,true)` (:937).
- The design (TC S2, `TRANSITION-CORRECTION.md:53`): "restored_phase is queued for no/current unentered intent, or awaiting_human for a known refused **current** intent still on its pinned cadence".

**The binding branch.** `eh_episode_guard` :875–888.
- `permitted_columns:=ARRAY['phase','manual_reason','predecessor','predecessor_seq','artifact_id','artifact_sha256','owner_operator_id','next_due_at']` (:876).
- The head is read at :878–879. The refusal conditions are :880–884.
- `NEW.artifact_id:=a.artifact_id;NEW.artifact_sha256:=a.artifact_sha256;` (:886), and `NEW.owner_operator_id:=coalesce(OLD.owner_operator_id,a.owner_operator_id)` (:887).
- The INSERT pins the head when the source is eligible and the head is valid (:791–793). It sets `waiting_proof` when that head's proof is not yet sealed (:795–796).

**Invalid reason.** `M::eh_invalid_reason` :1179. For a non-null artifact: `IF EXISTS(… revocations … artifact_id=a.artifact_id) OR NOT EXISTS(… heads … artifact_id=a.artifact_id) THEN RETURN 'artifact_revoked'` (:1200–1201).

**Mirrors and admissions (E-16).**
- `M::eh_episode_mirrors` :1510–1523: `ELSIF box.state='claimed' THEN UPDATE … SET state='reconcile'` (:1518). Its comment is at :1506–1509.
- The outbox admission it relies on is `NEW.state='reconcile' AND OLD.state='claimed' AND e.recovery_pending AND (…) AND EXISTS(… x->>'operation'=e.phase)` (:1252–1254).
- The attempt guard's clock branch is :1154–1158. Its `moment` is taken at DECLARE (:1032), before its row locks (:1045–1046).

**The enclosure today.**
- `M::eh_context` :258–262 checks only `t IS DISTINCT FROM spine.current_tenant()` and `transaction_isolation <> 'read committed'`.
- Synthetic is checked at the store in only two places:
  - `eh_artifact_prepare` :496–497 (`eh_synthetic`);
  - `eh_current_epoch` :455 (`OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=t AND synthetic)`), which guards every claim, permit and entry fence.

**The organ.** `packages/spine/triage/handoff.py`.
- `_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"` (:879). The comment above it (:872–878) says it is "lifted with E-19's reviewed 0127 amendment, which admits queued/no_intent for that case".
- `_RESTORABLE` (:881–891) and `_restore` (:1111–1149) each read the latest attempt through `… ORDER BY x.contact_index DESC LIMIT 1) a ON true` and filter on `_CURRENT`.
- `_intent` joins the current attempt: `LEFT JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)` (:1167–1168).
- `_BINDABLE` (:809–816) is "eh_episode_guard's own waiting_proof→queued admission, over the row `h`" (:808). It checks only the tenant's head.
- `_state` binds first, then manualizes (:1008–1015).
- The restoration arm runs only with a seam: `if fake is not None:` (:1501–1505).
- `_fictional` (:200–206) is read at `sweep`'s entry (:1485–1487) and in every transaction's `_start` (:218).

**The incumbent pager.**
- `packages/spine/paging.py::sweep_pages` :86. Its stale arm (:109–151) selects `FROM spine.pages WHERE tenant_id = %s AND acked_at IS NULL AND stale_sealed_at IS NULL AND ack_deadline < now()` (:111–117), with no subject kind and no enclosure. Each row goes in its own transaction (:119–151), with no try/except. The stale arm runs before the high-need arm (:165–199).
- The `page` organ is window-gated (`worker.py:1788–1791`).
- Organ order: `emergency_handoff` first (`worker.py:1714`), `chain` (the fold) sixth (`:1736`).

**What is witnessed today**
- `test_governed_handoff_races.py::GovernedHandoffCutCPerformerCure.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual` (:1885–1925). It witnesses the restriction: it asserts `restored [0, 0, 0]`, no `seam_restored`, store `{'refused': 1}` and one page.
- `test_E_W6b_restoration_with_no_attempt_still_restores_and_dispatches` (:1927–1950): the no-attempt restoration. Its σ names `_CURRENT` (:1938).
- `test_C_W19` (:1176–1209) and `test_governed_handoff.py::GovernedHandoffCutBProofShapes.test_settled_pending_backend_loss_does_not_reopen_uncertainty` (:1324–1351): pending-current restoration.
- The absorbing-reason restoration refusals: `test_governed_handoff.py` :1366–1367 and :1989–1991.
- Known-refused-current restoration: only door 4678's drive D10 (recheck :72). **No committed witness.**
- Binding is witnessed only for null-artifact episodes: C-W4 (`test_governed_handoff.py:3522–3555`) and :2448–2450.
- E-17's re-pin, E-16 and E-21: **no witness** of any of them.

---

## §1 The design

**The residuals, and what this unit builds.** Four residuals (1+1+1+1). Build E-19 and E-17. Record E-16 and E-21 (see §6).

### E-19 — the store reads the current attempt, and the organ's restriction is lifted (one fix commit)

**Store hunk** (M:926–927). Replace the read with:
```sql
   attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id
       AND x.contact_index=OLD.contact_index);
```
- `OLD.contact_index` equals `NEW.contact_index` here, because the branch permits only `phase` and `manual_reason` (:922, enforced at :962).
- `UNIQUE(tenant_id,episode_id,contact_index)` (:203) makes the result one row or none.
- The three arms (:929–936) are unchanged. What they now mean:
  - no attempt at the current index → queued/`no_intent`. This now also covers "an older refused attempt, none at this index", because every earlier attempt is observed (:894), and accepted ones already refuse (:924–925).
  - a refused current attempt → awaiting_human, as today.
  - a pending current attempt → a fresh `not_seen` is required, as today.
- The progress payload's `attempt_id` (:967) becomes null for `no_intent`. `eh_progress_shape` admits null (:1556–1557).
- Nothing else in the branch moves.

**Organ hunks** (`handoff.py`)
- Delete `_CURRENT` and its comment (:872–879). Replace the comment with one true line: S2 reads the attempt at the episode's current index — the one `_intent` joins (:1167–1168) and 0127's `seam_restored` branch reads — or none.
- In `_RESTORABLE` (:882–886) and in `_restore`'s re-read (:1120–1124), replace the latest-attempt LATERAL with `_intent`'s own join, `LEFT JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)`. Drop `" AND " + _CURRENT +`.
- In `_RESTORABLE`, `a.kind` in the ORDER BY becomes `a.lookup_observations->-1->>'kind'`.
- The branch logic in `_restore` (:1130–1149) is unchanged.
- **Both hunks must land in one commit.** A store amended without the organ amended leaves the organ's filter in place. An organ lifted without the store amended asks for `queued`, the store reads index 0's refusal and requires `awaiting_human`, and the result is a refusal `eh_episode_transition` in `failures` every beat.

### E-17 — a pinned artifact identity never changes (same fix commit)

**Which transition escapes.**
- M:813 refuses a changed non-null artifact identity, but it compares the **caller's** `NEW` with `OLD` *before* the branch runs.
- The caller (`_state`, `handoff.py:1009`) writes only `phase='queued'`, so :813 passes.
- The `waiting_proof→queued` (`authority_bound`) branch then rewrites `NEW.artifact_id`/`artifact_sha256` from the current head (:886). The final check (:962) admits the change because both columns are in that branch's permitted list (:876).
- No other branch permits `artifact_id`, so exactly this transition escapes. It escapes on an episode whose `OLD.artifact_id` is non-null and whose tenant head is now a different artifact.
- `predecessor` cannot escape the same way: `eh_predecessor` reports a source that disagrees with the pinned predecessor as `ambiguous_predecessor` (:392, :403), and the branch refuses a non-eligible source (:880).

**Store hunk.** Add one line to the refusal at :880–884:
```sql
    OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)
```
- A pinned episode then binds only to its own artifact; :886 assigns the same value.
- Null-artifact episodes (discovered awaiting the fold) still bind to the head, as PR-123 qualified.

**Organ hunk.** Inside `_BINDABLE`'s `EXISTS` (:811–816), add `" AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)"`. The constant then remains the guard's own admission (its comment at :808 stays true).
- Without this hunk, `_state` would ask to bind, be refused, and log a failure every beat, and the episode would never reach `_INVALID`.
- With it, the episode reaches `_INVALID` (:822–825). `eh_invalid_reason` returns `artifact_revoked` (:1200–1201): a replacement always revokes the old head (`eh_artifact_record` :655–662).
- The result is manual and paged, as contract §4 says: "existing episodes remain bound to the old artifact and become manual if it loses validity" (`CONTRACT-4650.md:67`; also :29).

**Reachability, by reading.**
- In the worker's own order, a replacement ratified between beats is folded by `chain` (#6) *after* the next beat's pass 2a (#1), so pass 2a manualizes the episode first.
- The re-pin needs one of these:
  - the replacement to land inside the window between organ 1 and organ 6 of one beat;
  - a beat whose handoff organ fails before pass 2a while `chain` still folds;
  - an out-of-band fold.
- How wide the window is has not been measured.

### Transactions, locks, timeouts: unchanged

- Restoration and binding each stay one top-level transaction under PRE(t) (`handoff.py:922–926`: seven SHARE table locks, then heads and revocations SHARE) and ROWS(ep) (:929–941: card, head row, episode, outbox and attempt rows FOR UPDATE).
- Timeouts are `lock_timeout 250ms` and `statement_timeout 2000ms` (:212–213).
- The guard re-takes locks it already holds (M:877 `eh_lock_authority`; M:937 → :433–438). No new lock edge.

### Idempotence

- Restoration is keyed on state: a second worker re-reads under ROWS, finds `phase<>'manual_required'`, and returns None (:1128–1129).
- A refused binding leaves the row unchanged, and the next pass-2a nomination manualizes it through `_INVALID`.

### Failures

| Event | Outcome |
|---|---|
| Worker dies after the restoration commits | Queued; pass 4 dispatches on the next beat (`_DUE`, :894–901). |
| Worker dies mid-dispatch | Cut C's U1/U8 paths, unchanged. |
| Database refuses the restoration | Episode stays manual. `_isolated` sends `eh_entry_authority` to `_drift`/`_state` (:1397–1398); any other refusal becomes a `failures` entry. |
| Seam absent | Arm 3 does not run (:1501). |
| Clock regressed | `_restore` returns `"regressed"` (:1131–1132) → `_clock` → `clock_uncertain`. |
| Two workers race | Row locks serialize them; the second finds nothing to do. |
| Human confirms at the same moment | Serialized on the card lock. Confirmation first → no restoration. Restoration first → the confirmation then cancels pending work (M:1474–1484). |
| Artifact revoked while parked | `eh_current_epoch(…,true)` refuses (:463) → drift → `_state` manualizes `artifact_revoked`. |

### Written failure modes (enumerated before any code)

- **FM-1.** After a refused contact, an advance, and a no-seam manualization at the next index, the returning seam leaves the ladder parked: never contacted, never exhausted.
- **FM-2.** A writer asks `awaiting_human` for an index with no attempt, and the store admits it. That parks the ladder.
- **FM-3.** An episode pinned to artifact A binds to replacement B and runs B's ladder.
- **FM-4.** The organ asks to bind what the store refuses, and every beat logs a failure instead of manualizing.
- **FM-5.** Restoration of an episode manualized before any attempt stops working. This is E-W6b's mode.

---

## §2 What the machine may not do

The store refuses, and the organ never asks, to:
- **Restore** an absorbing manual reason, a `recovery_pending` episode, or any episode with an accepted attempt (M:923–925).
- **Restore to `awaiting_human`** an index that has no attempt (the amended M:929–930).
- **Restore a pending current attempt** without a fresh `not_seen` from this same transaction (:934–935).
- **Restore under a changed or invalid authority** (:937).
- **Bind a pinned episode to any artifact but its own** (the new E-17 clause).

It never:
- sends in the restoration transaction (no permit, no accept; dispatch is pass 4's separate B and C transactions);
- confirms a handoff, releases a hold, manualizes a drift, re-authorizes, or re-pages a subject (`page_one_per_subject`, `paging.py:264`);
- reads a worker clock.

It never claims:
- that `seam_restored` means a contact happened;
- that `no_intent` means more than "no attempt existed at this contact index";
- that a fake's acceptance is human confirmation (contract §4, :76).

---

## §3 What a person sees

**The member who reported.** Unchanged. The 911/campus-safety deflection was sealed before this unit's code ever runs. The member is told nothing about the ladder.

**The fictional safety-desk recipients** (`CUTC_DESK` 555-0142, `CUTC_SECOND` 555-0143; `test_governed_handoff.py:3227–3228`).
- After E-19, the second desk receives the fixed fictional referral (M:1059–1061) through the fake once the seam returns. Before E-19 it never did.
- After E-17, an episode discovered under an artifact that was replaced before binding contacts no one automatically.

**The operator and the on-call human.**
- The console has no screen for governed handoffs (FF-6, handoff note :86). The reads are the API, `GET /api/console/emergency-handoffs` and `GET /api/console/cards/{card_id}/emergency-handoff` (`_episode`, `handoff.py:541–556`), and the card ledger. The ledger renders `redirect.handoff_progress` raw: `'event:redirect.handoff_progress': null` (`web/src/console/lexicon.ts:272`).
- **What happened:**
  - E-19: `seam_restored` with `{"from_reason":"adapter_missing","restored_phase":"queued","resolution":"no_intent"}`, then a new attempt at index 1.
  - E-17: `manual_required`/`artifact_revoked` and a page.
- **What stays uncertain:** whether any human was reached. A provider acceptance is never human confirmation.
- **Who is responsible:** the episode's named task owner and the on-call human paged.
- **What they can do next:** acknowledge the page, claim the task, or confirm through the incumbent `POST /api/console/cards/{card_id}/handoff-confirmed`. "A revoked/expired episode remains manual; an operator can lawfully confirm" (contract :29).
- **Pages:**
  - The page sent when the seam went absent is the episode's one lifetime page (contract §4 :81, "Dedup remains one page per subject").
  - After the ladder resumes, that page is not withdrawn. If unacknowledged, it seals stale after the 30-minute clock, even though contact 1 was reached.
  - If the episode goes manual again later, no new page tells anyone (PR-127's A2; see §7 F-1).

**The verifier.** The card-scoped progress facts are sealed as before. The published verifier checks integrity, not v1 semantics (contract §3 :59). Nothing changes.

**The maintainer.** Nothing changes.

**Words.** None new are needed.
- Every code involved (`adapter_missing`, `artifact_revoked`, `seam_restored`, `no_intent`, `recorded_seam`) is an existing raw machine term.
- `exchange/SEATED_SENTENCES_2026-09-24.md` seats no handoff sentence. By grep, its only "emergency" text is the ride-back SMS prefix at :12 and :40.
- The unit is therefore honest with the words that exist: raw.

---

## §4 The paths

**The paths a maker may change: three**
1. `db/migrations/0127_governed_emergency_handoff.sql`: the E-19 read (:926–927) and the E-17 clause (:880–884). **Amended in place, no new migration** (D-1).
2. `packages/spine/triage/handoff.py`: `_CURRENT` and its comment (:872–879), `_RESTORABLE` (:881–891), `_restore`'s read (:1118–1127), `_BINDABLE` (:809–816).
3. `packages/spine/tests/test_governed_handoff_races.py`:
   - E-W6 (:1885–1925) replaced by AM2-W1;
   - AM2-W2 added;
   - E-W6b's docstring (:1928–1939): its failure-mode sentence names R5's restriction, and its σ names `_CURRENT`;
   - the class docstring (:1614–1620) and the section comment (:1579–1590), per D-6.

**Disjointness from maker 4691.** Measured from its diff against `276fde73`:
- Its `handoff.py` hunks are `@@ -832,13 +832,35 @@` (comments above `_UNDISCOVERED`, plus `_SMS_ONLY_ENGAGED` after it), the `sweep` docstring (~:1420–1507) and one loop after :1493.
- Mine are :809–816 (ending 16 lines above its first hunk), :872–891 (below its hunk's end at old :844) and :1111–1149. Every line differs.
- Everything below :832 shifts by +22 after 4691 lands (its hunk's measured growth). The maker re-greps.
- 4691's new `recovered`/`held` docstring sentences stay true after my unit: `_restore` still appends a lookup only for a pending current attempt.
- 4691 also changes `test_governed_handoff.py` (8 lines) and `test_overlay_release.py` (+332). I touch neither.

**The sealed set.** None of the paths above is sealed. The sealed files are untouched.

**The fourteen stranger-bound files (PR-132).** Unchanged, file by file:

| File | Changed by this unit |
|---|---|
| `packages/spine/tests/__init__.py` | no |
| `db_util.py` | no |
| `local_tsa.py` | no |
| `stranger_capture.py` | no |
| `test_capability_ledger.py` | no |
| `test_journey_1_member_reports.py` | no |
| `test_journey_2_operator_accepts.py` | no |
| `test_journey_3_recipient_guided.py` | no |
| `test_journey_4_maintainer_recovers.py` | no |
| `test_journey_5_verifier_establishes.py` | no |
| `test_living_loop.py` | no |
| `test_third_party_verifier.py` | no |
| `tools/stranger.py` | no |
| `verifier/verify_libration_export.py` | no |

(Listed from `tools/stranger_sources.json` in W2: 14 keys.)

**Incumbent instruments.** Moved: none. The maker proves each.

| Instrument | Moves? | Why, and the proof |
|---|---|---|
| `test_migrations` | no | ALWAYS anchor 104 and RLS anchor 63 (`test_migrations.py:1714–1724`) are unchanged by function-body edits. L6 (`_WEAKENING`, :1321–1326) finds no new spelling: 0127 stays `["DROP CONSTRAINT","DROP CONSTRAINT"]` (:142). Gapless numbering is unchanged. |
| `test_archmap` / `ARCHITECTURE_MAP.md` | no | The map prints public symbols and module docstrings. All changed symbols are private. 0127's row `7 \| 30 \| 37 \| 7 \| 0` (:1263) counts CREATE POLICY, CREATE TRIGGER, `CHECK (`, FORCE RLS and GRANT, and the hunks add none. The races module is already listed (:1033). Proof: run `python3 tools/archmap.py`, compare to the file, expect no difference. **A difference is a scope return.** |
| `test_tenant_coherence` | no | No FK or trigger changes. |
| `test_rls_probe` | no | No table or column changes. |
| `test_access_matrix` | no | No route. |
| `test_assignment_words` | no | No literal. |
| `test_console_lexicon` / `DESIGN.md` §11 | no | No event word. |
| `test_human_act_actor` | no | No human act. |
| `test_notice_templates` | no | No template-store reader. |
| `test_living_loop` | no | No organ. |
| `test_suite_integrity` | green, with conditions | No skip; no duplicate method name; a new class needs its own `setUpClass`/`start_db`. |
| `test_stranger` | untouched | Stays RED on PR-132's own cause until FF-9. |
| Refusal census (door 4670's `grep -o "eh_refuse('[a-z_]*')" M \| sort \| uniq -c`) | no | No new `eh_refuse` call. |

---

## §5 The witnesses, red-first

Both new witnesses drive the real routes and the worker's own `beat`.
- **Routes:** `POST /api/reports`, the deflection render, and ratification through `/api/console/emergency-handoff/artifacts`.
- **Beats:** `gh.cutc_beat`, `test_governed_handoff.py:3384`.
- **Artifact:** doctrine §2's "a stored record read back through its own reader" — `GET /api/console/cards/{card_id}/emergency-handoff` after `gh.handoff_login` (:149) — plus the fake's independent SQLite receipts (`gh.cutc_store`, :3293).
- **The published verifier is not used:** the per-card verifier lane is held (handoff note :54).
- **Store probes:** each witness ends with one probe leg. The shape follows `test_rls_probe.py:182–189`: `try: with self.conn.transaction(force_rollback=True): SET LOCAL ROLE spine_app; <UPDATE>; SET CONSTRAINTS ALL IMMEDIATE`, catching `psycopg.Error` to record `(sqlstate, constraint)`. The probe is always rolled back, and its outcome is **asserted last**, so the end-to-end red comes first (D-7).

### 1. AM2-W1 — E-19 (replaces E-W6)

- **Failure mode:** FM-1, with FM-2 as its final leg.
- **Construction** (E-W6's own, :1902–1914):
  1. `gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))`, `gh.cutc_card`, `self._oncall()` (:1639), and `gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))`.
  2. Beat with the seam → index 0 refused.
  3. `gh.cutc_after_entry` (real wait ≈ 60 s; bound 90 s).
  4. Beat without a seam. Assert manual `adapter_missing` at index 1, attempts `[(0,'observed','refused')]`, and `gh.cutc_pages` equal to `[episode]`. This is the half that holds before the unit: the ladder has stopped and a human is paged.
  5. The FM-2 probe: `UPDATE … SET phase='awaiting_human',manual_reason=NULL`.
  6. One beat with the seam.
- **Assertions, in order:**
  1. **FIRST:** `gh.cutc_organ(back).get('restored') == 1`. Its message should carry `(back, gh.cutc_episode(self, card), gh.cutc_pages(self))`.
  2. The `seam_restored` fact's `data == {'from_reason':'adapter_missing','restored_phase':'queued','resolution':'no_intent'}` and `attempt_id is None` — the "admitted queued with no_intent" requirement.
  3. The route read: phase `awaiting_human`, `contact_index` 1, attempts `[(0,'refused'),(1,'accepted')]`.
  4. Store calls `{'refused': 1, 'accepted': 1}`.
  5. Pages still `[episode]`: the one lifetime page, which predates the resumption.
  6. The probe is `('23514','eh_episode_transition')`.
- **Why that first assertion:** it is the first observable the restriction changes. Everything before it is identical at base and tip. At the base it reads 0, because `_CURRENT` excludes the episode from arm 3 (:886). The red run's message is the committed "before" half of the story: parked, and paged.
- **σ:**
  - store read reverted to latest → RED at the first assertion (the organ asks `queued`; the store requires `awaiting_human`);
  - `_restore`'s join reverted to latest → RED at the first assertion (the reverse);
  - M:930's `queued` requirement dropped → RED only at the probe;
  - `_RESTORABLE`'s join alone reverted to latest → **masked** (the nomination still includes the row). That is benign inside the frozen fake's one-store model (FF-5). Disclosed; no witness planned.
- **Finite:** one real wait of 90 s at most (measured 59.8–60.1 s, door 4678 recheck :231); four beats; no skip, no clock override, no trigger disablement.
- **Module and runtime:** races module, shard 1. About the same as E-W6's, so net about 0 s.

### 2. AM2-W2 — E-17

- **Failure modes:** FM-3 and FM-4.
- **Construction:**
  1. `gh.cutc_card(self)` (card sealed, no head).
  2. `a = gh.cutc_ratify(self, fold=False)` (A's proof pending).
  3. `self._oncall()`; `path, fake = gh.cutc_fake(self)`.
  4. A beat with `None` → discovery pins A as `waiting_proof`. The beat's chain organ then seals A. Assert the phase is `waiting_proof` and `artifact_id == a['artifact_id']`.
  5. `b = gh.cutc_ratify(self, contacts=(gh.CUTC_SECOND,))`, which replaces A and folds. This stands in for the organ-1-to-organ-6 window with a direct `fold_staging` (disclosed).
  6. The FM-4 probe: `UPDATE … SET phase='queued'`.
  7. One beat with the seam.
- **Assertions, in order:**
  1. **FIRST:** the route read `episode['artifact_id'] == a['artifact_id']`. At the base it reads B, re-pinned at M:886. The re-pin is the defect itself; the rest follows from it.
  2. `(phase, manual_reason) == ('manual_required','artifact_revoked')`.
  3. `gh.cutc_attempts == []`.
  4. `gh.cutc_store(path, TENANT) == ([], {})`.
  5. No `authority_bound` among the operations.
  6. Pages `[episode]`.
  7. The probe is `('23514','eh_episode_transition')`.
- **σ:**
  - store clause dropped → RED only at the probe;
  - `_BINDABLE` clause dropped → RED at assertion 2 (the bind is refused, so the episode stays `waiting_proof` with a failure);
  - both dropped → RED at assertion 1.
- **Finite:** no real waits; two beats.
- **Runtime:** derived at +2 to +4 s. Door 4678's class runs were 89.005 s and 89.775 s for 10 tests. Of that, 59.8–60.1 s and 9.9–10.0 s are measured waits (recheck :224–232), leaving about 19–20 s for one container, ten fixtures and all beats. Beats measured 0.01–0.56 s.

### 3. E-W6b — retained

- Assertions unchanged.
- Rewrite its docstring's failure mode as FM-5.
- Its σ must be re-measured after the build: "`_restore` returns None before its re-read" → RED at "restored 1".

### Isolated tests

None separate. The two probe legs are the only witnesses of the σs that escape the end-to-end legs:
- M:930's `queued` requirement (AM2-W1);
- the E-17 store clause (AM2-W2).

### Placement and cost

- **Where:** the races module, shard 1. Measured with `partition(discover(), 6)`: 153 modules, dealt `[26,26,26,25,25,25]`; `test_governed_handoff_races` in shard 1, `test_governed_handoff` in shard 6.
- **Why not elsewhere:**
  - a new module re-deals 38 to 92 of the 153 (the number whose shard changes, for three candidate names; `scratchpad/4692/shards.py`);
  - `test_governed_handoff` is in shard 6, which may gain no time;
  - shard 1 already holds the governed handoff's witnesses and their apparatus (`gh.*`, `_oncall`).
- **Projected shard 1:** +2–4 s if appended in-class (D-6), on top of 904.1 s. That 904.1 s was measured at `276fde73`, before `1be34465`'s P-W classes, whose time I did not measure. The cap is 1,800 s.
- **Shard 6:** +0 s.

---

## §6 Decisions for the orchestrator

**D-1. How the migration is amended.**
- **First: amend 0127 in place.**
  - 11 fix commits already amend it in place: `git log -- db/migrations/0127…` shows 12 commits (1 `feat` + 11 `fix`).
  - It is not on origin/main: `git log origin/main -- …0127…` shows 0 commits, and W2 is 145 ahead and 0 behind.
  - Every test database applies it fresh; `file_sha256` is computed at apply time (`db/apply_harness.py:350`).
  - No anchor, L6 entry or map row moves (§4).
- **Second: a new migration restating `eh_episode_guard`.**
  - `CREATE OR REPLACE FUNCTION` is an L6 spelling (`test_migrations.py:1321–1326`). It would need an `ALLOWED_WEAKENINGS` entry with a `named=` re-witness in `db/apply_harness.py` — a checker change under ruling 64.
  - Plus a map regeneration (127 → 128, `ARCHITECTURE_MAP.md:1133`), a number allocated at landing (SR-3, `STANDING_AUTHORITY.md:295`), and a 220-line function restated for two lines.
  - This becomes the right choice the day 0127 reaches main or any non-test database. From that day, in-place amendment ends.
- **Either way the unit is migration-bearing:** no other migration-bearing unit may be in flight beside it.

**D-2. E-16.**
- **First: keep it out of this unit.**
  - It fails closed.
  - The organ never reaches it: every attempt write that follows `_rows` holds card and episode first, and `_recover`/`_restore` return `"regressed"` before any `not_seen` (:1084–1085, :1131–1132).
  - It has no lawful red-first witness under this brief's rules (no clock override). Door 4670 said the same (REPORT :299).
- **If built later:**
  - First: option 1. One hunk narrows an arm: M:1518 `ELSIF box.state='claimed' AND NEW.recovery_pending THEN`. The direct manual branch sets P from `EXISTS(… claimed …)` (:917–918), so its behaviour is unchanged. The projection-driven clock case leaves the box `claimed` for the same transaction's settlement to cancel.
  - Second: option 2. It needs two hunks: the clock branch (:1154–1157), **and** a widening of the reconcile admission at :1240–1241, which today refuses `reconcile` on a `not_seen`. It would also put P on an attempt whose store just said `not_seen`.
- **A lawful witness may exist (reading, not established).** The attempt guard reads `moment` at DECLARE (:1032) before locking card and episode (:1045–1046). A second connection holding the episode row and committing an episode transition while the first waits could make `moment < last_observed_at` with no clock fault. A two-connection measurement would establish it.

**D-3. E-W6's replacement.**
- **First: treat it as a checker change.**
  - `TESTING_DOCTRINE.md` §6 says "Deletions are checker changes". E-W6's id is deleted and its teeth reverse.
  - So: the unit's second door is charged with the bypass question; the hand drafts the register entry; the revert is `git revert` of the fix commit and then the test commit (newest first), which restores E-W6 and `_CURRENT` together; and a digest line.
- **Second: an expectation change anticipated by PR-125(3)** ("R5's restriction is lifted in that same reviewed unit"), on PR-126(4)'s precedent: maker and door, no register entry.

**D-4. E-17's cure.**
- **First:** the store clause plus the `_BINDABLE` clause (§1). Two lines. PR-123 already qualified PR-121's "bind to the new head" exit to null-artifact episodes.
- **Second:** read the pinned artifact in place of the head when `OLD.artifact_id` is non-null. Same outcome, but it adds a second read path.
- Not recommended: record only.

**D-5. E-21.**
- **First: keep it out.** It gets its own planned unit after this one.
- **Why it may wait:**
  - No send is reachable outside the enclosure: M:455 and M:496–497 refuse every send-bearing step, and the organ refuses at entry and in every transaction (`handoff.py:1485–1487`, :218).
  - What remains is the incumbent stale arm sealing an existing page. Door 4679 recheck :134: "It calls no contact, moves no episode and creates no page", and it runs only with a window seam (`worker.py:1788–1791`).
- **Why it must not ride along:**
  - The recorded cure, a synthetic check in `eh_context`, would newly refuse on a non-synthetic campus at every caller: `eh_lock_authority`, and through it `eh_current_epoch`, `eh_artifact_prepare`, `eh_revocation_prepare`, the episode INSERT, binding and `eh_validate_entry`; `eh_predecessor_stage`/`eh_predecessor`; and the episode, attempt, outbox, permit, page (emergency subject, :1423–1425) and staging (guarded literals, :1674–1675) guards.
  - Among these are `sweep_pages`' stale UPDATE and its `page.stale_escalated` staging, and `acknowledge_page`.
  - `sweep_pages` does not isolate rows. A stale-arm refusal escapes before the high-need arm (:165–199), so the page lane would stop for that campus every beat.
  - Through the confirmation mirror (M:1474–1478 → :767), the human's confirmation would also be refused (§7 F-2).
- **Its unit needs:**
  - the refusal placed at the page and staging guards or at machine-only guards;
  - `sweep_pages`' stale arm to skip emergency subjects, which `_STALE` (:913–915) already seals inside the enclosure. That is a `paging.py` change, which ends its E-5 byte-identity and re-owes the 30-minute acceptance (handoff note :25);
  - an `acceptance_` method only the orchestrator runs.
- **Second:** in, restricted to the machine-write guards (attempt, outbox, permit, episode INSERT), leaving pages and human acts alone.

**D-6. Where AM2 lives.**
- **First:** replace E-W6 in `GovernedHandoffCutCPerformerCure` with AM2-W1, and append AM2-W2 there. This needs no container build. Amend the class docstring (:1618 names E-W6) and the section comment's "RED on the performer's tip (419912b4)" sentence (:1584–1586) so that both stay true.
- **Second:** a new class at the end, with its own `setUpClass`/`start_db` (`test_suite_integrity`), borrowing `_oncall` the way :2088 borrows `_world`. It adds one container build, which I have not measured; `statespec_shards.py:147` says "~20s of setup apiece" per module, and I have no per-class figure.

**D-7. Probe legs.**
- **First:** keep them inside the end-to-end witnesses, asserted last. This shares AM2-W1's 60 s construction.
- **Second:** separate methods. AM2-W1's would need a second 60 s wait.

---

## §7 Forks for the founder

**F-1. One lifetime page per episode after a restoration.**
- **The rule:** contract §4 :81, "Dedup remains one page per subject", enforced by `page_one_per_subject` (`paging.py:264`, :51–53). PR-127 recorded door 4678's A2 "as the contract's own rule, beside E-19 … goes to the founder with it."
- **Evidence:** after E-19 there is no R5 parking. But an episode restored and later made manual again is not re-paged. The page sent at parking seals stale 30 minutes later even though the ladder resumed.
- **Options:**
  - (A) keep one page;
  - (B) re-page when an episode becomes manual again after a seam restoration. This needs a change to `page_one_per_subject` and to what the on-call human is told.
- **Recommendations:** first (A), because the episode's own read shows its state and E-19 removes the parking that raised the concern. Second (B).
- **Buildable without him:** all of AM2. It changes no page behaviour.

**F-2. Flagged ahead, not for this unit.** An enclosure at `eh_context` would refuse a named human's confirmation on a non-synthetic campus that holds an episode (M:1474–1478 → :767). Whether the enclosure may ever refuse a human act is his. The E-21 unit's plan must bring it to him or keep human acts out of the refusal.

---

## §8 The cut

**Unit AM2: one maker, two doors (ordinary, and bypass-charged).**
- **Order:**
  - only after 4691 integrates;
  - with no other migration-bearing unit in flight;
  - it may run beside a migration-free unit that does not touch `handoff.py`, 0127 or the races module.
- **Commit 1 (test):**
  - AM2-W1 replaces E-W6; AM2-W2 is added; E-W6b's docstring and the class and section text are updated.
  - Red at the base, at the two FIRST assertions named in §5.
  - E-W6b stays green.
  - Red logs committed as evidence.
- **Commit 2 (fix):** the 0127 hunks and the `handoff.py` hunks. Everything green.
- **Done means this evidence:**
  - red logs at commit 1 and green logs at commit 2;
  - each named σ's red log, applied in a scratch worktree and reverted;
  - the whole races module;
  - the whole `test_governed_handoff` module (shard 6's runtime unchanged);
  - `test_migrations`, `test_archmap`, `test_tenant_coherence`, `test_suite_integrity`, `test_paging`, journey 1 and the living loop;
  - the refusal-census diff empty and the archmap comparison empty;
  - `git diff --quiet <base> HEAD -- <the 14 bound files>` exiting 0, and the sealed set unchanged;
  - numstat matching §4's three paths;
  - container and volume closure.
- **Then, root-owned:** the full oracle. It stays RED on PR-132's cause until FF-9, and is reported so. No acceptance is owed by this unit: `paging.py` is not changed, and no path is clock-bound.
- **Later:**
  - the E-21 unit: its own plan, doors and 30-minute acceptance;
  - E-16: only after a measured lawful construction (D-2).

---

## §9 What I could not establish

- **Runtimes.** AM2-W2's runtime and the cost of a new class's container build are derived, not measured. So is shard 1's wall after `1be34465`.
- **Predicted reds.** That the base, after 4691 integrates, shows exactly the two FIRST reds I name. That rests on reading; the maker's red run establishes it.
- **E-17's window.** How wide the organ-1-to-organ-6 window is in a real beat, which is E-17's live reach.
- **E-16 by contention.** Whether a contended attempt write can take the clock branch with no clock fault (D-2). The same reading suggests `_uncertain` (`handoff.py:977–982`, PRE only, no ROWS) could meet it if a writer holding card and episode — for example a claim — commits during its wait. Not measured. It may be a candidate residual.
- **4691's final bytes.** Its `handoff.py` was uncommitted when I read it.
- **The force-rollback probe shape inside these guards.** Not run by me, only read from its precedent (`test_rls_probe.py:182–189`, `test_lifecycle.py:1130`).
- **The first-round reports** of doors 4678 and 4679: not read.
