"""THE DEAD-LETTER GETS A READER — the reports the machine destroyed.

**FOUNDER RULING C4-3 (THE FOURTH COUNCIL, 2026-08-14), verbatim:** *"THE
QUARANTINE GETS A READ SURFACE + HUMAN RE-ADMIT (behind require_operator;
re-entry respects the cap + the received_at law; the person UNTOUCHED; what
the person is TOLD stays a T1 question)."*

**WHY THIS FILE EXISTS.** `0100` cured a live P1 — a member's emergency SMS
(*"There is smoke in the east stairwell"*, the `tripwire_lexicon` lane) was
destroyed past the cap and filed under a reason that was FALSE about it — and
in curing it measured the hole underneath: `spine.staging_quarantine` had
THREE WRITERS and ZERO READERS. `0100`'s own header says so
(*"no query, no view, no console projection, no API route anywhere in
`packages/` or `web/` reads it"*), and the payloads are intact the whole time.
A table that holds destroyed safety reports and cannot be opened is not a
dead-letter, it is a grave. This is the reader.

**THIS MODULE IS A READ, AND ONLY A READ.** The act is one module over —
`intake/damper.py::readmit_quarantined` — which is where the intake law and
both report-shaped writers already live, exactly as `escalation_read.py`
reads and `notify/restore_reach.py::resolve_restore_reach_task` acts.

── THE PERSON-DATA QUESTION, DECIDED AND DECLARED ─────────────────────────

**THIS READ SERVES NO PERSON-DATA AT ALL: not the reporter's contact, not
their words, and there is no per-row open that reveals either.** That is a
DECISION, and the four measurements it rests on are:

  1. **THE SCHEMA ALREADY REFUSES THE CONTACT.** `spine_console_reader`
     (migration 0015) holds SELECT on NAMED COLUMNS of `spine.reports` and
     `reporter_ref` is deliberately not among them — *"reaching for it does
     not leak a reporter; it raises InsufficientPrivilege"* (`console/
     queue.py`'s header). The application connects as `postgres`
     (`rolsuper`/`rolbypassrls`), so that GRANT cannot bind this statement —
     which means this read must not do BY CONNECTION what the console's own
     role is denied BY GRANT. `staging_row->'payload'->>'reporter_ref'` is
     the same reporter field one table over.
  2. **THE WORDS HAVE NO SHIELD HERE, AND ON THE QUEUE THEY DO.**
     `console.queue` shows `content_text` only under `content_withheld`,
     computed per report from `shield_level = 'elevated'` (W4-P2a: content
     re-identifies). A quarantined row NEVER BECAME A REPORT — no card, no
     `spine.reports` row, no shield level — so there is no way to know
     whether these particular words are the withheld kind. Serving them here
     would publish, unshielded, exactly what the console's own shield exists
     to withhold, on the one population whose report already went wrong once.
  3. **THE NECESSITY THAT JUSTIFIED THE ONE EXISTING DEPARTURE DOES NOT
     EXIST HERE.** `escalation_read.py` carries `member_ref` because *"a
     human cannot work the last inch without knowing WHO to reach"* (§11-A26,
     ruled built at R3). The founder's C4-3 ruling says the opposite about
     this surface in its own words: **the person is UNTOUCHED**. The operator
     reaches nobody; they decide whether a payload goes back into intake. A
     name would be person-data this act has no use for.
  4. **WHAT THE JUDGMENT ACTUALLY NEEDS IS ALL NON-PERSON**, and it is
     served in full: the reason the machine recorded, the channel and tier
     the payload CLAIMS, the lane, the clock, and whether the row is
     report-shaped at all. On the P1's own row that reads *"queue row names
     no usable source_channel · member_sms · unverified · tripwire_lexicon"*
     — which is a destroyed emergency, undeniably, with nobody's words on the
     screen. (**The tier read `authenticated_member` here until 2026-08-21 —
     the re-door's quarantine F-4.** That row is not constructible:
     `damper.py`'s `damped = (verification_tier == "unverified" and …)` is
     ~~the only door into `spine.intake_overflow`~~ one of two doors into
     `spine.intake_overflow` — since ruling 252, `appeal.py::submit_appeal`
     queues an appeal past the web cap too (door 5063's A6), and it writes
     `unverified` as well — so every row the report-shaped writers and the
     appeal can quarantine claims `unverified`. `fix_plan.md`'s
     account of the same row already said `unverified`; this copy had
     drifted.)

**THE COST OF THAT DECISION, NAMED — it is not free.** An operator cannot
read the report to judge whether it is real, so they are judging the RECORD
(a reason, a lane, a channel) and not the content. That is the right trade
here — the question is *"did the machine destroy something it should not
have"*, which is a question about the machine — but it is a trade, and if the
founder wants the words on this seat that is his to rule. **Flagged §11-A42**
rather than decided by a per-row open nobody asked for.

**THE WORDS ARE STILL READ INTO THIS PROCESS, and that is said rather than
hidden:** `_OPEN` selects the whole `staging_row`, because the lane is a
function of the text. They are used to compute one word and are never
returned, never logged, and never put in a model field.

── THE ROLE, AND THE TENANT BELT ──────────────────────────────────────────

The same wall `console/ledger.py`, `console/notice_read.py`,
`console/posture.py` and `console/escalation_read.py` all met:
`spine_console_reader` holds SELECT on three `console.` views and no base
table, `spine.staging_quarantine` is not among them, and minting a `console.`
DEFINER view over it is a migration `db/migrations` owns. So this read runs as
the connected role with the tenant predicate written explicitly into the
statement, and `assert_session_tenant` proves the SESSION may see that tenant
before a row is read.

**~~"because the table is FORCE-RLS and an unset `app.tenant_id` would
otherwise return EMPTY, which on THIS surface reads as 'nothing was
destroyed'"~~ — RETIRED 2026-08-21 (the re-door's quarantine F-2), and retired
rather than deleted because it is the reason a reader will otherwise
re-derive.** RLS never binds on this path at all: the application connects as
`postgres`, `rolsuper`/`rolbypassrls` — which every sibling read's own header
states, several of them within a few lines of saying this. So the named
failure mode, a silent empty from a forgotten GUC, cannot occur here. The
guard's real job is the other one: nothing below this line would refuse a
`tenant_id` this SESSION has no right to, so the session's claim to a campus is
proved LOUDLY here or nowhere. The conclusion is unchanged and the guard stays
— it is also the belt already in place the day Q-7's posture change lands and
this connects as a role RLS does bind on, at which point the retired sentence
becomes true and this one is still right.

── WHAT IS IN THE RECORD AND WHAT IS NOT ──────────────────────────────────

The operator sees `quarantined_at`, the moment the machine wrote this row
into quarantine. On re-admission the report's provenance follows the channel
time or, where it is absent, the enqueue receipt in the finished overflow
row when that row is still available. Those clocks describe separate events.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from packages.spine.intake.damper import (
    INTAKE_SOURCE, _sql_norm_ref, _sql_uuid32, priority_of,
    resolve_operator_refs, uuid_hex_refs)
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: The marker `intake/damper.py`'s two writers put on a REPORT-shaped row.
#: `store/fold.py`'s rows carry no `source` key at all — they are an
#: unfoldable STAGED EVENT (`staging_id`/`card_id`/`literal`/`payload`), a
#: different thing entirely, and nothing may re-admit one through intake.
#:
#: **IMPORTED, NOT RESTATED (the re-door's quarantine F-7, 2026-08-21).** This
#: module declared its own `INTAKE_SOURCE = "spine.intake_overflow"` beside
#: `damper.py`'s copy, with nothing holding the two equal: the READ decides
#: `readmittable` from one and the ACT refuses a row from the other, so a drift
#: offers an act the act then refuses — or, worse in the other direction,
#: refuses a row this surface told a human was recoverable. Same one-home
#: reason `priority_of` was made public on the line above. The name is still
#: bound here, so anything reading `quarantine_read.INTAKE_SOURCE` still gets
#: the marker — now from its writer.

# THE OPEN DEAD-LETTER, NEWEST FIRST (the founder's own word). Newest-first
# and not oldest-first because this queue's subject is a DEFECT: the rows
# arriving now are the ones a live bug is producing, and an operator meeting
# a three-week-old row before today's would be reading the archive while the
# machine is still destroying reports. `quarantine_id` is the stable final
# tiebreak so two reads render one order.
#
# W6-3 EXISTENCE-SCOPING (#2108): any quarantine row linked to a card whose
# `implicated_refs` names the reading seat (by canonicalized handle or
# directory UUID) is withheld, whether linked via direct `card_id`,
# `report_id`/`queued_report_id`/`overflow_id`/`appeal.report_id`,
# `staging_id`/`quarantine.readmitted` (`event_staging`),
# `event_id`/`quarantine.readmitted` (`events`), or `appeal_id` (`appeals`).
_OPEN = (
    "SELECT q.quarantine_id, q.reason, q.created_at, q.staging_row "
    "FROM spine.staging_quarantine q "
    "WHERE q.tenant_id = %(t)s "
    "  AND q.reconciled_at IS NULL "
    "  AND NOT EXISTS ("
    "      SELECT 1 "
    "      FROM pg_catalog.jsonb_array_elements_text("
    "          CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'_w6_3_shield'->'implicated_refs') = 'array' "
    "               THEN q.staging_row->'payload'->'_w6_3_shield'->'implicated_refs' "
    "               ELSE '[]'::jsonb END"
    "      ) AS wref(val) "
    "      WHERE wref.val IS NOT NULL "
    "        AND ("
    + _sql_norm_ref("wref.val") + " = ANY (%(seat_refs)s::text[]) "
    "            OR ("
    + _sql_uuid32("wref.val") + " OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$' "
    "                AND " + _sql_uuid32("wref.val")
    + " = ANY (%(seat_uuid_hex)s::text[])"
    "            )"
    "        )"
    "  ) "
    "  AND NOT EXISTS ("
    "      SELECT 1 "
    "      FROM spine.cards c "
    "      WHERE c.tenant_id = %(t)s "
    "        AND c.implicated_refs IS NOT NULL "
    "        AND EXISTS ("
    "            SELECT 1 "
    "            FROM pg_catalog.unnest(c.implicated_refs) AS ref "
    "            WHERE ref IS NOT NULL "
    "              AND ("
    + _sql_norm_ref("ref") + " = ANY (%(seat_refs)s::text[]) "
    "                  OR ("
    + _sql_uuid32("ref") + " OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$' "
    "                      AND " + _sql_uuid32("ref")
    + " = ANY (%(seat_uuid_hex)s::text[])"
    "                  )"
    "              )"
    "        ) "
    "        AND ("
    "            pg_catalog.replace(c.card_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'card_id'") + ", "
    + _sql_uuid32("q.staging_row->>'readmitted_card_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'card_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'appeal'->>'card_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'emergency'->>'card_id'")
    + "]) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM pg_catalog.jsonb_array_elements_text("
    "                    CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'card') = 'array' "
    "                         THEN q.staging_row->'payload'->'subjects'->'card' "
    "                         ELSE '[]'::jsonb END"
    "                ) AS sc(val) "
    "                WHERE " + _sql_uuid32("sc.val")
    + " = pg_catalog.replace(c.card_id::text, '-', '')"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM pg_catalog.jsonb_array_elements_text("
    "                    CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'_w6_3_shield'->'linked_card_ids') = 'array' "
    "                         THEN q.staging_row->'payload'->'_w6_3_shield'->'linked_card_ids' "
    "                         ELSE '[]'::jsonb END"
    "                ) AS wc(val) "
    "                WHERE " + _sql_uuid32("wc.val")
    + " = pg_catalog.replace(c.card_id::text, '-', '')"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.reports r "
    "                WHERE r.tenant_id = %(t)s "
    "                  AND r.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(r.report_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'report_id'") + ", "
    + _sql_uuid32("q.staging_row->>'overflow_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'report_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'queued_report_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'appeal'->>'report_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'emergency'->>'report_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'provenance'->'contest'->>'report_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'report') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'report' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS sr(val) "
    "                          WHERE " + _sql_uuid32("sr.val")
    + " = pg_catalog.replace(r.report_id::text, '-', '')"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.event_staging s "
    "                WHERE s.tenant_id = %(t)s "
    "                  AND s.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(s.staging_id::text, '-', '') = "
    + _sql_uuid32("q.staging_row->>'staging_id'")
    + "                      OR (s.literal = 'quarantine.readmitted' "
    "                          AND " + _sql_uuid32("s.payload->>'quarantine_id'")
    + " = pg_catalog.replace(q.quarantine_id::text, '-', ''))"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.events e "
    "                WHERE e.tenant_id = %(t)s "
    "                  AND e.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(e.event_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'event_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'event_id'")
    + "]) "
    "                      OR (e.literal = 'quarantine.readmitted' "
    "                          AND " + _sql_uuid32("e.payload->>'quarantine_id'")
    + " = pg_catalog.replace(q.quarantine_id::text, '-', ''))"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.appeals a "
    "                WHERE a.tenant_id = %(t)s "
    "                  AND a.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(a.appeal_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'appeal_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'appeal_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'appeal'->>'appeal_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->'provenance'->'contest'->>'appeal_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'appeal') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'appeal' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS sa(val) "
    "                          WHERE " + _sql_uuid32("sa.val")
    + " = pg_catalog.replace(a.appeal_id::text, '-', '')"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.notices n "
    "                WHERE n.tenant_id = %(t)s "
    "                  AND n.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(n.notice_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'notice_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'notice_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'notice') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'notice' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS sn(val) "
    "                          WHERE " + _sql_uuid32("sn.val")
    + " = pg_catalog.replace(n.notice_id::text, '-', '')"
    "                      ) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM spine.restore_reach_tasks rrt "
    "                          WHERE rrt.tenant_id = %(t)s "
    "                            AND rrt.notice_id = n.notice_id "
    "                            AND ("
    "                                pg_catalog.replace(rrt.task_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'task_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'task_id'")
    + "]) "
    "                                OR EXISTS ("
    "                                    SELECT 1 "
    "                                    FROM pg_catalog.jsonb_array_elements_text("
    "                                        CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'task') = 'array' "
    "                                             THEN q.staging_row->'payload'->'subjects'->'task' "
    "                                             ELSE '[]'::jsonb END"
    "                                    ) AS st(val) "
    "                                    WHERE " + _sql_uuid32("st.val")
    + " = pg_catalog.replace(rrt.task_id::text, '-', '')"
    "                                )"
    "                            )"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.escalation_tasks et "
    "                WHERE et.tenant_id = %(t)s "
    "                  AND et.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(et.task_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'task_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'task_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'task') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'task' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS setk(val) "
    "                          WHERE " + _sql_uuid32("setk.val")
    + " = pg_catalog.replace(et.task_id::text, '-', '')"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.pages p "
    "                WHERE p.tenant_id = %(t)s "
    "                  AND p.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(p.page_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'page_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'page_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'page') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'page' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS sp(val) "
    "                          WHERE " + _sql_uuid32("sp.val")
    + " = pg_catalog.replace(p.page_id::text, '-', '')"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.assignment_states asg "
    "                WHERE asg.tenant_id = %(t)s "
    "                  AND asg.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(asg.assignment_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'assignment_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'assignment_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'assignment') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'assignment' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS sasg(val) "
    "                          WHERE " + _sql_uuid32("sasg.val")
    + " = pg_catalog.replace(asg.assignment_id::text, '-', '')"
    "                      )"
    "                  )"
    "            ) "
    "            OR EXISTS ("
    "                SELECT 1 "
    "                FROM spine.emergency_handoffs eh "
    "                WHERE eh.tenant_id = %(t)s "
    "                  AND eh.card_id = c.card_id "
    "                  AND ("
    "                      pg_catalog.replace(eh.episode_id::text, '-', '') = ANY (ARRAY["
    + _sql_uuid32("q.staging_row->>'episode_id'") + ", "
    + _sql_uuid32("q.staging_row->'payload'->>'episode_id'")
    + "]) "
    "                      OR EXISTS ("
    "                          SELECT 1 "
    "                          FROM pg_catalog.jsonb_array_elements_text("
    "                              CASE WHEN pg_catalog.jsonb_typeof(q.staging_row->'payload'->'subjects'->'episode') = 'array' "
    "                                   THEN q.staging_row->'payload'->'subjects'->'episode' "
    "                                   ELSE '[]'::jsonb END"
    "                          ) AS seh(val) "
    "                          WHERE " + _sql_uuid32("seh.val")
    + " = pg_catalog.replace(eh.episode_id::text, '-', '')"
    "                      )"
    "                  )"
    "            )"
    "        )"
    "  ) "
    "ORDER BY q.created_at DESC, q.quarantine_id"
)


class QuarantinedRow(BaseModel):
    """One thing the machine destroyed, as an operator may see it.

    `extra="forbid"` — this crosses the API boundary, and a field that
    arrives without passing through this docstring is a claim nobody read.
    On this model that is load-bearing twice over: the fields NOT here are
    the person's words and the person's contact, and `forbid` is what makes
    their absence a contract rather than an omission.
    """

    model_config = ConfigDict(extra="forbid")

    #: WHAT THE RE-ADMIT ACT IS PERFORMED AGAINST. 0002's primary key.
    quarantine_id: str
    #: THE REASON THE MACHINE RECORDED, VERBATIM AND IN ITS OWN VOICE —
    #: `queue row names no usable source_channel`, `undrainable
    #: intake_overflow row: <Type>`, `unfoldable staging row: <Type>`, and
    #: (the F5 cure, 2026-08-15) `human-act literal without its human:
    #: <literal>` and `_actor is not {type, ref}: <literal>` — the two
    #: shapes the fold CHOOSES rather than catches. It is
    #: NOT re-worded here, because the whole point of the P1 was that this
    #: sentence can be FALSE about the payload it filed, and an operator can
    #: only catch that by reading what the machine actually claimed.
    reason: str
    #: WHEN THE MACHINE DESTROYED IT — `created_at`. Read the module
    #: docstring: this is NOT when the person reported, and the enqueue
    #: moment is not in the record at all.
    quarantined_at: datetime

    #: WHICH WRITER, from the row's own marker: `spine.intake_overflow` for
    #: the two intake writers, `None` for the fold's unfoldable staged event.
    source: str | None
    #: WHETHER THE RE-ADMIT ACT WILL TAKE THIS ROW. Derived, never a taste:
    #: only a report-shaped row can go back through intake, and a surface
    #: that offered the act on a row the act refuses would be teasing a
    #: recovery that cannot happen. An unfoldable EVENT is visible here —
    #: it is equally invisible in the repo today and equally a human's
    #: problem — but it is not a report and re-admitting it would fabricate
    #: one.
    readmittable: bool

    #: WHAT THE PAYLOAD CLAIMS ABOUT ITSELF — claims, never facts, and the
    #: word is chosen: the P1 happened precisely because a payload's claimed
    #: channel and the column derived from it disagreed. `None` when the
    #: payload does not carry the key (every field of a fold-shaped row).
    claimed_channel: str | None
    claimed_tier: str | None
    #: THE LANE, RECOMPUTED — `damper.priority_of` under TODAY's lexicon, the
    #: same function the arrival path computes with. The lane the row carried
    #: when it was queued is NOT in the record (both writers drop the queue
    #: row's `priority` column), so this is a fresh derivation and is named
    #: as one. That is also the SAFE direction: the tripwire lexicon only
    #: ever grows, so a report the old lexicon missed reads as the emergency
    #: it is — the same floor-upward rule `intake_report` applies at landing.
    #: `tripwire_lexicon` here is the loudest fact on this surface: an
    #: emergency-lane report was destroyed.
    claimed_lane: str | None


class OpenQuarantine(BaseModel):
    """Everything this campus destroyed and has not reconciled. An EMPTY
    list is not a miss and never a 404 — it is §7.1's best state, the calm
    page that says the machine has destroyed nothing. The distinction
    between empty-because-empty and empty-because-the-read-failed is the
    surface's to keep honest, and it is the sharpest such distinction in the
    product: a false calm here says "nothing was lost"."""

    model_config = ConfigDict(extra="forbid")

    quarantined: list[QuarantinedRow]


def read_quarantine(conn, *, tenant_id: str,
                    operator_ref: str | None = None) -> OpenQuarantine:
    """The OPEN quarantine rows for this campus, newest first.

    Read-only; opens no transaction. Returns every row with
    `reconciled_at IS NULL` that is not withheld from the reading seat by
    W6-3 `implicated_refs` existence-scoping (#2108) — a reconciled row has
    been dealt with by a named human and drops out, which is what makes this
    the live work rather than a history. Never raises `LookupError`: this is a
    seat-scoped read like `read_escalations`, and its empty answer is a
    truthful calm, not a missing record.

    When `operator_ref` is supplied it must be non-blank (a blank string
    raises `ValueError` rather than silently bypassing W6-3). When omitted,
    the session's `app.reader_seat` GUC is consulted so seat-scoped database
    sessions remain shielded.

    **AND "EVERY ROW" MEANS EVERY ROW — THERE IS NO `LIMIT`, SAID HERE
    RATHER THAN LEFT TO BE DISCOVERED (the re-door's quarantine F-9,
    2026-08-21).** The neighbour one module over does the opposite and
    writes its reason down: `console/queue.py` pages on a KEYSET cursor and
    carries `count(*) OVER ()` so that *"a queue that silently drops rows"*
    cannot tell an operator a smaller truth than it has. This read and
    `read_escalations` both take the whole open set instead, and that is a
    decision with a cost — the set IS the live dead-letter backlog, so a bug
    destroying thousands of reports produces a response carrying thousands
    of rows, and the hour this surface matters most is the hour it is
    largest. Paginating it is not a limb: it needs the pre-limit total, a
    cursor on this ORDER BY's own key, and a surface that renders both,
    or the operator is shown less than was destroyed and cannot tell —
    which is the very defect the neighbour's comment names. **Docketed as
    design, for this read and its escalations sibling together.**
    """
    if operator_ref is not None and not has_visible_character(operator_ref):
        raise ValueError(
            "operator_ref must name a seat when supplied — a blank "
            "operator_ref cannot bypass W6-3 existence-scoping")
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW.
        # ~~"the table is FORCE-RLS; with `app.tenant_id` unset RLS returns
        # EMPTY"~~ — RETIRED 2026-08-21 (the re-door's quarantine F-2): the
        # app connects as `postgres` (rolsuper/rolbypassrls) and RLS does not
        # bind on this path, so that silent zero is not this path's failure
        # mode. What IS: nothing below refuses a tenant this SESSION may not
        # see, and "nothing was destroyed" said about the wrong campus — on
        # the surface built because something WAS destroyed — is the same lie
        # by another route. Refuse loudly, naming the GUC.
        assert_session_tenant(cur, tenant_id)
        seat = operator_ref if operator_ref is not None else None
        if seat is None:
            cur.execute("SELECT pg_catalog.current_setting('app.reader_seat', true)")
            guc_row = cur.fetchone()
            guc_seat = guc_row[0] if guc_row else None
            if isinstance(guc_seat, str) and has_visible_character(guc_seat):
                seat = guc_seat
        seat_refs = (
            resolve_operator_refs(cur, tenant_id=tenant_id, operator_ref=seat)
            if seat is not None else []
        )
        cur.execute(
            _OPEN,
            {"t": tenant_id,
             "seat_refs": seat_refs,
             "seat_uuid_hex": uuid_hex_refs(seat_refs)},
        )
        rows = cur.fetchall()
    return OpenQuarantine(quarantined=[
        _row(quarantine_id, reason, created_at, staging_row)
        for (quarantine_id, reason, created_at, staging_row) in rows])


def _row(quarantine_id, reason, created_at, staging_row) -> QuarantinedRow:
    """One row, derived from the record and inventing nothing.

    Every arm tolerates a shape it does not recognise rather than raising:
    a row this function could not parse is a row an operator would never
    see, and hiding a destroyed report because its envelope surprised us is
    this surface's one unforgivable failure. Unknown shape ⇒ the claims read
    `None` and `readmittable` is false, which is the honest answer — the
    reason and the clock still surface, and those are the two facts that
    prove something was destroyed at all.
    """
    row = staging_row if isinstance(staging_row, dict) else {}
    payload = row.get("payload")
    if not isinstance(payload, dict):
        payload = {}
    text = payload.get("content_text")
    channel = payload.get("source_channel")
    if not isinstance(channel, str):
        channel = None
    return QuarantinedRow(
        quarantine_id=str(quarantine_id),
        reason=reason,
        quarantined_at=created_at,
        source=row.get("source") if isinstance(row.get("source"), str)
        else None,
        readmittable=row.get("source") == INTAKE_SOURCE,
        claimed_channel=channel,
        claimed_tier=payload.get("verification_tier")
        if isinstance(payload.get("verification_tier"), str) else None,
        # THE WORDS ARE READ AND NOT RETURNED. `priority_of` is the arrival
        # path's own function (one home — `damper.headroom`'s lesson), and
        # its answer is the only thing that leaves this line. It is asked
        # with the CLAIMED channel (ruling 127: a texted reserved word is
        # the emergency lane on a text only).
        claimed_lane=priority_of(text, source_channel=channel)
        if isinstance(text, str) and text else None,
    )
