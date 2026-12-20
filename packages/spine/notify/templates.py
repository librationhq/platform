"""The words a member reads: SELECTED from a release, FILLED from the record.

**THE FOUNDER'S RULING D-086 (2026-08-17), verbatim:** *"Ratified templates
+ the record's facts — the machine SELECTS a ratified template and FILLS it
from the card; it never authors member-facing prose."* He refused the
ninth-U-step reading with its reason: *"it would put a model's prose in front
of a frightened person, the one place this architecture has always refused to
let a model speak."*

So nothing in this module composes a sentence. It picks one of the founder's,
by a key the notice already carries, and substitutes facts the record already
holds. The only strings it can produce are a ratified body with its slots
filled — or an exception.

**THIS IS THE ONLY PRODUCTION MODULE THAT READS THE STORE, AND THAT IS A
WITNESSED FACT RATHER THAN A CONVENTION.** `understand/taxonomy.py` states
the discipline for the taxonomy — *"THE VOCABULARY IS DATA, AND THIS IS THE
ONLY MODULE THAT READS IT"* — and states it as prose. Here it is held by
`test_notice_templates.py::OnlyReader`, a source scan over
`packages/spine/**/*.py` minus the test package: no other production module
may name `spine.notice_templates`, and none may read a template `body`. A
second reader is a second place for the selection rule to drift.

**THE SCAN'S RESIDUAL, DISCLOSED RATHER THAN IMPLIED AWAY:** it matches the
table name and the `body` column as source TEXT, so a query assembled from
fragments, a name reached through a view, or `psql` at a console are all
outside it — and the TEST package is exempt by construction, because the
witnesses have to seat and read fixture rows to drive anything at all. What
the scan CAN do is make a second production reader impossible to add
silently, which is the failure it exists for.

── THE SELECTION KEY, AND WHY IT IS THESE TWO FACTS ────────────────────
`(urgency, harm_correction)`. The derivation is written out in 0103's header
§3 and is not repeated here, but its shape is: they are the only two
content-bearing facts a notice already carries; they are exactly the two
byte-identities F-D measured (a critical evacuation reading like a routine
notice; a confession reading like the notice it corrects); and they are the
only two axes the founder's own drawn bodies distinguish. `safety_adjacent`
is EXCLUDED as a delivery fact (Q-38's opt-out carve-out — it answers "may we
reach them", never "what do they need to be told"), and `issue_class` is
excluded as a LIMIT, not a design: no table anywhere carries a card's leaf or
resolved entity, and a leaf→noun map is 37 more of his sentences.

── THE FILL IS PERSON-DATA-CLEAN BY TWO INDEPENDENT FACTS ──────────────
① **`{place}` is read through the NAMEABLE partition** (`understand/
   prompts.py`), which is an ALLOW-LIST of the 14 entity types *"a person
   reporting that something is broken could be describing"* — and its own
   comment says why the direction matters: *"Excluding known furniture would
   paste every FUTURE type into a prompt by default — including `member_ref`,
   which the ontology marks `{"lifecycle": "runtime_only", "opaque": true}`
   and which is A PERSON."* `test_prompts` holds `NAMEABLE | FURNITURE` TOTAL
   over the ratified ontology, so a type the release gains goes RED naming
   it. This module inherits that pinned law rather than restating it.
② **Every value and every rendered body passes `pii.non_fictional_pii`**,
   the ONE register the repo-wide source scan and the pipeline's runtime
   precondition both read. The two checks are NOT redundant and it is worth
   saying which is which: the FILL check sees a dirty graph label and stops
   it before it is ever persisted; the RENDER check sees a dirty TEMPLATE
   BODY, which no fill check can ever look at. Dropping either leaves a real
   path open, and both are driven.

**⚠ A PERSON'S NAME IS NOT COVERED BY EITHER OF THEM, AND THE FIRST VERSION
OF THIS PARAGRAPH CLAIMED IT WAS.** It said *"what keeps a person's NAME out
of a body is ①, the type gate"* — and a door was right to refuse it. ① keeps
out the `member_ref` TYPE, the ontology's runtime person handle. **It cannot
audit a LABEL.** A `space` node of a ratified graph release labelled with a
person's name is a NAMEABLE node, passes ①, and `non_fictional_pii` cannot
see it either (`pii.py`'s own words: *"names — no regex separates a fictional
surname from a real one"*). So the honest statement is: **nothing in this
module keeps a person's name out of a member-facing body if a graph release
put one in a node label.** That residual belongs to the RELEASE's
ratification — a graph release is a founder-ratified, immutable, provenance-
bearing artifact (§6.1), and what its labels say is decided there, once,
under a name. Written out because the false version would have let a reader
relax the one gate that IS real.

② does cover the two things it names, on BOTH resolvers, and the `{campus}`
half is easy to forget: a `spine.tenants.display_name` carrying a real-looking
phone or address is refused at the fill exactly as a graph label is. Driven.

── RATIFIED vs CANDIDATE ───────────────────────────────────────────────
`render_body` REFUSES a `BUILD_AUTHORED` row. Not "warns", not "marks" —
refuses. The seven rows 0103 ships are all candidates;
`A45_NOTICE_TEMPLATES.md` carries them for his hand, and his ruling arrives
as a NEW RELEASE (`authority` can never be UPDATEd — the store is
INSERT-only).

**THE CLAIM IS ABOUT `render_body`, AND IT USED TO BE WIDER THAN THE CODE.**
It read *"a candidate cannot become member-facing bytes on any surface, in
any artifact, on any wire"* — which a door refused, because `render`
immediately below is PUBLIC, pure, and checks neither authority nor
person-data, and this module's own witnesses call it on candidate bodies to
compare two of them. `render` is the substitution PRIMITIVE; `render_body` is
the guarded door, and only the guarded door reads the store. What the source
scan makes true is the load-bearing half: **no production module other than
this one can read a template `body` at all**, so every production path to
member-facing bytes goes through `render_body` and meets the refusal.
**DATED 2026-09-30 — "every production path" is now one path short, and
said so here.** The ride-back ask (`ride_back.py`; the founder's rulings
134–137) texts a reporter and serves them a page in words that are NOT this
store's: they are the founder's seated sentences
(`exchange/SEATED_SENTENCES_2026-09-24.md` §1), held as constants in that
module byte for byte and pinned against the seated file by its witnesses.
Its one fill, `{place}`, is `_place` below — the same NAMEABLE gate and the
same person-data register. No module but this one still reads a template
`body`; the claim above holds of the notice templates, not of every
member-facing byte.

── PIECE 2 IS BUILT, AND THIS IS WHERE IT MEETS THIS MODULE ────────────
D-086 clause (2) landed with 0106: `notify/compose.py::rendering_artifact`
calls `render_body` below at approval time and binds the rendered bytes —
with the selection and the operator's `instruction` — into `artifact_hash`
BEFORE the signature; `notify/send.py::_drive_queued` sources the wire text
FROM THAT SAME SIGNED ARTIFACT (recomputing the hash, or refusing) and its
literal is gone; and `spine.notices`' four content columns
(`template_release/template_id/template_slots/instruction`) are sealed
after approval by 0106's trigger. The fork F-D named is decided as
F-A45-7's (a): the signed body is PERSON-FREE and the per-recipient
capability link (`{base}/n/{page_token}`) is appended at send time OUTSIDE
the signed bytes — the artifact records that rule, never a person's token.
The `{instruction}` slot (A45 Q1(a), `notice-templates/v2`) fills at
RENDER from the notice's own column: typed text plus one trailing space
when non-empty, nothing at all when NULL — so an empty slot renders his v1
bytes exactly. What is still NOT here: the console field where the typing
happens (piece 3), and with it the draft-side person-data lint over the
typed line — until then the finished-body scan in `render_body` is the one
gate over it, at approval and again wherever the body is re-rendered.
"""
from __future__ import annotations

