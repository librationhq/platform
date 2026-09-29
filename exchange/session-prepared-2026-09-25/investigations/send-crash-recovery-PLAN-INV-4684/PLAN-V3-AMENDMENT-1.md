*Saved by the orchestrator from investigator 4684's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# PLAN-V3-AMENDMENT-1: send-crash recovery under the founder's rulings 130 and 131 (G-A10-a; also serves AC-10, J-3.delivery, J-4). Investigator 4684, report-only.

This amends plan v3 (`…/scratchpad/4684/PLAN-V3.md`). Plan v3 still stands wherever this text does not replace it. Every replacement names the v3 section it replaces. A builder works from v3 plus this document. Why this is an amendment and not a v4 is in the Closure.

## Basis

- **Tips.**
  - W2 moved three times during this run, forward only: `0425c9f9` (named in the brief), then `99b3b45b` (the re-binding of `test_living_loop.py`'s digest under ruling 123), then `8e9a12da…` (`git -C W2 rev-parse HEAD` → `8e9a12daa1a1e827421a13e04ec698b807828b31`), which integrates the SMS unit (`710a5c1b`, `aee161c7`, `1c49eeeb`, `8e9a12da`).
  - `git -C W2 diff --stat 1be34465 8e9a12da` names 5 files: `test_governed_handoff.py`, `test_governed_handoff_races.py`, `test_overlay_release.py`, `triage/handoff.py`, `tools/stranger_sources.json`.
  - The same diff restricted to this unit's paths printed nothing. The paths were `worker.py`, `notify/`, `paging.py`, `console/`, `api/`, `db/migrations`, `web`, `test_send_deferral.py`, journey 3, `test_migrations.py`, `db/apply_harness.py`, `test_console_lexicon.py`, `design`, `ARCHITECTURE_MAP.md`.
  - **So every product anchor below is the same at `1be34465` and at `8e9a12da`.** I re-took each one with `git -C W2 show 8e9a12da:<path> | grep -n …` / `sed -n`.
  - Records checkout C is at `128b05cd`.
  - The committed witnesses are at `55a1000c`, whose parent is `1be34465`.
- **Read:**
  - rulings 123 and 128–131, verbatim, at `C:exchange/RULINGS_2026-09-30.md:15-19, 49-73`;
  - maker 4702's report, whole;
  - the witness module at `55a1000c`;
  - `paging.py`, whole;
  - the handoff's pass 5 (`triage/handoff.py:1326-1374, 1508-1521`);
  - `restore_reach.py`, whole;
  - `correction.py:175-212, 423-474`;
  - `compose.py:573-900`;
  - `reassess.py:60-100, 280-371`;
  - `lifecycle.py:503-595`;
  - `escalation.py:30-45, 155-191`;
  - `dispatch_read.py`;
  - journey 3, whole;
  - `tools/stranger_sources.json`;
  - 0094;
  - 0120 (`:80-130`);
  - 0127 (`:170-179, 1879-1886`);
  - the censuses of `test_migrations` and `test_schema_immutability`;
  - the lexicon test and `lexicon.ts`.
- **I ran nothing:** no worktree, no container, no test. **Every first red and every sabotage outcome below is predicted, not run.**
- **This run was compacted once and resumed.** Every anchor was re-taken after the resume.
- **Effort:** my definition pins extra-high. I ran as defined.

---

## §0 What exists: additions to v3 §0 (at `8e9a12da`)

**Counting today (`notify/dispatch.py`).**
- `attempt_count` (0002:201) moves in one place only: `_release` (`:1037`, SET at `:1045-1048`). `proceed_to_wire` calls `_release`:
  - at `:784`, when its recompute raised;
  - at `:787`, when the epoch moved between claim and wire;
  - at `:1027`, when the fence UPDATE (`:833`) matched nothing.
- **Every refusal inside `claim_for_send` is raised before its UPDATE (`:722` before `:725`) and writes nothing.** Those refusals are:
  - expiry (`:345`);
  - not approved (`:358`);
  - policy rows missing or malformed (`:393-416`);
  - a live freeze (`:421-425`);
  - an over-cap signed audience (`:436-441`);
  - the claim's own compare-and-swap (`:731-734`).
- **Correction to what the founder was told** (ruling 130's reading: *"refusals at a freeze or a cap write nothing and are not counted"*). This holds at the claim. It does **not** hold between the claim and the fence:
  - a freeze thrown, or a cap moved, in that window is refused by the recompute (`:781`), by the compare (`:786`) or by the fence's own freeze legs (`:840-846`);
  - each of those paths calls `_release`, which counts +1.
  - §1.7 cures this.

**The page lane (`paging.py`).**
- `sweep_pages:86` runs:
  - a window-blind stale arm (`:109-151`);
  - the on-call contact read, which returns `{"unconfigured": "oncall_contact"}` before any sending arm when there is none (`:155-162`);
  - arm 3, any hour (`:165-199`);
  - the window gate (`:201-206`);
  - arms 1–2, after hours only (`:208-244`).
- `_page:249` writes the row and `page.sent` in one transaction. `ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING` returns 0 when a page already exists for that subject.
- The ack route is `POST /api/console/pages/{page_id}/acknowledge` (`console_api.py:2849`).
- Unacked pages surface on `GET /api/console/dispatch` (`dispatch_read.py:49-55`), with `subject_kind` rendered raw (`:99-104`, `Dispatch.tsx:653`).
- The organ runs only when a `window_at` seam is configured (`worker.py:1788-1791`), and it runs after `chain` (`:1736`).

**The handoff's pass 5** calls paging's own `_page` with its own contact and ack reads (`handoff.py:1344-1347, 1510-1517`).

**The approval machinery.**
- The route is `console_approve_notice` (`console_api.py:1765`).
- It calls `record_approval` (`compose.py:573`), which:
  - admits `draft` and `pending_approval` only (`:748-759`; the latter is Q-19 door F3's "fresh gate");
  - derives the lineage's newest snapshot (`:739`);
  - renders the artifact (`:760`);
  - takes `lock_notice_parent` (`:788`);
  - inserts `spine.approvals` with `rendering_hash = artifact_hash(artifact)` and `snapshot_digest` (`:850-857`);
  - compare-and-swaps the notice to `approved` with the new id (`:859-867`);
  - stages `notice.approved` (`:893`).
- `approvals.approved_at` defaults to `now()` (0006:24) and is insert-only (`test_schema_immutability.py:170`).
- **The labels "G-1/D10" are NOT FOUND** by grep in `compose.py` or `console_api.py`. I describe the binding by its bytes above.

**The machine re-touch.**
- `reassess.py:326-331` runs `UPDATE spine.notices SET state = 'pending_approval', approval_id = NULL … AND state = 'approved' AND approval_id = %s`, then `complete_protect` (`:343`).
- Reassess refuses confessions (`:68-84`).
- **`reassess_notice` has no production caller** (`escalation.py:38-42`).

**Other readers this unit moves.**
- The stale sweep escalates `pending_approval` notices older than the approval SLA by `created_at` (`escalation.py:159-191`).
- `lifecycle._REST_REASON` (`:516-519`) and `rest_holds` (`:522-557`) hold a card only for a live item (`pending`/`claimed`).
- `complete_recalls` (`:560`, UPDATE `:585-594`) dead-letters `pending` items of withdrawn or rejected notices.

**The last inch.**
- `restore_reach._CLOSED` is at `:262-265`.
- The reason is chosen at `:563-570`: `channel_failed` if any row is failed, else `unreached_timeout`, else the suppression arm.
- `outcome_ambiguous` closes nothing today (`:64-67`, `:98`).
- The reason CHECK was last defined at 0094:86-99 with three words.
- The page-subject CHECK was last defined at 0127:1881-1883 with four kinds.
- `correction.py:471` is `reason = "unreached"  # a channel still live: the clock is running`. Its word is defined at `:197-199`.

---

## §1 The design: amendments

### 1.7 THE DEAD LETTER (new)

**The mark.**
- `spine.outbox.state = 'dead_letter'` and `dead_lettered_at = now()` (0002:197, :202), the word `complete_recalls` already writes.
- Plus one new column, `spine.outbox.dead_letter_approval_id uuid` (0128). It holds the approval this dead letter ended.
- **The column is what tells a ruling-130 dead letter (non-null) from a recall's (null).** It is also what keys the page and the read after the notice's own `approval_id` is cleared.
- No FK. The value is copied under the notice lock from `notices.approval_id`, which already references `approvals`, and approvals are insert-only.
  - *ponytail: a composite FK is possible (`approvals_tenant_approval_unique`, 0006:37-38). It would move `test_tenant_coherence`'s pinned 50 (`:284-286`). Add it if a second writer of the column ever appears.*

**The counting rule, and where each case is decided in the bytes.**
- **Counted:** a write that returns the item to re-validation.
  - (a) `_release` (`dispatch.py:1037`), except when the freeze or the cap moved since the claim (below).
  - (b) v3's two reaper resets: the `claimed` compare-and-swap, and statement 3 for `executed` strands.
  - A crash strand counts: a poison item (v3's E, which raises "no timezone" after the fence on every beat) is a send refused again and again.
- **Not counted:**
  - (a) every refusal inside `claim_for_send` (`:722` raises before `:725` writes), which covers freeze, cap, expiry, not-approved, malformed policy, and the compare-and-swap (which now also covers a due item, §1.8);
  - (b) at the fence, any `_release` whose freeze or cap VERSION moved since the claim.
- **The cure in `_release`.** Its SET becomes `attempt_count = attempt_count + CASE WHEN <_HELD_SINCE_CLAIM> THEN 0 ELSE 1 END`, with one module constant:
  ```sql
  (SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'global_send_freeze')
      IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'global'->>'version'
  OR COALESCE((SELECT f.version FROM spine.tenant_send_freeze f
               WHERE f.tenant_id = outbox.tenant_id), 0)::text
      IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'tenant'->>'version'
  OR (SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'blast_radius_cap')
      IS DISTINCT FROM outbox.claimed_epoch->'policy_cap'->>'version'
  ```
  - SET expressions read the OLD row, so `claimed_epoch` is still the claim's even though the same statement clears it.
  - The epoch's version fields are written by `current_epoch` (`:442-452`); 0068's trigger bumps each version on every write.
  - A freeze or cap that arrived after the claim necessarily moved one of the three.
  - The reaper's resets always count. A crash is not a freeze.
  - Post-fence `ValueError`s (`send.py:571`, `:588`, `:633`) write nothing themselves. They count when the reaper resets the strand.

**The minimum age.**
- It is measured from the notice's CURRENT approval's `approved_at` (0006:24), on the database's clock (`now()`), never the beat's `now`.
- The count and the age are joined in one module constant, `_DEAD_LETTER_DUE`, qualified by the table name so one text serves every statement that uses it:
  ```sql
  outbox.attempt_count >= %(n)s
  AND EXISTS (SELECT 1 FROM spine.notices dn
                JOIN spine.approvals da ON da.tenant_id = dn.tenant_id
                                       AND da.approval_id = dn.approval_id
               WHERE dn.tenant_id = outbox.tenant_id
                 AND dn.notice_id::text = outbox.payload_ref->>'notice_id'
                 AND dn.state = 'approved'
                 AND da.approved_at <= now() - make_interval(secs => %(age)s))
  ```

**The two provisional constants** (ruling 72 / SR-4). Both live in `packages/spine/notify/dispatch.py`, each marked `# PROVISIONAL (ruling 72, SR-4)` on its own line. Both are read as module attributes at call time.
- `REFUSED_AFTER_ATTEMPTS = 3`.
  - **It BECOMES the count** (it was a read threshold in v3). It moves from `console/rail_read.py` to `dispatch.py`; `rail_read` imports it, so `console.rail_read.REFUSED_AFTER_ATTEMPTS` still resolves.
  - One number, two consequences: the read lists a send once it reaches 3, and the machine ends it once its approval is also old enough.
  - Ratifying it means: *"three counted refusals may end an approved send."*
- `DEAD_LETTER_MIN_AGE_SECONDS = 1800`.
  - Reason: a burst of crash-reaps or claim/fence races minutes after a signature never ends a fresh approval.
  - Thirty minutes is the one ratified number in this lane for how long a person may wait before a human is owed (SMS channel timeout, ruling 4, `restore_reach.py:3-6`).
  - Ratifying it means: *"an approval unable to fly for thirty minutes, after three refusals, is stale."*
- The register `exchange/PROVISIONAL_SETTINGS.md` is still NOT FOUND at C `128b05cd` (`git ls-tree --name-only HEAD exchange/`). The hand creates it and adds these two rows beside v3's two.

**The function that ends the item:** `dispatch.dead_letter_refused(conn, *, tenant_id) -> dict`, returning `{"dead_lettered": int, "contended": int}`.
- It starts with `_assert_connection_contract(conn)` and `assert_session_tenant(cur, tenant_id)`.
- **D0** (autocommit, plain): the candidates.
  ```sql
  SELECT outbox_id::text, payload_ref->>'notice_id' FROM spine.outbox
   WHERE tenant_id = %(t)s AND side_effect_type = 'notice.dispatch' AND state = 'pending' AND <_DEAD_LETTER_DUE>
   ORDER BY outbox_id
  ```
- **Per candidate, `with conn.transaction():`**
  - **D1:** `lock_notice_parent(cur, tenant_id=…, notice_id=…)` (`notify/locking.py:17-43`: the card `FOR NO KEY UPDATE`, then the notice `FOR NO KEY UPDATE`). This is the parent-first order every notice writer takes (PR-38). A `LookupError` means `contended`; leave.
  - **D2** (a separate, later statement): **the single statement that ends the item.** Its fresh snapshot sees anything that committed while D1 waited. No row means `contended`; leave.
    ```sql
    UPDATE spine.outbox SET state = 'dead_letter', dead_lettered_at = now(),
           dead_letter_approval_id = %(a)s
     WHERE tenant_id = %(t)s AND outbox_id = %(item)s AND state = 'pending'
       AND <_DEAD_LETTER_DUE>
    RETURNING attempt_count
    ```
    `%(a)s` is `locked.approval_id`.
  - **D3, ordinary notices only** (`not locked.harm_correction`): reassess's own compare-and-swap text (`reassess.py:326-331`) with `approval_id = %(a)s`. The rowcount must be 1, else raise, and the whole transaction rolls back so the item is not ended. Then `complete_protect(cur, tenant_id=…, card_id=locked.card_id)`, following U11g's law "every act that ends a flight evaluates the protect track" as `reassess.py:343` does. The slot is unserved, so the track does not complete (`lifecycle.py:168-172`).
  - **A confession gets no D3.** Its notice stays `approved` under A, for reassess's reason (`reassess.py:68-84`): a re-approval would bind the newest of the confession lineage, possibly a sibling's.
  - COMMIT, then `dead_lettered += 1`.
- **Locks and order.** Card, then notice, then the item row (D2's own row lock).
  - The only new wait is D1's, on short human-act transactions holding the same parent. Its ceiling joins E-26 beside `_activate`'s (v3 §1.6).
  - D2 targets a `pending` item, so it waits only on a concurrent claim's compare-and-swap. That is a single autocommit statement holding nothing, which keeps v3's invariant: nobody waits on an `executed` item's lock.
  - No cycle: once D1 holds card and notice, D2 and D3 wait only on single autocommit statements or on rows this transaction holds. **This is reasoned, not driven; the bypass door is charged with it.**
- **Where it runs among the reaper's statements.** It runs after `reap_stale_claims` (v3's statements 0–3) returns, as step `dead_letter` of `_recover_sends`, before the sweep.
  - So a strand reset in this beat to a due count is ended before the drain can claim it.
  - Its texts carry none of the hook texts the committed witnesses key on: no `make_interval(secs => %(grace)s)`, no `o.outbox_id = %(o)s`, no `SET state = 'claimed'` or `'executed'`.
- **What ends the item, said once:** D2, under the card and notice locks, the second statement of its own transaction, ordered after the reaper and before the sweep.

### 1.8 A STALE APPROVAL CAN NEVER FLY LATE (new)

**What in the store refuses a dead letter for ever** (0128):
```sql
CREATE FUNCTION spine.outbox_dead_letter_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.state = 'pending' AND NEW.attempt_count = 0
     AND NEW.claimant IS NULL AND NEW.claimed_epoch IS NULL
     AND NEW.tenant_id = OLD.tenant_id AND NEW.payload_ref = OLD.payload_ref
     AND NEW.side_effect_type = OLD.side_effect_type
     AND NEW.dead_lettered_at IS NOT DISTINCT FROM OLD.dead_lettered_at
     AND NEW.dead_letter_approval_id IS NOT DISTINCT FROM OLD.dead_letter_approval_id
     AND EXISTS (SELECT 1 FROM spine.notices n JOIN spine.approvals a
                   ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
                  WHERE n.tenant_id = OLD.tenant_id
                    AND n.notice_id::text = OLD.payload_ref->>'notice_id'
                    AND n.state = 'approved' AND NOT n.harm_correction
                    AND a.approved_at > OLD.dead_lettered_at) THEN
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'outbox item %: a dead letter returns to the rail only under a fresh human approval of its ordinary notice (ruling 130)', OLD.outbox_id;
END $$;
CREATE TRIGGER outbox_dead_letter_guard BEFORE UPDATE ON spine.outbox
  FOR EACH ROW WHEN (OLD.state = 'dead_letter') EXECUTE FUNCTION spine.outbox_dead_letter_guard();
ALTER TABLE spine.outbox ENABLE ALWAYS TRIGGER outbox_dead_letter_guard;
```
- `WHEN (OLD.state = 'dead_letter')` means no other outbox update pays for the guard.
- **Why nothing else can send a dead letter:**
  - the claim takes `pending` only (`:728`);
  - `_pending_items` lists `pending` only (`worker.py:828`);
  - the reaper takes `claimed`/`executed` only;
  - `resume_send`/`release_deferred` act on `dispatching`/`notice_active` notices;
  - 0097's index refuses a second item;
  - `_arm_approved`'s `NOT EXISTS` sees the dead item.
- **For an ordinary notice there is a second, independent lock.** D3 detaches A from the notice (`approval_id = NULL`), so `current_epoch` refuses it outright (`:353-361`), and A is never re-attached (`record_approval` always inserts a new approval, `:850-858`).
- **Individual guard legs are mutually subsumed and are declared, not witnessed** (the tree's `dispatch.py:861` convention). Each leg (`n.state = 'approved'`, `NOT harm_correction`, freshness) is covered by another in every constructible case. The guard is witnessed as a whole (σ: the trigger removed).

**The belt.** `claim_for_send`'s UPDATE gains `AND NOT (<_DEAD_LETTER_DUE>)`.
- Its parameters become named (`%(t)s`, `%(item)s`, …; never `%(o)s` or `%(grace)s`), and its text still begins `UPDATE spine.outbox SET state = 'claimed'`.
- Its refusal sentence keeps `was not pending` and adds `, or is due to be dead-lettered (ruling 130)` — no test reads it (`git grep` on the sentence: only `dispatch.py:733-734`).
- So a due item is never claimed by any worker, even while the dead-letter step is failing or has not yet run (the two-worker window).

**What "a fresh human approval" is, in the existing machinery — nothing new:**
- **Ordinary notice.** After D3 it reads `pending_approval` with no approval. The fresh approval is Q-19 door F3's own fresh gate: the incumbent route `POST /api/console/notices/{notice_id}/approve` → `record_approval`, unchanged. It re-derives the newest snapshot of the notice's lineage, renders the artifact, and inserts a new `approvals` row with `rendering_hash = artifact_hash(artifact)` and `snapshot_digest`. It compare-and-swaps `pending_approval → approved` with the new id and seals `notice.approved` under the witnessed session's name.
  - **The return to the rail** is `worker._rearm_dead_letters(conn, *, tenant_id) -> int`, step `rearm` of `_recover_sends`, after `dead_letter`. It is one statement, and the guard admits exactly it:
    ```sql
    UPDATE spine.outbox o SET state = 'pending', attempt_count = 0
      FROM spine.notices n JOIN spine.approvals a
             ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
           JOIN spine.cards c ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id
     WHERE o.tenant_id = %s AND n.tenant_id = %s
       AND o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
       AND n.notice_id::text = o.payload_ref->>'notice_id'
       AND n.state = 'approved' AND NOT n.harm_correction
       AND c.base <> ALL(%s) AND a.approved_at > o.dead_lettered_at
    ```
    `OFF_SPAN` is as in `_arm_approved`. The `OFF_SPAN` and freshness legs are subsumed by `record_approval`'s own refusals and by D3, and are declared as belts.
  - The next claim pins the NEW approval. This matches `rest_holds`' own sentence: a re-touched notice "flies on that item the moment a human signs it again" (`lifecycle.py:510-512`).
- **Confession.** Its notice stays `approved` under A. `record_approval` refuses re-signing it (`:748-759`, unchanged). Its lawful ends:
  - the human's withdraw (`console_api.py:1607`);
  - for a fresh apology, a NEW correction and confession: the guard refuses re-confessing the same correction while any of its notices is armed (`confession.py:1306-1347`).
  - **No machine path ever re-arms a confession** (the ARC-ε law, `worker.py:749-781`).
- **An ordinary notice's human may instead reject it** (`console_api.py:1861`), which ends it. The dead item then holds nothing (`rest_holds` counts `pending`/`claimed` only).

### 1.9 THE PAGE (new)

**The subject migration.**
- 0128 re-states `pages_subject_kind_check` by 0121/0127's DROP-and-re-ADD discipline.
- The four prior kinds stay byte-identical (0127:1881-1883), and one is appended: **`'send_dead_letter'`**.

**Who is paged.** The campus's one on-call contact (`spine.oncall_contacts`, 0120:86-91, `channel = 'seam'`), through paging's own `_page`.
- It is a new **arm 4 in `sweep_pages`, placed directly after arm 3 and above the window gate: any hour.**
  - Reasons: the ruling names no window; the thing ended is a named human's approved send; arm 3 and pass 5 are the window-blind precedents.
  - Moving it below the gate is a one-hunk change if the founder rules otherwise.
- Arm 4's nominate query:
  ```sql
  SELECT o.dead_letter_approval_id, n.card_id, n.notice_id, o.outbox_id, o.attempt_count,
         a.approved_at, o.dead_lettered_at
    FROM spine.outbox o
    JOIN spine.notices n ON n.tenant_id = o.tenant_id AND n.notice_id::text = o.payload_ref->>'notice_id'
    JOIN spine.approvals a ON a.tenant_id = o.tenant_id AND a.approval_id = o.dead_letter_approval_id
    LEFT JOIN spine.pages p ON p.tenant_id = o.tenant_id AND p.subject_kind = 'send_dead_letter'
                           AND p.subject_id = o.dead_letter_approval_id
   WHERE o.tenant_id = %s AND <DEAD_LETTER_AWAITING> AND p.page_id IS NULL
   ORDER BY o.dead_lettered_at, o.outbox_id
  ```
- **`DEAD_LETTER_AWAITING`** is one constant in `dispatch.py`, over aliases `o` and `n`, imported by `paging.py` and `console/rail_read.py` so the page and the read cannot disagree:
  ```sql
  o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
  AND o.dead_letter_approval_id IS NOT NULL
  AND ((NOT n.harm_correction AND n.state = 'pending_approval' AND n.approval_id IS NULL)
       OR (n.harm_correction AND n.state = 'approved' AND n.approval_id = o.dead_letter_approval_id))
  ```
- The count `out["dead_letter_pages"]` is always present in `sweep_pages`' return.

**The page's facts.** `_page(conn, tenant_id=…, subject_kind='send_dead_letter', subject_id=<the ended approval's id>, card_id=<the notice's card>, contact_ref=…, channel=…, ack_minutes=…, extra={"class": "send_dead_lettered", "notice_id": …, "outbox_id": …, "attempt_count": …, "approved_at": …, "dead_lettered_at": …})`.
- `page.sent` then carries those keys plus paging's own: `page_id`, `subject_kind`, `subject_id`, `contact`, `channel`, `ack_deadline`, `_actor`.
- **The seal is card-scoped. It never carries a member ref, endpoint, body or the approver's handle.** The console says who.
- Ack is by the existing route. It goes stale through `sweep_pages`' subject-agnostic stale arm (`:109-151`), sealing `page.stale_escalated` after the 30-minute `oncall_page_ack` clock.

**With no contact configured.**
- `sweep_pages` returns `unconfigured: "oncall_contact"` before arms 3–4 (`:160-162`), and the dead letter stands unpaged.
- The read shows it with `paged: false`.
- **The first beat after a contact exists pages it**, while it still awaits a human, because the arm keys on the page's absence (pass 5's pattern, `handoff.py:1326-1335`).
- A campus with no window seam never runs the page organ (`worker.py:1788-1791`). Arm 3 has the same ceiling today. Disclosed.

**One page per what.**
- One page per ENDED APPROVAL (`subject_id = dead_letter_approval_id`), held by `page_one_per_subject` (0120:121-122).
- Subject = outbox id was rejected: after a fresh approval, the same item can be dead-lettered again, and `_page` would silently return 0 (`:268-270`).
- **After hours, a retouched notice can also be paged a second time.** Once its `created_at` is past the approval SLA, the stale sweep (`escalation.py:159-191`) opens a `notice_draft` task and seals `notice.stale_escalated`, and arm 1 pages that task. That is two pages about two facts, the ended send and the unsigned draft. Disclosed.

**The words:** drafted in §7, marked DRAFT, not seated, carried in no code. Nothing renders a page's text today; `Dispatch.tsx:653` shows the kind raw, which `dispatch_read.py:99-104` records as lawful.

**Ruling 128.** Its coalescing unit is for emergencies ("MANY EMERGENCIES AT ONCE"). **This subject need not be coalescible by its letter, and nothing here forecloses it.**
- It is a distinct kind, one row per subject, nominated then paged exactly like arm 3.
- Until someone rules otherwise, a burst of dead letters pages once per ended approval. Disclosed.

**Ruling 129** (a page per transfer of responsibility) is ruled for the handoff's pages (contract 4650 §4), and **it bears by analogy only.**
- The subject choice above already gives one page per transfer: each dead letter hands an approval's send to a human, and a second dead letter after a fresh approval is a new transfer and a new page.
- Its "earlier page marked resolved when the machine resumes" needs 129's own page fact (a migration of its unit).
- When that lands, the re-arm (§1.8) is the resumption at which this subject's page should be marked resolved. Until then, a page a human answered by re-approving goes stale unless acked, as every kind's does today.
- Whichever unit lands second re-anchors on the other's migration number and `pages` constraints (SR-3).

### 1.10 THE SHOWING (new)

**`GET /api/console/rail`** (v3 §1.4) gains one list. `refused` and `unknown` keep exactly their v3 fields, which the committed witnesses fix exactly: RAIL_REFUSED at `55a1000c:388-389`, RAIL_UNKNOWN at `:390-391`.
- **`dead_lettered`:** `[{outbox_id, notice_id, card_id, notice_state, attempt_count, approval_id, approved_at, dead_lettered_at, paged}]`.
  - It is `FROM spine.outbox o JOIN spine.notices n … JOIN spine.approvals a ON a.approval_id = o.dead_letter_approval_id WHERE o.tenant_id = %(t)s AND <DEAD_LETTER_AWAITING>`.
  - `paged` is `EXISTS` a `send_dead_letter` page for `o.dead_letter_approval_id`.
  - Ordered by `dead_lettered_at, outbox_id`.
  - `notice_state` is `pending_approval` (ordinary: awaiting a fresh signature or a reject) or `approved` (confession: awaiting a withdraw). `approval_id`/`approved_at` are the ENDED approval's.
- **Docstring contract lines to add:**
  - a send in `refused` at the count is ended at `approved_at` + the minimum age and then listed here;
  - a dead letter leaves this list when a human re-approves (the item returns to the rail), rejects or withdraws;
  - a recall's dead letter (null approval column) never appears;
  - no person data, as before.

**Other reads, all existing shapes:**
- the dispatcher read (`GET /api/console/dispatch`) lists the unacked page: kind `send_dead_letter` raw, `subject_id` the ended approval, `card_id`, acknowledge act;
- the case room's notices read shows the ordinary notice as `pending_approval`, with its seated `notice_state` sentence — the truth: a signature is owed — and a confession as `approved`;
- `GET /api/console/escalations` shows nothing for a dead letter, which is not a last-inch task.

**An unknown-outcome recipient.**
- `unknown` is unchanged (per notice and channel).
- Per person, `GET /api/console/escalations` (`escalation_read.Escalation`, unchanged shape) lists them with `reason: "outcome_unknown"`.
  - It renders as `sentence('reason:outcome_unknown') ?? e.reason` (`Escalations.tsx:343`), so raw until seated.
  - A high-need one is paged by arm 3, any hour, unchanged.
- The rail read's docstring sentence "its people's outcomes stay unknown and untasked" becomes "…stay unknown; each such person holds a last-inch task (`outcome_unknown`) until a named human closes it".

### 1.11 THE UNKNOWN OUTCOME (new)

**The word.**
- First choice: **`outcome_unknown`**.
  - It is his own word in ruling 131 ("OUTCOME IS UNKNOWN").
  - It is already spelled in the tree with the same meaning in another vocabulary (0127:178, the handoff's `manual_reason`), which is not a lexicon registry (`test_console_lexicon.py:77-89`), so nothing collides.
- Second choice: `outcome_ambiguous`, the delivery state's own word.
  - It is exact to the row, but it puts one word in two lexicon registries (`delivery:` and `reason:`), the `endpoint_suppressed` hazard `lexicon.ts:29-34` names, even though here with one meaning.
- It joins `spine.restore_reach_tasks.reason`'s CHECK `restore_reach_tasks_reason_check`, last defined at 0094:86-99.
- 0128 re-states it by 0094's own discipline:
  - the three prior arms byte-identical, with their comments;
  - one arm appended, with its comment: `-- ruling 131 (2026-09-30): a send left and its answer never came back (outcome_ambiguous is terminal by 0089's edge list); no clock ran out and no channel is known dead`;
  - `COMMENT ON COLUMN spine.restore_reach_tasks.reason` refreshed to name the fourth fact.
  - The CHECK must stay in the `CHECK (reason IN (…))` shape the lexicon test's regex reads (`test_console_lexicon.py:188-205`).
- The sentence for seating is in §7.

**The rule that opens the task** (`restore_reach.py`).
- A new constant `_TIMED_OUT` holds today's clock clause verbatim.
- `_CLOSED = f"(d.state IN ('failed', 'outcome_ambiguous') OR {_TIMED_OUT})"`.
- `derive_unreached` adds `bool_or(<_TIMED_OUT>)` beside `bool_or(d.state = 'failed')`.
- The reason at `:566` becomes `"channel_failed" if any_dead else ("unreached_timeout" if any_timed_out else "outcome_unknown")`.
  - Dead beats clock beats unknown, so each word stays literally true: a dead channel is still named; a lapsed clock is still named.
  - The new word appears only where the only closures are unknown outcomes.
- **For which recipients, exactly:** a person on a notice who has no row at `gateway_accepted`-or-better (`_REACHED`, `:227`), whose rows close under R5's unchanged split, now with `outcome_ambiguous` counted closed beside `failed` and a lapsed ratified clock:
  - high-need: at the first closed channel (`bool_or`);
  - ordinary: only when every channel is closed (`bool_and`);
  - and for whom no dead channel and no lapsed clock is among the closures.
  - `sending` and `queued` rows close nothing. A `sending` row becomes ambiguous only by v3's sweep after the provisional 60 s.
  - The suppression arm (`:567-568`) is unchanged and still comes after the closure arm.
- **When:** immediately, with no window.
  - `outcome_ambiguous` has no outbound edge (0089), so no clock can help (R6 flag 2's reasoning, `restore_reach.py:34-44`).
  - The task opens in the same beat the row becomes ambiguous, whether at the wire (`SendAmbiguous`) or by the sweep in `_recover_sends`, because `last_inch` runs after `dispatch` (`worker.py:1730-1735`).
- **Idempotent** by the existing machinery, unchanged:
  - 0091's partial unique index (one open task per person per notice);
  - the notice lock;
  - the named-resolution check (G-J3-e, `:764-770`);
  - one `restore_reach.opened` seal per task actually opened.
- **What closes it:** a named human, through `POST /api/console/escalations/{task_id}/resolve` (`resolve_restore_reach_task:803`), sealing `restore_reach.resolved`. The machine closes nothing, because a later DLR cannot upgrade an ambiguous row (v3 §2).
  - When G-A10-b (resend on ambiguity) lands, whether a resend's accept closes the task is that unit's question. Docket it.
- **Prose, appended as corrections, never rewritten:**
  - `restore_reach.py:64-67` ("NOT ruled, and it is flagged rather than cured here");
  - `:98` ("dropped PERMANENTLY");
  - `_CLOSED`'s comment (`:244-261`, now three ways);
  - `escalation_read.py:192-195` (now four words).

**The other reader (`correction.py:471`).**
- With the task, a harmed person whose only rows are ambiguous is in `walked` (an open task), so `_reach_holds` reads `last_inch_open` (`:462-463`), which is true.
- `:471` itself does not change. Its comment and the word's definition at `:197-199` are corrected:
  - `unreached` now means "a channel still live, or a closure the last-inch sweep has not yet turned into a task";
  - an unknown outcome is no longer "a channel still live".
- **Residuals, named:**
  - the moment between the dispatch organ's ambiguity and the `last_inch` organ's task, in one beat;
  - a notice whose derivation `derive_unreached` refused (unclassifiable person), which opens no task for anyone on it — pre-existing and not this unit's.
- **No new witness:** the only sabotage that reverts this is the task's, and journey 3's moved pin refuses it (§5). `test_living_loop.py:2856` already refuses a `_reach_holds` that ignores an open task.

### 1.5′ Thresholds (replaces v3 §1.5)

- **Four provisional numbers** (ruling 72):
  - `SEND_AMBIGUOUS_AFTER_SECONDS = 60` and `STALE_CLAIM_GRACE_SECONDS = 30`, both in `worker.py`, unchanged;
  - `REFUSED_AFTER_ATTEMPTS = 3` and `DEAD_LETTER_MIN_AGE_SECONDS = 1800`, both in `dispatch.py`.
- **`DEAD_LETTER_MIN_AGE_SECONDS` must exceed any committed witness's span from approval to read.** I-R's span is seconds; 1800 s is far above it. The only dead-letter witnesses that change the value do so through `mock.patch.object(dispatch, "DEAD_LETTER_MIN_AGE_SECONDS", …, create=True)`, restored in cleanup.

---

## §2 What the machine may not do (replaces v3 §2's first, fifth and sixth bullets; the rest stand)

**Replaced:**
- "Never ends a named human's approved send. It writes no `dead_letter`" becomes: **it ends one only after `REFUSED_AFTER_ATTEMPTS` counted refusals AND `DEAD_LETTER_MIN_AGE_SECONDS` since the approval (ruling 130). The ending is shown, paged, and never undone by the machine.**
- "Never pages, never tasks, seals no new word" becomes:
  - **it pages a dead letter (`send_dead_letter`) and tasks an unknown outcome (`outcome_unknown`);**
  - it seals only incumbent literals (`page.sent`, `restore_reach.opened`), and still mints none.
  - The re-touch itself is unsealed: `_activate` and the reaps are unsealed too, and a literal for the dead letter would be the founder's to mint and was not asked. The record of an ended send is the page's `page.sent` (when a contact exists), the approvals row that stays, and the notice's re-touch, which the stale sweep later seals as `notice.stale_escalated` once past its SLA.
- **Added:**
  - **never counts a freeze or a cap, at the claim or at the fence;**
  - **never lets a stale approval fly:** a due item is never claimed; a dead item is never claimed and leaves `dead_letter` only under a fresh approval (the store's guard);
  - **never re-arms a confession;**
  - **never re-touches a confession.**

**Unchanged and restated:**
- never re-drives a `sending` or ambiguous row;
- never sends twice;
- nobody waits on the rail item. The new waits are D1's parent locks, a ceiling joined to E-26.

---

## §3 What a person sees (amends v3 §3)

- **Recipient.** An ambiguous person is now reached by a human under `outcome_unknown`. Nothing more is ever sent to them by the machine.
- **Operator.**
  - Sees the dead letter in the rail read.
  - The notice reads `pending_approval`, meaning a signature is owed: approve afresh (it flies once) or reject.
  - A confession stays `approved` until withdrawn.
  - The on-call sees the page in the dispatcher lane and acks it.
  - The case room's `outcome_ambiguous` stays raw (v3).
- **Verifier.** The export carries `page.sent` for a paged dead letter and `restore_reach.opened` for an unknown person.
- **v3 §3's line "a stranded harmed person reads `unreached` … false"** is now `last_inch_open`, which is true.

---

## §4 The paths (replaces v3 §4's table and "Prose that must survive"; the rest of v3 §4 stands as amended here)

### 4.1 What the build changes, by file and function

| # | Path | Change |
|---|---|---|
| 1 | `db/migrations/0128_<name>.sql` (new; number re-checked at build time, SR-3; the tree ends at 0127) | (a) `pages_subject_kind_check` + `'send_dead_letter'`; (b) `restore_reach_tasks_reason_check` + `'outcome_unknown'`, with the reason column COMMENT refreshed; (c) `ALTER TABLE spine.outbox ADD COLUMN dead_letter_approval_id uuid` + COMMENT; (d) `spine.outbox_dead_letter_guard()` + trigger + `ENABLE ALWAYS TRIGGER` (house idiom of 0127's trigger functions; `CREATE FUNCTION`, never `CREATE OR REPLACE`) |
| 2 | `packages/spine/notify/dispatch.py` | the two constants; `_HELD_SINCE_CLAIM` and its use in `_release`; `_DEAD_LETTER_DUE`; `DEAD_LETTER_AWAITING`; `claim_for_send`'s WHERE, named parameters and sentence; new `dead_letter_refused`; header's NO DEAD-LETTER paragraph (`:61-76`) corrected by an appended paragraph |
| 3 | `packages/spine/worker.py` | `_recover_sends` steps in order `reap`, `dead_letter`, `rearm`, `sweep`, `activate`; `recovered` gains `dead_lettered` and `rearmed`; new `_rearm_dead_letters` beside `_arm_approved`; `_dispatch`'s docstring (`:838-842`, "the declared no-dead-letter gap") corrected |
| 4 | `packages/spine/paging.py` | arm 4 in `sweep_pages` after arm 3; `out["dead_letter_pages"]`; module docstring (the subject classes; *"no page reaches anyone yet"* stays true) and return docstring |
| 5 | `packages/spine/console/rail_read.py` (v3 new) | `dead_lettered` + its model (`extra="forbid"`); `REFUSED_AFTER_ATTEMPTS` imported from `dispatch`; contract lines (§1.10) |
| 6 | `packages/spine/notify/restore_reach.py` | `_TIMED_OUT`, `_CLOSED`, `derive_unreached`'s aggregate and reason; appended prose (§1.11) |
| 7 | `packages/spine/notify/correction.py` | prose only: `:197-199`, and the comment at `:471` |
| 8 | `packages/spine/console/escalation_read.py`, `console/dispatch_read.py` | prose only: the reason words (`:192-195`); the page kinds (`:99-100`) |
| 9 | `packages/spine/notify/lifecycle.py` | prose only: `complete_recalls`' ponytail (`:577-581`); the failing dead letter is told apart by `dead_letter_approval_id` |
| 10 | `packages/spine/api/console_api.py` | none beyond v3's rail route |
| 11 | `web/src/console/lexicon.ts` | `'reason:outcome_unknown': null,` in the reason block (`:382-404`); header counts re-counted by its own strike convention (`:36-61`: 118 keys, 26 with a sentence, 92 null); `:72`'s "3 of 3" becomes "3 of 4" |
| 12 | `design/console/DESIGN.md` | §11-A20's derived numbers (`:914`; reason 3 → 4, totals +1) and §11-A35's list (`:930`; + `reason:outcome_unknown`), exactly as `test_console_lexicon.py:784-845` derives them |
| 13 | `packages/spine/tests/test_migrations.py` | `ALLOWED_WEAKENINGS["0128"] = ["DROP CONSTRAINT", "DROP CONSTRAINT"]` with its reason (the 0121/0094 shape, `:548-555`, `:613-640`); the stripped ALWAYS anchor 104 → 105, re-measured and dated (`:1346-1354`) |
| 14 | `db/apply_harness.py` | `probe_0128_…()` called from `main` (0127's shape, `:204-294`, `:2589`): `bogus_kind` still refuses `named='pages_subject_kind_check'` and `send_dead_letter` lands; the unruled word still refuses `named='restore_reach_tasks_reason_check'` and `outcome_unknown` lands on a real task row (0094's probe, near `:1411-1465`); a dead-letter move with no fresh approval refuses, naming `outbox_dead_letter_guard` |
| 15 | `packages/spine/tests/test_governed_handoff.py` | `:3168` and `:3187` compare `sweep_pages`' return EXACTLY; each gains `'dead_letter_pages':0`. The method `acceptance_real_thirty_minute_…` (`:3141`) is collected by no loader (no `test` prefix, no `load_tests`, no other reference: `git grep`), so the oracle never runs it, but it must stay true. The SMS unit's one hunk in this file is at `:3482`, so there is no overlap |
| 16 | `packages/spine/tests/test_send_deferral.py` | U1′ (§5): six new witnesses and apparatus. **Bound: no** |
| 17 | `packages/spine/tests/test_journey_3_recipient_guided.py` | U1′ (§4.2). **Bound: yes** |
| 18 | `tools/stranger_sources.json` | line 19 only; the hand's commit (§4.2) |
| 19 | `ARCHITECTURE_MAP.md` | `python3 tools/archmap.py > ARCHITECTURE_MAP.md` |

The hand also writes `exchange/PROVISIONAL_SETTINGS.md` (create; four rows) and `exchange/CHECKER_CHANGES.md` entries for rows 13, 14, 15 and 18, and for rows 11–12 if it counts them as checker moves.

**Prose that must survive every rewrite** (replaces v3's list):
- a send is ended only after the count AND the age, visibly: shown, paged, never silently;
- a freeze or a cap is never counted;
- a dead letter returns to the rail only under a fresh human approval of its ordinary notice;
- a confession is never re-touched or re-armed by the machine;
- an unknown outcome is tasked under its own word and never re-sent to;
- nobody waits on the rail item.

### 4.2 The journey file (ruling 131 → ruling 123)

**What moves.** The anchors are journey 3 at digest `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5`. I verified that digest: `git show 8e9a12da:<file> | shasum -a 256` equals `stranger_sources.json:19`.
- Tam's send fails `SendAmbiguous` at the wire in ② (`:295`). The beat is SMS-only (`beat(phones)` passes no mail, and `send.py:598-599` mints email only with an email adapter). So Tam's one row closes, and the dispatching beat opens his task.
- **The assertions** (these edits are the maker's, in U1′):
  - `:349`: `self.assertEqual(dispatched["last_inch"]["opened"], 2)` → `…, 3)`.
  - `:355-359`: the expected list gains `(TAM, "outcome_unknown", False)` after Nadia. The escalation read's order is `high_need DESC, opened_at, member_ref` (`escalation_read.py:166`), and the opener runs `ORDER BY notice_id, recipient_ref`, one transaction per task, so Nadia is before Tam. The message's "or it holds Tam, whom nothing tasks today (the pin)" becomes "or Tam is not on it under his own word for an unknown outcome (ruling 131)".
  - `:370`: `[(NADIA, "endpoint_suppressed", False)]` → `[(NADIA, "endpoint_suppressed", False), (TAM, "outcome_unknown", False)]`.
- **The prose**, by the file's own correction convention (`:57-62`): struck with `~~ ~~` and appended to, never rewritten.
  - `:39` (④'s row): "Tam is on no queue (the pin below)" → "…and Tam's (`outcome_unknown`, ruling 131)".
  - `:46-50` THE DISCLOSURE PIN: the old sentence struck; appended: "THE PIN, MOVED (ruling 131, 2026-09-30): ④ asserts the seat's queue exactly, and Tam is on it under `outcome_unknown`. The day a resend on ambiguity lands (G-A10-b), ④ moves again."
  - `:78-81`: "`mark_ambiguous` is not run by the worker" becomes false after v3's build. A dated correction is appended.
  - `:82-85` ("A dead-letter and a reaper … named, not asserted here"): a dated correction is appended. Both now exist. ⑦'s apology is refused at the claim (EXPIRED), which counts nothing, so it is retried and never dead-lettered: a freeze, a cap or an expiry ends no send.
  - `:127-129` (RED-FIRST, measured at `e6ddd721`): a dated note is appended. That sabotage is now the law; the pin's sabotage is now the reverse (an ambiguous row not closed → 2 ≠ 3 at `:349`); not re-measured.
- ⑤, ⑦ and ⑨ are unchanged. ⑨'s ordered-literal walk (`:488-496`) tolerates Tam's extra `restore_reach.opened`, and its human-act counter (`:497-504`) is unchanged.

**The new digest's place:** `tools/stranger_sources.json:19`, one line. Nothing else in the contract moves:
- `required_ids` are unchanged (journey 3's test id is unchanged);
- line 22 was re-bound at `99b3b45b`;
- `reviewed_base` has no reader.

**The shape is `99b3b45b`'s own:** "One digest, one file … An instrument change under ruling 64, by the founder's ruling 123 … Not landed by this commit … Revert path".

**Evidence the re-binding's doors need (ruling 123's conditions, in order):**
1. **The refusal, recorded first.** `test_stranger` on the U1′ tip, with the instrument's own sentence `source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`, captured, with its sha and command.
2. **An ordinary door's signature on the changed journey 3 bytes.** This is U1′'s witness door, and U2's door must find them green on the build.
3. **A second door, charged only with this question and answering in writing:**
   - (a) *binds only reviewed bytes:* the new digest equals `shasum -a 256` of exactly the bytes both doors read, at the landing commit, and no later commit touches the file;
   - (b) *does not weaken:* every changed assertion demands more — opened 2 → 3, and the two queue lists each gain a person. No assertion is removed or loosened. The prose moves are corrections. The other thirteen digests and `required_ids` are unchanged.
4. **A register entry** in `exchange/CHECKER_CHANGES.md`.
5. **The revert path:** `git revert <rebinding sha>` restores the refusal.
6. **The founder's digest line.**

### 4.3 Bound and sealed; incumbent instruments

- **Sealed** (`tools/session.py` SEALED): none touched. The per-command cap is `timeout=1800` at `evals/run_evals.py:267`, sealed and read only.
- **Bound:**
  - journey 3 changes (the hand re-binds);
  - `test_living_loop.py` is imported only;
  - journey 4's stale prose (`:58-66`) stays docketed (D10). It is unchanged and stays green: its freeze is thrown before the arm (claim-time, uncounted); its stalled claim is released once (+1); its approval is seconds old.
- **Moved by rule:**
  - `test_migrations` (allowlist + anchor);
  - `db/apply_harness.py` (probe);
  - `test_console_lexicon`'s derived surfaces (`lexicon.ts`, `DESIGN.md` — the test itself is unedited);
  - `test_governed_handoff.py:3168/3187`;
  - `test_archmap` (regenerate).
- **Unmoved, and why:**
  - `test_schema_immutability`'s census (declared ALWAYS set = live set: the new `ENABLE ALWAYS` statement is literal, `:185-216`);
  - `test_tenant_coherence` (no new FK);
  - `test_statespec` (the model is untouched; its `notice_approve` guard is `pending_approval` only, `model.py:608-612`, and the build's fresh approval uses exactly that edge; the re-touch is a store-side edge the model does not carry, like reassess's, `dispatch.py:984-1003`);
  - `test_restore_reach` (no ambiguous row in it: `git grep outcome_ambiguous`);
  - `test_paging` and `test_walked_reach` (per-key asserts);
  - `test_notify_dispatch.py:388` (`_release`'s `AND state='claimed'` guard is unchanged);
  - journey 4.
- **`resume_send` / `mark_ambiguous` callers:** as in v3.

---

## §5 The witnesses, by test id

Every id is `packages.spine.tests.test_send_deferral.SendCrashRecovery.<name>` unless stated. Base means product bytes `1be34465` (= `8e9a12da` for these paths).

### 5.1 The ten committed (`55a1000c`) — all KEEP

| Test | Verdict | Why it still holds after the amended build |
|---|---|---|
| `test_A5_a_FAILING_RECOVERY_STEP_leaves_the_DRAIN_running` (`:885`) | KEEP | Its hook keys on statement 0's texts, which no new statement carries; later steps find nothing due |
| `test_I_2_TWO_WORKERS_sweep_ONE_ROW_once` (`:931`) | KEEP | The swept person is now tasked (`outcome_unknown`) by each beat's `last_inch`; the opener serializes on the notice lock and `ON CONFLICT DO NOTHING`; no error, no asserted count moves |
| `test_I_B1a_…` (`:1029`), `test_I_B1b_…` (`:1106`), `test_I_B1c_…` (`:1186`), `test_I_B1d_…` (`:1260`) | KEEP | Counts reach 1, below 3; the new steps run after `reap`, target `pending` or `dead_letter` rows only, and contain no hook text; `recovered` only gains keys (read by `.get`) |
| `test_I_B2_the_GUARD_spares_EVERY_PAST_SEND` (`:1348`) | KEEP | Approvals are seconds old; counts are at most 1 |
| `test_I_R_the_READ_shows_what_only_a_HUMAN_can_end` (`:1480`) | KEEP | P and E reach 3 while their approvals are seconds old, well under 1800 s, so they are listed in `refused`, not ended; RAIL_REFUSED is unchanged |
| `test_W1_a_SEND_CRASH_recovered_ONCE_and_a_STRANGER_verifies_it` (`:1605`) | KEEP | Tam is tasked in b2; `errors == {}` still holds (the page organ is unconfigured with no `window_at`); Tam's two moves and RAIL_UNKNOWN are unchanged. No change adds signal: its sabotage is journey 3's |
| `test_the_DEAD_CLAIMANT_…_I_1` (`:1713`) | KEEP | Counts reach 1 |

**Apparatus changes** (no witness's assertion moves; every first red stays where maker 4702 ran it):
- QUIET gains `"a dead letter awaiting a human"`: `SELECT count(*) FROM spine.outbox o JOIN spine.notices n … WHERE … o.state = 'dead_letter' AND n.state IN ('pending_approval','approved')`. It uses no new column, so it cannot ERROR before the build.
- `_end_own` gains `pending_approval` → `POST …/notices/{id}/reject` (`console_api.py:1861`); the withdraw route takes `approved` only (`:1626`). This also ends I-R's SQL-re-touched C.
- Module-level additions: `RAIL_DEAD = {"outbox_id","notice_id","card_id","notice_state","attempt_count","approval_id","approved_at","dead_lettered_at","paged"}`; `PAGE_FACTS` (the keys of §1.9); `DL_END = "SET state = 'dead_letter'"`; `AGE = "%(age)s"`; `WIRE_ENTRY = "SELECT payload_ref, claimed_epoch, state, claimant"` (incumbent, `dispatch.py:756`); `from packages.spine.notify import dispatch`; `from unittest import mock`; `from packages.spine.notify.freeze import set_freeze`; `claim_for_send, proceed_to_wire` (incumbent names).

### 5.2 New witnesses (U1′: one commit on `claude/gh-send-crash-witness-4702`, parent `55a1000c`, red; all named to sort before `test_the_…`)

**Two shared constructions:**
- **P-like refusal:** `_approved_notice(text)`, then `_newer_snapshot(card)` (`55a1000c:1463`). Every beat's fence then refuses the send (snapshot leg) and `_release` counts.
- **Stall cycle:** `claim_for_send(self.conn, tenant_id=loop.T1, outbox_id=item, claimant="fictional-stalled", lease_seconds=600)`, then `_age_lease(notice)`, then `assertRaises(EpochStale): proceed_to_wire(…, claimant="fictional-stalled")`, which counts +1 on the lease leg. This is journey 4's precedent (`:412-426`): the cause vanishes, so a fresh approval can fly.

**`test_DL_1_a_send_REFUSED_past_its_COUNT_is_ENDED_SHOWN_PAGED_and_a_STRANGER_verifies_it`** (ruling 130, end to end)
- **Failure modes:** a send refused again and again is retried for ever on its approval; it is ended before its count; it is ended silently (not listed, not paged, not in the proof); the page carries person-data.
- **Construction:**
  - P-like refusal;
  - `sign, ca, ca_path = self._authority()`;
  - `DEAD_LETTER_MIN_AGE_SECONDS` patched to 0 with `create=True`;
  - on-call contact `fictional-oncall-dl` inserted (0120:86-91; `test_paging.py:58` / `:153` precedent), deleted in cleanup;
  - A = the notice's `approval_id` by SQL;
  - beats b1–b5: `worker.beat(self.conn, tenant_id=loop.T1, adapter=loop.FakeWire(), window_at=lambda _: "business_hours", sign=sign, now=loop.NOW)`. Business hours proves any-hour and keeps arms 1–2 shut.
- **Assertions:**
  1. after b1 `('pending', 1)` and after b2 `('pending', 2)` — the count leg; holds on base;
  2. after b3 `('pending', 3)`;
  3. **after b4 `('dead_letter', 3)`;**
  4. every wire empty;
  5. the notice `('pending_approval', None)`, with A's approvals row present;
  6. b4's `recovered.dead_lettered == 1`, `page.dead_letter_pages == 1`; b5's is 0;
  7. exactly one `spine.pages` row, `(send_dead_letter, A, card)`;
  8. the read's `dead_lettered` is exactly one entry for this notice, with `RAIL_DEAD` fields, `notice_state` `pending_approval`, `attempt_count` 3, `approval_id` A, `paged` true; `refused` does not list it; no `loop-`, `+1555015` or `@example.edu` in the JSON;
  9. `_one_authority(sign)` (b5 folded the page's seal, since the page organ runs after chain), then `_skeptic(card, ca_path)` GREEN, carrying exactly one `page.sent` with `subject_id` A whose payload keys equal `PAGE_FACTS` and contain none of the three person marks.
- **First red on base (predicted):** (3), `('pending', 4) != ('dead_letter', 3)`. A FAIL.
- **Sabotages** (one hunk each):
  - delete the `dead_letter` step's call → (3);
  - drop `outbox.attempt_count >= %(n)s` from `_DEAD_LETTER_DUE` → (1), `('dead_letter', 0) != ('pending', 1)`;
  - skip D3 → (5);
  - delete arm 4 → (6);
  - delete the `dead_lettered` query → (8).
- **About 15 s.**

**`test_DL_2_a_DEAD_LETTER_flies_by_NO_PATH_until_a_FRESH_APPROVAL_and_then_ONCE`**
- **Failure modes:** the stale approval flies later by any path — the drain, a direct `run_send`, `resume_send`, `release_deferred`, the reaper, the arming, or a SQL write; a fresh approval cannot send it, or sends it twice, or flies under the old approval.
- **Construction:** notice L; M patched to 0; three stall cycles (asserting `('pending', 1)`, `('pending', 2)`, `('pending', 3)`, which hold on base); A read by SQL; b1 = `_beat(wire=w)`.
- **Assertions:**
  1. **after b1 `('dead_letter', 3)`** and `w.sent == []`;
  2. b2: still dead and nothing sent;
  3. `run_send(self.conn, tenant_id=loop.T1, outbox_id=item, claimant="fictional-late", adapter=w)` raises `EpochStale`;
  4. `resume_send(…, notice_id=L, adapter=w)` raises (`EpochStale`, `ValueError`);
  5. `release_deferred(…)` returns nothing for L;
  6. `UPDATE spine.outbox SET state = 'pending', attempt_count = 0 WHERE …` refuses with text containing `outbox_dead_letter_guard`;
  7. the approve route on L answers 200;
  8. b3: `recovered.rearmed == 1`; the wire carries Okafor, Tam and Wren once each; the item is `('executed', 0)`; its `claimed_epoch → approval → approval_id` equals the notice's new approval, which is not A;
  9. b4 sends nothing.
- **First red on base:** (1). On base, b1's drain sends L (the cause is gone), giving `('executed', 3)`. A FAIL.
- **Sabotages:**
  - drop the `CREATE TRIGGER` → (6), the write lands;
  - delete the `rearm` call → (8);
  - drop the claim's `AND state = 'pending'` → (3)… **not counted** (incumbent);
  - skip D3 → (7) answers 409.
- **About 6 s.**

**`test_DL_3_the_MINIMUM_AGE_holds_a_send_back_from_its_end`**
- **Failure mode:** a burst of refusals right after a signature ends a fresh approval.
- **Construction:** P-like refusal; M patched to 3600; b1–b4.
- **Assertions:**
  1. after b4 `('pending', 4)` — holds on base;
  2. set M to 0; b5 gives **`('dead_letter', 4)`**.
- **First red on base:** (2), `('pending', 5)`. A FAIL.
- **Sabotage:** drop `da.approved_at <= now() - make_interval(secs => %(age)s)` → (1) goes red (ended at b4's head, count 3).
- **About 6 s.**

**`test_DL_4_a_DUE_send_is_never_CLAIMED_while_its_ending_FAILS`**
- **Failure mode:** between the count and the ending — the ending step failing, or a second worker — the stale approval flies.
- **Construction:** notice K; three stall cycles; M patched to 0; one beat on `self._watch(before_statement=…)` whose hook raises `RuntimeError("fictional fault")` on the first statement containing both `DL_END` and `AGE` (D2; `complete_recalls`' text has no `%(age)s`); `worker.beat(conn, tenant_id=loop.T1, adapter=w, claimant="fictional-dl4", now=loop.NOW)`.
- **Assertions:**
  1. **`"dead_letter: RuntimeError: fictional fault"` in `out["errors"].get("dispatch", "")`;**
  2. `w.sent == []`;
  3. `('pending', 3)`;
  4. `_refusals(out, item)` carries `due to be dead-lettered`;
  5. a plain beat gives `('dead_letter', 3)` with nothing sent.
- **First red on base:** (1), `'' ` does not contain it. A FAIL; on base the drain would also send K.
- **Sabotage:** drop `AND NOT (<_DEAD_LETTER_DUE>)` from the claim → (2), the wire carries K.
- **About 4 s.**

**`test_DL_5_a_dead_lettered_CONFESSION_keeps_its_approval_and_ends_only_by_a_HUMAN`**
- **Failure mode:** the machine re-touches a named human's confession, so a re-approval binds the confession lineage's newest (possibly a sibling's) snapshot. That is reassess's own refusal (`reassess.py:68-84`).
- **Construction:** `_approved_notice` sent by `_beat(wire=loop.FakeWire())`; `_correct(card, notice)`; `_beat()`; `q = _confess(card)` (`55a1000c:641-668`); three stall cycles on q's item; M patched to 0; one beat.
- **Assertions:**
  1. **q's item `('dead_letter', 3)`;**
  2. q's notice is `('approved', A)`;
  3. the approve route on q answers 409;
  4. the SQL write refuses with text naming the guard;
  5. withdraw answers 200, and the read's `dead_lettered` no longer lists q.
- **First red on base:** (1), `('executed', 3)` (the beat sends q). A FAIL.
- **Sabotage:** apply D3 to confessions too → (2) reads `pending_approval`.
- **About 8 s.**

**`test_FC_a_FREEZE_or_a_CAP_between_CLAIM_and_FENCE_counts_nothing_and_ends_no_send`**
- **Failure mode:** a freeze or cap arriving between a claim and its fence is counted, so freezes and caps end approved sends.
- **Construction:** notice F; M patched to 0; three beats on `self._watch(before_statement=hook)`, each hook firing once:
  - **t1:** at `WIRE_ENTRY`, throw the campus freeze via `POST /api/console/send-posture/freeze` (journey 4's route, `:394-395`); lift it after the beat;
  - **t2:** at `WIRE_ENTRY`, lower `blast_radius_cap` to `{"cap": 1}` by SQL (precedent `test_governed_handoff_races.py:1015-1017`, restore registered first);
  - **t3:** at `FENCE`, `set_freeze(self.conn, actor_ref="ops-lead", reason="fictional fence-window freeze", frozen=True)`, global; lift after.
  - Cleanup reads each switch before lifting, because `set_freeze` refuses a no-op (`freeze.py:43-59`).
- **Assertions:**
  1. **after t1 `('pending', 0)`;**
  2. after t2 `('pending', 0)`;
  3. after t3 `('pending', 0)`;
  4. t4, a plain beat: F sent once (three recipients), `('executed', 0)`, never `dead_letter`.
- **First red on base:** (1), `('pending', 1)`. A FAIL.
- **Sabotages:** drop `_HELD_SINCE_CLAIM`'s tenant leg → (1); its cap leg → (2); its global leg → (3). Deleting the whole CASE turns all three red and, with M = 0 and N = 3, dead-letters F at t4's head → (4).
- **About 6 s.**

**Ruling 131's witness is journey 3's move** (`packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`, CHANGE, §4.2).
- It is the E2E verdict and ends in the export verified in its own process.
- **New first red on base (predicted):** `:349`, `AssertionError: 2 != 3`. A FAIL; ①–③ hold on base.
- **Sabotage:** drop `'outcome_ambiguous'` from `_CLOSED` → `:349`.
- Also: the reason precedence swapped (`outcome_unknown` checked before `unreached_timeout`) leaves Tam's word unchanged here, so **the precedence for a person with a lapsed or dead channel AND an unknown one is not witnessed.** No fixture produces that mixed person without a second losing wire. Declared.
- **An isolated `outcome_unknown` witness was designed and dropped.** Under the doctrine's signal definition, every sabotage it would catch is already refused by journey 3 (for the task) or by `test_restore_reach`'s R5 witnesses (the split is one uniform `_CLOSED`, with no ambiguous-specific path).
- **`correction.py:471`:** no witness, for the reason in §1.11.

### 5.3 Runtime (projection, not measured)

- **Measured bases:**
  - shard 4: 553.0 s (`S/runs/oracle-276fde73-20260930/capture.txt:26`, "per-shard …/553.0/…"); the brief says 545.2 s; I measured neither;
  - the module at base: 16.285 s (4702);
  - the committed class under 4702's build-emulation (not a build): 87.144 s, of which W1 was about 63 s; red: 79.0 s, of which 53.2 s was the admission wait.
- **New witnesses:** about 45 s of beats and one verifier run, plus up to about 60 s of `_admitted` waiting. They add six reports (27 in the class) against the damper's 20 per 60 s.
- **Class, green:** about 130–190 s. **Shard 4:** about 553 + 130–190 ≈ **685–745 s** (≈ 675–735 s on the 545.2 basis), against the sealed 1,800 s per-command bound.
- The one real wait is still W1's 60 s. Every new witness patches the age and uses no clock.

---

## §6 Decisions (adds to v3 §6)

- **D13 — the fresh approval.**
  - First (built): the machine re-touches an ordinary notice into Q-19's fresh gate (reassess's compare-and-swap + `complete_protect`), and the approval machinery stays byte-for-byte.
    - For: no second approval mechanism; the notice stops claiming the stale approval (a second lock, in `current_epoch`); the case room and the stale sweep then tell the truth (a signature is owed).
    - Against, named: it is the **first production writer** of `approved → pending_approval` (reassess has none, `escalation.py:38-42`), on an edge no statespec Action carries (`dispatch.py:993`). It is unsealed. It takes the parent locks inside the ending.
  - Second (not built): widen `record_approval` to re-sign an `approved` ordinary notice whose item is dead.
    - No notice move and no locks.
    - But it modifies the approval mechanism, and every surface keeps reading `approved`/live.
- **D14 — the page lives in the page lane** (arm 4, any hour), not in `_recover_sends` (pass 5's shape).
  - For: one lane; the stale arm, contact read and ack come free.
  - Cost: the window-seam organ gate (arm 3's ceiling) and the two exact-dict edits (§4.1 row 15).
- **D15 — `REFUSED_AFTER_ATTEMPTS` becomes the count** (one number for "shown" and "ended").
- **D16 — the cure in `_release`** makes the founder's told fact true.

---

## §7 For the founder — only what is his

1. **The sentence for `reason:outcome_unknown`** — DRAFT, not seated (ruling 131; SR-5), drafted in the voice of the three he ratified (`lexicon.ts:391-404`):
   > *"nobody can say whether the guidance reached them — the send left and its answer never came back, so the last inch is a human’s to walk."*

   Until seated, `lexicon.ts` carries `null` and the queue shows the raw word (`Escalations.tsx:343`).
2. **The page's words** — DRAFT, not seated. They are carried in no code: no page renders words today, and the dispatcher shows the kind raw.
   - Ordinary:
     > *"A send of protective guidance was ended: it was refused {attempt_count} times since it was approved at {approved_at}, and it will not go out on that approval. A named human may approve it afresh, or reject it — open the case."*
   - Confession:
     > *"…and it will not go out on that approval. A named human may withdraw it; a new apology needs a new correction."*

---

## §8 The cut (amends v3 §8)

- **U1′ — witnesses (one maker, now).** One commit on `claude/gh-send-crash-witness-4702` (parent `55a1000c`): the six new witnesses, the apparatus changes, and journey 3's move.
  - **Done:** every new first red is a FAIL at its named assertion, never an ERROR, on base; the ten committed witnesses fail exactly where 4702 ran them; the six `Deferral` tests are green; journey 3 FAILs at `:349`; `test_stranger` is RED only with the source-differs sentence for journey 3 (captured: the refusal recorded first). All shown by run lines.
  - Doored by a witness door.
- **U2 — the build (a second maker),** re-anchored on the tip at build time: everything in §4.1 except rows 16–18.
  - **Done:** U1 and U1′ green; every sabotage kept as a diff with its red run line; modules green whole — v3's list plus `test_paging`, `test_walked_reach`, `test_restore_reach`, `test_console_escalations`, `test_console_lexicon`, `test_migrations`, `test_schema_immutability`, `test_statespec`, `test_governed_handoff`, `test_terminal_organ`, journeys 1–5, `test_living_loop`; `db/apply_harness.py`; `test_stranger` RED only on journey 3's digest.
  - Doored by an ordinary door, plus a bypass door charged with v3's invariant **and** §1.7's D1 waits.
- **U3 — the hand:** the re-binding commit and its second door (§4.2); the registers; the correction record (conflict 1 below); E\* admission after landing; the digest.

---

## Maker 4702's three departures, and its twelve interface choices

**Departures:**
1. **I-1 named to sort last: ADOPTED.** The shared campus forces it. The six new witnesses are named to sort before it.
2. **`_end_own` also uses the incumbent `mark_ambiguous(…, 0)` and `resume_send`: ADOPTED.** After ruling 131, the cleanup's sweep makes those people ambiguous, and the next beat tasks them. That residue is harmless to QUIET and to every count asserted. The amendment adds the reject branch.
3. **`_admitted`'s damper wait (bounded 90 s): ADOPTED.** The new witnesses post through it; §5.3 prices it.

Also adopted: I-2's `_until(paused or A finished)`; the `pg_stat_activity` reads in I-B1b and I-B1d; `_health_outcomes` not borrowed.

**The twelve interface choices: none contradicts the plan as amended.**
- 2 and 5 are protected: the amendment adds no field to `refused` or `unknown`, only a new list.
- 4 holds because the minimum age (1800 s) far exceeds I-R's span.
- 7 holds because the page organ is unconfigured in `_beat`.
- 8 holds because a task adds no `delivery.state_changed`.
- 10 holds because the new steps run after `reap` returns and open no transaction between statement 0 and the per-item BEGIN.
- 11 holds because `mark_ambiguous`'s `out=` stays optional and `resume_send` and the withdraw route stay.
- 1, 3, 6, 9 and 12 are untouched.

## The SMS unit, re-checked

At W2's current tip `8e9a12da`, which already integrates the SMS unit, `git diff --stat 1be34465 8e9a12da` names five files. **This unit shares only two of them:**
- `tools/stranger_sources.json`: that change is line 22 (`99b3b45b`, the living loop); this unit changes line 19.
- `test_governed_handoff.py`: the SMS unit's one hunk is at `:3482`; this unit edits `:3168` and `:3187`.

The same diff over every other path of this unit printed nothing. `triage/handoff.py`'s diff has no line matching `_page`, `subject_kind` or `paging`. No migration was added (the tree still ends at 0127).

## THE INTERFACE THE NEW WITNESSES FIX (adds to v3's)

- **Constants:** `dispatch.REFUSED_AFTER_ATTEMPTS = 3` and `dispatch.DEAD_LETTER_MIN_AGE_SECONDS = 1800`, both read at call time as module attributes (witnesses patch the latter with `create=True`). `console.rail_read.REFUSED_AFTER_ATTEMPTS` still resolves.
- **Functions:** `dispatch.dead_letter_refused(conn, *, tenant_id) -> {"dead_lettered", "contended"}` and `worker._rearm_dead_letters(conn, *, tenant_id) -> int`.
- **`_recover_sends`:**
  - steps `reap`, `dead_letter`, `rearm`, `sweep`, `activate`;
  - `recovered` gains `dead_lettered` and `rearmed`;
  - a step failure reads `"<step>: TypeName: sentence"`.
- **`sweep_pages`:** its return always carries `dead_letter_pages`.
- **SQL texts:**
  - D2 contains `SET state = 'dead_letter'` and `%(age)s`;
  - the claim still begins `UPDATE spine.outbox SET state = 'claimed'`, contains `%(age)s`, and never `SET state = 'dead_letter'`, `%(o)s` or `%(grace)s`;
  - no new statement contains `make_interval(secs => %(grace)s)` or `o.outbox_id = %(o)s`;
  - `proceed_to_wire`'s first statement still begins `SELECT payload_ref, claimed_epoch, state, claimant`.
- **The claim's refusal** contains `due to be dead-lettered`.
- **The store's refusal** names `outbox_dead_letter_guard`.
- **The read:** `dead_lettered` entries are exactly `RAIL_DEAD`.
- **The page:** kind `send_dead_letter`, `subject_id` the ended approval, payload keys `PAGE_FACTS`.
- **The reason word:** `outcome_unknown`.

## What changed since v3

- F-1 is answered (ruling 130, option (b)). §1.7–§1.10 added: the dead letter, the store's guard, the belt, the re-touch and re-arm, the page, the read's third list.
- F-2 is answered (ruling 131, the word joined to the task). §1.11: `_CLOSED`, the precedence, the migration word, and `correction.py`'s prose.
- **"No migration" is withdrawn:** one migration, 0128. **"No new literal" stands.**
- **"The fourteen bound files are unchanged" is withdrawn:** journey 3 moves, and the hand re-binds it under ruling 123.
- v3 §1.5's `REFUSED_AFTER_ATTEMPTS` moves home and becomes the count.
- v3 §2's three reversed lines and §4's "prose that must survive" are replaced.
- The counting rule is exact, and `_release`'s fence-window count is cured.
- F-3 is unruled: the read stays API-only, and the dead letter is also shown by the dispatcher lane and by the notice's own state.

## For the orchestrator — conflicts found

1. **The founder was told something the bytes contradict in one window.** Ruling 130's reading says "refusals at a freeze or a cap write nothing and are not counted, so a freeze ends no send". That is true at the claim. It is false between the claim and the fence (`dispatch.py:784`, `:787`, `:1027` → `:1048`). The build makes it true (§1.7). The record should carry the correction, appended. I rate it P2: the window is milliseconds and the count needs three such events plus the age. The correction still belongs with the ruling.
2. **D13 introduces the first production machine un-approval.** This is engineering inside his promise (ruling 100), but it is the kind of edge a door may want his eye on. The second option is recorded.
3. **A dead-lettered confession's "fresh approval" is a new correction and confession.** The confession guard (`confession.py:1321-1347`) refuses re-confessing the same correction while its dead item exists. If he meant the same correction may be re-confessed, that is a change to the ARC-ε law and is his.
4. **The two exact-dict assertions in an uncollected acceptance method** (`test_governed_handoff.py:3168`, `:3187`) must move with arm 4, or D14 must be reversed.
5. **W2 moved from `0425c9f9` to `8e9a12da` during this run.** No path of this unit changed.

## Could not verify

1. Every first red and every sabotage outcome. All are predicted; nothing was run.
2. The green time of the class and of shard 4, and whether the admission wait engages on a green run.
3. D1's lock waits and the absence of a cycle through the card, notice and item locks, reasoned from the statement texts. The same goes for `complete_protect`'s locks under the parent lock (reassess's precedent).
4. The trigger function's house idiom (a pinned `search_path`) in 0127's functions — not re-read.
5. Whether `test_access_matrix` or any other census counts functions, triggers or outbox columns beyond the two anchors named.
6. The seeded approval-SLA minutes, so exactly when a re-touched notice is escalated by the stale sweep in production.
7. Whether the case room's screen offers approve and reject on a `pending_approval` notice. The routes exist (`console_api.py:1765`, `:1861`).
8. That `cutc_watch`'s `before_statement` sees named-placeholder SQL text. Relied on, as in v3; not re-measured.
9. That the route recipe builds DL-5's confession, and FC's three hook points, as sequenced.
10. The precedence for a person with mixed closures (unwitnessed, §5.2).
11. The labels "G-1/D10" (NOT FOUND by grep; §0).
12. CI's Python 3.12 and the suite image's minor version (as v3).

## Closure

- **Why an amendment and not a v4:** v3 is SAFE as signed and unchanged wherever this text is silent. Every replacement names its v3 section, so a builder's brief is v3 plus this document, with no merge to reconcile. A v4 would re-type about 860 lines of doored text and give a door a second copy to diff.
- **Scope of this run:** I wrote nothing, anywhere. Every command was a read against immutable commits (`git show <sha>:<path>`, `grep`, `sed`, `shasum`) in W2 and C, plus reads of my own and maker 4702's saved reports in the scratchpad.
- **Walls:** I opened no walled path and no vault path. No container, no network, no `gh`.
- **Person-data:** none printed. Every name above is the fixture's fictional handle.
- **Path of this report:** none. The harness refuses a sub-agent's report file, so this message is the whole amendment.
