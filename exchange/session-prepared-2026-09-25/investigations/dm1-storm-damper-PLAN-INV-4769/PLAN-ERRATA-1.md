*Saved by the orchestrator from investigator 4769's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN-ERRATA-1 — DM-1: canon's B-13 storm damper; cures for door 4792's refusal (INVESTIGATOR 4769)

Hand-back time: Thu Oct 1 03:41:22 IST 2026, read with `date` on this machine's clock (IST).

## Basis

- **Who ran this.** Opus 5.5 at the extra-high effort my definition pins; the founder asked for high.
- **Clock.** Start `Thu Oct 1 03:28:53 IST 2026`; this hand-back `Thu Oct 1 03:41:22 IST 2026`. Both from `date`.
- **Tips.**
  - r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read in a fresh detached worktree `<S>/4769/wt` made from W2 and since removed.
  - main = `85434a0e`.
  - C at `7ade9f17d`, read at that tip. Its working copy carries `exchange/RULINGS_2026-09-30.md` and `exchange/DOCKET-2026-09-26.md` modified and uncommitted; the door's report and the plan directory are untracked.
- **What is corrected.**
  - `…/dm1-storm-damper-PLAN-INV-4769/PLAN.md`: sha256 `fde0ebcb83511ab0ff3c6e9c8a0680bd483169ca7c5c4eb648596f889be9d07c`, confirmed with `shasum`.
  - `wc -l` gives 564, as door 4792 counted; the brief said 562. The file's last line has no trailing newline, so an editor shows 565. Every `:NNN` below is the line number an editor shows, which is the numbering the door used.
- **What I read whole.**
  - Door 4792's report (`…/doors/dm1-storm-damper-PLAN-DOOR-4792/REPORT.md`).
  - The plan.
  - `exchange/PROVISIONAL_SETTINGS.md` (PS-1…PS-15).
  - Rulings 175–192 with the hand's readings (`RULINGS_2026-09-30.md:384-434`).
- **What I read in part.** `ACTIVATION_SHEET.md` §7 (`:289-331`) and `AUDIT-OF-FORKS-2026-10-01.md:140-148`.
- **What I re-read at r17 against every finding.**
  - `db/migrations/`: 0002:105-170; 0067:22-29; 0068:33-46; 0070:78-98; 0071:55-60; 0083:359-512; 0089 (the `mutable` list, `:18-21` of its function); 0127:1428-1466, :1453-1463, :1668-1700.
  - `packages/spine/`:
    - `notify/send.py` :985-1000, :1204-1216, :1725-1740;
    - `notify/lifecycle.py:303-316`;
    - `api/app.py:1210-1222`;
    - `notify/correction.py:422-482`;
    - `console/ledger.py:232-244`;
    - `tests/test_restore_reach.py` :100-200 and its exact-shape assertions;
    - `tests/test_living_loop.py:404-500`;
    - `tests/test_migrations.py:1370-1400`;
    - `window.py:85-92`.
  - `web/`: `package.json` (`"build": "tsc -b && vite build"`); `tsconfig.json` (`"include": ["src"]`); `src/console/Escalations.tsx:444-493`.
- **What I ran.**
  - `git`/`grep`/`sed` reads, and `shasum`/`wc` on the plan.
  - No container, no database, no test, no Python, no network, no `gh`, no push, no commit, no stash, no `cd`.
- **The harness refused nothing.**

## How to read this errata

- PLAN.md is not edited. Where an erratum below states a text, **that text replaces the plan's lines it names, whole**; everything the errata does not name stands as written.
- **Each erratum is headed with the plan lines it corrects and the door finding it answers.**
- **Two build units, named once here.**
  - **DM-1a** is the lawful default, buildable after TH-1 without any founder answer.
  - **DM-1b** is the hold, buildable in one unit and one migration once F-3 and F-4 are answered.

---

### E-1 · the plan in brief, :14 and :19 (answers A5)

Replace :14 with:

- **The hold waits for the founder** (F-3, F-4). **DM-1a** is the lawful default: an explainer. One incident per silence, one page, the incident and its cohort on the last-inch surface. Nobody is held: every person's task and page stays exactly as ruling 4 has it.
- **DM-1a is not the storm damper that ruling 161's selected option names** ("the storm damper built before any real SMS account is switched on"). Under DM-1a, canon's "does NOT fan out one task per recipient" (`ARCHITECTURE.md:855`) is still untrue of the build. **Only DM-1b makes it true.**

Add after :19:

- **DM-1 is not a prerequisite of ruling 167.** The audit's reach line (`AUDIT-OF-FORKS-2026-10-01.md:144`, "… → DM-1 (the storm damper) → the four adapters … → one real SES row (167)") is an order of work, not a dependency this plan requires.

### E-2 · §1.1, :158-172 (answers A3, A6, A7, A13)

Replace :163-169 with the text below. :170-172 stand.

**The signal.**
- Per `(tenant_id, channel)`, for each channel in `restore_reach._TIMEOUT_ROW`, in the detector's own transaction:

```sql
WITH last AS (
  SELECT max(updated_at) AS t_last
  FROM spine.delivery_projections
  WHERE tenant_id = %(t)s AND channel = %(c)s AND detail LIKE 'dlr:%%'
)
SELECT last.t_last,
       count(DISTINCT d.recipient_ref) AS dark_people
FROM last
LEFT JOIN spine.delivery_projections d
  ON  d.tenant_id = %(t)s AND d.channel = %(c)s
  AND d.state = 'dispatched'
  AND d.accepted_at IS NOT NULL
  AND d.accepted_at > coalesce(last.t_last, '-infinity'::timestamptz)
  AND d.accepted_at + make_interval(mins => %(window)s) <= now()
GROUP BY last.t_last
```

- `%(window)s` is `restore_reach._policy(cur)[channel]`, and `%%` is psycopg's escaped `%`.
- **N counts PEOPLE, not rows** (A3): `count(DISTINCT d.recipient_ref)`. A person silent on two notices counts once.
- **Two trips** (A6):
  - **`receipts_stopped`:** `t_last IS NOT NULL AND dark_people >= min_cohort`. The incident's `dark_since` = `t_last`.
  - **`receipts_never_seen`:** `t_last IS NULL AND dark_people >= min_cohort`. The incident's `dark_since` is NULL.
- **Only a `receipts_stopped` incident can ever hold anyone** (E-5). A `receipts_never_seen` incident is an explainer only: the activation day, or a status route that never worked, where "delivery likely succeeded" has no evidence.

**Where `t_last` comes from** (A13).
- `t_last` stays keyed on the delivery row's `updated_at`. No receipt moment at r17 is both sealed-immutable and the receipt's own moment:
  - `spine.events.recorded_at` is the fold's moment (`0002:122`), and the fold runs in the chain organ after `last_inch`;
  - email receipt seals carry no channel (SMS-1 §1.5: "The ESP route passes none");
  - `event_staging` rows of `delivery.state_changed` are unguarded (0127's `eh_staging_guard` returns early for non-handoff literals, `:1668-1685`).
- The row invariant holds today by reading. The only writer that sets `updated_at` on a row outside `state = 'queued'` is `send.py::_move` (`:217`); the other writers are `:990`, `:1209`, `:1729` and `lifecycle.py:307`, each `state = 'queued'`, and `app.py:1214` does not set it.
- **But the schema does not pin it:** 0089's guard lists `updated_at` as mutable (its function's `mutable` array, `:18-21`). **W-11 pins it** (E-14).

