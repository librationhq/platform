"""Issues #2568 & #2569 · Concurrency lock & terminal bare-card integrity in
`packages/spine/appeal.py`.

Zero-DB unit tests driving the public entry points (`appeal.open_appeal`,
`appeal.submit_appeal`, `appeal.folds_her_next_contest`, and `_same_words`)
through a deterministic in-memory store with an injected clock (never wall
clock) and simulated PostgreSQL READ COMMITTED + `FOR SHARE OF a` EvalPlanQual
(EPQ) semantics.

Kill table (every failure mode refused by this module):
  K1 (#2568 identity leg)
      Calm `open_appeal()` identity-collapse `SELECT` omits `FOR SHARE OF a`,
      fails to wait for an uncommitted `answer_appeal()` (`FOR UPDATE`), reads
      the pre-commit `'routed'` row, and collapses the member's new calm
      contest (anchored OR un-anchored) into an already-answered appeal.
  K2 (#2568 content leg)
      Calm `_same_words()` omits `FOR SHARE OF a`, fails to wait for an
      uncommitted `answer_appeal()`, reads the pre-commit `'routed'` row, and
      joins Person 2's matching calm un-anchored appeal onto Person 1's
      already-answered appeal's card (or folds an anchored calm repeat into an
      answered appeal) instead of opening a fresh appeal / bare card. Also
      verifies rollback behavior: if the racing answer rolls back, EPQ still
      sees the row open and collapse/join proceeds normally.
  K3 (#2568 lock-order deadlock freedom)
      `open_appeal()` locks `spine.cards` in a mode that conflicts with
      `answer_appeal()` (`spine.cards FOR SHARE` -> `spine.appeals FOR UPDATE`)
      or locks `spine.cards` AFTER `spine.appeals FOR SHARE`. Calm and
      un-anchored `open_appeal()` must acquire `FOR SHARE OF a` (never locking
      table `c`) without conflicting card locks; anchored emergency
      `open_appeal()` must lock `spine.cards FOR NO KEY UPDATE` BEFORE
      `_same_words()`'s `FOR SHARE OF a`. Read-only `folds_her_next_contest()`
      must NOT emit `FOR SHARE`.
  K4 (#2569 content leg — terminal bare card)
      When Person 1's un-anchored bare card reaches ANY terminal base in
      `statespec.model.TERMINALS` (`closed_not_campus`, `resolved`,
      `closed_unverified`, `merged`) while its appeal stays unanswered,
      Person 2's matching calm un-anchored appeal inside the burst window
      reuses the terminal card and stages `appeal.opened` / `appeal.routed`
      onto it instead of birthing a fresh `received` bare card. Person 3 with
      the same words afterwards must join Person 2's live `received` card.
  K5 (#2569 identity leg — terminal bare card)
      When Person 1's un-anchored bare card reaches ANY terminal base in
      `TERMINALS` while its appeal stays unanswered, Person 1's calm repeat
      collapses into the appeal stranded on the terminal bare card instead of
      birthing a fresh `received` bare card.
  K6 (#2569 non-regression controls)
      (a) Un-anchored bare cards in non-terminal bases (`received`, `triaged`,
          `active`, `reopened_for_correction`) STILL join (content leg) and
          collapse (identity leg).
      (b) Anchored report cards in terminal bases (`closed_not_campus`,
          `resolved`, `closed_unverified`, `merged`) STILL collapse on calm
          repeats (`folds_her_next_contest() == True`) and STILL fold on
          anchored emergency repeats (`can_engage=False`, preserving #669 /
          #1063 without birthing duplicate emergency report cards).

Fictional campus identities only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import copy
import json
import os
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.statespec.model import Base, TERMINALS  # noqa: E402

T1 = "00000000-0000-4000-8000-00000000ab11"
TEST_SECRET = "test-session-secret-appeal-2568-2569"
HOLDER = "ops-lead"
TERMINAL_VALUES = sorted(b.value for b in TERMINALS)


def _norm(sql: str) -> str:
    return " ".join(sql.split()).lower()


class _RaceStore:
    """In-memory relational model for `appeal.py` SQL with injected clock and
    PostgreSQL READ COMMITTED + `FOR SHARE OF a` EPQ lock simulation."""

    def __init__(self, *, now: datetime):
        self.now = now
        self.guc_tenant: str | None = T1
        self.synthetic_tenants: set[str] = {T1}
        self.operators: dict[tuple[str, str], bool] = {(T1, HOLDER): True}
        self.oncall: dict[str, str] = {T1: HOLDER}
        self.cards: list[dict] = []
        self.reports: list[dict] = []
        self.appeals: list[dict] = []
        self.appeal_clocks: list[dict] = []
        self.content_keys: dict[tuple[str, str, bytes], dict] = {}
        self.event_staging: list[dict] = []
        self.events: list[dict] = []
        self.quarantine: list[dict] = []
        self.dek_registry: list[dict] = []
        self.sql_log: list[tuple[str, object]] = []
        # Simulated uncommitted `answer_appeal()` holding `FOR UPDATE` on an
        # appeal row: {appeal_id_str: {"outcome": "commit"|"rollback"}}.
        # Under READ COMMITTED:
        #   - Without `FOR SHARE OF a`: reader sees pre-commit `state` ('routed').
        #   - With `FOR SHARE OF a`: reader blocks until writer finishes; on
        #     "commit", row becomes `state='answered'` and EPQ re-checks
        #     `a.state <> 'answered'` -> drops row; on "rollback", row remains
        #     `'routed'` and EPQ retains it.
        self.in_flight_answers: dict[str, str] = {}
        self.waited_for_answers: list[str] = []
        self._staging_seq = 0

    def snapshot(self) -> dict:
        return copy.deepcopy({
            "cards": self.cards,
            "reports": self.reports,
            "appeals": self.appeals,
            "appeal_clocks": self.appeal_clocks,
            "content_keys": self.content_keys,
            "event_staging": self.event_staging,
            "events": self.events,
            "quarantine": self.quarantine,
            "dek_registry": self.dek_registry,
            "in_flight_answers": self.in_flight_answers,
            "waited_for_answers": self.waited_for_answers,
            "_staging_seq": self._staging_seq,
        })

    def restore(self, snap: dict) -> None:
        self.cards = snap["cards"]
        self.reports = snap["reports"]
        self.appeals = snap["appeals"]
        self.appeal_clocks = snap["appeal_clocks"]
        self.content_keys = snap["content_keys"]
        self.event_staging = snap["event_staging"]
        self.events = snap["events"]
        self.quarantine = snap["quarantine"]
        self.dek_registry = snap["dek_registry"]
        self.in_flight_answers = snap["in_flight_answers"]
        self.waited_for_answers = snap["waited_for_answers"]
        self._staging_seq = snap["_staging_seq"]

    def advance(self, seconds: int) -> None:
        self.now = self.now + timedelta(seconds=seconds)

    def seed_report(self, *, tenant_id: str = T1, base: str = "received",
                    overlay: str = "none") -> dict:
        cid = uuid.uuid4()
        rid = uuid.uuid4()
        self.cards.append({
            "card_id": cid, "tenant_id": tenant_id,
            "base": base, "overlay": overlay,
        })
        self.reports.append({
            "report_id": rid,
            "tenant_id": tenant_id,
            "card_id": cid,
            "source_channel": "member_web",
            "reporter_ref": "seed-reporter@example.edu",
            "verification_tier": "unverified",
            "content_text": "Loop Hall south stairwell light is out.",
            "received_at": self.now - timedelta(hours=1),
        })
        return {"card_id": str(cid), "report_id": str(rid)}

    def card_by_id(self, card_id: str) -> dict:
        for c in self.cards:
            if str(c["card_id"]) == str(card_id):
                return c
        raise KeyError(card_id)

    def set_card_base(self, card_id: str, base: str) -> None:
        self.card_by_id(card_id)["base"] = base

    def begin_uncommitted_answer(self, appeal_id: str,
                                 resolution: str = "commit") -> None:
        assert resolution in ("commit", "rollback")
        self.in_flight_answers[str(appeal_id)] = resolution

    def finish_uncommitted_answer(self, appeal_id: str) -> None:
        aid = str(appeal_id)
        resolution = self.in_flight_answers.pop(aid, None)
        if resolution == "commit":
            for a in self.appeals:
                if str(a["appeal_id"]) == aid:
                    a["state"] = "answered"
                    a["answer_class"] = "covered"
                    a["answered_by"] = HOLDER

    def staged_on_card(self, card_id: str) -> list[dict]:
        return [e for e in self.event_staging if str(e["card_id"]) == str(card_id)]


class _RaceCursor:
    def __init__(self, conn: "_RaceConn"):
        self.connection = conn
        self.store = conn.store
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def _tid_eq(self, a: str, b: str) -> bool:
        return str(uuid.UUID(str(a))) == str(uuid.UUID(str(b)))

    def _holder(self, a: dict) -> str | None:
        routed = a.get("routed_to")
        if routed is None:
            return None
        if a["state"] == "answered":
            return routed
        if self.store.operators.get((str(uuid.UUID(str(a["tenant_id"]))), routed)):
            return routed
        return None

    def _resolve_for_share(self, a: dict, has_for_share_of_a: bool) -> bool:
        """Simulate PG READ COMMITTED + `FOR SHARE OF a` EPQ recheck.
        Returns True if row survives `a.state <> 'answered'`."""
        aid = str(a["appeal_id"])
        if has_for_share_of_a and aid in self.store.in_flight_answers:
            self.store.waited_for_answers.append(aid)
            self.store.finish_uncommitted_answer(aid)
        return a["state"] != "answered"

    def _sql_excludes_terminal_bare(self, ql: str, params: dict) -> bool:
        """Inspect whether the executed SQL + params actually exclude terminal
        bare cards for un-anchored appeals (`c.base <> all(%(terminals)s)` or
        `c.base not in (...)`)."""
        if "c.base <> all(%(terminals)s)" in ql:
            return "terminals" in params and set(params["terminals"]) == set(TERMINAL_VALUES)
        if "c.base not in" in ql:
            return all(f"'{t}'" in ql for t in TERMINAL_VALUES)
        return False

    def execute(self, sql: str, params=None):
        ql = _norm(sql)
        self.store.sql_log.append((ql, copy.deepcopy(params)))
        self._rows = []
        self.rowcount = 0

        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.store.guc_tenant) if self.store.guc_tenant else None
            self._rows = [(val,)]
            return

        if "pg_advisory_xact_lock" in ql:
            self._rows = [(None,)]
            return

        if "from spine.reports r join spine.tenants t" in ql:
            tenant_id, report_id = params
            for r in self.store.reports:
                if (self._tid_eq(r["tenant_id"], tenant_id)
                        and str(r["report_id"]) == str(report_id)
                        and str(uuid.UUID(str(r["tenant_id"])))
                        in self.store.synthetic_tenants):
                    self._rows = [(r["card_id"], r["verification_tier"])]
                    return
            return

        if ql.startswith("insert into intake_meta.content_keys"):
            tenant_id, source_channel, key, _secs_ins, secs_upd = params
            k = (str(uuid.UUID(str(tenant_id))), source_channel, bytes(key))
            existing = self.store.content_keys.get(k)
            if existing is None or existing["expires_at"] < self.store.now:
                seen = 1
            else:
                seen = existing["seen_count"] + 1
            self.store.content_keys[k] = {
                "seen_count": seen,
                "expires_at": self.store.now + timedelta(seconds=secs_upd),
            }
            self._rows = [(seen,)]
            return

        if ql.startswith("insert into spine.cards"):
            tenant_id, overlay = params
            cid = uuid.uuid4()
            self.store.cards.append({
                "card_id": cid, "tenant_id": tenant_id,
                "base": "received", "overlay": overlay,
            })
            self._rows = [(cid,)]
            return

        if ql.startswith("select ") and "from spine.cards where tenant_id" in ql and "for no key update" in ql:
            tenant_id, card_id = params
            for c in self.store.cards:
                if (self._tid_eq(c["tenant_id"], tenant_id)
                        and str(c["card_id"]) == str(card_id)):
                    can_engage = (
                        c["overlay"] == "none"
                        and c["base"] not in TERMINAL_VALUES
                    )
                    held_now = c["overlay"] in ("engaged", "contact_attempted")
                    self._rows = [(can_engage, held_now)]
                    return
            return

        if ql.startswith("update spine.cards set overlay = 'engaged'"):
            tenant_id, card_id = params
            for c in self.store.cards:
                if (self._tid_eq(c["tenant_id"], tenant_id)
                        and str(c["card_id"]) == str(card_id)
                        and c["overlay"] == "none"
                        and c["base"] not in TERMINAL_VALUES):
                    c["overlay"] = "engaged"
                    self.rowcount = 1
            return

        if ql.startswith("select dek_id, wrapped_dek, shredded_at from spine.dek_registry"):
            tenant_id, person_ref, _p2, data_class, card_id = params
            for d in self.store.dek_registry:
                if (self._tid_eq(d["tenant_id"], tenant_id)
                        and d["person_ref"] == person_ref
                        and d["data_class"] == data_class
                        and str(d["card_id"]) == str(card_id)):
                    self._rows = [(d["dek_id"], d["wrapped_dek"], d["shredded_at"])]
                    return
            return

        if ql.startswith("insert into spine.dek_registry"):
            tenant_id, person_ref, data_class, card_id, salt, salt_comm = params
            dek_id = uuid.uuid4()
            self.store.dek_registry.append({
                "dek_id": dek_id, "tenant_id": tenant_id,
                "person_ref": person_ref, "data_class": data_class,
                "card_id": card_id, "wrapped_dek": salt,
                "salt_commitment": salt_comm, "shredded_at": None,
            })
            self._rows = [(dek_id,)]
            return

        if ql.startswith("insert into spine.reports"):
            (report_id, tenant_id, card_id, source_channel, reporter_ref,
             verification_tier, content_text, occurred_at, provenance_json,
             intake_priority) = params
            rid = report_id or uuid.uuid4()
            self.store.reports.append({
                "report_id": rid, "tenant_id": tenant_id, "card_id": card_id,
                "source_channel": source_channel, "reporter_ref": reporter_ref,
                "verification_tier": verification_tier,
                "content_text": content_text, "received_at": self.store.now,
            })
            self._rows = [(rid,)]
            return

        if ql.startswith("insert into spine.appeals"):
            appeal_id, tenant_id, card_id, opened_by, concerns_json, state, routed_to = params
            aid = uuid.UUID(appeal_id) if appeal_id else uuid.uuid4()
            self.store.appeals.append({
                "appeal_id": aid,
                "tenant_id": tenant_id,
                "card_id": card_id,
                "opened_by": opened_by,
                "concerns": json.loads(concerns_json),
                "state": state,
                "routed_to": routed_to,
                "created_at": self.store.now,
            })
            self._rows = [(aid,)]
            return

        if ql.startswith("insert into spine.appeal_clocks"):
            self.store.appeal_clocks.append({"params": params})
            self.rowcount = 1
            return

        if ql.startswith("insert into spine.event_staging"):
            self.store._staging_seq += 1
            if "values (%s, %s, 'report.received', %s)" in ql:
                tenant_id, card_id, payload_json = params
                literal = "report.received"
            else:
                tenant_id, card_id, literal, payload_json = params
            self.store.event_staging.append({
                "staging_id": str(uuid.uuid4()),
                "staging_seq": self.store._staging_seq,
                "tenant_id": tenant_id,
                "card_id": str(card_id) if card_id is not None else None,
                "literal": literal,
                "payload": json.loads(payload_json),
                "created_at": self.store.now,
                "folded": False,
            })
            self.rowcount = 1
            return

        # _route()
        if ql.startswith("with contested as"):
            tid = str(uuid.UUID(str(params["t"])))
            seat = self.store.oncall.get(tid)
            if seat and self.store.operators.get((tid, seat)):
                self._rows = [(seat,)]
            return

        # _recorded_appeal_hit()
        if ql.startswith("select 'quarantine'::text"):
            tid, aid = params[0], params[1]
            rows = []
            for s in self.store.event_staging:
                if (self._tid_eq(s["tenant_id"], tid)
                        and s["literal"] == "appeal.opened"
                        and s["payload"].get("appeal_id") == str(aid)):
                    rows.append((
                        "staged", s["card_id"], s["payload"], s["folded"],
                        None, None,
                    ))
            self._rows = rows
            return

        # Emergency lookup on anchored collapse
        if ql.startswith("select concerns->'emergency' from spine.appeals"):
            tenant_id, aid = params
            for a in self.store.appeals:
                if (self._tid_eq(a["tenant_id"], tenant_id)
                        and str(a["appeal_id"]) == str(aid)):
                    self._rows = [(a["concerns"].get("emergency"),)]
                    return
            return

        # folds_her_next_contest() -> SELECT EXISTS (SELECT 1 FROM spine.appeals a ...)
        if ql.startswith("select exists (select 1 from spine.appeals a"):
            rows = self._eval_identity_query(ql, params, has_for_share_of_a=False)
            self._rows = [(bool(rows),)]
            return

        # open_appeal() identity-collapse leg
        if (ql.startswith("select a.appeal_id, a.card_id,")
                and "a.concerns->>'report_id' from spine.appeals a" in ql):
            has_lock = "for share of a" in ql
            rows = self._eval_identity_query(ql, params, has_for_share_of_a=has_lock)
            self._rows = rows[:1]
            return

        # damper.window_counts() for un-anchored submit_appeal()
        if ql.startswith("select count(*) from spine.reports where tenant_id = %s"):
            tenant_id, channel, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for r in self.store.reports
                if self._tid_eq(r["tenant_id"], tenant_id)
                and r["source_channel"] == channel
                and r["verification_tier"] == "unverified"
                and r["received_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if ql.startswith("select count(*) from spine.appeals where tenant_id = %s"):
            tenant_id, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for a in self.store.appeals
                if self._tid_eq(a["tenant_id"], tenant_id)
                and a["created_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if "from spine.intake_overflow" in ql and ql.startswith("select count(*)"):
            self._rows = [(0,)]
            return

        # _same_words() content leg
        if (ql.startswith("select a.appeal_id, a.card_id,")
                and "a.concerns, c.overlay, a.opened_by from spine.appeals a join spine.cards c" in ql):
            has_lock = "for share of a" in ql
            self._rows = self._eval_same_words_query(ql, params, has_for_share_of_a=has_lock)
            return

        raise AssertionError(f"Unhandled SQL in _RaceCursor: {sql!r}")

    def _eval_identity_query(self, ql: str, params: dict, *,
                             has_for_share_of_a: bool) -> list[tuple]:
        tid = params["t"]
        report = params["report"]
        by = params["by"]
        cutoff = self.store.now - timedelta(seconds=params["window"])
        excludes_terminal_bare = self._sql_excludes_terminal_bare(ql, params)
        candidates = [
            a for a in self.store.appeals
            if self._tid_eq(a["tenant_id"], tid)
            and a["state"] != "answered"
            and a["concerns"].get("report_id") == report
            and a["opened_by"] == by
            and a["created_at"] > cutoff
        ]
        candidates.sort(key=lambda a: (a["created_at"], str(a["appeal_id"])))
        out = []
        for a in candidates:
            card = self.store.card_by_id(a["card_id"]) if a["card_id"] else None
            is_anchored = "report_id" in a["concerns"]
            if excludes_terminal_bare and not is_anchored and card is not None:
                if card["base"] in TERMINAL_VALUES:
                    continue
            if not self._resolve_for_share(a, has_for_share_of_a):
                continue
            out.append((
                a["appeal_id"], a["card_id"], self._holder(a),
                a["concerns"].get("report_id"),
            ))
        return out

    def _eval_same_words_query(self, ql: str, params: dict, *,
                               has_for_share_of_a: bool) -> list[tuple]:
        tid = params["t"]
        report = params["report"]
        cutoff = self.store.now - timedelta(seconds=params["window"])
        excludes_terminal_bare = self._sql_excludes_terminal_bare(ql, params)
        candidates = [
            a for a in self.store.appeals
            if self._tid_eq(a["tenant_id"], tid)
            and a["state"] != "answered"
            and a["concerns"].get("report_id") == report
            and a["created_at"] > cutoff
        ]
        candidates.sort(key=lambda a: (a["created_at"], str(a["appeal_id"])))
        out = []
        for a in candidates:
            card = self.store.card_by_id(a["card_id"])
            is_anchored = "report_id" in a["concerns"]
            if excludes_terminal_bare and not is_anchored:
                if card["base"] in TERMINAL_VALUES:
                    continue
            if not self._resolve_for_share(a, has_for_share_of_a):
                continue
            out.append((
                a["appeal_id"], a["card_id"], self._holder(a),
                a["concerns"], card["overlay"], a["opened_by"],
            ))
        return out

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _RaceConn:
    def __init__(self, store: _RaceStore):
        self.store = store

    def cursor(self):
        return _RaceCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        snap = self.store.snapshot()
        try:
            yield self
        except BaseException:
            self.store.restore(snap)
            raise


class Appeal2568And2569Test(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": TEST_SECRET}))
        self.clock = datetime(2026, 12, 14, 9, 0, 0, tzinfo=timezone.utc)
        self.store = _RaceStore(now=self.clock)
        self.conn = _RaceConn(self.store)

    # ── K1: #2568 identity-collapse leg concurrency & SQL lock ───────────────

    def test_K1_anchored_calm_identity_leg_waits_for_uncommitted_answer_and_opens_fresh(self):
        rep = self.store.seed_report(base="closed_not_campus")
        first = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            report_id=rep["report_id"],
            words="The south hall exit sign is still dark.",
        )
        self.assertFalse(first["collapsed"])

        # Racing seat answer holds FOR UPDATE on `first["appeal_id"]` uncommitted.
        self.store.begin_uncommitted_answer(first["appeal_id"], "commit")
        self.store.advance(5)

        second = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            report_id=rep["report_id"],
            words="The sign was still dark this morning too.",
        )

        self.assertIn(first["appeal_id"], self.store.waited_for_answers,
                      "identity-collapse leg did not wait via FOR SHARE OF a")
        self.assertFalse(second["collapsed"],
                         "calm repeat collapsed into an already-answered appeal")
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertEqual(len(self.store.appeals), 2)

    def test_K1_unanchored_calm_identity_leg_waits_for_uncommitted_answer_and_opens_fresh(self):
        first = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="alice.member@example.edu",
            words="The west library ramp closure had no notice.",
            where="West Library",
            when="Monday",
        )
        self.assertFalse(first["collapsed"])

        self.store.begin_uncommitted_answer(first["appeal_id"], "commit")
        self.store.advance(5)

        second = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="alice.member@example.edu",
            words="The west library ramp is still blocked with no notice.",
            where="West Library",
            when="Monday afternoon",
        )

        self.assertIn(first["appeal_id"], self.store.waited_for_answers,
                      "un-anchored identity leg did not wait via FOR SHARE OF a")
        self.assertFalse(second["collapsed"])
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertNotEqual(second["card_id"], first["card_id"])
        self.assertEqual(self.store.card_by_id(second["card_id"])["base"], "received")

    # ── K2: #2568 calm content leg `_same_words()` concurrency & rollback ────

    def test_K2_unanchored_calm_content_leg_waits_for_uncommitted_answer_and_births_fresh_card(self):
        words = "The north hall water fountain has been shut off since Friday."
        first = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="person1@example.edu",
            words=words,
            where="North Hall",
            when="Friday",
        )
        self.assertFalse(first["collapsed"])

        # Racing seat answer holds FOR UPDATE on Person 1's appeal uncommitted.
        self.store.begin_uncommitted_answer(first["appeal_id"], "commit")
        self.store.advance(5)

        # Person 2 submits identical calm words -> misses identity leg, enters `_same_words()`.
        second = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="person2@example.edu",
            words=words,
            where="North Hall",
            when="Friday",
        )

        self.assertIn(first["appeal_id"], self.store.waited_for_answers,
                      "calm `_same_words()` did not wait via FOR SHARE OF a")
        self.assertFalse(second["collapsed"])
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self.assertNotEqual(second["card_id"], first["card_id"],
                            "Person 2's appeal joined Person 1's answered card")
        self.assertEqual(self.store.card_by_id(second["card_id"])["base"], "received")

    def test_K2_rollback_of_uncommitted_answer_preserves_collapse_and_join(self):
        words = "The annex side door lock is sticking."
        first = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="carol@example.edu",
            words=words,
            where="Annex",
            when="Tuesday",
        )
        # Identity-leg rollback: answer rolls back -> EPQ still sees open -> collapses.
        self.store.begin_uncommitted_answer(first["appeal_id"], "rollback")
        same_person = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="carol@example.edu",
            words="Different words while racing answer rolls back.",
        )
        self.assertIn(first["appeal_id"], self.store.waited_for_answers)
        self.assertTrue(same_person["collapsed"])
        self.assertEqual(same_person["appeal_id"], first["appeal_id"])

        # Content-leg rollback: answer rolls back -> EPQ still sees open -> joins live card.
        self.store.waited_for_answers.clear()
        self.store.begin_uncommitted_answer(first["appeal_id"], "rollback")
        other_person = appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by="dave@example.edu",
            words=words,
            where="Annex",
            when="Tuesday",
        )
        self.assertIn(first["appeal_id"], self.store.waited_for_answers)
        self.assertFalse(other_person["collapsed"])
        self.assertEqual(other_person["card_id"], first["card_id"])

    def test_K2_same_words_emits_for_share_of_a_unconditionally_across_all_four_modes(self):
        rep = self.store.seed_report()
        key = content_key("Corridor lighting outage in Loop Hall.")
        for report_id, hit in (
            (None, False),
            (None, True),
            (rep["report_id"], False),
            (rep["report_id"], True),
        ):
            with self.subTest(anchored=report_id is not None, hit=hit):
                self.store.sql_log.clear()
                with mock.patch.object(damper, "record_content_key", return_value=2):
                    with self.conn.cursor() as cur:
                        appeal._same_words(
                            cur, T1, key, report_id, hit,
                            rep["card_id"] if report_id else None,
                            can_engage=False,
                        )
                selects = [sql for sql, _ in self.store.sql_log
                           if "from spine.appeals a join spine.cards c" in sql]
                self.assertEqual(len(selects), 1)
                self.assertTrue(
                    selects[0].endswith("for share of a"),
                    f"_same_words SQL missing unconditional FOR SHARE OF a: {selects[0]}",
                )
                self.assertNotIn("for share of a, c", selects[0])
                self.assertNotIn("for share of c", selects[0])

    # ── K3: #2568 lock-order deadlock-freedom & read-only folds check ────────

    def test_K3_lock_order_deadlock_freedom_and_readonly_folds_her_next_contest(self):
        rep = self.store.seed_report(base="closed_not_campus")

        # 1. Calm open_appeal: advisory lock -> FOR SHARE OF a -> zero card row locks.
        self.store.sql_log.clear()
        appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            report_id=rep["report_id"],
            words="Calm anchored appeal for lock-order audit.",
        )
        sqls = [sql for sql, _ in self.store.sql_log]
        adv_idx = next(i for i, s in enumerate(sqls) if "pg_advisory_xact_lock" in s)
        id_idx = next(i for i, s in enumerate(sqls)
                      if "from spine.appeals a" in s and "for share of a" in s)
        self.assertLess(adv_idx, id_idx)
        self.assertFalse(
            any("from spine.cards" in s and ("for update" in s or "for no key update" in s or "for share" in s)
                for s in sqls),
            "calm open_appeal must not acquire row locks on spine.cards",
        )

        # 2. Anchored emergency repeat: advisory -> spine.cards FOR NO KEY UPDATE -> FOR SHARE OF a.
        alarm = "There is smoke in the Loop Hall stairwell right now."
        appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            report_id=rep["report_id"],
            words=alarm,
        )
        self.store.sql_log.clear()
        appeal.open_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            report_id=rep["report_id"],
            words=alarm,
        )
        sqls = [sql for sql, _ in self.store.sql_log]
        adv_idx = next(i for i, s in enumerate(sqls) if "pg_advisory_xact_lock" in s)
        card_idx = next(i for i, s in enumerate(sqls)
                        if "from spine.cards" in s and "for no key update" in s)
        share_idx = next(i for i, s in enumerate(sqls)
                         if "from spine.appeals a join spine.cards c" in s and "for share of a" in s)
        self.assertLess(adv_idx, card_idx)
        self.assertLess(card_idx, share_idx,
                        "anchored hit must lock spine.cards BEFORE spine.appeals FOR SHARE")

        # 3. Read-only folds_her_next_contest must NOT emit FOR SHARE.
        self.store.sql_log.clear()
        with self.conn.cursor() as cur:
            folds = appeal.folds_her_next_contest(
                cur, tenant_id=T1, report_id=rep["report_id"],
            )
        self.assertTrue(folds)
        for sql, _ in self.store.sql_log:
            self.assertNotIn("for share", sql)
            self.assertNotIn("for update", sql)

    # ── K4: #2569 un-anchored calm content leg excludes ALL terminal bases ───

    def test_K4_unanchored_calm_content_leg_never_attaches_to_any_terminal_bare_card(self):
        for terminal in TERMINAL_VALUES:
            with self.subTest(terminal=terminal):
                words = f"Un-anchored calm report about {terminal} hallway notice."
                p1 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=f"p1-{terminal}@example.edu",
                    words=words,
                    where="Loop Hall",
                    when="Wednesday",
                )
                c1 = p1["card_id"]
                self.store.set_card_base(c1, terminal)
                staged_before = list(self.store.staged_on_card(c1))

                # Person 2 repeats identical calm words inside burst window.
                self.store.advance(10)
                p2 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=f"p2-{terminal}@example.edu",
                    words=words,
                    where="Loop Hall",
                    when="Wednesday",
                )

                self.assertFalse(p2["collapsed"])
                self.assertNotEqual(
                    p2["card_id"], c1,
                    f"Person 2 attached onto terminal ({terminal}) bare card",
                )
                self.assertEqual(self.store.card_by_id(p2["card_id"])["base"], "received")
                self.assertEqual(self.store.card_by_id(p2["card_id"])["overlay"], "none")
                # Terminal card C1 received ZERO new staged events.
                self.assertEqual(self.store.staged_on_card(c1), staged_before)
                # Fresh card C2 received Person 2's appeal.opened & appeal.routed.
                c2_lits = [e["literal"] for e in self.store.staged_on_card(p2["card_id"])]
                self.assertEqual(c2_lits, ["appeal.opened", "appeal.routed"])

                # Person 3 with identical calm words joins Person 2's live card C2
                # (skipping terminal C1, not birthing a third card).
                self.store.advance(10)
                p3 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=f"p3-{terminal}@example.edu",
                    words=words,
                    where="Loop Hall",
                    when="Wednesday",
                )
                self.assertFalse(p3["collapsed"])
                self.assertEqual(p3["card_id"], p2["card_id"])
                self.assertNotEqual(p3["appeal_id"], p2["appeal_id"])
                self.assertEqual(self.store.staged_on_card(c1), staged_before)

    # ── K5: #2569 un-anchored calm identity leg excludes ALL terminal bases ──

    def test_K5_unanchored_calm_identity_leg_does_not_collapse_into_terminal_bare_card(self):
        for terminal in TERMINAL_VALUES:
            with self.subTest(terminal=terminal):
                who = f"repeat-{terminal}@example.edu"
                p1 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=who,
                    words=f"Initial calm claim before {terminal}.",
                    where="Science Annex",
                    when="Thursday",
                )
                c1 = p1["card_id"]
                self.store.set_card_base(c1, terminal)
                staged_before = list(self.store.staged_on_card(c1))

                self.store.advance(10)
                p2 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=who,
                    words=f"Follow-up calm claim after {terminal}.",
                    where="Science Annex",
                    when="Thursday evening",
                )

                self.assertFalse(
                    p2["collapsed"],
                    f"same-identity un-anchored repeat collapsed into {terminal} bare card",
                )
                self.assertNotEqual(p2["appeal_id"], p1["appeal_id"])
                self.assertNotEqual(p2["card_id"], c1)
                self.assertEqual(self.store.card_by_id(p2["card_id"])["base"], "received")
                self.assertEqual(self.store.staged_on_card(c1), staged_before)

    # ── K6: #2569 non-regression controls ────────────────────────────────────

    def test_K6_non_terminal_bare_cards_still_join_and_collapse(self):
        for non_terminal in (
            Base.RECEIVED.value,
            Base.TRIAGED.value,
            Base.ACTIVE.value,
            Base.REOPENED_FOR_CORRECTION.value,
        ):
            with self.subTest(base=non_terminal):
                words = f"Shared calm claim on live {non_terminal} bare card."
                who = f"live-{non_terminal}@example.edu"
                p1 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=who,
                    words=words,
                    where="East Quad",
                    when="Friday",
                )
                self.store.set_card_base(p1["card_id"], non_terminal)

                # Same identity collapses.
                same_id = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=who,
                    words="Different calm words same identity on live card.",
                )
                self.assertTrue(same_id["collapsed"])
                self.assertEqual(same_id["appeal_id"], p1["appeal_id"])

                # Second identity with matching calm words joins the live bare card.
                p2 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=f"other-{non_terminal}@example.edu",
                    words=words,
                    where="East Quad",
                    when="Friday",
                )
                self.assertFalse(p2["collapsed"])
                self.assertEqual(p2["card_id"], p1["card_id"])
                self.assertNotEqual(p2["appeal_id"], p1["appeal_id"])

    def test_K6_anchored_appeals_on_terminal_report_cards_still_collapse_calm_and_emergency(self):
        for terminal in TERMINAL_VALUES:
            with self.subTest(terminal=terminal):
                rep = self.store.seed_report(base=terminal)
                # 1. Calm anchored contest on terminal report card collapses on repeat.
                a1 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    report_id=rep["report_id"],
                    words=f"Calm contest of {terminal} report.",
                )
                self.assertFalse(a1["collapsed"])
                with self.conn.cursor() as cur:
                    self.assertTrue(appeal.folds_her_next_contest(
                        cur, tenant_id=T1, report_id=rep["report_id"],
                    ))
                a1_repeat = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    report_id=rep["report_id"],
                    words="Second calm contest of same terminal report.",
                )
                self.assertTrue(a1_repeat["collapsed"])
                self.assertEqual(a1_repeat["appeal_id"], a1["appeal_id"])

                # 2. Emergency anchored contest on terminal report card births one
                # emergency report (#1063) and repeat folds into it (#669), never
                # birthing a second emergency report card.
                alarm = f"There is smoke in the {terminal} stairwell right now."
                e1 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    report_id=rep["report_id"],
                    words=alarm,
                )
                self.assertFalse(e1["collapsed"])
                self.assertIsNotNone(e1["emergency"])
                cards_after_e1 = len(self.store.cards)

                e2 = appeal.open_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    report_id=rep["report_id"],
                    words=alarm,
                )
                self.assertTrue(e2["collapsed"])
                self.assertEqual(e2["appeal_id"], e1["appeal_id"])
                self.assertEqual(e2["emergency"], e1["emergency"])
                self.assertEqual(len(self.store.cards), cards_after_e1)

    def test_K6_submit_appeal_public_door_entry_respects_2568_and_2569(self):
        """Drive through `appeal.submit_appeal()` (the public door entry point)
        for an anchored signed receipt and verify both #2568 and #2569."""
        rep = self.store.seed_report(base="closed_not_campus")
        tok = receipt_door.token(T1, rep["report_id"])
        prov = {"source": "member_web", "chain": "direct"}

        # First calm anchored contest via submit_appeal.
        r1 = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            words="The door latch is still broken after not-campus.",
            receipt=tok,
            provenance=prov,
        )
        self.assertEqual(r1["disposition"], "appealed")
        self.assertFalse(r1["collapsed"])

        # Racing uncommitted answer -> second calm submit_appeal waits & opens fresh.
        self.store.begin_uncommitted_answer(r1["appeal_id"], "commit")
        r2 = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            words="Still broken after the answer.",
            receipt=tok,
            provenance=prov,
        )
        self.assertEqual(r2["disposition"], "appealed")
        self.assertFalse(r2["collapsed"])
        self.assertNotEqual(r2["appeal_id"], r1["appeal_id"])

    def test_K6_W_BA_8_calm_live_vs_closed_not_campus_bare_card_contract(self):
        """Mirror `test_W_BA_8`'s updated live-vs-closed calm bare-card control
        through `appeal.submit_appeal()`:
          1. On a live (`received`) bare card, Person 2's identical calm words
             still join Person 1's card.
          2. Once a bare card closes `closed_not_campus` with its appeal
             unanswered, Person 2's identical calm words birth a fresh
             `received` bare card (issue #2569) with zero new staged events on
             the terminal card, and Person 3 joins Person 2's live card."""
        prov = {"source": "member_web", "chain": "direct"}

        live_words = "I should have been told about the live fictional annex."
        live_first = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="bae-calm-live-one@example.edu",
            words=live_words,
            where="Fictional Annex",
            when="today",
            provenance=prov,
        )
        live_second = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="bae-calm-live-two@example.edu",
            words=live_words,
            where="Fictional Annex",
            when="today",
            provenance=prov,
        )
        self.assertEqual(live_first["disposition"], "appealed")
        self.assertEqual(live_second["disposition"], "appealed")
        self.assertFalse(live_second["collapsed"])
        self.assertEqual(live_second["card_id"], live_first["card_id"])
        self.assertNotEqual(live_second["appeal_id"], live_first["appeal_id"])

        closed_words = "I should have been told about the closed fictional annex."
        first = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="bae-calm-one@example.edu",
            words=closed_words,
            where="Fictional Annex",
            when="today",
            provenance=prov,
        )
        self.store.set_card_base(first["card_id"], Base.CLOSED_NOT_CAMPUS.value)
        staged_before = len(self.store.staged_on_card(first["card_id"]))

        second = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="bae-calm-two@example.edu",
            words=closed_words,
            where="Fictional Annex",
            when="today",
            provenance=prov,
        )
        self.assertEqual(second["disposition"], "appealed")
        self.assertFalse(second["collapsed"])
        self.assertNotEqual(second["card_id"], first["card_id"])
        self.assertEqual(
            self.store.card_by_id(second["card_id"])["base"],
            Base.RECEIVED.value,
        )
        self.assertEqual(
            len(self.store.staged_on_card(first["card_id"])),
            staged_before,
        )

        third = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="bae-calm-three@example.edu",
            words=closed_words,
            where="Fictional Annex",
            when="today",
            provenance=prov,
        )
        self.assertEqual(third["disposition"], "appealed")
        self.assertFalse(third["collapsed"])
        self.assertEqual(third["card_id"], second["card_id"])
        self.assertNotEqual(third["appeal_id"], second["appeal_id"])


if __name__ == "__main__":
    unittest.main()
