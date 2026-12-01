"""WHO MAY ACKNOWLEDGE A PAGE, AS ONE TABLE (issue 547; decision DD-006).

`POST /api/console/pages/{id}/acknowledge` admits a seat the page was sent
to and refuses every other one before the store is asked
(`paging.page_addressed_to`). A page is sent to: the seat its row names
(`contact_ref`); the seat of each delivery attempt, read from the attempt's
roster revision and slot; and the backup of the roster revision its
escalation was bound to, tried or not.

This module drives that rule as ONE table: every delivery state a page can
be in when someone asks, against every kind of asker, each cell the whole
answer (status and sentence). The states are read from the schema's own
CHECKs (`page_delivery_attempts.state`, `page_deliveries.phase` and
`page_deliveries.sealed_cascade`): a value added there fails
`test_the_table_has_a_row_for_every_declared_delivery_state` until someone
decides its row and how the table reaches it.

Each state is built on a fresh fictional campus, through the doors a
stranger could use: rosters through the roster route (signed in as a desk
seat no page ever addresses), pages through the real sweeps, tries and
escalations through the real delivery organ (`page_delivery.beat`). The
table runs twice: the route connecting as the application's own database
role (`spine_app`), and as the database's owner, where row security does
not bind and only the rule's own campus filters keep another campus's
roster out. Deadlines are aged by a row write on the database's own clock;
nothing sleeps and nothing reads the wall clock.

Every campus has four roster revisions. Rev 1 (N, B2): a NEIGHBOUR page is
written to N, tried to N, escalated to B2 and answered by N, before any
other page exists, so N and B2 are addressed by another page of the same
campus and nothing else of the table's pages. Rev 2 (P, B): the table's
pages are written, so P is their contact. Rev 3 (L, B2): before any try or
escalation, so a try goes to L, who is not the contact, and an escalation
binds rev 3's backup B2. Rev 4 (N, B2): after the pages' last move, so N is
the current primary and contact and B2 the current backup. B2's handle is
P's handle in other letter case, so the own-seat comparison of an answered
page is reached by an addressed variant.

Each refusal is checked to write nothing: every row of the five page tables
of both campuses, and the row count of every table of the `spine` schema,
before and after. Each admission is checked to change exactly the asked
page's answer and stage exactly one `page.acknowledged` seal in the asker's
name.

Fictional data only: endpoints in the 555-01xx range kept for fiction, and
fictional seat handles.
"""
import os
import pathlib
import re
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731

DESK = "desk-ack-table"                 # sets every roster; never paged
P, EP_P = "pager-p", "+12015550181"     # rev 2's primary: the contact
B, EP_B = "pager-b", "+12015550182"     # rev 2's backup
L, EP_L = "pager-l", "+12015550183"     # rev 3's primary
B2, EP_B2 = "PAGER-P", "+12015550184"   # rev 1's, 3's and 4's backup
N, EP_N = "pager-n", "+12015550185"     # rev 1's and rev 4's primary
V = "Pager-P"                           # P in other letter case; on no roster
O, EP_O = "pager-o", "+12015550186"     # another campus's primary
O2, EP_O2 = "pager-q", "+12015550187"   # another campus's backup
PADDED = f" {P} "                       # P with padding: no seat can hold it
HERE = (DESK, P, B, L, B2, N, V, O, O2)  # this campus's directory
THERE = (DESK, P)                       # the other campus's directory

#: The askers, in the order of each row's cells.
ASKERS = (
    "the page's contact (rev 2's primary)",
    "rev 3's primary (the seat a try is sent to)",
    "rev 3's backup (the seat an escalation binds; the contact's case twin)",
    "rev 2's backup (on the roster when the page was written)",
    "rev 4's primary (the current contact; the neighbour's contact and try)",
    "a stranger (the desk that set every roster)",
    "the contact's handle in other letter case",
    "the contact's handle padded",
    "the contact's handle signed in at another campus",
    "a seat only another campus's roster names (its primary)",
    "a seat only another campus's roster names (its backup)",
    "the contact deactivated with a live session",
)

ADMIT = "admitted"
#: The sentences a refused seat reads, whole (the route's and the guard's).
NOT_SENT = (403, "This page was not sent to this seat; nothing was written.")
OWN = (409, "This seat already acknowledged this page; the acknowledgment "
            "is recorded in its name. Nothing more was written.")
