"""The fictional campus the wiring slice's witnesses share (#502 slice 2).

Test support, never product. A hall of residents with dialable fictional numbers (area code 415 and `555 01xx`, the form the
adapter and the provider fake both admit), an on-call roster, a page owed from the product's own sweeps, and a
drafted notice: the same fixture shape as `test_withdrawn_fallback` (`assess_and_draft`, the machine's own drafting
step, is the fixture; every human act is a console route on whatever client the caller holds: the in-process
`TestClient` or an `httpx.Client` on a started API).

`ACCOUNT`, `SECRET` and `SENDER` are the loopback wire's own placeholders, COPIED from `notify/wires.py` on purpose:
the provider fake must be configured with what the started worker will present, and the started worker takes a port
and nothing else. `test_wired_worker` asserts the two copies agree. The secret is a placeholder, not a key: no key
exists anywhere in this repository.
"""
from __future__ import annotations

import base64
import itertools
import uuid
from datetime import datetime, timedelta, timezone

from packages.spine.escalation import sweep_stale
from packages.spine.notify.draft import assess_and_draft
from packages.spine.paging import sweep_pages
from packages.spine.tests import db_util

T1 = db_util.TENANT
#: Before the database's own clock: a mirrored belief may not claim freshness from the future.
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)
RELEASE = "wired-campus/v1"
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
OWNER = "ops-lead"
ONCALL, EP_ONCALL = "wired-oncall", "+16175550142"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731

#: The loopback wire's placeholders (`notify/wires.py`), copied: see the module docstring.
ACCOUNT = "loopback-fake-account"
SECRET = "loopback-fake-placeholder-not-a-key"
SENDER = "+12025550100"

_numbers = itertools.count(101)
_notice_cards: dict[str, str] = {}


def letters() -> str:
    """An id fragment with no digits: a digit run is phone-shaped, and 0111's guard refuses a graph node id that
    could reach a person."""
    return uuid.uuid4().hex[:8].translate(str.maketrans("0123456789", "ghijklmnop"))


def number() -> str:
    """The next resident number, area code 415 and `555 01xx`."""
    n = next(_numbers)
    if n > 199:
        raise AssertionError("the campus ran out of fictional numbers")
    return f"+1415555{n:04d}"


def needles(endpoint: str) -> list[str]:
    """The spellings of an endpoint a log, a row or a seal must never carry: digits only, and the `+` encoded."""
    digits = endpoint.lstrip("+")
    return [digits, "%2B" + digits, "%2b" + digits]


def secret_needles() -> list[str]:
    """The credential raw, and as Basic auth carries it: `base64(account:secret)`, which does not contain it."""
    pair = base64.b64encode(f"{ACCOUNT}:{SECRET}".encode("ascii")).decode("ascii")
    return [SECRET, pair]


def open_release(conn) -> str:
    """The campus's graph release, in force for the class's database. Returns the ontology release."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
        ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
            "VALUES (%s,'graph','founder (#502)','2026-11-25','the wired campus')", (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
            "VALUES (%s,%s,%s,%s)",
            (T1, RELEASE, ontology, '{"source":"synthetic fixture","ingestion_run":"wired"}'))
        cur.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Wired On-Call', "
            "crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
            (T1, ONCALL, PW))
    return ontology


def _person(cur, ref, space, endpoint, *, high_need=False):
    if high_need:
        cur.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, target_ref, target_kind, relation, "
            "placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
            (T1, ref, space, NOW - timedelta(days=5)))
    else:
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, "
            "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (T1, ref, space, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
    cur.execute(
        "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
        "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s)",
        (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))


def drafted(conn, ontology, people, *, urgency="urgent"):
    """A card and its drafted notice for one hall whose residents are `people`: `{ref: {"high_need": bool,
    "endpoint": str}}` (each key optional; the endpoint defaults to the next campus number). SMS contacts only.
    Returns the notice id and each person's number."""
    tag = letters()
    space = f"space-wired-{tag}"
    phones = {}
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T1, RELEASE, ontology, space, f"Wired Hall {tag}"))
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id", (T1,))
        card = str(cur.fetchone()[0])
        for ref, how in people.items():
            phones[ref] = how.get("endpoint") or number()
            _person(cur, ref, space, phones[ref], high_need=how.get("high_need", False))
    out = assess_and_draft(conn, tenant_id=T1, card_id=card, entities=[space], owner_ref=OWNER, now=NOW,
                           urgency=urgency)
    if out["recipient_count"] != len(people):
        raise AssertionError(f"the draft did not name every resident: {out}")
    _notice_cards[out["notice_id"]] = card
    return out["notice_id"], phones