import json
import re
from collections.abc import Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from types import MappingProxyType
from unittest.mock import Base as _MockBase

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None

from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.prompts import NAMEABLE, graph_release_in_force

#: Ratified U4 urgency classes (`notify/compose.py::URGENCY_CLASSES`).
URGENCY_CLASSES = ("routine", "elevated", "urgent", "critical")


_UNSET = object()
_TYPE_DIR = type.__dir__
_EXC_TB_GET = BaseException.__traceback__.__get__


def _safe_type_name(t: type) -> str:
    """Return a bounded ASCII-identifier type name, failing safe to `'<type>'`
    on metaclass `@property __name__` exceptions, non-str/oversized names,
    ANSI/control/whitespace characters, or PII-shaped names."""
    try:
        name = t.__name__
    except Exception:
        return "<type>"
    if (
        type(name) is str
        and 0 < len(name) <= 64
        and name.isascii()
        and name.isidentifier()
    ):
        return name
    return "<type>"


def _bracketed_type_name(t: type) -> str:
    name = _safe_type_name(t)
    return name if name == "<type>" else f"<{name}>"


def _is_mock(value) -> bool:
    return issubclass(type(value), _MockBase)


def _flag_is_bad(value, *, allow_mock: bool = False) -> bool:
    """Fail-closed check for psycopg `closed`/`broken` flags: permits only
    exact `False`, exact `int` `0`, or (only when `allow_mock=True`) a genuine
    `unittest.mock.Base` leaf."""
    t = type(value)
    if allow_mock and issubclass(t, _MockBase):
        return False
    if t is bool:
        return value
    if t is int:
        return value != 0
    return True