STORE = "the store's 409"               # its sentence names the page id
UNWITNESSED = (401, "this seat has no witnessed session — an operator must "
                    "sign in. This refusal does not say whether a session "
                    "was absent, expired, or forged, deliberately.")
SIGN_IN_REFUSED = (
    "sign-in refused — the handle and password did not match an active "
    "seat. This refusal does not say which was wrong, deliberately.")

_ = NOT_SENT
U = UNWITNESSED
A = ADMIT
#: THE TABLE. Each key is a delivery state the page is in when the askers
#: ask; each cell is the whole answer, in the order of ASKERS.
TABLE = {
    ("no try",):
        (A, _, _, _, _, _, _, U, U, _, _, U),
    ("first try", "submitting"):
        (A, A, _, _, _, _, _, U, U, _, _, U),
    ("first try", "unknown"):
        (A, A, _, _, _, _, _, U, U, _, _, U),
    ("first try", "accepted"):
        (A, A, _, _, _, _, _, U, U, _, _, U),
    ("first try", "refused"):
        (A, A, _, _, _, _, _, U, U, _, _, U),
    ("escalated", "backup", "backup"):
        (A, _, A, _, _, _, _, U, U, _, _, U),
    ("escalated", "manual_required", "backup"):
        (A, _, A, _, _, _, _, U, U, _, _, U),
    ("escalated", "manual_required", "none_configured"):
        (A, _, _, _, _, _, _, U, U, _, _, U),
    ("acknowledged by the contact", "after escalation to the backup"):
        (OWN, _, STORE, _, _, _, _, U, U, _, _, U),
}


class _Wire:
    """The SMS seam's shape: every send does `outcome`."""

    wire = "acktablefake"

    def __init__(self, outcome):
        self.outcome = outcome
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if self.outcome == "refuse":
            raise SendRefused("the fictional carrier refused")
        if self.outcome == "lost":
            raise SendAmbiguous("the fictional transport died")
        if self.outcome == "crash":
            raise ConnectionResetError("the fictional worker died mid-send")
        return f"PR-{uuid.uuid4().hex}"


def _check_values(conn, table, column):
    """The values `column` may hold, read from `table`'s own CHECK."""
    defs = [d for (d,) in conn.execute(
        "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
        "conrelid = %s::regclass AND contype = 'c'", (f"spine.{table}",))
        if re.search(rf"\(\(?{column} = ANY \(ARRAY\[", d)]
    assert len(defs) == 1, (table, column, defs)
    return set(re.findall(r"'([^']*)'::text", defs[0]))