**The partial-brownout ceiling** (A7), to be written as a comment in `receipts_dark.py` beside the SQL:
`# ponytail: one straggler receipt resets t_last, so a carrier that answers a trickle never trips; the upgrade is D-2's windowed ratio (a window W and a ratio ρ), taken only if the pilot measures a partial brownout.`

### E-3 · §1.2, :174-202 (answers A1, A3, A6, A14)

Replace :175-200 with this text for **DM-1a**. :201-202 stand.

**`spine.receipt_incidents`:**
- `incident_id uuid PRIMARY KEY DEFAULT gen_random_uuid()`
- `tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id)`
- `channel text NOT NULL CHECK (channel IN ('sms','email'))`
- `kind text NOT NULL CHECK (kind IN ('receipts_stopped','receipts_never_seen'))`
- `dark_since timestamptz` (the `t_last` at the trip; NULL for `receipts_never_seen`)
- `opened_at timestamptz NOT NULL DEFAULT now()`
- `dark_people integer NOT NULL CHECK (dark_people > 0)` (PEOPLE at the trip, E-2)
- `receipts_returned_at timestamptz` (the earliest receipt with `updated_at > coalesce(dark_since, '-infinity')`; for `receipts_never_seen`, the first receipt ever)
- `closed_at timestamptz`
- `close_reason text CONSTRAINT receipt_incidents_close_reason_check CHECK (close_reason IN ('receipts_returned','first_receipt_heard'))`

**Table constraints:**
- `receipt_incident_kind_has_its_silence CHECK ((kind = 'receipts_stopped') = (dark_since IS NOT NULL))`
- `receipt_incident_closed_together CHECK ((closed_at IS NULL) = (close_reason IS NULL))`
- `receipt_incident_close_fits_kind CHECK (close_reason IS NULL OR (close_reason = 'receipts_returned' AND kind = 'receipts_stopped') OR (close_reason = 'first_receipt_heard' AND kind = 'receipts_never_seen'))`
- `receipt_incident_returned_before_close CHECK (closed_at IS NULL OR receipts_returned_at IS NOT NULL)`
- `UNIQUE (tenant_id, incident_id)`
- `UNIQUE (tenant_id, channel, dark_since)`
- the partial unique index `receipt_incidents_one_open (tenant_id, channel) WHERE closed_at IS NULL`

A `receipts_never_seen` incident's NULL `dark_since` escapes the plain unique. At most one can ever exist per channel, because the partial index allows one open, and once a `dlr:` row exists (delivery rows are never deleted, `0070:90-98`), `t_last` is never NULL again.

**Row security:** as :191.

**`spine.receipt_incident_moves()`**, the table's own function (A14; the `0127:1453-1463` precedent, `sent_at := transaction_timestamp()`), fired by `BEFORE INSERT OR UPDATE OR DELETE` (row) and `BEFORE TRUNCATE` (statement), both `ENABLE ALWAYS`. **Anchors: still +2 ALWAYS, +1 RLS.**
- **DELETE or TRUNCATE:** raise "a receipts incident is never deleted: it ends by a lawful close, and its row is the record of that end".
- **INSERT:**
  - `NEW.opened_at := transaction_timestamp()`, which overrides any supplied value;
  - raise if `receipts_returned_at`, `closed_at` or `close_reason` arrives non-NULL ("a receipts incident is born open").
- **UPDATE:**
  - raise if any of `(incident_id, tenant_id, channel, kind, dark_since, opened_at, dark_people)` changes;
  - raise if `receipts_returned_at` changes once non-NULL;
  - when it moves from NULL, raise if the new value is `> transaction_timestamp()`, or is `<= OLD.dark_since` when `dark_since` is non-NULL;
  - raise if `closed_at` or `close_reason` changes once `closed_at` is non-NULL;
  - when `closed_at` moves from NULL, set `NEW.closed_at := transaction_timestamp()`.

**`spine.restore_reach_tasks.incident_id`:** as :197. **It is built in DM-1a** (E-9).

**`pages_subject_kind_check`:** as :198.

**`send_policy_value_is_typed`:** restated whole from the latest restatement at integration (`0120:143-219` at r17), plus exactly this arm for DM-1a:

```sql
OR (policy_key = 'receipts_dark_damper'
    AND jsonb_typeof(value) = 'object'
    AND value ? 'min_cohort' AND value ? 'settle_minutes'
    AND jsonb_typeof(value->'min_cohort') = 'number'
    AND jsonb_typeof(value->'settle_minutes') = 'number'
    AND value->>'min_cohort' ~ '^[1-9][0-9]*$'
    AND (value->>'min_cohort')::integer >= 2
    AND value->>'settle_minutes' ~ '^(0|[1-9][0-9]*)$')
```

- The values are integers because `make_interval(mins => …)` takes an integer.
- `settle_minutes = 0` means "close on the first receipt".

**The seeded row:** `('receipts_dark_damper', '{"min_cohort": 10, "settle_minutes": 15}', 1, 'PROVISIONAL (ruling 72) — the hand''s setting, entered in exchange/PROVISIONAL_SETTINGS.md, awaiting his weekly ratification', <the migration's date>)`.

**DM-1b's migration** (stated here so DM-1b is buildable in one unit):
1. Drop `send_policy_value_is_typed`.
2. `UPDATE spine.send_policy SET value = value || '{"max_hold_minutes": 30}'::jsonb, ratified_by = <PROVISIONAL text> WHERE policy_key = 'receipts_dark_damper'` (`send_policy_bump` moves `version`, `0068:33-46`).
3. Re-add the whole CHECK with the arm above plus `AND value ? 'max_hold_minutes' AND jsonb_typeof(value->'max_hold_minutes') = 'number' AND value->>'max_hold_minutes' ~ '^(0|[1-9][0-9]*)$'`. `0` means "the hold is off" (D-14).
4. As the orchestrator decided: drop `receipt_incidents_close_reason_check` and re-add it with `'hold_expired'` appended. This is a `KNOWN_WIDENINGS` move, `("01MM", "spine.receipt_incidents.close_reason", "01NN", ("hold_expired",))`. Restate `receipt_incident_close_fits_kind` with `OR (close_reason = 'hold_expired' AND kind = 'receipts_stopped')`.
- `ALLOWED_WEAKENINGS["01MM"]` is one `DROP CONSTRAINT` per constraint dropped (three with step 4), each with its authorising comment.
- See "Disagreements": with the bound inside HELD, step 4 is no longer needed for anyone's release.

### E-4 · §1.3, :204-226 (answers B1, A6)