def _read_closed(conn, *, message: str):
    try:
        return conn.closed
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "closed" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_broken(conn, *, message: str):
    try:
        return conn.broken
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "broken" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_autocommit(conn, *, message: str):
    try:
        return conn.autocommit
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "autocommit" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_info(conn, *, message: str):
    try:
        return conn.info
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "info" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_tx_status(info, *, message: str):
    try:
        return info.transaction_status
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(info))
        if (
            tb is None
            or tb.tb_next is not None
            or "transaction_status" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _exact_tx_status(value):
    """Return the matching `TransactionStatus` member by identity, or `None`."""
    if _PgTransactionStatus is None:
        return None
    for member in _PgTransactionStatus:
        if value is member:
            return member
    return None


def _safe_label(value, *, fallback: str = "<redacted>") -> str:
    """Format an identifier for error messages ONLY when it is an exact `str`
    carrying zero non-fictional PII; otherwise return a redacted/type-only
    placeholder (#3636)."""
    if type(value) is not str:
        return _bracketed_type_name(type(value))
    if non_fictional_pii(value):
        return fallback
    return repr(value)


def _safe_notice_id(notice_id) -> str:
    if type(notice_id) is str:
        try:
            return repr(require_canonical_uuid(notice_id, field="notice_id"))
        except ValueError:
            pass
    return _safe_label(notice_id)


def _check_conn_health(conn):
    """Zero-SQL fail-closed connection health check (#3566, #3637, #3708).

    Returns `(tx_status_member_or_None, autocommit_value)` for `_read_snapshot`.
    Never short-circuits parent `_MockBase` doubles (`conn`, `conn.info`); only
    permits `_MockBase` leaf attributes when `conn` itself is a genuine
    `_MockBase` double.
    """
    if conn is None:
        raise RuntimeError(
            "template read refused: connection is closed or broken"
        )
    conn_is_mock = _is_mock(conn)
    conn_closed = _read_closed(
        conn, message="template read refused: connection is closed or broken"
    )
    conn_broken = _read_broken(
        conn, message="template read refused: connection is closed or broken"
    )
    if (
        conn_closed is not _UNSET
        and _flag_is_bad(conn_closed, allow_mock=conn_is_mock)
    ) or (
        conn_broken is not _UNSET
        and _flag_is_bad(conn_broken, allow_mock=conn_is_mock)
    ):
        raise RuntimeError(
            "template read refused: connection is closed or broken"
        )
    autocommit = _read_autocommit(
        conn,
        message="template read refused: connection autocommit state is invalid",
    )
    if autocommit is not _UNSET and not (conn_is_mock and _is_mock(autocommit)):
        if not (
            autocommit is True
            or autocommit is False
            or (type(autocommit) is int and autocommit == 0)
        ):
            raise RuntimeError(
                "template read refused: connection autocommit state is invalid "
                f"({_safe_type_name(type(autocommit))})"
            )
    info = _read_info(
        conn, message="template read refused: connection info is unavailable"
    )
    if info is _UNSET and autocommit is _UNSET:
        return None, _UNSET
    if info is _UNSET or info is None:
        raise RuntimeError(
            "template read refused: connection info is unavailable"
        )
    tx_status = _read_tx_status(
        info,
        message="template read refused: connection transaction_status is invalid",
    )
    if conn_is_mock and _is_mock(info) and _is_mock(tx_status):
        return None, autocommit
    if _PgTransactionStatus is None:
        return None, autocommit
    if tx_status is _UNSET:
        raise RuntimeError(
            "template read refused: connection transaction_status is invalid"
        )
    status = _exact_tx_status(tx_status)
    if status is None:
        raise RuntimeError(
            "template read refused: connection transaction_status is invalid "
            f"({_safe_type_name(type(tx_status))})"
        )
    if status is _PgTransactionStatus.IDLE:
        if autocommit is _UNSET:
            raise RuntimeError(
                "template read refused: connection autocommit state is invalid "
                "(missing)"
            )
        return status, autocommit
    if status is _PgTransactionStatus.INTRANS:
        return status, autocommit
    raise RuntimeError(
        f"template read refused: connection transaction_status is "
        f"{status.name} (expected IDLE or INTRANS)"
    )


@contextmanager
def _read_snapshot(conn, *, atomic_on_autocommit: bool = False, _health=None):
    """Run template reads in a bounded ``REPEATABLE READ, READ ONLY`` snapshot
    without leaking an open transaction (#3322, #3566, #3637, #3708)."""
    status, autocommit = _check_conn_health(conn) if _health is None else _health
    if status is None or _PgTransactionStatus is None:
        yield
        return
    if status is _PgTransactionStatus.IDLE:
        if _is_mock(conn) and _is_mock(autocommit):
            yield
            return
        if autocommit is True and not atomic_on_autocommit:
            yield
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    yield

#: 0103's two authority classes, spelled once. **The word `BUILD_AUTHORED`
#: is A35/A43/A44's house term** — "the build wrote this, he has not ruled
#: it" — and NOT a reference to `web/src/console/lexicon.ts`'s class of that
#: name, which A35 DELETED (its own guard demanded a deletion rather than an
#: emptying). An earlier version of this comment cited that class and would
#: have sent the next reader to a file where the name no longer appears.
CANDIDATE = "BUILD_AUTHORED"
RATIFIED = "FOUNDER_RATIFIED"

#: 0075's NULL urgency, given a word because a null cannot key a row. The
#: definition is the COLUMN's own — *"NULL = unclassified, which is NOT held
#: at quiet hours"* — carried, never re-read.
UNCLASSIFIED = "unclassified"


class NoLawfulTemplate(ValueError):
    """No ratified sentence covers this notice's shape, so it gets none.

    **THIS IS A REFUSAL, AND THE ALTERNATIVE IS WHY.** The lawful-looking
    alternative is to fall back to `send.py`'s literal — which is precisely
    the state F-D measured: a critical evacuation byte-identical to a routine
    notice. A silent fallback would make the template store decorative on
    exactly the shapes nobody remembered to cover.

    **§8.4 AND WHAT AN OPERATOR ACTUALLY SEES, said plainly rather than
    dressed up.** Canon's on-call law is *"safe degradation and honest
    visibility, never a pretended NOC."* ~~At T0 there is no pager anywhere
    in `packages/`~~ — the page lane landed 2026-08-28 (`paging.py`, the
    seam), but this refusal's class is not among its ruled triggers — so the
    honest visibility this refusal gets is: the message NAMES the exact missing
    (release, urgency, lineage) triple, and `worker.py::_understand`'s
    per-card `except` records `f"{type(exc).__name__}: {exc}"` into the
    beat's `failures` list. The card is left where the beat found it — a
    strand, the same one `walk.py` already declares for a mid-pass failure.
    **WHAT IS NOT BUILT:** a first-class operator task for a card the machine
    could not give words to. The two lawful closes are named and neither is
    invented here — a `triage_review` re-entry from `triaged` (a statespec
    edge, which is sealed structure and his), or a `restore_reach`-shaped
    task row with its own console read. Building either without a ruling
    would be inventing a lane.
    """


class UnratifiedTemplate(ValueError):
    """The selected sentence is the BUILD's, and it may not reach a person."""


class PersonDataInNotice(ValueError):
    """A slot value or a template body carries real-looking person-data.

    Names the KIND and the WHERE, never the value — `pii.py`'s discipline,
    because a value echoed into a traceback commits the leak the guard exists
    to prevent.
    """

    def __init__(self, *, where: str, kinds: list[str]):
        self.where = where
        self.kinds = kinds
        super().__init__(
            f"non-fictional person-data ({', '.join(kinds)}) in {where} of a "
            "member-facing notice; this is a fictional-only system "
            "(@example.edu / 555-01xx only) and a real person's contact "
            "details must never be sent to a campus as campus news")


@dataclass(frozen=True)
class Selection:
    """Which of his sentences serves this notice, and what fills it."""

    release_id: str
    template_id: str
    slots: dict[str, str]


def release_in_force(conn) -> str | None:
    """The notice-template release this campus's notices are written from.

    **AUTHORITY FIRST, THEN RECENCY — AND THE FIRST KEY IS A DOOR'S FINDING,
    NOT A REFINEMENT.** The first version of this function was
    `resolve._release_in_force`'s rule verbatim: *most recently ratified, the
    id as tiebreak*. That rule is right for the taxonomy and the graph, where
    every release in the registry is ratified by definition. **It is wrong
    here, because this registry deliberately holds UNRATIFIED releases** —
    the candidate sheets, which is the whole shape of D-086's *"the words
    themselves never ship unratified"*.

    Driven by the door: seat the founder's `v1` (FOUNDER_RATIFIED, in force),
    then land the NEXT candidate sitting as `v2` — and `v2` won. Every
    sentence he had ratified was demoted by a sheet nobody had ruled: a
    critical draft selected `v2`'s candidate row and died at `render_body`,
    and any shape `v2` did not cover refused outright. **The next candidate
    sitting after A45 returns would have silently un-seated his whole
    release.** That contradicts D-086 in its own words.

    So the order carries authority first: **a release holding at least one
    FOUNDER_RATIFIED row outranks EVERY release holding none**, and recency
    decides only within a class. Consequences, both intended:
      · a candidate release can never displace ratified words — the property
        the door proved missing;
      · while NO release is ratified (today — all seven of 0103's rows are
        candidates), the candidate releases still order by recency, so the
        store works, `select_and_fill` answers, and drafting is unaffected.

    **WHY A PREDICATE ON CONTENT RATHER THAN A COLUMN ON `spine.releases`.**
    It is `taxonomy.load_release`'s own shape, one release over: that reader
    refuses a release carrying no leaves because *"a release with no leaves
    must not read as 'no leaf is valid'"* — the READER asks whether the
    release carries usable content. Here "usable" means "his". Putting
    ratification on `spine.releases` instead is a real alternative with a
    real argument, and it is A45's flag **F-A45-8** rather than a decision
    this function may make.

    **`None` IS AN ANSWER**, and it is the honest one for a database with no
    template release at all: `select_and_fill` turns it into a
    `NoLawfulTemplate` naming what is missing, rather than raising a
    different exception from a different layer for the same fact.

    Global, like the taxonomy — no tenant predicate, because 0103's store is
    platform vocabulary and the one per-campus word in it is a SLOT.
    """
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            # `has_ratified DESC` is the whole cure and it is one line. The two
            # remaining keys are unchanged and still `resolve._release_in_force`'s
            # — `ratified_at` before `release_id`, because a door already fixed a
            # string-sort bug where `…/v10` lost to `…/v9`.
            cur.execute(
                "SELECT release_id FROM ("
                "  SELECT r.release_id, r.ratified_at, EXISTS ("
                "    SELECT 1 FROM spine.notice_templates t "
                "     WHERE t.release_id = r.release_id "
                "       AND t.authority = 'FOUNDER_RATIFIED') AS has_ratified "
                "  FROM spine.releases r WHERE r.kind = 'notice_templates') s "
                "ORDER BY has_ratified DESC, ratified_at DESC, release_id DESC "
                "LIMIT 1")
            row = cur.fetchone()
    return row[0] if row else None


def _campus(conn, *, tenant_id: str, entities) -> str:
    """`{campus}` — the institution's own name, from its own row.

    `spine.tenants.display_name` and not the graph's `campus` node: the
    column is `NOT NULL` and there is exactly one row per tenant, while a
    graph release is free to carry no campus node at all or several. The
    signature under a notice must never be the thing that could not be
    resolved.
    """
    health = _check_conn_health(conn)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, _health=health):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT display_name FROM spine.tenants "
                        "WHERE tenant_id = %s", (tenant_id,))
            row = cur.fetchone()
    if row is None:
        # Unreachable through `compose_notice` (its INSERT has an FK to this
        # row), and refused anyway rather than returning a name nobody has.
        raise NoLawfulTemplate(
            f"tenant {tenant_id!r} has no row, so the notice has no "
            "institution to sign it")
    return row[0]