class PageAckSeatTable(unittest.TestCase):
    """The table, the route running as the application's own role."""

    #: The role the console's route connects as.
    ROUTE_DSN = APP_DSN

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._connect()

    @classmethod
    def _connect(cls):
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.tables = [t for (t,) in cls.owner.execute(
            "SELECT table_name FROM information_schema.tables WHERE "
            "table_schema = 'spine' AND table_type = 'BASE TABLE' "
            "ORDER BY table_name")]

    # ── the campuses ───────────────────────────────────────────────────
    def _campus(self, handles):
        t = str(uuid.uuid4())
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional Ack College', true)",
            (t, "ack-" + t[:8]))
        for handle in handles:
            self._seat(t, handle)
        return t

    def _seat(self, t, handle):
        self.owner.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
            (t, handle, f"Seat {handle}", PW))

    def _at(self, tenant):
        """The console bound to `tenant`, connecting as `ROUTE_DSN`."""
        return mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self.ROUTE_DSN, "SPINE_TENANT_ID": tenant,
            "SPINE_SESSION_SECRET": "fictional-ack-table"})

    def _sign_in(self, handle):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _roster(self, tenant, primary, backup=None):
        body = {"primary_ref": primary[0], "primary_endpoint": primary[1]}
        if backup:
            body.update(backup_ref=backup[0], backup_endpoint=backup[1])
        with self._at(tenant):
            self._sign_in(DESK)
            r = self.client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["revision"]

    def _machine(self, tenant):
        conn = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (tenant,))
        return conn

    def _pages(self, tenant, machine, count):
        """`count` pages from the real sweeps, one per card nobody moved,
        each addressed to the roster's primary of this hour."""
        cards = []
        for _i in range(count):
            card = str(self.owner.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, "
                "'received') RETURNING card_id", (tenant,)).fetchone()[0])
            self.owner.execute(
                "UPDATE spine.cards SET created_at = now() - interval "
                "'300 minutes' WHERE tenant_id = %s AND card_id = %s",
                (tenant, card))
            cards.append(card)
        sweep_stale(machine, tenant_id=tenant)
        sweep_pages(machine, tenant_id=tenant, window_at=AFTER_HOURS)
        pages = []
        for card in cards:
            [(page,)] = self.owner.execute(
                "SELECT p.page_id::text FROM spine.pages p JOIN "
                "spine.escalation_tasks t ON t.tenant_id = p.tenant_id AND "
                "t.task_id = p.subject_id WHERE p.tenant_id = %s AND "
                "t.card_id = %s", (tenant, card)).fetchall()
            pages.append(page)
        return pages

    def _overdue(self, tenant, machine, pages):
        self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - "
                           "interval '1 minute' WHERE tenant_id = %s AND "
                           "page_id = ANY(%s::uuid[])", (tenant, pages))
        sweep_pages(machine, tenant_id=tenant, window_at=AFTER_HOURS)

    def _backup_overdue(self, tenant, pages):
        self.owner.execute(
            "UPDATE spine.page_deliveries SET escalated_at = escalated_at - "
            "interval '2 hours', backup_deadline = backup_deadline - "
            "interval '2 hours' WHERE tenant_id = %s AND "
            "page_id = ANY(%s::uuid[])", (tenant, pages))

    def _try(self, machine, tenant, state, pages):
        """Each page's first try, left in `state`, by the real organ."""
        if state == "submitting":
            # The worker dies between the intent and the result: one page
            # per beat, its try left `submitting` under its lease.
            for _page in pages:
                with self.assertRaises(RuntimeError):
                    page_delivery.beat(machine, tenant_id=tenant,
                                       wire=_Wire("crash"))
            return
        outcome = {"accepted": "ok", "refused": "refuse",
                   "unknown": "lost"}[state]
        wire = _Wire(outcome)
        out = page_delivery.beat(machine, tenant_id=tenant, wire=wire)
        self.assertEqual(out[state], len(pages), out)
        self.assertEqual(wire.sent, [EP_L] * len(pages))

    def _neighbour(self, t, machine):
        """Rev 1 (N, B2) and one page written to N, tried to N, escalated
        to B2 and answered by N, before the table's pages exist."""
        self.assertEqual(self._roster(t, (N, EP_N), (B2, EP_B2)), 1)
        [page] = self._pages(t, machine, 1)
        wire = _Wire("ok")
        self.assertEqual(page_delivery.beat(machine, tenant_id=t,
                                            wire=wire)["accepted"], 1)
        self.assertEqual(wire.sent, [EP_N])
        self._overdue(t, machine, [page])
        self.assertEqual(page_delivery.beat(machine, tenant_id=t,
                                            wire=None)["escalated"], 1)
        self.assertEqual(self._ack(t, page, ("seat", N))[:2],
                         (200, {"page_id": page, "acknowledged_by": N}))
        self.assertEqual(self.owner.execute(
            "SELECT p.contact_ref, p.acked_by, a.slot, a.state, "
            "a.roster_revision, d.phase, d.roster_revision FROM spine.pages "
            "p JOIN spine.page_delivery_attempts a ON a.tenant_id = "
            "p.tenant_id AND a.page_id = p.page_id JOIN "
            "spine.page_deliveries d ON d.tenant_id = p.tenant_id AND "
            "d.page_id = p.page_id WHERE p.tenant_id = %s AND p.page_id = %s",
            (t, page)).fetchall(),
            [(N, N, "primary", "accepted", 1, "backup", 1)])

    def _build(self, key, count):
        """A fresh campus whose `count` table pages are all in state `key`,
        beside one answered neighbour page."""
        t = self._campus(HERE)
        self.campuses = (t, self.there)
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (t,))
        machine = self._machine(t)
        self._neighbour(t, machine)
        rev2 = self._roster(t, (P, EP_P), (B, EP_B))
        pages = self._pages(t, machine, count)
        kind = key[0]
        cascade = key[2] if kind == "escalated" else "backup"
        rev3 = self._roster(t, (L, EP_L),
                            (B2, EP_B2) if cascade == "backup" else None)
        if kind == "no try":
            self.assertEqual(
                page_delivery.beat(machine, tenant_id=t, wire=None),
                {"unconfigured": "adapter (the SMS seam)"})
        elif kind == "first try":
            self._try(machine, t, key[1], pages)
        else:
            self._overdue(t, machine, pages)
            out = page_delivery.beat(machine, tenant_id=t, wire=None)
            moved = "escalated" if cascade == "backup" else "manual"
            self.assertEqual(out[moved], count, out)
            if kind == "escalated" and key[1:] == ("manual_required",
                                                   "backup"):
                self._backup_overdue(t, pages)
                out = page_delivery.beat(machine, tenant_id=t, wire=None)
                self.assertEqual(out["manual"], count, out)
            if kind == "acknowledged by the contact":
                for page in pages:
                    self.assertEqual(self._ack(t, page, ("seat", P))[:2],
                                     (200, {"page_id": page,
                                            "acknowledged_by": P}))
        rev4 = self._roster(t, (N, EP_N), (B2, EP_B2))
        self.assertEqual((rev2, rev3, rev4), (2, 3, 4))
        for page in pages:
            self._assert_in_state(t, page, key)
        return t, pages

    def _assert_in_state(self, t, page, key):
        """The page really is in the row's state, read from its rows."""
        acked, contact = self.owner.execute(
            "SELECT acked_by, contact_ref FROM spine.pages WHERE "
            "tenant_id = %s AND page_id = %s", (t, page)).fetchone()
        tries = self.owner.execute(
            "SELECT slot, try_no, state, roster_revision FROM "
            "spine.page_delivery_attempts WHERE tenant_id = %s AND "
            "page_id = %s ORDER BY slot, try_no", (t, page)).fetchall()
        esc = self.owner.execute(
            "SELECT phase, sealed_cascade, roster_revision FROM "
            "spine.page_deliveries WHERE tenant_id = %s AND page_id = %s",
            (t, page)).fetchall()
        kind = key[0]
        if kind == "no try":
            want = (None, [], [])
        elif kind == "first try":
            want = (None, [("primary", 1, key[1], 3)], [])
        elif kind == "escalated":
            want = (None, [], [
                (key[1], key[2], 3 if key[2] == "backup" else None)])
        else:
            want = (P, [], [("backup", "backup", 3)])
        self.assertEqual((contact, acked, tries, esc), (P,) + want, key)

    # ── the asking ─────────────────────────────────────────────────────
    def _asker(self, index):
        return [("seat", P), ("seat", L), ("seat", B2), ("seat", B),
                ("seat", N), ("seat", DESK), ("seat", V), ("padded", PADDED),
                ("elsewhere", P), ("seat", O), ("seat", O2),
                ("deactivated", P)][index]

    def _ack(self, t, page, asker):
        """Ask as `asker`; return (status, body, before, after), where the
        two snapshots bracket the request alone."""
        how, handle = asker
        with self._at(t):
            if how == "seat":
                self._sign_in(handle)
            elif how == "padded":
                self.client.cookies.clear()
                r = self.client.post("/api/console/session/login",
                                     json={"handle": handle, "password": PW})
                self.assertEqual((r.status_code, r.json()["detail"]),
                                 (401, SIGN_IN_REFUSED))
            elif how == "elsewhere":
                with self._at(self.there):
                    self._sign_in(handle)
            elif how == "deactivated":
                self._sign_in(handle)
                self.owner.execute(
                    "UPDATE spine.operators SET active = false WHERE "
                    "tenant_id = %s AND handle = %s", (t, handle))
            before = self._snapshot()
            r = self.client.post(f"/api/console/pages/{page}/acknowledge",
                                 json={})
            after = self._snapshot()
        return r.status_code, r.json(), before, after

    def _snapshot(self):
        """Every row of the five page tables, and every table's count."""
        rows = {}
        for table, order in (("pages", "page_id"),
                             ("page_deliveries", "page_id"),
                             ("page_delivery_attempts", "attempt_id"),
                             ("page_manual_fallbacks", "action_id"),
                             ("event_staging", "staging_id")):
            rows[table] = [r for (r,) in self.owner.execute(
                f"SELECT to_jsonb(x) FROM spine.{table} x WHERE "
                f"x.tenant_id = ANY(%s::uuid[]) ORDER BY x.tenant_id, "
                f"x.{order}", (list(self.campuses),))]
        counts = self.owner.execute(" UNION ALL ".join(
            f"SELECT '{t}', count(*) FROM spine.\"{t}\"" for t in self.tables
        )).fetchall()
        return rows, dict(counts)

    def _assert_refused(self, cell, page, got):
        status, body, before, after = got
        if cell == STORE:
            cell = (409, f"no UNACKED page {page!r} in this campus — it may "
                         "be already acknowledged, or not exist. Nothing was "
                         "written")
        self.assertEqual((status, body), (cell[0], {"detail": cell[1]}))
        self.assertEqual(after, before, "a refusal wrote")

    def _assert_admitted(self, page, handle, got):
        status, body, (rows, counts), (rows2, counts2) = got
        self.assertEqual((status, body),
                         (200, {"page_id": page, "acknowledged_by": handle}))
        answered = [p for p in rows2["pages"] if p["page_id"] == page]
        self.assertEqual([(p["acked_by"], p["acked_at"] is None)
                          for p in answered], [(handle, False)])
        want = [dict(p, acked_by=handle, acked_at=answered[0]["acked_at"])
                if p["page_id"] == page else p for p in rows["pages"]]
        self.assertEqual(rows2["pages"], want, "another page moved")
        for table in ("page_deliveries", "page_delivery_attempts",
                      "page_manual_fallbacks"):
            self.assertEqual(rows2[table], rows[table], table)
        new = [s for s in rows2["event_staging"]
               if s not in rows["event_staging"]]
        self.assertEqual(len(rows2["event_staging"]),
                         len(rows["event_staging"]) + 1)
        self.assertEqual(
            [(s["literal"], s["payload"]["page_id"], s["payload"]["_actor"])
             for s in new],
            [("page.acknowledged", page, {"type": "human", "ref": handle})])
        self.assertEqual(counts2, dict(counts, event_staging=counts[
            "event_staging"] + 1))

    # ── the witnesses ──────────────────────────────────────────────────
    def test_the_table_has_a_row_for_every_declared_delivery_state(self):
        declared = {
            "first try": _check_values(self.owner, "page_delivery_attempts",
                                       "state"),
            "escalated phase": _check_values(self.owner, "page_deliveries",
                                             "phase"),
            "escalated cascade": _check_values(self.owner, "page_deliveries",
                                               "sealed_cascade"),
        }
        rows = {
            "first try": {k[1] for k in TABLE if k[0] == "first try"},
            "escalated phase": {k[1] for k in TABLE if k[0] == "escalated"},
            "escalated cascade": {k[2] for k in TABLE if k[0] == "escalated"},
        }
        self.assertEqual(rows, declared)
        self.assertEqual({len(cells) for cells in TABLE.values()},
                         {len(ASKERS)})
        # The padded asker cannot be a seat: the directory refuses it.
        t = self._campus(())
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._seat(t, PADDED)

    def test_who_may_acknowledge_a_page_in_each_delivery_state(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        # The other campus: the contact's handle is a seat there, and its
        # rosters name O and O2 at the same revision numbers as here.
        asked_cells = []
        self.there = self._campus(THERE)
        for _rev in (1, 2, 3, 4):
            self._roster(self.there, (O, EP_O), (O2, EP_O2))
        for key, cells in TABLE.items():
            with self.subTest(state=key):
                admitted = [i for i, c in enumerate(cells) if c == ADMIT]
                t, pages = self._build(key, 1 + len(admitted))
                asked = iter(pages[1:])
                order = [i for i in range(len(ASKERS))
                         if self._asker(i)[0] != "deactivated"
                         and cells[i] != ADMIT] + admitted + [
                    i for i in range(len(ASKERS))
                    if self._asker(i)[0] == "deactivated"]
                for i in order:
                    asked_cells.append((key, i))
                    with self.subTest(state=key, asker=ASKERS[i]):
                        asker = self._asker(i)
                        page = next(asked) if cells[i] == ADMIT else pages[0]
                        got = self._ack(t, page, asker)
                        if cells[i] == ADMIT:
                            self._assert_admitted(page, asker[1], got)
                        else:
                            self._assert_refused(cells[i], page, got)
        self.assertEqual(sorted(asked_cells), sorted(
            (key, i) for key in TABLE for i in range(len(ASKERS))),
            "a cell of the table was never asked")



class PageAckSeatTableAsTheOwner(PageAckSeatTable):
    """The same table, the route connecting as the database's owner, where
    row security does not bind: the campus filters the rule writes itself
    are then the only thing between this campus's page and another
    campus's roster (the console's own comment records that a deployed
    console has connected so)."""

    ROUTE_DSN = db_util.DSN

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._connect()


if __name__ == "__main__":
    unittest.main()