**At :207, add one note.** The key `policy_key` is send_policy's primary key (`0067:23`), so `ORDER BY version DESC LIMIT 1` is harmless and unnecessary.

**Replace :206 ("For each channel, one READ COMMITTED transaction:") with:**
- **For each channel, one READ COMMITTED transaction, each inside its own `try`.**
- A failure on one channel is recorded as `refused[channel] = "<ExceptionType>: <sentence>"` (never a person) and the loop goes on to the next channel.
- A connection that has closed (`conn.closed`) is re-raised: the world, not the organ.

**Replace step 3 (:209-215) with:**
- **None open:** run E-2's SQL.
- If a trip holds:
  - `INSERT (tenant_id, channel, kind, dark_since, dark_people) … ON CONFLICT DO NOTHING RETURNING incident_id, opened_at`;
  - only if a row returned, stage `degrade.entered` with `card_id = NULL` in the same transaction, with payload

    `{"scope": "tenant", "dependency": "delivery_receipts", "channel": c, "kind": k, "incident_id": …, "window": {"dark_since": <iso or null>}, "trip": {"dark_people": n, "min_cohort": N}, "_actor": {"type": "system_job", "ref": "notify.receipts_dark"}}`.

**Replace step 4's first two bullets (:217-218) with:**
- If `receipts_returned_at IS NULL`, stamp it with `min(updated_at)` over the channel's `dlr:` rows with `updated_at > coalesce(dark_since, '-infinity')`, if any exist.
- Close by CAS when `receipts_returned_at + make_interval(mins => settle_minutes) <= now()`: `receipts_returned` for `receipts_stopped`, `first_receipt_heard` for `receipts_never_seen`.
- DM-1b only, as decided: `hold_expired` when `opened_at + make_interval(mins => max_hold_minutes) <= now()`.

**Replace :220 with:** the return is counts: `{"opened": n, "returned": n, "closed": n, "open": n, "refused": {channel: sentence}}`. `_sweep` carries them as `"incidents"`.

**Replace :221 with:**
- **If the detector refuses on either channel**, the other channel's transaction still runs. `_sweep` still opens the tasks, then raises `_Partial(report, sentence)` naming the refused channels.
- **A broken detector never blocks the last inch, and never extends a hold.** HELD carries its own bound and its own settle (E-5), so a held person is tasked at the bound whether or not the detector ever runs again.
- **What a broken detector can do:** fail to open a new incident, which is the safe direction (everyone tasked as ruling 4 has it); or fail to close an open one on the surface, so the explainer outlives the silence. The hold still ends by HELD's own terms.

### E-5 · §1.4, :228-240 (answers B1, A1, A8)

Replace :229-239 whole with the following.

**The policy read inside `derive_unreached` (DM-1b).**
- `derive_unreached` reads the damper row itself, in its own policy read, separately from `_policy`'s required keys: `SELECT value FROM spine.send_policy WHERE policy_key = 'receipts_dark_damper'`.
- **If the row is absent, `max_hold` and `settle` are passed as NULL, and HELD is then false for every row** (the `EXISTS` below finds no row). Nobody is held, and the detector's own read refuses loudly into `_Partial`.
- A missing damper row must never become "no tasks for anyone". Its DELETE is not guarded: 0083's delete guard names only `global_send_freeze` (`:498-503`).

**HELD (DM-1b), whole:**

```sql
d.state = 'dispatched' AND EXISTS (
  SELECT 1 FROM spine.receipt_incidents i
  WHERE i.tenant_id = d.tenant_id AND i.channel = d.channel
    AND i.kind = 'receipts_stopped'
    AND i.closed_at IS NULL
    AND d.accepted_at > i.dark_since
    -- THE BOUND, carried by the predicate itself (B1)
    AND i.opened_at + make_interval(mins => %(max_hold)s::integer) > now()
    -- THE SETTLE, read from the receipt rows themselves (B1)
    AND NOT EXISTS (
      SELECT 1 FROM spine.delivery_projections r
      WHERE r.tenant_id = d.tenant_id AND r.channel = d.channel
        AND r.detail LIKE 'dlr:%%'
        AND r.updated_at > i.dark_since
        AND r.updated_at + make_interval(mins => %(settle)s::integer) <= now()))
```

- Under **F-3's harmed-person option (i)**, append inside the outer `EXISTS`: `AND NOT EXISTS (SELECT 1 FROM spine.notices n WHERE n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id AND n.harm_correction)`.
- `_CLOSED_HELD` = `d.state = 'failed' OR (<lapsed> AND NOT (<HELD>))`.
- The ordinary leg becomes `bool_and(_CLOSED_HELD)`.
- The high-need leg follows F-3: option A `bool_or(_CLOSED_HELD)`; options B, B+ and C `bool_or(_CLOSED)`, unchanged.

**The task→incident link (DM-1a; built without the hold).**
- `derive_unreached`'s grouped SELECT adds:
  - `(array_agg(i.incident_id ORDER BY i.opened_at) FILTER (WHERE i.incident_id IS NOT NULL))[1]`;
  - over `LEFT JOIN spine.receipt_incidents i ON i.tenant_id = d.tenant_id AND i.channel = d.channel AND d.state = 'dispatched' AND d.accepted_at IS NOT NULL AND d.accepted_at > coalesce(i.dark_since, '-infinity') AND d.accepted_at < coalesce(i.receipts_returned_at, 'infinity')`.
- Silences on one channel do not overlap, because a stopped silence begins at or after the previous one's first receipt. So each row joins at most one incident and the aggregates are unchanged.
- Every returned dict gains `"incident_id"` (a string or None; None on refused rows).
- `open_restore_reach_tasks` writes it on INSERT. The `restore_reach.opened` payload is unchanged: 0094's literal note names its keys.
- A task opened before its incident's trip carries no link. That is true of when it opened.

**Effect on tasks (DM-1b):** as :237-240. The release now comes from HELD's own bound or settle, or from the detector's close, whichever is first.

### E-6 · §1.5, :248 (answers A9; see F-6)

Replace :248 with:
- **Hours: the lawful default is the page lane's inherited rule.** Arm 4 runs inside the window gate, after hours only, like arms 1–2 (`paging.py:201-206`). This is the rule the hand took for RA-1's F-5 ("a park pages at night, the inherited arm-1 rule").
- Any-hour paging for this class is his word (F-6).
- `"incident_pages": 0` is in `sweep_pages`'s initial dict (`:99-100`), so it appears in every return, including the window-open return.

### E-7 · §1.6, :252-256 (answers B1)

Replace :253-255 with:
- **Receipts return:** the earliest receipt newer than the silence stamps `receipts_returned_at`.
  - Once it is `settle_minutes` old, the incident closes (`receipts_returned` or `first_receipt_heard`).
  - In DM-1b, HELD stops holding at the same moment by its own settle term, even if the detector never runs.
  - The §8.1 SLO measures from that moment.
- **The bound (DM-1b):** HELD stops holding at `opened_at + max_hold_minutes`, by its own term. As decided, the detector also closes the incident `hold_expired`.
- **Without the hold** (DM-1a), an incident stays open until receipts return plus the settle.