def _place(conn, *, tenant_id: str, entities) -> str:
    """`{place}` — the label of the ONE thing this notice is about.

    **EXACTLY ONE, and that is §5.1's gate rather than a rule invented
    here.** `walk.py` resolves a confident card to a single entity — U3 is a
    RANKED resolution whose gate is the top-1/top-2 gap, so a report
    implicating two entities trips `_ambiguous` and goes to a human. A body
    that named one place while the notice covered two would be a false
    record; a body that named two would be the machine composing.

    **THE LABEL COMES THROUGH THE NAMEABLE GATE**, which is what makes it a
    campus fact rather than a person. `graph.nodes` is the DEFINER view
    (0031) that already excludes the `hypothesis` quarantine by PRIVILEGE,
    and `node_type = ANY(NAMEABLE)` excludes `member_ref` and the other nine
    furniture types by an allow-list `test_prompts` holds TOTAL.
    """
    health = _check_conn_health(conn)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, atomic_on_autocommit=True, _health=health):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
        if isinstance(entities, (str, bytes, bytearray)) or not isinstance(
            entities, Sequence
        ):
            raise NoLawfulTemplate(
                "this notice's template names a place and the draft supplied "
                f"a non-sequence entities value ({type(entities).__name__})"
            )
        n_entities = len(entities)
        if n_entities != 1:
            raise NoLawfulTemplate(
                f"this notice's template names a place and the draft supplied "
                f"{n_entities} entities: §5.1's U3 gate resolves a confident "
                "card to exactly one, and the machine may not choose between "
                "two or invent one from none")
        entity = entities[0]
        if type(entity) is not str:
            raise NoLawfulTemplate(
                "this notice's place entity must be a plain text node id "
                f"(got {type(entity).__name__})")
        release = graph_release_in_force(conn)
        if release is None:
            raise NoLawfulTemplate(
                "no graph release is in force, so there is no ratified name for "
                "the place this notice is about")
        if type(release) is not str:
            raise NoLawfulTemplate(
                "graph release id must be plain text "
                f"(got {type(release).__name__})")
        with conn.cursor() as cur:
            cur.execute("SELECT label FROM graph.nodes WHERE release_id = %s "
                        "AND node_id = %s AND node_type = ANY(%s)",
                        (release, entity, sorted(NAMEABLE)))
            row = cur.fetchone()
    if row is None:
        raise NoLawfulTemplate(
            f"the supplied entity is not a NAMEABLE node of graph release "
            f"{_safe_label(release)}: a notice's place is a ratified campus fact, and "
            "routing furniture (a duty seat, an escalation policy, a "
            "member_ref) is never a place a person is told about")
    return row[0]


