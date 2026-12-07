"""Zero-DB witnesses for #1522: record-request pages batch to one page per beat.

Every test drives the public entry point `packages.spine.paging.sweep_pages`
against an in-memory transactional store with an explicit injected clock (never
wall clock) and real `record_requests.page_subject` commitments, real
`record_requests.anyone_can_read` -> `roles.holders`, and real
`tenancy.assert_session_tenant`.

Failure modes killed (kill table):
  K1  closed flood releases 30 marked requests -> 30 pages on one beat instead
      of 1;
  K2  repeat beat after a batch page emits another page for the remaining
      already-due requests;
  K3  no active shield seat with 10 waiting requests + 5 newly filed -> 10
      pages then 5 pages instead of <=1 per beat;
  K4  no active shield seat misses interim (`proofing_needed`) requests or pages
      final-answered requests;
  K5  mixed open flood + legitimate escalated requests either drops one kind or
      leaks open-flood marked requests into `record_request_unanswered`;
  K6  a flood-marked request that escalated BEFORE its flood closed is missed
      when the flood later closes (`GREATEST(escalated_at, flood_closed_at)`);
  K7  a genuine request escalating AFTER a flood batch page is starved;
  K8  a raced representative (answered between arm read and `_page` lock) gets
      paged, or prevents the remaining due request from being paged;
  K9  batching on campus T1 suppresses a due batch on campus T2, or a wrong
      session tenant is silently read instead of refused;
  K10 a single due request loses its exact `page_subject` / payload contract,
      or a page payload leaks a request id, 8-hex ref, or salt;
  K11 (P0 #1) regime switch active -> no_shield_seat starves pre-existing
      interim (`proofing_needed`) and waiting requests whose timestamps
      predate an earlier after-hours `escalated` page;
  K12 (P0 #2) MVCC delayed-commit (`created_at < sent_at`) or equal-timestamp
      (`due_at == sent_at`) requests committing after beat 1's snapshot are
      permanently silenced on beat 2+;
  K13 (P1 #3) top-to-bottom console triage answering `R_N` down to `R_2`
      collapses batch coverage and re-pages on every beat.

Every campus id, handle, and request here is fictional.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import paging  # noqa: E402
from packages.spine.record_requests import (  # noqa: E402
    FLOOD_KIND, UNANSWERED_KIND as RECORD_KIND, page_subject, ref)

T1 = "00000000-0000-4000-8000-0000000a1522"
T2 = "00000000-0000-4000-8000-0000000b1522"
ONCALL_T1 = "oncall-lead-t1"
ONCALL_T2 = "oncall-lead-t2"
OFFICER = "shield-officer"
BACKUP = "shield-backup"

T0 = datetime(2026, 12, 7, 18, 0, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda now: "after_hours"        # noqa: E731
BUSINESS_HOURS = lambda now: "business_hours"  # noqa: E731


class FakeClock:
    """Explicit database clock; advances only when a test advances it."""

    def __init__(self, start: datetime = T0):
        self.current = start

    def advance(self, seconds: int = 1) -> datetime:
        self.current += timedelta(seconds=seconds)
        return self.current


@dataclass
class RequestRow:
    tenant_id: str
    request_id: str
    created_at: datetime
    seal_salt: bytes | None
    escalated_at: datetime | None = None
    interim_class: str | None = None
    interim_at: datetime | None = None
    final_class: str | None = None
    flood_of: str | None = None
    flood_opens: bool = False
    flood_closed_at: datetime | None = None


@dataclass
class PageRow:
    page_id: str
    tenant_id: str
    subject_kind: str
    subject_id: str
    card_id: str | None
    contact_ref: str
    channel: str
    sent_at: datetime
    ack_deadline: datetime
    acked_at: datetime | None = None
    stale_sealed_at: datetime | None = None


@dataclass
class FakeStore:
    """In-memory tenant-scoped store supporting `paging.sweep_pages` SQL."""

    clock: FakeClock = field(default_factory=FakeClock)
    ack_minutes: int = 30
    contacts: dict[str, tuple[str, str]] = field(default_factory=dict)
    # tenant_id -> {handle: {"active": bool, "roles": set[str]}}
    operators: dict[str, dict[str, dict]] = field(default_factory=dict)
    requests: list[RequestRow] = field(default_factory=list)
    pages: list[PageRow] = field(default_factory=list)
    # (tenant_id, request_id, regime) -> covered_at
    coverage: dict[tuple[str, str, str], datetime] = field(
        default_factory=dict)
    advisory_locks: list[tuple[str, str]] = field(default_factory=list)
    staged: list[tuple[str, str | None, str, dict]] = field(
        default_factory=list)
    # Optional hook fired right before `_page`'s `FOR SHARE` check
    on_for_share: object = None
    # Optional hook fired right before `_page` checks coverage under lock
    on_lock_acquired: object = None

    def set_campus(self, tenant_id: str, contact_ref: str, *,
                   officer_active: bool = True,
                   backup_active: bool = True) -> None:
        self.contacts[tenant_id] = (contact_ref, "seam")
        self.operators[tenant_id] = {
            OFFICER: {"active": officer_active, "roles": {"shield_officer"}},
            BACKUP: {"active": backup_active, "roles": {"shield_backup"}},
        }

    def set_seat_active(self, tenant_id: str, handle: str,
                        active: bool) -> None:
        self.operators[tenant_id][handle]["active"] = active

    def add_request(self, tenant_id: str, *,
                    created_at: datetime | None = None,
                    escalated_at: datetime | None = None,
                    interim_class: str | None = None,
                    interim_at: datetime | None = None,
                    final_class: str | None = None,
                    flood_of: str | None = None,
                    flood_opens: bool = False,
                    flood_closed_at: datetime | None = None,
                    salt_seed: int | None = None,
                    scrubbed: bool = False) -> RequestRow:
        rid = str(uuid.uuid4())
        ts = created_at if created_at is not None else self.clock.advance(1)
        if scrubbed:
            salt = None
        else:
            b = (salt_seed if salt_seed is not None
                 else len(self.requests) + 1) % 256
            salt = bytes([b]) * 31 + bytes([((len(self.requests) + 1) >> 8)
                                            % 256])
        row = RequestRow(
            tenant_id=tenant_id, request_id=rid, created_at=ts,
            seal_salt=salt, escalated_at=escalated_at,
            interim_class=interim_class, interim_at=interim_at,
            final_class=final_class,
            flood_of=rid if flood_opens else flood_of,
            flood_opens=flood_opens, flood_closed_at=flood_closed_at)
        self.requests.append(row)
        return row

    def request_by_id(self, tenant_id: str,
                      request_id: str) -> RequestRow | None:
        for r in self.requests:
            if r.tenant_id == tenant_id and r.request_id == request_id:
                return r
        return None

    def record_pages(self, tenant_id: str,
                     kind: str | None = None) -> list[PageRow]:
        kinds = (kind,) if kind is not None else (RECORD_KIND, FLOOD_KIND)
        return [p for p in self.pages
                if p.tenant_id == tenant_id and p.subject_kind in kinds]


class _FakeCursor:
    def __init__(self, store: FakeStore, session_tenant: str | None):
        self.store = store
        self.session_tenant = session_tenant
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._rows = []

        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return

        if "FROM spine.send_policy" in norm and "oncall_page_ack" in norm:
            self._rows = [({"minutes": self.store.ack_minutes},)]
            return

        if "FROM spine.pages" in norm and "stale_sealed_at IS NULL" in norm:
            self._rows = []
            return

        if "FROM spine.oncall_contacts" in norm:
            (tid,) = params
            contact = self.store.contacts.get(tid)
            self._rows = [contact] if contact is not None else []
            return

        if "FROM spine.restore_reach_tasks" in norm:
            self._rows = []
            return

        if "FROM spine.operator_roles" in norm:
            tid = params["t"]
            role = params["r"]
            ops = self.store.operators.get(tid, {})
            handles = sorted(
                h for h, info in ops.items()
                if info["active"] and role in info["roles"])
            self._rows = [(h,) for h in handles]
            return

        if "FROM spine.escalation_tasks" in norm:
            self._rows = []
            return

        if "FROM spine.appeal_clocks" in norm:
            self._rows = []
            return

        if "FROM spine.staging_quarantine" in norm:
            self._rows = []
            return

        # Campus+regime advisory lock inside `_page`
        if "pg_advisory_xact_lock(" in norm:
            tid, regime = params
            self.store.advisory_locks.append((tid, regime))
            if self.store.on_lock_acquired is not None:
                self.store.on_lock_acquired(tid, regime)
            self._rows = [(None,)]
            return

        # Coverage table reads inside `_page` / `_record_arms`
        if "FROM spine.record_request_page_coverage" in norm:
            if "request_id = ANY(" in norm:
                tid, regime, rids = params
                want = set(rids)
                self._rows = [
                    (rid,) for (t, rid, reg) in self.store.coverage
                    if t == tid and reg == regime and rid in want]
                return
            if "request_id = %s" in norm:
                tid, rid, regime = params
                self._rows = (
                    [(1,)] if (tid, rid, regime) in self.store.coverage
                    else [])
                return

        # Coverage table append-only INSERT inside `_page`
        if norm.startswith("INSERT INTO spine.record_request_page_coverage"):
            tid, rids, regime = params
            now_ts = self.store.clock.current
            for rid in rids:
                if self.store.request_by_id(tid, rid) is None:
                    raise AssertionError(
                        f"FK violation: missing request_id {rid} on {tid}")
                self.store.coverage.setdefault((tid, rid, regime), now_ts)
            return

        # `_page` FOR SHARE re-check for record requests / floods
        if ("SELECT 1 FROM spine.record_requests" in norm
                and "FOR SHARE" in norm):
            tid, rid, is_flood, interim_too = params
            if self.store.on_for_share is not None:
                self.store.on_for_share(tid, rid, is_flood, interim_too)
            row = self.store.request_by_id(tid, rid)
            if row is None:
                return
            if is_flood:
                ok = row.flood_closed_at is None
            else:
                ok = (row.final_class is None
                      and (interim_too or row.interim_class is None))
            if ok:
                self._rows = [(1,)]
            return

        # `_record_arms` read of due record requests / open floods
        if ("FROM spine.record_requests r" in norm
                and "r.seal_salt IS NOT NULL" in norm):
            is_flood_q = "r.flood_opens AND r.flood_closed_at IS NULL" in norm
            if is_flood_q:
                (tid,) = params
                matched = [
                    r for r in self.store.requests
                    if r.tenant_id == tid and r.seal_salt is not None
                    and r.flood_opens and r.flood_closed_at is None]
                matched.sort(key=lambda r: (
                    r.escalated_at or datetime.max.replace(tzinfo=timezone.utc),
                    r.created_at, r.request_id))
                self._rows = [(r.request_id, r.seal_salt) for r in matched]
                return

            uses_coverage = "spine.record_request_page_coverage" in norm
            if uses_coverage:
                tid, regime = params
            else:
                (tid,) = params
                regime = None
            by_id = {r.request_id: r for r in self.store.requests
                     if r.tenant_id == tid}
            no_seat_q = "r.escalated_at IS NOT NULL" not in norm
            has_due_at = "GREATEST(" in norm
            matched = []
            for r in self.store.requests:
                if r.tenant_id != tid or r.seal_salt is None:
                    continue
                if no_seat_q:
                    if r.final_class is not None:
                        continue
                else:
                    if (r.escalated_at is None or r.final_class is not None
                            or r.interim_class is not None):
                        continue
                opener = by_id.get(r.flood_of) if r.flood_of else None
                if opener is not None and opener.flood_closed_at is None:
                    continue
                if (uses_coverage
                        and (tid, r.request_id, regime) in self.store.coverage):
                    continue
                if no_seat_q:
                    candidates = [r.created_at]
                    if r.escalated_at is not None:
                        candidates.append(r.escalated_at)
                    if r.interim_at is not None:
                        candidates.append(r.interim_at)
                    if opener is not None and opener.flood_closed_at is not None:
                        candidates.append(opener.flood_closed_at)
                    due_at = max(candidates)
                else:
                    candidates = [r.escalated_at]
                    if opener is not None and opener.flood_closed_at is not None:
                        candidates.append(opener.flood_closed_at)
                    due_at = max(candidates)
                matched.append((r, due_at))

            if has_due_at:
                matched.sort(
                    key=lambda item: (item[1], item[0].created_at,
                                      item[0].request_id),
                    reverse=True)
                self._rows = [(r.request_id, r.seal_salt, due_at)
                              for r, due_at in matched]
            elif uses_coverage:
                matched.sort(
                    key=lambda item: (item[0].created_at, item[0].request_id),
                    reverse=True)
                self._rows = [(r.request_id, r.seal_salt)
                              for r, _due_at in matched]
            else:
                matched.sort(key=lambda item: (
                    item[0].escalated_at
                    or datetime.max.replace(tzinfo=timezone.utc),
                    item[0].created_at, item[0].request_id))
                self._rows = [(r.request_id, r.seal_salt)
                              for r, _due_at in matched]
            return

        # `_record_arms` read of existing pages for candidate subjects
        if ("FROM spine.pages" in norm
                and "subject_id = ANY(" in norm):
            tid, kind, subjects = params
            want = set(subjects)
            with_sent = "sent_at" in norm
            self._rows = [
                (p.subject_id, p.sent_at) if with_sent else (p.subject_id,)
                for p in self.store.pages
                if p.tenant_id == tid and p.subject_kind == kind
                and p.subject_id in want]
            return

        # `_record_arms` concurrent-conflict check on spine.pages
        if ("SELECT 1 FROM spine.pages" in norm
                and "AND subject_id = %s" in norm):
            tid, kind, subject_id = params
            exists = any(
                p.tenant_id == tid and p.subject_kind == kind
                and p.subject_id == subject_id
                for p in self.store.pages)
            self._rows = [(1,)] if exists else []
            return

        # `_page` INSERT INTO spine.pages
        if norm.startswith("INSERT INTO spine.pages"):
            (tid, kind, subject_id, card_id, contact_ref, channel,
             ack_minutes) = params
            for p in self.store.pages:
                if (p.tenant_id == tid and p.subject_kind == kind
                        and p.subject_id == subject_id):
                    self._rows = []
                    return
            sent_at = self.store.clock.advance(1)
            deadline = sent_at + timedelta(minutes=ack_minutes)
            page_id = str(uuid.uuid4())
            self.store.pages.append(PageRow(
                page_id=page_id, tenant_id=tid, subject_kind=kind,
                subject_id=subject_id, card_id=card_id,
                contact_ref=contact_ref, channel=channel, sent_at=sent_at,
                ack_deadline=deadline))
            self._rows = [(page_id, deadline)]
            return

        # `_page` INSERT INTO spine.event_staging
        if norm.startswith("INSERT INTO spine.event_staging"):
            tid, card_id, literal, payload_json = params
            self.store.staged.append(
                (tid, card_id, literal, json.loads(payload_json)))
            return

        raise AssertionError(f"unexpected SQL in fake store: {norm}")


class _FakeConn:
    def __init__(self, store: FakeStore, session_tenant: str | None):
        self.store = store
        self.session_tenant = session_tenant

    def cursor(self):
        return _FakeCursor(self.store, self.session_tenant)

    @contextlib.contextmanager
    def transaction(self):
        yield


class RecordRequestBatchPagesTest(unittest.TestCase):
    """Zero-DB proofs for #1522 record-request one-page-per-beat batching."""

    def setUp(self):
        self.store = FakeStore()
        self.store.set_campus(T1, ONCALL_T1)
        self.store.set_campus(T2, ONCALL_T2)
        self.conn1 = _FakeConn(self.store, T1)
        self.conn2 = _FakeConn(self.store, T2)

    def _sweep(self, conn=None, tenant_id=T1, window_at=AFTER_HOURS):
        conn = conn if conn is not None else self.conn1
        return paging.sweep_pages(
            conn, tenant_id=tenant_id, window_at=window_at,
            now=self.store.clock.current)

    def _assert_no_secret_leak(self, tenant_id: str):
        """No staged page.sent payload ever carries a request id, 8-hex ref,
        or salt."""
        blob = json.dumps([p for t, _c, lit, p in self.store.staged
                           if t == tenant_id and lit == "page.sent"])
        for r in self.store.requests:
            if r.tenant_id != tenant_id:
                continue
            self.assertNotIn(r.request_id, blob)
            self.assertNotIn(uuid.UUID(r.request_id).hex, blob)
            self.assertNotIn(ref(r.request_id), blob)
            if r.seal_salt:
                self.assertNotIn(r.seal_salt.hex(), blob)

    # ── K1 & K2: closed flood pages once on a beat, zero on repeat beat ────
    def test_closed_flood_marked_requests_page_once_on_a_beat_and_zero_on_repeat_beat(self):  # noqa: E501
        """R2-2 (#1522): thirty marked requests whose flood closed without the
        bulk answer escalate together; after hours the on-call is paged ONCE
        (not thirty times), carrying batch_count=30 and zero leaks, and a
        repeat beat sends ZERO duplicate pages."""
        opener = self.store.add_request(T1, flood_opens=True)
        marked = [
            self.store.add_request(T1, flood_of=opener.request_id)
            for _ in range(30)]
        opener.flood_closed_at = self.store.clock.advance(5)
        for r in marked:
            r.escalated_at = self.store.clock.advance(1)

        out1 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out1["pages_sent"], 1,
                         f"closed flood paged {out1['pages_sent']} times")
        pages1 = self.store.record_pages(T1)
        self.assertEqual(len(pages1), 1)
        self.assertEqual(pages1[0].subject_kind, RECORD_KIND)

        staged = [p for t, _c, lit, p in self.store.staged
                  if t == T1 and lit == "page.sent"]
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["batch_count"], 30)
        self.assertEqual(staged[0]["scope"], "system")
        self._assert_no_secret_leak(T1)

        # Repeat beat with nothing new: zero duplicate pages.
        self.store.clock.advance(30)
        out2 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out2["pages_sent"], 0,
                         f"repeat beat sent {out2['pages_sent']} duplicate "
                         "pages")
        self.assertEqual(len(self.store.record_pages(T1)), 1)

    # ── K3: no shield seat pages once per beat (10 waiting, then 5 more) ───
    def test_no_shield_seat_pages_once_on_first_beat_and_at_most_once_when_more_arrive(self):  # noqa: E501
        """R2-3 (#1522): ten questions wait when the last shield seat leaves
        -> 1 page on beat 1 (zero on repeat beat); five more questions arrive
        -> 1 page on beat 2 (zero on repeat beat), all in business hours."""
        for _ in range(10):
            self.store.add_request(T1)
        self.store.set_seat_active(T1, OFFICER, False)
        self.store.set_seat_active(T1, BACKUP, False)

        out1 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out1["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1)), 1)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 10)

        # Repeat beat before new questions arrive: zero duplicate pages.
        self.store.clock.advance(30)
        out1_repeat = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out1_repeat["pages_sent"], 0)
        self.assertEqual(len(self.store.record_pages(T1)), 1)

        # Five more questions filed with no shield seat: at most one new page.
        for _ in range(5):
            self.store.add_request(T1)
        out2 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out2["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1)), 2)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 5)

        # Repeat beat after second wave: zero duplicate pages.
        self.store.clock.advance(30)
        out3 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out3["pages_sent"], 0)
        self.assertEqual(len(self.store.record_pages(T1)), 2)
        self._assert_no_secret_leak(T1)

    # ── K4: no shield seat includes interim and excludes final answers ─────
    def test_no_shield_seat_includes_interim_requests_and_skips_final_answers(self):  # noqa: E501
        """R2-1 preservation with batching: interim (`proofing_needed`) and
        waiting requests batch into one page; final-answered requests never
        trigger a page."""
        r_wait = self.store.add_request(T1)
        r_int1 = self.store.add_request(
            T1, interim_class="proofing_needed",
            interim_at=self.store.clock.advance(1))
        r_int2 = self.store.add_request(
            T1, interim_class="proofing_needed",
            interim_at=self.store.clock.advance(1))
        self.store.add_request(T1, final_class="not_proved")
        self.store.add_request(T1, final_class="answered_after_proof")
        self.store.set_seat_active(T1, OFFICER, False)
        self.store.set_seat_active(T1, BACKUP, False)

        out = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out["pages_sent"], 1)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 3)
        expected_subj = page_subject(r_int2.seal_salt, T1, RECORD_KIND,
                                     r_int2.request_id)
        self.assertEqual(self.store.record_pages(T1)[0].subject_id,
                         expected_subj)
        # Silence repeat beat; ensure waiting and first interim do not re-page.
        self.assertNotEqual(r_wait.request_id, r_int1.request_id)
        self.store.clock.advance(30)
        self.assertEqual(self._sweep(window_at=BUSINESS_HOURS)["pages_sent"],
                         0)

    # ── K5 & K6: mixed open flood + legitimate, then close releases batch ──
    def test_mixed_open_flood_and_legitimate_requests_then_close_releases_batch(self):  # noqa: E501
        """An open flood pages once (`record_request_flood`) while legitimate
        non-flood escalated requests batch once (`record_request_unanswered`).
        When the flood later closes without bulk answer, marked requests that
        had ALREADY escalated before beat 1 become newly due via
        `flood_closed_at` and batch into one new page."""
        legit1 = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        legit2 = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        opener = self.store.add_request(T1, flood_opens=True)
        marked = [
            self.store.add_request(
                T1, flood_of=opener.request_id,
                escalated_at=self.store.clock.advance(1))
            for _ in range(10)]

        out1 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out1["pages_sent"], 2)
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 1)
        self.assertEqual(len(self.store.record_pages(T1, FLOOD_KIND)), 1)
        rec_payload = [
            p for t, _c, lit, p in self.store.staged
            if t == T1 and lit == "page.sent"
            and p["subject_kind"] == RECORD_KIND][0]
        self.assertEqual(rec_payload["batch_count"], 2)
        self.assertEqual(
            self.store.record_pages(T1, RECORD_KIND)[0].subject_id,
            page_subject(legit2.seal_salt, T1, RECORD_KIND, legit2.request_id))
        self.assertNotEqual(legit1.request_id, legit2.request_id)

        # Repeat beat while flood is still open: zero new pages.
        self.store.clock.advance(30)
        self.assertEqual(self._sweep(window_at=AFTER_HOURS)["pages_sent"], 0)

        # Close flood without bulk answer; marked requests escalated BEFORE
        # beat 1, so only `flood_closed_at` postdates beat 1's page.
        opener.flood_closed_at = self.store.clock.advance(10)
        out3 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out3["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 2)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], len(marked))

        # Repeat beat after flood close: zero duplicate pages.
        self.store.clock.advance(30)
        self.assertEqual(self._sweep(window_at=AFTER_HOURS)["pages_sent"], 0)

    # ── K7: newly escalated genuine request after flood batch is not starved
    def test_newly_escalated_legitimate_request_after_flood_batch_is_never_starved(self):  # noqa: E501
        opener = self.store.add_request(T1, flood_opens=True)
        marked = [
            self.store.add_request(T1, flood_of=opener.request_id)
            for _ in range(15)]
        opener.flood_closed_at = self.store.clock.advance(5)
        for r in marked:
            r.escalated_at = self.store.clock.advance(1)
        self.assertEqual(self._sweep(window_at=AFTER_HOURS)["pages_sent"], 1)

        # Later, a genuine request escalates -> must get its own page.
        self.store.clock.advance(60)
        genuine = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        out2 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out2["pages_sent"], 1)
        latest_page = self.store.record_pages(T1, RECORD_KIND)[-1]
        self.assertEqual(
            latest_page.subject_id,
            page_subject(genuine.seal_salt, T1, RECORD_KIND,
                         genuine.request_id))
        self.assertNotIn("batch_count", self.store.staged[-1][3])

        self.store.clock.advance(30)
        self.assertEqual(self._sweep(window_at=AFTER_HOURS)["pages_sent"], 0)

    # ── K8: raced representative falls through; concurrent worker stops ────
    def test_raced_representative_falls_through_and_never_pages_answered(self):
        oldest = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        middle = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        newest = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        checked = []

        def answer_newest(tid, rid, _is_flood, _interim_too):
            checked.append(rid)
            if rid == newest.request_id:
                newest.final_class = "not_proved"

        self.store.on_for_share = answer_newest
        out = self._sweep(window_at=AFTER_HOURS)
        # Newest is tried first, answered mid-race, falls through to middle,
        # and oldest is never tried (1 page total, batch_count=2).
        self.assertEqual(checked, [newest.request_id, middle.request_id])
        self.assertEqual(out["pages_sent"], 1)
        pages = self.store.record_pages(T1, RECORD_KIND)
        self.assertEqual(len(pages), 1)
        self.assertEqual(
            pages[0].subject_id,
            page_subject(middle.seal_salt, T1, RECORD_KIND, middle.request_id))
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 2)
        self.assertNotEqual(oldest.request_id, middle.request_id)

        # Single due request answered mid-race -> zero pages.
        self.store.clock.advance(30)
        solo = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        self.store.on_for_share = (
            lambda _t, rid, _f, _i: setattr(solo, "final_class", "not_proved")
            if rid == solo.request_id else None)
        self.assertEqual(self._sweep(window_at=AFTER_HOURS)["pages_sent"], 0)
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 1)

        # Concurrent worker races and inserts newest's page before our INSERT:
        # ON CONFLICT returns 0 and we stop without double-paging the rest.
        self.store.clock.advance(30)
        r_a = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        r_b = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        b_subj = page_subject(r_b.seal_salt, T1, RECORD_KIND, r_b.request_id)
        conflict_checked = []

        def other_worker_wins(tid, rid, _is_flood, _interim_too):
            conflict_checked.append(rid)
            if rid == r_b.request_id:
                sent_at = self.store.clock.advance(1)
                self.store.pages.append(PageRow(
                    page_id=str(uuid.uuid4()), tenant_id=tid,
                    subject_kind=RECORD_KIND, subject_id=b_subj, card_id=None,
                    contact_ref=ONCALL_T1, channel="seam", sent_at=sent_at,
                    ack_deadline=sent_at + timedelta(minutes=30)))

        self.store.on_for_share = other_worker_wins
        out_race = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out_race["pages_sent"], 0)
        self.assertEqual(conflict_checked, [r_b.request_id])
        self.assertNotIn(
            page_subject(r_a.seal_salt, T1, RECORD_KIND, r_a.request_id),
            {p.subject_id for p in self.store.record_pages(T1, RECORD_KIND)})

        # Concurrent worker covers the batch while we wait on the advisory
        # lock: under-lock recheck sees coverage and stops with 0 extra pages.
        self.store.clock.advance(30)
        r_c = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        r_d = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        lock_calls = []

        def other_worker_covers(tid, regime):
            lock_calls.append((tid, regime))
            now_ts = self.store.clock.current
            self.store.coverage[(tid, r_c.request_id, regime)] = now_ts
            self.store.coverage[(tid, r_d.request_id, regime)] = now_ts

        self.store.on_for_share = None
        self.store.on_lock_acquired = other_worker_covers
        out_cov_race = self._sweep(window_at=AFTER_HOURS)
        self.store.on_lock_acquired = None
        self.assertEqual(out_cov_race["pages_sent"], 0)
        self.assertEqual(lock_calls, [(T1, "escalated")])
        self.assertNotIn(
            page_subject(r_c.seal_salt, T1, RECORD_KIND, r_c.request_id),
            {p.subject_id for p in self.store.record_pages(T1, RECORD_KIND)})
        self.assertNotIn(
            page_subject(r_d.seal_salt, T1, RECORD_KIND, r_d.request_id),
            {p.subject_id for p in self.store.record_pages(T1, RECORD_KIND)})

    # ── K9: cross-tenant isolation and tenancy guard refusal ───────────────
    def test_cross_tenant_isolation_and_wrong_session_tenant_refusal(self):
        for _ in range(5):
            self.store.add_request(T1)
        for _ in range(3):
            self.store.add_request(T2)
        self.store.set_seat_active(T1, OFFICER, False)
        self.store.set_seat_active(T1, BACKUP, False)
        self.store.set_seat_active(T2, OFFICER, False)
        self.store.set_seat_active(T2, BACKUP, False)

        # Beat T1 first; its sent_at postdates T2's requests.
        self.store.clock.advance(10)
        out_t1 = self._sweep(self.conn1, T1, BUSINESS_HOURS)
        self.assertEqual(out_t1["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1)), 1)
        self.assertEqual(len(self.store.record_pages(T2)), 0)

        # Beat T2: T1's batch page must never suppress T2.
        out_t2 = self._sweep(self.conn2, T2, BUSINESS_HOURS)
        self.assertEqual(out_t2["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T2)), 1)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 3)

        # Repeat beat on T2: zero duplicate pages.
        self.store.clock.advance(30)
        self.assertEqual(
            self._sweep(self.conn2, T2, BUSINESS_HOURS)["pages_sent"], 0)

        # Wrong session tenant refuses loudly before reading any row.
        wrong_conn = _FakeConn(self.store, T1)
        with self.assertRaises(ValueError):
            self._sweep(wrong_conn, T2, AFTER_HOURS)

    # ── K10: single due request contract, window gate, scrubbed request ────
    def test_single_due_request_window_gate_and_scrubbed_request(self):
        solo = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1))
        self.store.add_request(
            T1, escalated_at=self.store.clock.advance(1), scrubbed=True)

        # Business hours with active shield seat: window gate holds, 0 pages.
        day = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(day.get("reason"), "window_open")
        self.assertEqual(day["pages_sent"], 0)

        # After hours: exactly 1 page for `solo`, exact commitment subject,
        # no `batch_count` key, scrubbed row skipped.
        night = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(night["pages_sent"], 1)
        [page] = self.store.record_pages(T1, RECORD_KIND)
        self.assertEqual(
            page.subject_id,
            page_subject(solo.seal_salt, T1, RECORD_KIND, solo.request_id))
        [payload] = [p for t, _c, lit, p in self.store.staged
                     if t == T1 and lit == "page.sent"]
        self.assertEqual(payload["kind"], RECORD_KIND)
        self.assertEqual(payload["scope"], "system")
        self.assertNotIn("batch_count", payload)
        self._assert_no_secret_leak(T1)

    # ── K11 (P0 #1): regime switch active -> no_shield_seat never starves ─
    def test_regime_switch_to_no_shield_seat_pages_preexisting_interim_and_waiting(self):  # noqa: E501
        """Attacker P0 #1: R_wait and R_interim (proofing_needed) exist BEFORE
        R_old is paged after hours while shield seats are active. Later both
        shield seats leave (regime switches from 'escalated' to
        'no_shield_seat'). Even though R_wait and R_interim predate R_old's
        sent_at, they have NO 'no_shield_seat' coverage and MUST be paged
        immediately (batched once), with zero duplicates on repeat beats."""
        r_wait = self.store.add_request(T1)
        r_interim = self.store.add_request(
            T1, interim_class="proofing_needed",
            interim_at=self.store.clock.advance(1))
        r_old = self.store.add_request(
            T1, escalated_at=self.store.clock.advance(5))

        # After-hours beat while shield seats are active pages R_old only.
        out_esc = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out_esc["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 1)
        old_sent_at = self.store.record_pages(T1, RECORD_KIND)[0].sent_at
        self.assertLess(r_wait.created_at, old_sent_at)
        self.assertLess(r_interim.interim_at, old_sent_at)
        self.assertEqual(
            self.store.record_pages(T1, RECORD_KIND)[0].subject_id,
            page_subject(r_old.seal_salt, T1, RECORD_KIND, r_old.request_id))

        # Both shield seats leave; R_old is still open alongside R_wait and
        # R_interim. Business-hours beat MUST page R_wait + R_interim once!
        self.store.set_seat_active(T1, OFFICER, False)
        self.store.set_seat_active(T1, BACKUP, False)
        out_no_seat = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(
            out_no_seat["pages_sent"], 1,
            "pre-existing interim + waiting requests were starved after "
            "regime switch to no_shield_seat")
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 2)
        self.assertEqual(self.store.staged[-1][3]["batch_count"], 2)

        # Repeat beat in no_shield_seat regime: zero duplicate pages.
        self.store.clock.advance(30)
        self.assertEqual(
            self._sweep(window_at=BUSINESS_HOURS)["pages_sent"], 0)
        self._assert_no_secret_leak(T1)

    # ── K12 (P0 #2): MVCC delayed commit & equal-timestamp never starved ───
    def test_mvcc_delayed_commit_and_equal_timestamp_requests_are_paged_on_next_beat(self):  # noqa: E501
        """Attacker P0 #2:
        (a) A filing tx starts at t_early BEFORE beat 1's sent_at, is unseen by
            beat 1's snapshot, and commits after beat 1 finishes. Beat 2 MUST
            page it because it has no coverage row.
        (b) A request whose due timestamp equals beat 1's exact sent_at (and
            committed after beat 1's snapshot) MUST also be paged on beat 2."""
        self.store.set_seat_active(T1, OFFICER, False)
        self.store.set_seat_active(T1, BACKUP, False)

        # Capture a pre-beat timestamp for the delayed-commit transaction.
        t_early = self.store.clock.advance(1)
        for _ in range(3):
            self.store.add_request(T1)

        out1 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(out1["pages_sent"], 1)
        beat1_sent_at = self.store.record_pages(T1, RECORD_KIND)[0].sent_at
        self.assertLess(t_early, beat1_sent_at)

        # (a) Delayed-commit request finally becomes visible with created_at <
        # beat1_sent_at.
        r_delayed = self.store.add_request(T1, created_at=t_early)
        out2 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(
            out2["pages_sent"], 1,
            "MVCC delayed-commit request (created_at < sent_at) was "
            "permanently starved on beat 2")
        self.assertEqual(
            self.store.record_pages(T1, RECORD_KIND)[-1].subject_id,
            page_subject(r_delayed.seal_salt, T1, RECORD_KIND,
                         r_delayed.request_id))

        # (b) Equal-timestamp request committing after beat 2's snapshot with
        # created_at == beat2_sent_at.
        beat2_sent_at = self.store.record_pages(T1, RECORD_KIND)[-1].sent_at
        r_equal = self.store.add_request(T1, created_at=beat2_sent_at)
        out3 = self._sweep(window_at=BUSINESS_HOURS)
        self.assertEqual(
            out3["pages_sent"], 1,
            "equal-timestamp request (created_at == sent_at) was permanently "
            "starved on beat 3")
        self.assertEqual(
            self.store.record_pages(T1, RECORD_KIND)[-1].subject_id,
            page_subject(r_equal.seal_salt, T1, RECORD_KIND,
                         r_equal.request_id))

        # Repeat beat with nothing new: zero duplicate pages.
        self.store.clock.advance(30)
        self.assertEqual(
            self._sweep(window_at=BUSINESS_HOURS)["pages_sent"], 0)

    # ── K13 (P1 #3): top-to-bottom console triage emits zero re-pages ─────
    def test_top_to_bottom_triage_answering_newest_first_emits_zero_repages(self):  # noqa: E501
        """Attacker P1 #3: Ten escalated closed-flood requests R_1..R_10 are
        batched into 1 page on beat 1 (representative R_10). As a shield seat
        triages newest-first (answering R_10, then R_9, ..., down to R_2)
        across subsequent beats, every beat emits ZERO re-pages."""
        opener = self.store.add_request(T1, flood_opens=True)
        reqs = [
            self.store.add_request(T1, flood_of=opener.request_id)
            for _ in range(10)]
        opener.flood_closed_at = self.store.clock.advance(5)
        for r in reqs:
            r.escalated_at = self.store.clock.advance(1)

        out1 = self._sweep(window_at=AFTER_HOURS)
        self.assertEqual(out1["pages_sent"], 1)
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 1)

        # Triage top-to-bottom from R_10 down to R_2, running a beat after
        # every single answer.
        for idx in range(9, 0, -1):
            reqs[idx].final_class = "not_a_record_request"
            self.store.clock.advance(30)
            out_n = self._sweep(window_at=AFTER_HOURS)
            self.assertEqual(
                out_n["pages_sent"], 0,
                f"answering R_{idx + 1} during top-to-bottom triage caused a "
                f"spurious re-page ({out_n['pages_sent']})")
        self.assertEqual(len(self.store.record_pages(T1, RECORD_KIND)), 1)


if __name__ == "__main__":
    unittest.main()