### E-8 · §1.7, :266 (answers B1)

Replace :266 with:

| The database refuses inside the detector (a CHECK, a trigger, a timeout, a missing damper row) | That channel's transaction rolls back and the other channel still runs. Tasks still open. `_Partial` names the refusal. A hold still ends at its bound or its settle, because HELD reads both itself. A missing damper row makes HELD false for everyone. |

Add these rows:

| The detector fails on every beat after an incident opened | The explainer stays up. A held person is tasked on the first beat after `opened_at + max_hold`, or after the settle (W-13). |
| A channel has never produced a receipt | A `receipts_never_seen` explainer opens at N silent people. Nobody is ever held under it. |

### E-9 · §1.8, :276-279 (answers A1)

Replace :277 with:
- **DM-1a builds:**
  - §1.1 (E-2), §1.2 (E-3), §1.3 (E-4);
  - the task→incident link of §1.4 (the column, `derive_unreached`'s link read, the opener's write; E-5);
  - §1.5 inside the window gate (E-6) without arm 3's change;
  - §3's surface (E-11).
- **DM-1a does not build** HELD, the high-need split, the damper row's `max_hold_minutes`, the `hold_expired` word, or arm 3's option-B clause. **DM-1b builds exactly those.**
- **This agrees with D-5 (:457):** the link is built in DM-1a.

### E-10 · §2, :283-297 (answers B1, A4)

Replace :288 with:
- anyone past the bound he rules. **That is enforced inside HELD itself** (the `opened_at + max_hold` term and the settle term, E-5), not only by the detector's close.

Add after :297, verbatim:
- **The machine may never hold, delay or suppress an emergency episode, its ladder or its page.**

### E-11 · §3, :299-340 (answers A9, A3, A15, A1)