#: slot name → the fact in the record that fills it. CLOSED: a release that
#: mints a slot this map has not heard of REFUSES the draft by name rather
#: than rendering `{something}` to a person. Two entries today, and the
#: shortness is the point — every slot here is a fact the record already
#: holds, never a fact a template wishes it held.
RESOLVERS = MappingProxyType({"campus": _campus, "place": _place})


def select_and_fill(conn, *, tenant_id: str, entities: list[str],
                    urgency: str | None,
                    harm_correction: bool) -> Selection:
    """Pick the founder's sentence for this notice's shape, and fill it.

    Deterministic and total: one row per shape is a UNIQUE in 0103, so there
    is nothing to order by and nothing to choose; every reachable shape
    either resolves or raises `NoLawfulTemplate` naming what is missing.

    **THE SLOT SET IS THE TEMPLATE'S, NEVER THE CALLER'S.** The fill asks
    the row which slots it declares and resolves exactly those — which is
    why a correction, whose row declares `{campus}` alone, needs no entity
    and why an ordinary notice, whose row declares `{place}`, refuses
    without one. A caller cannot add a value, cannot omit one, and cannot
    name the template.
    """
    health = _check_conn_health(conn)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, atomic_on_autocommit=True, _health=health):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
        if urgency is not None and (
            type(urgency) is not str or urgency not in URGENCY_CLASSES
        ):
            raise NoLawfulTemplate(
                f"urgency must be None or one of {URGENCY_CLASSES} as a plain "
                f"text string (got {type(urgency).__name__})"
            )
        if type(harm_correction) is not bool:
            raise NoLawfulTemplate(
                "harm_correction must be a plain bool "
                f"(got {type(harm_correction).__name__})"
            )
        key = urgency if urgency is not None else UNCLASSIFIED
        release = release_in_force(conn)
        if release is None:
            raise NoLawfulTemplate(
                "no notice-template release exists, so this notice has no lawful "
                f"words for its shape (urgency {key!r}, harm_correction "
                f"{harm_correction}); releases are seeded by migration and "
                "ratified by the founder")
        if type(release) is not str:
            raise NoLawfulTemplate(
                "notice-template release id must be plain text "
                f"(got {type(release).__name__})")
        safe_release = _safe_label(release)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT template_id, slots FROM spine.notice_templates "
                "WHERE release_id = %s AND urgency_key = %s "
                "AND harm_correction = %s",
                (release, key, harm_correction))
            row = cur.fetchone()
        if row is None:
            raise NoLawfulTemplate(
                f"release {safe_release} carries no template for urgency {key!r} + "
                f"harm_correction {harm_correction}. The machine does not "
                "author member-facing prose (D-086), and falling back to a "
                "generic line is exactly the byte-identity F-D measured — so "
                "this notice is refused rather than sent in words nobody ruled")
        template_id, raw_declared = row[0], row[1]
        if type(template_id) is not str:
            raise NoLawfulTemplate(
                "template row carries a non-text template_id "
                f"({type(template_id).__name__})")
        safe_template_id = _safe_label(template_id)
        if isinstance(raw_declared, (str, bytes, bytearray)) or not isinstance(
            raw_declared, Sequence
        ):
            raise NoLawfulTemplate(
                f"template {safe_template_id} declares a non-sequence slot list "
                f"({type(raw_declared).__name__})")
        declared: list[str] = []
        seen_slots: set[str] = set()
        for raw_name in raw_declared:
            if type(raw_name) is not str:
                raise NoLawfulTemplate(
                    f"template {safe_template_id} declares a non-text slot name "
                    f"({type(raw_name).__name__})")
            if raw_name in seen_slots:
                continue
            seen_slots.add(raw_name)
            declared.append(raw_name)

        # Snapshot `entities` once so repeated resolvers or duplicate declared
        # slot names can never double-read a hostile sequence (`_FlipList`).
        entities_snapshot = entities
        if not isinstance(entities, (str, bytes, bytearray)) and isinstance(
            entities, Sequence
        ):
            n_entities = len(entities)
            if n_entities == 0:
                entities_snapshot = ()
            elif n_entities == 1:
                entities_snapshot = (entities[0],)
            else:
                entities_snapshot = range(n_entities)

        slots: dict[str, str] = {}
        for name in declared:
            if type(name) is str and name == "instruction":
                # **NOT A FILL-TIME SLOT, AND NOT AN OMISSION.** The
                # operator's typed line (A45 Q1(a)) lives on the notice row
                # itself — `spine.notices.instruction`, 0106 — and fills at
                # RENDER (`render_body` below), because at draft time the
                # named human has not typed yet and a `Selection` freezing an
                # empty line would make later typing a CONTENT change to a
                # stored fill. The closed-resolver refusal below still guards
                # every other slot a release could mint.
                continue
            resolver = RESOLVERS.get(name)
            if resolver is None:
                raise NoLawfulTemplate(
                    f"template {safe_template_id} declares a slot "
                    f"{_safe_label(name)} that no fact in the record fills "
                    f"(the resolvers are {sorted(RESOLVERS)}); rendering it "
                    "would put a literal brace in a member's message")
            value = resolver(conn, tenant_id=tenant_id, entities=entities_snapshot)
            if type(value) is not str:
                raise NoLawfulTemplate(
                    f"resolved slot value for {_safe_label(name)} must be plain "
                    f"text (got {type(value).__name__})")
            # **CHECKED BEFORE IT IS PERSISTED, which is the half a render-time
            # check can never do.** A dirty graph label written into
            # `notices.template_slots` is a permanent row in a system that has
            # no shred clock for it; refusing here means it never lands.
            dirty = non_fictional_pii(value)
            if dirty:
                raise PersonDataInNotice(
                    where=f"the {_safe_label(name)} slot", kinds=dirty)
            slots[name] = value
    return Selection(release_id=release, template_id=template_id, slots=slots)