def sign_in(client):
    client.cookies.clear()
    r = client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
    if r.status_code != 200:
        raise AssertionError(r.text)


def approve(client, notice):
    sign_in(client)
    card = _notice_cards.get(str(notice))
    if card is None:
        import os
        import psycopg
        with psycopg.connect(os.environ.get("SPINE_DATABASE_URL", db_util.DSN),
                             autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                cur.execute("SELECT card_id::text FROM spine.notices "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, str(notice)))
                row = cur.fetchone()
                if row is not None:
                    card = row[0]
    body = {"reason": "the outage affects this hall"}
    if card is not None:
        rd = client.get(f"/api/console/cards/{card}/notices")
        if rd.status_code == 200:
            for n in rd.json()["notices"]:
                if n["notice_id"] == str(notice) and n.get("rendering_hash"):
                    body["rendering_hash"] = n["rendering_hash"]
                    break
    r = client.post(f"/api/console/notices/{notice}/approve", json=body)
    if r.status_code != 200:
        raise AssertionError(r.text)


def set_roster(client):
    sign_in(client)
    r = client.put("/api/console/oncall/roster", json={"primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
    if r.status_code != 200:
        raise AssertionError(r.text)


def breach_page(conn) -> str:
    """One page from the real sweeps (`test_page_delivery._breach_page`'s): a card stuck past its clock, its
    task, its after-hours page. Returns the page id."""
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') RETURNING card_id", (T1,))
        card = str(cur.fetchone()[0])
        cur.execute("UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                    "WHERE tenant_id = %s AND card_id = %s", (T1, card))
    sweep_stale(conn, tenant_id=T1)
    sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id::text FROM spine.pages p JOIN spine.escalation_tasks t "
            "ON t.tenant_id = p.tenant_id AND t.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND t.tenant_id = %s AND t.card_id = %s", (T1, T1, card))
        return cur.fetchone()[0]


def rows(conn, notice) -> dict:
    """`{recipient: (state, detail, receipt_ref, accepted_at, updated_at)}` of the notice's SMS rows."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT recipient_ref, state, coalesce(detail,''), receipt_ref, accepted_at, updated_at "
            "FROM spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms'",
            (T1, notice))
        return {r[0]: tuple(r[1:]) for r in cur.fetchall()}


def attempts(conn, page) -> list[tuple]:
    """`[(slot, try_no, state, provider_ref)]` of the page's delivery attempts, by try."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT slot, try_no, state, provider_ref FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s ORDER BY slot, try_no", (T1, page))
        return cur.fetchall()


def notice_state(conn, notice):
    with conn.cursor() as cur:
        cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
        state = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id = %s "
                    "AND payload_ref->>'notice_id' = %s", (T1, notice))
        return state, cur.fetchone()[0]


def tasks(conn, notice) -> dict:
    """`{member: [(reason, open)]}` of the notice's restore-reach tasks."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT member_ref, reason, resolved_at IS NULL FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY opened_at", (T1, notice))
        out: dict = {}
        for m, reason, open_ in cur.fetchall():
            out.setdefault(m, []).append((reason, open_))
        return out


def seals_text(conn, since_seq=0) -> str:
    """Every staged seal's payload of the send and page words, as one text, for a search of what must not be
    in it."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT payload::text FROM spine.event_staging WHERE tenant_id = %s AND literal = ANY(%s)",
            (T1, ["delivery.state_changed", "page.delivery_attempted", "delivery.endpoint_suppressed",
                  "notice.dispatched"]))
        return "\n".join(p for (p,) in cur.fetchall())


def details_text(conn) -> str:
    with conn.cursor() as cur:
        cur.execute("SELECT coalesce(detail,'') FROM spine.delivery_projections WHERE tenant_id = %s", (T1,))
        return "\n".join(d for (d,) in cur.fetchall())


def db_now(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT now()")
        return cur.fetchone()[0]