**Replace :302 with:**
- **Today, after SMS-1, the storm's true size.** In an SMS receipts outage, at the 30-minute lapse:
  - every high-need person gets a task and an any-hour page (arm 3, `paging.py:165-199`);
  - every ordinary person with no other live channel gets a task, and ordinary people are never paged;
  - an ordinary person whose email leg is still inside its window is tasked only when that window also lapses without an MX answer (R5's `bool_and`).
- **After hours this adds no pages.** Arms 1–2 page `spine.escalation_tasks`, not restore-reach tasks. Door 4792's drive printed `high_need_pages: 3` in business hours and `0` more after hours.

**Replace :308-309 with:**
- **Placement.** An incident block, in its own `<div className="card esccard" role="group" aria-label="…">` (the label is a draft word, below), placed directly inside `<section className="escalations">` (`Escalations.tsx:450`) before the tasks card.
  - It renders whenever `incidents` is non-empty, including when `escalations` is empty and the tasks card (`:479-486`) does not render.
  - The seated calm (`:468-477`) renders only when both lists are empty.
- **Content.** One `.esc` row per open incident (never `.esc.high` in DM-1a; in DM-1b, `.esc.high` only when a high-need person is held, which is option A). It carries the mark `<p className="exportnote">DRAFT, not locked</p>` once per block.
- **Beneath it (DM-1b only):** the held people. They have no act, because no task exists yet.

**Add after :322:**
- The incident is on no card's ledger: `console/ledger.py:239` renders only rows whose `card_id` is the card's.
- Its only human surfaces are the escalations block and the Dispatch page row (`Dispatch.tsx:653`, raw).

**Replace the draft rows at :335-340.** Every row is DRAFT — not seated. The counts are defined first:
- **N** = the people counted by E-2's SQL for this incident's silence, live at read time: `accepted_at` in `(coalesce(dark_since, '-infinity'), coalesce(receipts_returned_at, 'infinity'))`.
- **K** = the people in N with an open restore-reach task on a notice they are silent on, whether linked or not.
- **H** (DM-1b only) = the people in N held right now: a held row, and no open task.

| slot | text |
|---|---|
| block label (aria) | "Receipts silent — the incident" |
| kicker, stopped | "receipts silent"; DM-1b adds "· held" when H > 0 |
| kicker, never seen | "no receipts yet" |
| who | "SMS delivery receipts" ("SMS" is his seated `channel:sms`; "email" likewise) |
| why, stopped, DM-1a | "No delivery receipt has come back on SMS since {HH:MM}, and {N} people’s SMS windows ran out in that silence. Their texts were accepted and may have arrived; the machine cannot prove it. Nothing is held: each person is tasked below by their own clock, and someone with a live second channel is tasked when that window also runs out." |
| why, never seen | "No delivery receipt has ever arrived on SMS for this campus, and {N} people’s SMS windows have run out without one. Either receipts are not set up or none has come yet; the machine cannot tell which. Nothing is held: each person is tasked below by their own clock." |
| why, stopped, DM-1b (replaces the DM-1a sentence's "Nothing is held…" clause) | "Ordinary people’s last-inch tasks wait until receipts have been back for {S} minutes or {M} minutes have passed since this began, whichever comes first. Anyone below can be reached by hand now." (plus F-3's clause for high-need and harmed people) |
| meta | "silent since {HH:MM} · {N} people · {K} with a task", plus "· {H} held" (DM-1b, when H > 0) and "· receipts back {HH:MM}"; for never-seen, "no receipt yet · {N} people · {K} with a task" |
| held person's row (DM-1b) | kicker "held · receipts silent"; why: "their SMS window ran out while no receipts came back — held for a named human, not dropped" |
| linked task's meta fragment, DM-1a | "while SMS receipts were silent (since {HH:MM})" |
| linked task's meta fragment, DM-1b released | "held while receipts were silent, {HH:MM}–{HH:MM}" |

The plan's :337 ("Each has a last-inch task below") and :338 ("{N} held") are withdrawn: each was false under the default.

### E-12 · §4, :342-392 (answers A1, A12, A13)

**Replace :348 with:**
- `packages/spine/notify/restore_reach.py`:
  - DM-1a: the link read in `derive_unreached`, `incident_id` on the opener's INSERT, and the docstring sentences at `:24-33`, `:55-67` and `:103-112`;
  - DM-1b: the damper read, HELD and `_CLOSED_HELD` (E-5).

**Replace :349 with:**
- `packages/spine/paging.py`:
  - DM-1a: arm 4 inside the window gate, and `"incident_pages": 0` in the initial dict;
  - DM-1b under option B: arm 3's `AND r.incident_id IS NULL`;
  - under F-6's any-hour answer: arm 4 moves beside arm 3.

**Replace :360-361 with:**
- `KNOWN_WIDENINGS += ("01NN", "spine.pages.subject_kind", <latest restater>, ("receipt_incident",))`.
- **No `KNOWN_WIDENINGS` line is owed for the send_policy arm:** `test_migrations.py:1386-1392` excludes send_policy's typed-value arms from `_COLUMN_VOCABULARY`.
- DM-1b adds `("01MM", "spine.receipt_incidents.close_reason", "01NN", ("hold_expired",))`, as decided (E-3).

**Add to the witness maker's files:**
- `test_receipts_dark.py` also holds W-11, W-12 and W-13 (E-14).
- **The expected red at the witness commit** (A12):
  - `npm --prefix web run build` fails. `tsc -b` compiles `src` (`web/tsconfig.json` `"include": ["src"]`), tests included, and the fixtures' `incidents` property under `satisfies OpenEscalations` is an excess property until the builder adds it to the type.
  - `npm --prefix web test` (vitest, no type check) fails only W-10.
  - The witness maker's report shows both lines.

**The web type** (the builder): `OpenEscalations = { escalations: Escalation[]; incidents: ReceiptIncident[] }`.
- `ReceiptIncident` = `{ incident_id, channel, kind, dark_since: string | null, opened_at, receipts_returned_at: string | null, people: number, with_task: number, held: number }`. `held` is always 0 in DM-1a.
- `Escalation` gains `incident_id`, `incident_channel`, `incident_dark_since` and `incident_receipts_returned_at`, each `string | null`.
- The Python models in `console/escalation_read.py` mirror these fields, `extra="forbid"`.

### E-13 · §5, E-1, :396-425 (answers A16, A2, A1)

Replace :397-425 whole.

**E-1 (end-to-end).**
- **Where:** `test_receipts_dark.py::ReceiptsDark`, on a base carrying SMS-1 and TH-1.
- **Failure mode:** a carrier silence becomes one task and one page per person with no incident, or the explainer is missing, false or not paged.
- **Construction.** Delivery rows are **seated**, by SMS-1 §2's rule (`SMS1-PLAN.md:206`: "Tests seat rows instead"). No ratified window is lowered, and there is no real wait.
  - `setUpClass` as `test_walked_reach.py::WalkedReach.setUpClass` (`:34-57`).
  - The fixture also seeds **10 fictional cohort members** by the seeding pattern of `test_living_loop.py:452-473`:
    - residence memberships of `HALL`;
    - **an SMS `member_contacts` row only, and no email contact** (A2). `prepare_living_campus` gives every member both channels (`:461-473`);
    - endpoints are fictional 555-01xx numbers generated by the fixture in the living campus's own `EP` shape, never a literal in this document;
    - two of the ten have a `declared_dependencies` row on `HALL`, so they are high-need.
  - **① The notice.** `WalkedReach._approved("Loop Hall east stair has no power.", sign)` (`:107-116`): report, beat, draft, approve through the route. The snapshot signs the four living-loop people and the ten.
  - **The beat's seams.** `_beat` passes `adapter=None`, so the dispatch organ is unconfigured and mints no rows. The page organ gets `window_at=lambda now: "after_hours"` (`window.py:91` returns that word), because arm 4 is window-gated by default (E-6).
  - **② The seated rows.** A new module helper `_seat(notice, ref, state, *, accepted_ago, updated_ago=None, detail=None, receipt_ref=None)` INSERTs `spine.delivery_projections` rows directly. INSERT is ungated: the table's triggers are BEFORE UPDATE (`0071:56-58`), DELETE (`0070:90-92`) and TRUNCATE (`0070:96-98`). `RestoreReach._row` (`test_restore_reach.py:161-176`) cannot seat `updated_at` or `receipt_ref`, so it is not used here.
    - Okafor: SMS `gateway_accepted`, `detail 'dlr:delivered'`, accepted 70 minutes back, `updated_at` 60 minutes back. This is the baseline receipt.
    - Wren: SMS `failed`, `accepted_at` NULL. Dead, not dark.
    - The ten: SMS `dispatched`, accepted 45 minutes back, each with its own `receipt_ref`.
  - The fixture sets the damper row to `{"min_cohort": 10, "settle_minutes": 0}` by UPDATE (the `test_notice_page.py::_window` precedent, `:645-650`). **The provisional settle only; no ratified window moves.**
  - **④** A beat, then `GET /api/console/escalations`.
  - **⑤** A second beat.
  - **⑥** `send.record_dlr(conn, tenant_id=T1, provider_ref=<one of the ten's ref>, status="delivered", channel="sms", wire="fake")`, which is SMS-1's signature and the library seam until U5. Then a beat.
  - **⑦** The route again.
  - **⑧** `LivingLoop._skeptic` on the card's route export.
- **Assertions, DM-1a:**
  1. **The first failure, at ④:** `[(i["channel"], i["kind"]) for i in r.json().get("incidents", [])] == [("sms", "receipts_stopped")]`. On the base: `[] != [('sms', 'receipts_stopped')]`.
  2. Exactly one `spine.pages` row with `subject_kind = 'receipt_incident'`, whose payload carries no `member_ref`.
  3. Exactly one `degrade.entered` in `spine.events`: `card_id IS NULL`, `payload->>'scope' = 'tenant'`, `kind` `receipts_stopped`, `trip.dark_people = 10`.
  4. Wren has a `channel_failed` task and one `restore_reach_high_need` page. Wren is not in `dark_people`.
  5. The calm assertion **moves to W-10**, because it is web-only.
  6. **DM-1b only, per F-3:** held ordinary people have no task at ④; the high-need lines follow the option.
  7. **DM-1a, at ④:** each of the ten has an open task (`unreached_timeout`) with `incident_id` equal to the incident's. The two high-need people have their own arm-3 pages. The route lists each task with its incident fields.
  8. At ⑤: no new incident, page, seal or task.
  9. At ⑥:
     - the incident is closed `receipts_returned`, with one `degrade.exited`;
     - the reported person's row reads `gateway_accepted`, and their task stays open until a named human closes it (the existing law);
     - no new task;
     - at ⑦, `incidents == []`.
  10. At ⑧: GREEN, with the head pinned.
- **What E-1 cannot show:** R5's ordinary leg with a live second channel. The cohort is SMS-only; `test_restore_reach`'s R5 witness carries that leg.
- **σ:**
  - DM-1a: delete the `sweep_incidents` call in `_sweep`, and E-1 is red at assertion 1;
  - DM-1b: drop HELD from the ordinary leg, and E-1 is red at assertion 6.
- **Finite:** no real wait, no clock override, no trigger disablement, no `session_replication_role`.
- **Seconds (estimates, not measured):** about 35–50 s (class about 20 s, campus preparation, about five beats, the export and the CLI).

### E-14 · §5, isolated witnesses, :427-449 (answers A1, A3, A6, A13, A14, B1)

**How rows are seated under E-3's function** (A14; read from the bytes):
- An incident row can never be aged: `opened_at := transaction_timestamp()` at INSERT, and the identity columns are frozen.
- **So no witness seats an incident with a past `opened_at` or a past lifecycle stamp.**
  - The settle is aged through **receipt rows**: `_seat`'s `updated_ago` on an ungated INSERT.
  - The bound is moved through **the damper row**: `max_hold_minutes` set to `0` by UPDATE. That is lawful: `send_policy_bump` moves `version` (`0068:33-46`); the freeze triggers are WHEN-gated to `global_send_freeze` (`0083:359`, `:385`); `send_policy_a_key_is_its_identity` fires only on a key change (`0083:486`).

**Replace these rows at :434-443:**
- **W-1 (DM-1a), the threshold, in people.**
  - With the baseline seated 60 minutes back: 9 people across 12 silent rows (three of them on a second notice) open no incident; a 10th person opens one with `dark_people = 10`.
  - σ: count rows instead of distinct people. W-1 is then red at 9 people.
- **W-2 (DM-1a), the explainer with no history.**
  - 10 silent people on a channel with no `dlr:` row open one `receipts_never_seen` incident, one page and one `degrade.entered`; all 10 are tasked.
  - Then a first receipt is seated 16 minutes back; the next beat closes the incident `first_receipt_heard`.
  - σ (DM-1a): drop the never-seen trip. σ (DM-1b): drop `i.kind = 'receipts_stopped'` from HELD, and people are held.
- **W-5 (DM-1b), as decided.**
  - An incident is open. Set `max_hold_minutes = 0`.
  - The next beat closes it `hold_expired` and seals `degrade.exited` once. No incident re-opens for the same `dark_since`.
  - σ: remove the detector's max-hold close.
- **W-6 (DM-1a), the settle, on two channels at once.**
  - After the trip, seat SMS's first return receipt 14 minutes back: the SMS incident stays open.
  - Seat email's first return receipt 16 minutes back, under `settle_minutes = 15`: the email incident closes.
  - σ: close on the first receipt, ignoring the settle.
- **W-8, the table's law** (D-9 may move it to the apply harness). Its current text stands, plus:
  - an INSERT carrying a past `opened_at` lands with the transaction's time;
  - an INSERT carrying `closed_at`, `close_reason` or `receipts_returned_at` is refused;
  - a `receipts_returned_at` in the future, or at or before `dark_since`, is refused.
- **W-10 (web).**
  - `{escalations: [], incidents: [one]}` renders the incident card inside `section.escalations`, with the mark once and no `.esccalm`.
  - `{escalations: [], incidents: []}` renders the calm.
  - Both lists non-empty: both cards render, the incident card first.
  - σ: render the calm on `escalations.length === 0` alone.

**New witnesses:**
- **W-11 (DM-1a), the receipt moment's writers** (A13).
  - A source census over string constants in `packages/spine` (tests excluded), the `test_human_act_actor.HUMAN_ACTOR_SITES` idiom.
  - Every statement containing `UPDATE spine.delivery_projections` is classed one of three ways: `_move`'s (`send.py:217`); a CAS on `state = 'queued'` (`send.py:990`, `:1209`, `:1729`, `lifecycle.py:307`); or not setting `updated_at` (`app.py:1214`).
  - The count per file is pinned.
  - σ: add `updated_at = now()` to `app.py:1214`'s SET. That is the notice-page fetch writer, which touches the row of a reached person who opens their link and would move `t_last`.
  - No E\* test opens a page link during a silence, so W-11 is the only witness of that σ.
- **W-12 (DM-1a), one channel's failure does not stall the other.**
  - Both channels have open incidents. Patch the per-channel function (`receipts_dark._one_channel`) to raise for `sms` only.
  - The beat still closes email's settled incident; `errors["last_inch"]` names `sms`; tasks open.
  - σ: move the `try` outside the channel loop.
- **W-13 (DM-1b), the B1 witness.**
  - Ten ordinary SMS-only people are held after a beat, and have no task.
  - Then `mock.patch.object(receipts_dark, "sweep_incidents", side_effect=RuntimeError(...))` for every later beat.
  - (a) Set `max_hold_minutes = 0`: the next beat tasks all ten, linked. `errors["last_inch"]` carries the `_Partial`. The incident is still open, because the detector never closed it.
  - (b) A fresh silence, detector patched the same way: seat a receipt newer than `dark_since` and 16 minutes back. The next beat tasks the still-silent people.
  - **Red first by construction:** on the plan's HELD (:230), which carries no time term, (a) and (b) leave everyone held.
  - σ: delete HELD's bound term, and (a) is red; delete its settle term, and (b) is red.

**Replace :425's seconds and the shard note:**
- DM-1a adds about 65–80 s: E-1 about 35–50 s, and the rules class about 20 s plus about 1 s per test for W-1, W-2, W-6, W-7, W-8, W-10's Python side, W-11 and W-12.
- DM-1b adds about 5–10 s (W-3, W-4, W-5, W-9, W-13).
- **Nothing waits in real time.**
- The module's shard is as :445-449.

### E-15 · §6, :451-468 (answers A9, A16, A1)

- **D-6 (:458) is withdrawn to F-6** (E-16). Until he answers, the build takes the inherited arm-1/2 rule (E-6).
- **D-8 (:460) is decided:** seated rows, no lowered ratified window, no real wait (E-13).
- **D-11 (:463-466) is withdrawn to F-7** (E-16). Ruling 175's reading makes a new row's metadata his word.
- **D-13 (:468) is replaced:**
  - DM-1a builds on TH-1's base without any answer.
  - DM-1b is one unit and one migration (E-3's "DM-1b's migration") once F-3 and F-4 are answered.
  - If he answers before DM-1a is dispatched, they are one unit and one migration.
- **New D-14, how the bound witnesses reach the bound.**
  - First: admit `max_hold_minutes = 0` ("the hold is off") and move the bound through the damper row. There is no real wait, and a value that means "never hold" is the safe direction.
  - Second: admit only integers ≥ 1, and give W-5 and W-13 one real wait of about 61 s, polled on the database clock with a 90-s bound. Cost: +61 s on the shard.

### E-16 · §7, :470-503 (answers A4, A8, A9, A10; SR-13, ruling 188)

Replace :472-503 whole. Each fork names every option as it will be offered, which option is the ambitious road, each option's cost in person terms, and a first and a second recommendation.

**F-3 · During an SMS receipts outage, who is held, and how is the on-call told?**
- **The storm's true size, after SMS-1, at the 30-minute lapse:** every high-need person gets a task and an any-hour page, and every ordinary person with no other live channel gets a task.
  - Ordinary people with a live email leg are tasked only if that leg also lapses unanswered.
  - Ordinary people are never paged.
  - Door 4792's drive: 10 SMS-only people, 3 high-need, gave 10 tasks and 3 pages, and 0 more after hours.
- **Ruling 4, quoted:** "restore-reach task opens IMMEDIATELY at timeout · unreached HIGH-NEED pages the named human immediately at timeout".
- **Canon:** "holding per-recipient timers … when … receipts are dark"; §8.1: "the SLO then measures from cluster resolution".
- **Ruling 128's precedent:** "one page naming the count … discovery is never delayed".

**The options:**
- **A — hold everyone, as canon writes it.**
  - A high-need person whose text truly failed gets no task and no page of their own until receipts return plus the settle, or the bound (up to `max_hold` extra, F-4), or a named human's release (a new act, owed under A).
  - The on-call gets one page per outage instead of one per high-need person.
- **B — hold ordinary people; tasks for high-need people at their own timeout; one page for the outage.**
  - Every high-need person gets a human at 30 minutes, exactly as today, listed first.
  - The on-call gets one page per outage. A high-need person who lapses after that page wakes no one, but is first on the console.
  - An ordinary held person waits up to `max_hold` longer than today.
- **B+ — B, plus a count page each beat that new high-need people lapse (EM-3's mechanism, as ruling 128 gives emergencies), plus a named human's release act for the held.** *The ambitious road.*
  - Nobody high-need lapses unannounced, and a human can end the hold at once.
  - Cost: it waits on EM-3 (unplanned, `PROGRAM-PHASE-1.md:348-357`) and needs a new human act, its word and its census entry.
- **C — hold ordinary people; high-need people tasked and paged one by one (ruling 4 and arm 3 unchanged).**
  - High-need people exactly as today; the on-call gets 1 + H pages.
  - An ordinary held person waits up to `max_hold` longer.
- **D — hold no one.** DM-1a's explainer only. Nobody waits longer than today; the operator gets every task and the on-call H + 1 pages. This is the storm, explained.

**Harmed people** (A8), their own line, whichever of A–C is chosen. A person owed a correction (`harm_correction`) is ordinary for the clock (`restore_reach.py:182-190`).
- **(i) Never held, like a high-need person.** *The ambitious road.* A human goes at their timeout (the principle of rulings 154 and 183).
- **(ii) Held like any ordinary person.**
  - Their card's holds read then gives them the reason word `unreached`, whose code gloss is "a channel still live: the clock is running" (`correction.py:476`).
  - That is false while they are held: the clock has run out and the machine is holding. The word would need correcting.

**Recommendation.**
- **First: B with (i).** It keeps every high-need and harmed person's task at ruling 4's timeout ("discovery is never delayed"), follows his newest paging precedent (ruling 128), and damps what canon exists to damp.
- **Second: C with (i).** Literal to ruling 4; no arm-3 change.
- **Recommended against for now: B+.** It waits on EM-3 and a new act; it can follow B without rework.
- **Built meanwhile:** D (DM-1a).

**F-4 · Is the hold bounded?**
- Canon's W3-4: "per-card timers held while the shared cause is live". B-14: "an indefinite visible hold is a drop with a dashboard entry".
- **(1) Bounded at `max_hold` = 30 minutes from the outage's start, enforced inside HELD itself.** An ordinary held person gets a human at most 30 minutes later than today. In a long outage the tasks arrive 30 minutes in, and the explainer stays.
- **(2) Bounded as (1), plus a named human's release act.** *The ambitious road.* The same, plus a human can release everyone at once. Cost: a new act, word and census entry.
- **(3) Unbounded while the silence lasts, with the release act owed.** An ordinary person can wait the whole outage (hours) for a human. Canon calls that a drop.
- **Recommendation: first (1), second (2).**

**F-5 · Equal protection during a receipts outage** (the texter ladder, ruling 182). The ladder runs "on the carrier's receipt", which an outage never delivers. The human attempt stays its first rung either way.
- **(1) The ladder reads DM-1's open incident as proof the receipt will not come, and advances without waiting, sharing one receipt signal with DM-1.** *The ambitious road.* A texter in danger gets the next automatic step without waiting on a receipt the machine knows will not come. Cost: DM-1 becomes the ladder's dependency, and texters who did receive the reply get extra human attempts during outages.
- **(2) The ladder waits its own ruled receipt clock, then advances as if unreceived.** Every texter in danger waits the full receipt clock during an outage before the automatic ladder moves, though the machine already knows.
- **Recommendation: first (1), second (2).**

**F-6 · Does the outage page wake the on-call during business hours?** (was D-6; RA-1 F-5's precedent)
- **(1) Any hour, beside arm 3.** *The ambitious road.* The on-call always learns of an outage, even when the console is watched. Needed under B and B+, where the page stands in for high-need pages. Cost: a daytime page an operator may already see.
- **(2) After hours only, like arms 1–2.** In the day the only sign is the console block. Sound only under C or D.
- **Recommendation: first (1) under B/B+; second (2).** Until he answers, the build uses (2), the inherited rule.

**F-7 · The ledger row for canon's B-13 damper** (was D-11; ruling 175: a new row's metadata is his word)
- **(1) A RED row in Phase 1 now: "canon's B-13 storm damper, with its hold".** *The ambitious road.* The gap is visible to the completion predicate. Cost: under ruling 157 the Phase 1 claim then waits on DM-1b, and so on F-3, F-4 and TH-1.
- **(2) A row in state `SCOPE-PHASE-2`** (committed for the phase that switches on real SMS; the ledger's own rule admits later-phase rows, `CAPABILITY_LEDGER.md:83`). DM-1a's explainer is named as built and DM-1b's hold as owed. Cost: the Phase 1 claim can pass with the hold unbuilt, disclosed.
- **(3) No row.** The activation sheet alone carries it.
- **Recommendation: first (2), second (1).**
- **Corrected draft words** (A5):
  - for DM-1a: "The receipts-silence explainer (canon B-13, detector half): a silence on one channel of one campus opens one sealed incident (`degrade.entered/exited`), one page, and the incident on the last-inch surface; nothing is held, so the per-person storm B-13 exists to damp still happens — witnessed end to end by `test_receipts_dark`";
  - for DM-1b: the same with "held persons per F-3/F-4" in place of "nothing is held, so … still happens".

**The provisional register** (A10). `exchange/PROVISIONAL_SETTINGS.md` exists (PS-1…PS-15); the plan's :494 "no such file exists" was true when written. The rows below are entered by the orchestrator at DM-1a's dispatch, in the register's own columns, and supersede PS-9's clause "storm N = 10 and a 30-minute hold (DM-1 plan)" by pointer.

| # | value | where it lives | set by · date | reason / derivation | what would change it | brought? | ratified? |
|---|---|---|---|---|---|---|---|
| PS-NN | `receipts_dark_damper.min_cohort = 10` (distinct people, per channel per campus) | `db/migrations/01NN_the_receipts_go_dark.sql`'s seeded row (PROVISIONAL), read by `packages/spine/notify/receipts_dark.py` | the hand (DM-1 plan, investigator 4769) · at DM-1a's dispatch | if a healthy carrier returns a receipt for a fraction q of accepted texts independently, ten people all silent after the last receipt occur by chance with probability ≤ (1−q)^10, below 1/1000 for q ≥ 0.5 (0.5^10 = 1/1024); carrier-correlated gaps break the independence | the pilot's measured DLR fidelity and latency (canon §5.6a: "measured empirically at pilot"); revisit at the first Monday batch after DM-1a lands (no earlier than 2026-10-05), then at the pilot | with DM-1a's digest line | no — waits on ruling 72's weekly ratification |
| PS-NN | `receipts_dark_damper.settle_minutes = 15` | the same row; read by the detector (DM-1a) and by HELD (DM-1b) | the same | canon B-14's reconciliation-window Registry seed (`ARCHITECTURE.md:820`, "Registry seed: 15 min"), the same class of wait: evidence from a provider API that was degraded | the pilot's measured receipt-backlog flush time; revisit as above | with DM-1a's digest line | no — ruling 72 |
| PS-NN (**enter only with DM-1b**) | `receipts_dark_damper.max_hold_minutes = 30` | DM-1b's migration; read by HELD | the same · at DM-1b's dispatch | the shortest ratified window (ruling 4's SMS 30): an ordinary held person's time to a human is at most their window + 30 minutes + one beat | F-4's answer; the pilot's measured outage lengths; revisit as above | with F-4 | no — F-4 and ruling 72 |

**Canon prose** (his; ruling 95). The draft replaces :503.
- "…holding ordinary recipients' per-recipient timers — for at most the ratified hold, a bound the hold itself carries — only when the evidence says delivery likely succeeded and receipts are dark; a high-need recipient's and a harmed recipient's timer is never held: their task opens at their own timeout and the cluster's single page names them; held recipients' tasks open when receipts have been back for the ratified settle or the bound passes."
- **The departure, named, not hidden.** Canon's "genuine per-recipient last-inch work spawns as the cohort is worked down" (`ARCHITECTURE.md:864`) is not what the build does. Held people are released by the machine's events (the settle or the bound), not as a human works the cohort. A named human may reach anyone listed at any time, and only B+'s release act would let a human end the hold.

### E-17 · §8, :505-539 (answers A12, A4, A5, A6)

**Add to item 2's done line (:515):** `npm --prefix web run build` fails at the witness commit (E-12), and the report shows it.

**Add after :532:**
- **For the planner of the texter ladder (ruling 182).**
  - Read DM-1's open `receipts_stopped` incident on SMS as the evidence that the carrier receipt will not come.
  - Take the receipt signal from `receipts_dark.py` (E-2's SQL, one home) rather than computing another.
  - F-5 is his question.

**Add after :539, for the activation sheet §7 ("What must already be true"; the orchestrator enters these):**
- "Canon's storm damper with its hold (DM-1b) has landed, which waits on your answers to F-3 and F-4. **If it has not, you are told in these words before any real SMS account is switched on: only an explainer exists — during a receipts outage every person is still tasked and every high-need person is still paged one by one; the storm damper your ruling 161 named is not built.**"
- "Before the first real notice to members by SMS: one carrier receipt observed on the campus's SMS channel (a test text to your own phone, reported delivered through the status route). Until then an outage is explained as 'no receipt has ever arrived on this channel', and nothing is held."

### E-18 · §9, :541-553 (answers A11, A12, A10)

- **Strike :551** ("A latent defect…"). `send_policy.policy_key` is the PRIMARY KEY (`0067:23`), and `send_policy_bump` moves `version` in place (`0068:33-46`), so no second version row can exist. `_policy` is correct, and no maker "fixes" it.
- **Strike :549** (the `KNOWN_WIDENINGS` question). `test_migrations.py:1386-1392` settles it (E-12).
- **Strike :494's parenthesis** "no such file exists at r17, `85434a0e` or C". The register exists (E-16).
- **Add:**
  - E-2's never-seen trip widens who can trip: any test that runs `worker.beat` over 10 or more silent people on one channel of one campus, with no `dlr:` row, now opens an explainer, a page and a card-free seal. Tests that call `open_restore_reach_tasks` directly never run the detector. The builder's incumbent run (§8 item 3) measures it.
  - `derive_unreached`'s new LEFT JOIN's cost at scale is not measured.

---

## Disagreements with the door

1. **None on the facts.** Every finding I re-read (B1, A1–A16) matches the bytes at r17 and in C as the door states it. That includes A11's primary key and version bump, A12's `:1386-1392` and `tsc -b` scope, A15's `ledger.py:239`, A2's `test_living_loop.py:453-473`, and A8's `correction.py:476`.
2. **A precision to B1's cure, within the orchestrator's decision.** "Read in `derive_unreached`'s own policy read" must not reuse `_policy`'s refuse-if-missing law for the damper row. That row's DELETE is unguarded (0083's delete guard names only `global_send_freeze`, `:498-503`), and a refusal there would stop every last-inch task on the campus. E-5 makes a missing row mean "nobody held"; the detector still refuses loudly.
3. **A consequence of B1 for A1's settled `hold_expired`.** With the bound inside HELD, closing the incident at the bound is no longer needed for anyone's release, and it takes the explainer off the surface while the outage continues. I recommend DM-1b keep the incident open until receipts return, and not add `hold_expired`; W-5 would then be dropped and DM-1b's migration loses one `DROP CONSTRAINT`. **The errata is written as decided.** The choice is the orchestrator's.
4. **A13's second cure is not available.** The door offers "key on the sealed receipt moment". No receipt moment at r17 is both immutable and the receipt's own (E-2). So `updated_at` stays, and W-11 pins it.
5. **A14 cannot be met by seating.** The door asks how W-5 and W-6 "seat rows then". Under the pin, no incident row can be aged. E-14 ages receipt rows and moves the bound through the damper row, which needs `max_hold_minutes = 0` to be lawful (D-14). The alternative is a real wait.
6. **A4's "a receipts brownout itself stalls every texter's automatic ladder"** is a statement about a unit that is not yet planned. I carry it as F-5 without asserting the stall.

## Could not verify

- **Unlanded bytes:** SMS-1's (`record_dlr(channel=, wire=)`, `FakeWire.report`), U5's and TH-1's. That includes whether TH-1's head checkpoint covers `degrade.*` and card-free `page.*` exactly as assumed. E-1's end state (GREEN) rests on it.
- **The ledger's phase scoping:** whether it admits a `SCOPE-PHASE-2` row for B-13 as F-7 (2) proposes. `CAPABILITY_LEDGER.md:83` admits later-phase rows; whether real SMS belongs to Phase 2 is his.
- **Shard walls** at DM-1's base, and every seconds figure here (estimates).
- **Incumbent tests:** whether any would trip either trip (E-18), and `test_console_escalations`'s and `test_console_design`'s full rules against the new DOM and the new response field. The door read the amber rule only.
- **The design door's verdict** (ruling 147) on reusing `.exportnote` and a second `.card.esccard` on this screen.
- **Real carriers' DLR fidelity, latency and backlog flush time**, which are the basis of all three numbers.
- **The texter ladder's design** (ruling 182; unplanned) and EM-3's (unplanned), on which F-5 and B+ depend.
- **C's rulings and docket files are uncommitted** at `7ade9f17d`, so their line numbers may move.

## Closure

- **Worktree:** `<S>/4769/wt` (detached at `d3c31be4`) was created for this errata, read only, and removed with `git worktree remove --force` (rc 0). `worktree list | grep -c scratchpad/4769` gives `0`. `<S>/4769/` is empty.
- **Container:** none, no database, no test.
- **Not done:** no network, `gh`, push, commit, stash, `cd` or `pkill`.
- **Walls:** no walled path opened; the vault was not opened. `sheets/` is cited nowhere. No phone number is written as a literal. The data is fictional.
- **The harness refused nothing.**
- **Written:** nothing but this hand-back. PLAN.md is unchanged.