#: A slot marker in a body, and the ONLY thing `render` substitutes. The
#: same `[^{}]*` 0103's CHECK extracts with, so the schema and the renderer
#: agree on what a slot is by construction rather than by two regexes
#: somebody keeps in step.
_SLOT = re.compile(r"\{([^{}]*)\}")


def render(body: str, slots: dict[str, str]) -> str:
    """(body, slots) → the exact bytes. PURE, deterministic, total, ONE PASS.

    Substitution and nothing else — no formatting, no conditionals, no
    pluralisation. Not `str.format`, deliberately: `format` would interpret
    braces the founder wrote for a member to read, and a body containing `{`
    for any other reason would raise from inside a stdlib call rather than
    from a law with a sentence on it.

    **ONE PASS, AND THE ITERATED VERSION WAS A DRIVEN INJECTION.** This used
    to loop `out = out.replace("{"+name+"}", value)` over the slots — so a
    slot VALUE containing a brace was fed back into the next iteration's
    scan. A door drove it: a campus whose `display_name` is
    `'Evil {place} College'` had the `{place}` INSIDE ITS OWN NAME
    substituted with the real place, because dict order happened to put
    `campus` first. **The output depended on which slot the template
    happened to name first** — the opposite of deterministic, on the one
    string a frightened person reads. `re.sub` with a callback substitutes
    each marker in the ORIGINAL body exactly once and never re-scans what it
    wrote, so no slot value can ever become a slot marker.

    A slot the map does not carry REFUSES by name, and a leftover brace
    REFUSES after the pass. The second is not the first again: after one-pass
    substitution a leftover brace can only come from a slot VALUE (the
    injection above, now inert but still refused rather than sent) — which is
    fail-closed and loud, and an institution whose real name contains a brace
    would be blocked until a human looked. Said plainly rather than
    discovered.
    """
    if type(body) is not str:
        raise NoLawfulTemplate(
            f"template body must be plain text (got {type(body).__name__})")
    if type(slots) is not dict:
        raise NoLawfulTemplate(
            f"template slot fill must be a plain dict (got {type(slots).__name__})")
    bad_key_types = sorted({type(k).__name__ for k in slots if type(k) is not str})
    if bad_key_types:
        raise NoLawfulTemplate(
            f"template slot fill carries non-text slot key type(s) {bad_key_types}")
    bad_val_types = sorted(
        {type(v).__name__ for v in slots.values() if type(v) is not str}
    )
    if bad_val_types:
        raise NoLawfulTemplate(
            f"template slot fill carries non-text slot value type(s) {bad_val_types}")

    def _fill(m: re.Match) -> str:
        try:
            return slots[m.group(1)]
        except KeyError:
            raise NoLawfulTemplate(
                "this notice's body names a slot that its stored fill does "
                f"not carry ({len(slots)} slot(s) supplied), so the message "
                "would have gone out with a literal brace in it") from None

    out = _SLOT.sub(_fill, body)
    if "{" in out or "}" in out:
        raise NoLawfulTemplate(
            "a slot VALUE in this notice put a brace into the finished "
            "message; one-pass substitution means it was not interpreted as "
            "a slot, and it is refused rather than sent")
    return out


def _slot_map(notice_id: str, slots) -> dict[str, str]:
    """`notices.template_slots` as a `{str: str}` map, or a refusal.

    **`jsonb` IS NOT `dict`, AND THIS FUNCTION EXISTS BECAUSE A COERCION
    PRETENDED IT WAS.** `render_body` used to write
    `dict(slots) if not isinstance(slots, dict) else slots` — a line whose
    only job was to ACCEPT shapes that should be refused, and which raised a
    bare `TypeError`/`ValueError` from inside a stdlib call on six of them.
    A door enumerated all six: `jsonb 'null'` arrives as `None`, a JSON
    string as `str`, an array as `list`, a number as `int`/`float`, a boolean
    as `bool`, and an OBJECT whose values are not strings as a `dict` full of
    them. Every one is reachable — `template_slots` is a `jsonb` column on an
    UPDATE-able table, and `the_selection_is_whole` only counts non-NULLs, so
    it cannot see inside.

    The refusal names the SHAPE, because the operator reading it needs to
    know which row was written wrong, not that Python could not iterate
    something.
    """
    shown_notice = _safe_notice_id(notice_id)
    if type(slots) is not dict:
        raise NoLawfulTemplate(
            f"notice {shown_notice} stores its slot fill as "
            f"{type(slots).__name__}, not a JSON object: the column is "
            "written only by `compose_notice` via `as_json`, so a value of "
            "any other shape is a row somebody wrote by hand, and this "
            "notice has no fill a body could be rendered from")
    bad_keys = sorted(type(k).__name__ for k in slots if type(k) is not str)
    if bad_keys:
        raise NoLawfulTemplate(
            f"notice {shown_notice} stores non-text slot name type(s) {bad_keys}: "
            "every slot name in a notice's fill must be a plain text string")
    bad_val_types = sorted(
        {type(v).__name__ for v in slots.values() if type(v) is not str}
    )
    bad_count = sum(1 for v in slots.values() if type(v) is not str)
    if bad_count:
        raise NoLawfulTemplate(
            f"notice {shown_notice} stores {bad_count} non-text slot value(s) "
            f"(type(s): {bad_val_types}): a slot's value is the exact text "
            "substituted into a member's message, and a number or a null "
            "there would either raise mid-render or send the word 'None' to "
            "a person")
    return {k: v for k, v in slots.items()}


def render_body(conn, *, tenant_id: str, notice_id: str) -> str:
    """The words THIS notice sends — or a refusal. Piece 2's entry point.

    Reads the selection frozen on the notice at draft, the ratified body it
    names, and returns the filled bytes. **It refuses a `BUILD_AUTHORED`
    row**, which is what makes "a candidate cannot reach the wire" a
    property of the code rather than a fact about what happens to be wired
    today.
    """
    health = _check_conn_health(conn)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, _health=health):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            notice_id = require_canonical_uuid(notice_id, field="notice_id")
            cur.execute(
                "SELECT n.template_release, n.template_id, n.template_slots, "
                "       n.instruction, t.body, t.authority "
                "FROM spine.notices n "
                "LEFT JOIN spine.notice_templates t "
                "  ON t.release_id = n.template_release "
                " AND t.template_id = n.template_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id))
            row = cur.fetchone()
    if row is None:
        raise ValueError(f"no notice {notice_id!r} in this tenant")
    release, template_id, slots, instruction, body, authority = row
    if release is None:
        raise NoLawfulTemplate(
            f"notice {notice_id!r} carries no template selection, so it has "
            "no words a person could read. Every notice drafted since 0103 "
            "carries one; a notice without one predates the store and must "
            "not be dressed in a generic line")
    if type(release) is not str:
        raise NoLawfulTemplate(
            f"notice {notice_id!r} stores its template_release as "
            f"{type(release).__name__}, not plain text")
    if type(template_id) is not str:
        raise NoLawfulTemplate(
            f"notice {notice_id!r} stores its template_id as "
            f"{type(template_id).__name__}, not plain text")
    safe_release = _safe_label(release)
    safe_template_id = _safe_label(template_id)
    if body is None:
        raise NoLawfulTemplate(
            f"template {safe_template_id} of {safe_release} does not exist in "
            "the template store, so this notice has no words a person could read")
    if type(authority) is not str or authority != RATIFIED:
        shown_auth = (
            _safe_label(authority)
            if type(authority) is str
            else type(authority).__name__
        )
        raise UnratifiedTemplate(
            f"template {safe_template_id} of {safe_release} is {shown_auth}: "
            "these words are the BUILD's, not the founder's. D-086 makes "
            "the member-facing texts HIS — they ship when A45 returns and a "
            "new release seats them with his cite, never because a machine "
            "found them adequate")
    if type(body) is not str:
        raise NoLawfulTemplate(
            f"template {safe_template_id} of {safe_release} stores its body as "
            f"{type(body).__name__}, not plain text")
    if instruction is not None and type(instruction) is not str:
        raise NoLawfulTemplate(
            f"notice {notice_id!r} stores its instruction as "
            f"{type(instruction).__name__}, not plain text")
    # **THE RULED FILL FOR THE OPERATOR'S LINE (A45 Q1(a) + council 5
    # ruling 4, seated by 0106):** `{instruction}` resolves from the
    # notice's OWN column — the typed text plus ONE trailing space when
    # non-empty, the empty string when NULL — so an empty slot leaves the
    # v1 bytes untouched (no double space, no blank line). The merge sits
    # AFTER the stored map so the column is always the source; a v1 body
    # simply never names the slot, and `render`'s one-pass law extends to
    # the typed text unchanged: a brace in it is never substituted and
    # refuses after the pass, and the finished-body scan below covers it
    # for person-data.
    filled = _slot_map(notice_id, slots)
    filled["instruction"] = f"{instruction} " if instruction else ""
    # **THE SECOND CHECK, AND IT IS NOT THE FIRST ONE AGAIN.** `select_and_
    # fill` scanned the slot VALUES; this scans the finished body, which is
    # the only place a dirty TEMPLATE TEXT is ever visible. A migration
    # seeding a body with a real phone number passes every fill check ever
    # written.
    out = render(body, filled)
    dirty = non_fictional_pii(out)
    if dirty:
        raise PersonDataInNotice(
            where=f"the body of template {safe_template_id}",
            kinds=dirty)
    return out


def as_json(slots: dict[str, str]) -> str:
    """The slots as the column stores them — sorted, so the same fill is the
    same bytes on every pass. `rendering_hash` will bind this (piece 2), and
    a dict whose key order followed insertion would make one notice's
    artifact depend on which slot the template happened to name first."""
    return json.dumps(slots, sort_keys=True, separators=(",", ":"))
