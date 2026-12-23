"""THE RECEIPT'S DOOR — a receipt opens that one report's status and nothing
else (the founder's ruling 144 of 2026-09-30, `exchange/RULINGS_2026-09-30.md`).

**WHOSE, AND UNDER WHAT.** Investigator 4732's plan MB-1 (PLAN-V2 §1–§3), door
4740's re-check (SAFE) and the hand's adjudication of its advisories; the
witnesses are maker 4766's (`tests/test_member_door.py`, journey 1's legs, the
deflection and preflight teeth); built by maker 4795 (Claude Opus 5.5).

**WHAT HAPPENS.** `POST /api/reports` hands a web reporter on a fictional
campus a `token`: her report's id and an HMAC over (campus, report), 43
characters of base64url. `GET /r/{receipt}` (`api/app.py::report_read`) reads
it back with `read`, which touches no database, then asks `status` for her
report's state and `render`s it. A receipt that does not verify, a report
that does not exist, and a campus that is not fictional all get ONE page,
`refused_page()`, byte for byte; a database that cannot answer gets
`unavailable_page()`. Nothing here writes.

**WHAT THE PAGE NEVER SHOWS** (PLAN-V2 §2): any other report — a merged card
reads as a state this page cannot say (D10), never as a join that tells her
another report exists (door 4740's A1; D10m is the founder's to seat) — nor a
reporter, a contact, an operator's name, the raw `owner_ref`, her words, the
report or card id, an audience, a literal or a reason a human typed. Its only
filled slots are a place label through `templates._place`'s NAMEABLE gate and
a role-typed node's label, each through the person-data register and escaped.
The register checks addresses and telephone numbers, not names, so a
role-typed node labelled with a person's name prints that name: only the
graph's labels keep a person off this page (door 5087's A8; 2026-10-12).

**THE WORDS.** `SEATED` is the founder's §3 table
(`exchange/SEATED_SENTENCES_2026-09-24.md`), byte for byte, shown only where
its slots fill. `DRAFTS`, D11 and D12 are the hand's drafts, each shown with
`NOT_SEATED` (ruling 69) and only on a fictional campus. `TITLE`, `REFUSED`,
`UNAVAILABLE` are the hand's words under ruling 100, shown on any campus.
`REENTERED_TRIAGE` is shown only on a fictional campus's status page. These
words are his to strike or amend. Every page carries "DRAFT, not locked"
once, through `ride_back._html`, until his member design round (ruling 147).
The page is English (`lang=en`): a member's language on the record
(his decision of 2026-10-01) is another unit's.

**HER LINK MAY FILE ONE** (the founder's ruling 261 of 2026-10-13,
exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves the
contest, and her link may file one. Her
report's page ends with the contest form, after D12, and D12 says so: "see
this page and contest in your name". The form posts back to the page's own
address (`POST /r/{receipt}`, `api/app.py`), so the receipt never appears in
the page. The receipt proves the contest exactly as the report door's JSON
contest does. An appeal's own page has no form and keeps D12's first words.
~~ponytail: an emergency-worded contest filed here is answered with her
page … A rendered deflection on this route is the upgrade.~~ — round 8,
2026-10-13 (doors 5063 and 5064, B1): an emergency-worded contest filed here
is answered with the §5.8 deflection page (`deflection_page`). When the
contest engaged her card, the route seals that render as the member page's
callback does (`redirect.deflection_sealed`, the card to `contact_attempted`,
so the governed handoff's pass 1 takes it). When it is queued, the page says
honestly that what she said waits in line, and nothing is sealed, since
nothing is engaged yet; its card engages at the drain, as a queued emergency
report's does (ruling 246's lane).
The server seals as it composes the page: the seal records that the
deflection was SENT, not that she saw it, and no record may read it as "she
saw the guidance" (doors 5063 and 5064, round-7 A2; 2026-10-13).

**A CONTEST, FIRST** (the founder's ruling 252; the appeals' round 5b,
2026-10-12). When she has said through the report door that her report's
handling was wrong, her page leads with that contest, before any row below,
`returned` too: that a named human holds it, never which (ruling 215's
interim), then the answer's outcome, a record-expired one citing its policy
and never a date of the record (`appeal.receipt`). These are the hand's
drafts, each marked `NOT_SEATED`; the seat's typed reason is not shown,
as above. The contest is read only through this receipt: MB-1 deleted the
read keyed by an id. (2026-11-22, issue #624; the founder's decision of
2026-11-21: ~~"her page leads with that contest"~~: her page leads with
every contest anchored on her report, each in its own state, in the order
the door received them (`appeal.contests`; a contest still queued past the
cap has no entry until the drain opens it). With one, the page is byte for
byte what it was; with more, they are one list named by a routine label,
`CONTEST_LIST`, each item that contest's own words after a routine label,
`CONTEST_ENTRY`, inside the mark.)

**BEFORE ANY REAL CAMPUS** (PLAN-V2 §1.2, D-1, verbatim): ~~"Before any real
campus: this receipt is keyed by the operator-session secret
`SPINE_SESSION_SECRET`, so rotating that secret voids every receipt a person
holds; a dedicated receipt key held as current-plus-previous, or a stored
per-report token, is owed first (PR-184)."~~ (2026-11-26, #601: built, a
receipt key of its own, `SPINE_RECEIPT_KEY`, which signs, and one accepted
key, `SPINE_RECEIPT_KEY_ACCEPTED`, which only verifies; each counts only when
it is not blank, and with the first unset or blank a receipt is signed under
`SPINE_SESSION_SECRET` as before. They key the two receipt domains only: the
emergency guidance's render token, like every other token in this framing,
stays on the session key, so a retired receipt key cannot forge its seal. A
rotation takes two steps: every process first accepts the new key while the
old one still signs; then every process signs with the new key and accepts
the old. A receipt survives one rotation (provisional; his to widen). A key
neither current nor accepted is revoked, and restoring an older
configuration un-revokes it; a key retired because it leaked is never listed
as accepted, since dropping it is the revocation. Neither name is in the
deploy's secret map yet (`infra/secrets.tf`), so a deploy keys receipts by
`SPINE_SESSION_SECRET` until it is. The access log's copies of a receipt
keep opening while its key is accepted.) (2026-11-27, #601, round two: the
first time `SPINE_RECEIPT_KEY` is set, the old `SPINE_SESSION_SECRET` must
be listed as the accepted key, or every receipt handed out so far stops
opening. Values are compared byte for byte: a trailing newline pasted into
one process and not another makes that process refuse, and nothing says
so. The one warning is for a blank `SPINE_RECEIPT_KEY`; nothing is logged
when it is absent, and nothing warns about a non-blank value.) Also owed
then: an access log that
does not keep the request path, which today records the receipt as it records
`/n/{token}` (PLAN-V2 §1.8). The receipt carries the report id in clear;
~~it names nothing the open queue does not serve today (Q-13)~~ (2026-11-24,
#534: ruling 213 gated the queue, so no console read serves the report id to
a caller without a seat any more; the receipt is now where it rides in clear).
Two more ceilings,
named (door 4818's A5; door 5087's A4; 2026-10-12): a receipt never expires
(PLAN-V2 F-6, his to set); and with `SPINE_SESSION_SECRET` unset each process
signs with its own ephemeral key (`session._secret`), so a receipt stops
opening after a restart and on another worker.

**COUPLED TO THE RIDE-BACK PAGE** (door 4740's A12): this page is
`ride_back._html`'s shell, `ride_back.SAFETY` and `DRAFT_MARK`, and
`ride_back._place_of`'s place rule; a change to any of them moves this page.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
import hashlib
import hmac
import html
import logging
import os
from unittest.mock import Base as _MockBase
import uuid
from typing import NamedTuple

from packages.spine import appeal, ride_back
from packages.spine.api import session
from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.prompts import graph_release_in_force

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover - psycopg is a runtime dependency
    _PgTransactionStatus = None

_MISSING = object()
_TYPE_DIR = type.__dir__
if _PgTransactionStatus is not None:
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
    _PG_TX_INERROR = _PgTransactionStatus.INERROR
    _PG_TX_ACTIVE = _PgTransactionStatus.ACTIVE
    _PG_TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
else:  # pragma: no cover
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None
    _PG_TX_INERROR = None
    _PG_TX_ACTIVE = None
    _PG_TX_UNKNOWN = None

# ── THE HAND'S WORDS, UNDER RULING 100 (his to strike or amend) ──
# TITLE/REFUSED/UNAVAILABLE: any campus; REENTERED_TRIAGE: fictional status only.
TITLE = "Report status"
REFUSED = ("This link does not open a report here. Check that the whole link "
           "was copied. To tell the campus about a problem, make a new "
           "report.")
UNAVAILABLE = "This page cannot be shown right now. Please try again later."
#: When the campus turned her report away and the verdict was the error
#: (J-1.outsider, ruling 117), in the register of the seated reporter's
#: return (§3, whose not-campus row this answers). What happened, who is
#: answerable (the campus), what is not known yet, and what she need not do;
#: it claims no telling that never happened. Moved from `api/app.py`.
REENTERED_TRIAGE = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again.")

# ── HIS SEATED WORDS (§3, 2026-09-24), byte for byte, slots unfilled ────────
SEATED = {
    "received": "We have your report about {place}. It is with the campus. "
                "This page will say what happens next.",
    "routed": "Your report about {place} has been given to {owner role}.",
    "done": "The work you reported at {place} has been recorded as done.",
    "closed_verified": "Your report about {place} is closed. The fix held.",
    "closed_unverified": "Your report about {place} is closed. We could not "
                         "confirm the fix with anyone. If it has not been put "
                         "right, tell us again.",
    # its first sentence only: his second (his register) was not read for
    # #1048, so DRAFTS["not_campus"] follows it and points her to the form.
    "not_campus": "Your report is not something the campus can act on.",
}

# ── THE HAND'S DRAFTS (ruling 69: marked, fictional campus only) ────────────
NOT_SEATED = "DRAFT — not seated"
DRAFTS = {
    "received": "We have your report. It is with the campus. This page will "
                "say what happens next.",
    "unrouted": "We have your report. The campus has not yet decided who will "
                "handle it. A person will look at it next.",
    "routed": "Your report has been given to the people responsible for it.",
    "done": "The work you reported has been recorded as done.",
    "closed_verified": "Your report is closed. The fix held.",
    "closed_unverified": "Your report is closed. We could not confirm the fix "
                         "with anyone. If it has not been put right, tell us "
                         "again.",
    "not_campus": "If you think that is wrong, say why in the form below.",
    "reopened": "Your report was opened again. We do not know yet what "
                "happens next.",
    "unknown": "The campus has your report, but this page cannot say where it "
               "is now.",
}
NO_NEED_TO_REPORT_AGAIN = "You do not need to report it again."
#: D12. ~~"Anyone with this link can see this page, so keep it to
#: yourself."~~ — the founder's ruling 261 (2026-10-13) widens it, on her
#: report's page, to say what the link can do now. DRAFT under the mark until
#: his weekly lock (`exchange/SHEET-DRAFTS.md`).
ANYONE_WITH_THE_LINK = ("Anyone with this link can see this page and contest "
                        "in your name, so keep it to yourself.")
#: D12's first words, kept for an un-anchored appeal's own page, which has no
#: form: its link can see the page and nothing more (round 7). DRAFT.
ANYONE_WITH_THE_APPEAL_LINK = ("Anyone with this link can see this page, so "
                               "keep it to yourself.")
#: The §5.8 deflection her receipt page answers an emergency contest with
#: (round 8). The heading and the first two sentences are the member
#: page's own deflection (`web/src/ReportPage.tsx`); the last is new. All are
#: the hand's words, DRAFT under the mark (`exchange/SHEET-DRAFTS.md`).
DEFLECTION_HEADING = "If someone may be in danger, call 911 now"
DEFLECTION_SAYS = (
    "Your words suggest this could be an emergency.",
    "Call 911, or Campus Safety at 555-0199 (demo) — a person answers, "
    "immediately.")
CONTEST_RECEIVED = "We received what you said, and the campus will see it too."
CONTEST_QUEUED = ("We saved what you said, but it is still waiting in line. "
                  "Do not wait for it.")
#: The contest form's words (ruling 261), the member page's own (DRAFT).
CONTEST_LABEL = "What is wrong with how this was handled?"
CONTEST_BUTTON = "Say this is wrong"
#: Issue #624 (2026-11-22): the routine label on each of her contests when
#: her receipt holds more than one. It only tells the entries apart, and says
#: nothing of a right, an outcome or a promise; each entry's sentences are
#: `appeal`'s, unchanged. The hand's, DRAFT inside each entry's mark. Its
#: number is the order the door received her contests (`appeal.contests`).
CONTEST_ENTRY = "Contest {n}:"
#: Issue #624: the routine label that names that list, for a screen reader
#: (the list's accessible name) and on the page; the hand's, DRAFT.
CONTEST_LIST = "Your contests"
#: Routine error sentences for a refused emergency contest (no words saved;
#: same register as `ask_door.py`, <= 20 words per sentence).
WHY_EMPTY = ("Your contest was not sent because it is empty. "
             "Write your words below and send it again.")
WHY_TOO_LONG = ("Your contest was not sent because it is longer than 20,000 "
                "characters. Your words are below: shorten them and send it "
                "again.")
WHY_UNKEEPABLE = ("Your contest was not sent because it had a character this "
                  "page cannot keep. It has been taken out below: check your "
                  "words and send it again.")
WHY_NOT_SENT = ("Your contest was not sent. Check your words below and send "
                "it again.")
#: Upper bound (UTF-8 bytes) on the HTML-escaped `words` value echoed into a
#: 422 textarea (`_keepable`), preventing 6x HTML-entity reflection
#: amplification (`"` -> `&quot;`) while keeping normal over-limit edits
#: intact (#3129; shared with `ask_door.py`).
_KEEPABLE_MAX_ESCAPED_BYTES = 24_576
#: The states whose page adds D11 (PLAN-V2 §1.4).
_STILL_OPEN = {"received", "unrouted", "routed", "reopened"}

# ── THE STATE, READ OFF THE CARD'S TUPLE (PLAN-V2 §1.3) ─────────────────────
#: base → key; `None` means the resolve track decides.
BASE_KEY = {
    "received": "received", "understanding": "received",
    "triage_review": "received", "triaged": "received",
    "routing_exception": "unrouted",
    "active": None, "resolved_pending_proof": None,
    "resolved": "closed_verified",
    "closed_unverified": "closed_unverified",
    "closed_not_campus": "not_campus",
    "merged": "unknown",   # door 4740's A1: never "joined with another"
    "reopened_for_correction": "reopened",
}
RESOLVE_KEY = {
    "none": "unknown",
    "owner_assigned": "routed", "acknowledged": "routed",
    "in_progress": "routed",
    "work_done": "done", "verified_resolved": "done",   # D-6: done until proof
    "closed_unverified": "unknown",
}
#: The owner's node types whose label may fill `{owner role}` (D-7): a seat,
#: a team, a unit — never a person or any other node the route names.
ROLE_TYPES = ("duty_seat", "response_team", "org_unit")

# ── THE CAPABILITY (PLAN-V2 §1.2) ───────────────────────────────────────────
#: The MAC's own prefix: no other signature under the same key (the operator
#: session's, the email stop link's) can read as a receipt.
_DOMAIN = b"libration.receipt\x00"
#: An un-anchored appeal's own receipt (ruling 252; the appeals' round 5b,
#: 2026-10-12): the same shape over the appeal's id, under its own prefix,
#: so a report's receipt never reads as an appeal's, nor the reverse.
APPEAL_DOMAIN = b"libration.appeal\x00"
#: (2026-11-26, #601) The two domains the receipt keys sign. Every other
#: domain in this framing, the render token's (`api/app.py::_RENDER_DOMAIN`)
#: among them, signs and verifies under the session key alone.
_RECEIPT_DOMAINS = (_DOMAIN, APPEAL_DOMAIN)
#: The receipt key, which signs, and the one accepted key, which only
#: verifies. Read from the environment on every call, as `session._secret`.
_CURRENT, _ACCEPTED = "SPINE_RECEIPT_KEY", "SPINE_RECEIPT_KEY_ACCEPTED"
_LOG = logging.getLogger(__name__)


def _env_key(name: str) -> bytes | None:
    """The variable as a key, byte for byte as the environment holds it, or
    None when it is absent or blank: a value with no visible character
    (empty, whitespace or invisible only) is no key
    (`reasons.has_visible_character`, the tree's one emptiness gate).
    (2026-11-30, #601, round two's O1: `os.fsencode` is the inverse of how
    `os.environ` decoded the value, so a byte that is not UTF-8, which
    arrives as a lone surrogate, is given back as itself;
    `encode("utf-8")` raised on it. A value made only of such bytes has no
    visible character, so it is blank.)"""
    value = os.environ.get(name)
    if value is None or not has_visible_character(value):
        return None
    return os.fsencode(value)


def _require_domain(domain: object) -> bytes:
    """Enforce exact `bytes` for MAC key-domain isolation (#601, #3309)."""
    if type(domain) is not bytes:
        raise ValueError("receipt domain must be exact bytes")
    return domain


def _require_canonical_uuid(value: object, *, field: str) -> str:
    """Validate `value` as a canonical PostgreSQL UUID (`str` or initialized
    `uuid.UUID`), converting uninitialized/forged `object.__new__(uuid.UUID)`
    and non-`str` values into fail-closed `ValueError` without invoking
    untrusted `__repr__` (#3286, #3309, #3457, #3482)."""
    if type(value) is uuid.UUID:
        try:
            raw_int = value.int
        except AttributeError:
            raise ValueError(f"{field} must be a valid UUID") from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(f"{field} must be a valid UUID")
        return str(uuid.UUID(int=raw_int))
    if type(value) is not str:
        raise ValueError(f"{field} must be a valid UUID")
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(f"{field} must be a valid UUID") from None


def _signing_key(domain: bytes) -> bytes:
    """The key `domain` is signed with: the receipt key, for a receipt
    domain when it is set; the session key otherwise, as before #601."""
    domain = _require_domain(domain)
    key = _env_key(_CURRENT) if domain in _RECEIPT_DOMAINS else None
    return session._secret() if key is None else key


def _verifying_keys(domain: bytes) -> tuple[bytes, ...]:
    """The keys `domain` verifies under: the signing key, then, for a
    receipt domain only, the accepted key when it is set."""
    domain = _require_domain(domain)
    accepted = _env_key(_ACCEPTED) if domain in _RECEIPT_DOMAINS else None
    signing = _signing_key(domain)
    return (signing,) if accepted is None else (signing, accepted)


def _mac(tenant_id: str, report: bytes, domain: bytes = _DOMAIN, *,
         key: bytes | None = None) -> bytes:
    # ~~ponytail: one key, no keyring — the operator-session secret; the
    # upgrade is the module docstring's "Before any real campus" line.~~
    # (2026-11-26, #601: `key`, or the domain's signing key.)
    domain = _require_domain(domain)
    if type(report) is not bytes or len(report) != 16:
        raise ValueError("report bytes must be exact 16-byte bytes")
    if key is not None and type(key) is not bytes:
        raise ValueError("receipt key must be exact bytes")
    canonical_tenant = _require_canonical_uuid(tenant_id, field="tenant_id")
    return hmac.new(_signing_key(domain) if key is None else key,
                    domain + uuid.UUID(canonical_tenant).bytes + report,
                    hashlib.sha256).digest()[:16]


def token(tenant_id: str, report_id: str, domain: bytes = _DOMAIN) -> str:
    """Her receipt: the report's 16 bytes and 16 of their MAC, base64url
    without padding — 43 characters. (`domain=APPEAL_DOMAIN`: an
    un-anchored appeal's, over its id.) Signed with the current key only
    (#601)."""
    domain = _require_domain(domain)
    canonical_tenant = _require_canonical_uuid(tenant_id, field="tenant_id")
    canonical_report = _require_canonical_uuid(report_id, field="report_id")
    report = uuid.UUID(canonical_report).bytes
    if (domain in _RECEIPT_DOMAINS and _CURRENT in os.environ
            and _env_key(_CURRENT) is None):
        _LOG.warning("receipt door: SPINE_RECEIPT_KEY is set but blank; "
                     "signing receipts with the session key")
    return base64.urlsafe_b64encode(
        report + _mac(canonical_tenant, report, domain,
                      key=_signing_key(domain))).rstrip(b"=").decode("ascii")


def read(receipt: str, tenant_id: str,
         domain: bytes = _DOMAIN) -> str | None:
    """The report id THIS campus's key signed, or None — touching no
    database. One spelling opens: the decoded bytes must re-encode to the
    receipt exactly, which refuses the sibling last characters, `+`, `/`
    and padding. (Not `session._b64d`: it is lenient.) A MAC under the
    current key or the accepted one opens, and nothing else (#601)."""
    domain = _require_domain(domain)
    if type(receipt) is not str or len(receipt) != 43:
        return None
    try:
        # a character outside ASCII raises ValueError here too
        raw = base64.b64decode(receipt + "=", altchars=b"-_", validate=True)
    except ValueError:  # binascii.Error is one
        return None
    if (len(raw) != 32
            or base64.urlsafe_b64encode(raw).rstrip(b"=").decode() != receipt):
        return None
    canonical_tenant = _require_canonical_uuid(tenant_id, field="tenant_id")
    if not any([hmac.compare_digest(
            raw[16:], _mac(canonical_tenant, raw[:16], domain, key=key))
            for key in _verifying_keys(domain)]):
        return None
    return str(uuid.UUID(bytes=raw[:16]))


# ── THE STATUS (one statement, then the slots) ──────────────────────────────
class Status(NamedTuple):
    key: str
    card_id: str    # for a later answer keyed by the receipt; never rendered
    place: str | None
    role: str | None
    # ruling 252 (round 5b): ~~her contest's words, shown first, or None~~
    # issue #624 (2026-11-22): every contest's words, in the order the door
    # received them, shown first; empty when she has contested nothing
    contests: tuple[str, ...] = ()
    # issue 1048 (round one's attack): on a not-campus decision, whether a
    # contest she files now would fold into an open one of hers and keep
    # none of her words (`appeal.folds_her_next_contest`)
    folds: bool = False


_STATUS = (
    "SELECT r.card_id, c.base, c.resolve, EXISTS (SELECT 1 FROM "
    "spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'card.reterminalized' "
    "AND s.payload ? 'verdict_error'), (SELECT s.payload->>'owner_ref' FROM "
    "spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'route.resolved' "
    "ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1) "
    "FROM spine.reports r JOIN spine.cards c ON c.tenant_id = r.tenant_id "
    "AND c.card_id = r.card_id JOIN spine.tenants t "
    "ON t.tenant_id = r.tenant_id AND t.synthetic "
    "WHERE r.tenant_id = %s AND r.report_id = %s")


def _role(conn, owner_ref: str | None) -> str | None:
    """`{owner role}`: the owner's label, when the owner is a role-typed node
    of the release in force and the label is clean; None otherwise."""
    release = graph_release_in_force(conn)
    if owner_ref is None or release is None:
        return None
    with conn.cursor() as cur:
        cur.execute("SELECT label FROM graph.nodes WHERE release_id = %s "
                    "AND node_id = %s AND node_type = ANY(%s)",
                    (release, owner_ref, list(ROLE_TYPES)))
        row = cur.fetchone()
    return row[0] if row and not non_fictional_pii(row[0]) else None


def _is_mock(obj: object) -> bool:
    return issubclass(type(obj), _MockBase)


def _classify_attr_error(obj: object, attr: str, exc: AttributeError) -> object:
    """Return `_MISSING` only when `attr` is genuinely absent on `obj`.

    Fails closed with `RuntimeError` when `attr` exists on `type(obj)` (e.g.
    an unset slot or broken/hollow `@property`) or when the `AttributeError`
    came from a Python property/`__getattr__` frame on a non-mock object."""
    cls = type(obj)
    if attr in _TYPE_DIR(cls):
        raise RuntimeError(
            f"receipt door read refused: connection attribute {attr!r} failed"
        ) from None
    tb = exc.__traceback__
    if not _is_mock(obj) and tb is not None and tb.tb_next is not None:
        raise RuntimeError(
            f"receipt door read refused: connection attribute {attr!r} failed"
        ) from None
    return _MISSING


def _get_closed(conn: object) -> object:
    try:
        return conn.closed
    except AttributeError as exc:
        return _classify_attr_error(conn, "closed", exc)
    except Exception:
        raise RuntimeError(
            "receipt door read refused: connection attribute 'closed' failed"
        ) from None


def _get_broken(conn: object) -> object:
    try:
        return conn.broken
    except AttributeError as exc:
        return _classify_attr_error(conn, "broken", exc)
    except Exception:
        raise RuntimeError(
            "receipt door read refused: connection attribute 'broken' failed"
        ) from None


def _get_info(conn: object) -> object:
    try:
        return conn.info
    except AttributeError as exc:
        return _classify_attr_error(conn, "info", exc)
    except Exception:
        raise RuntimeError(
            "receipt door read refused: connection attribute 'info' failed"
        ) from None


def _get_transaction_status(info: object) -> object:
    try:
        return info.transaction_status
    except AttributeError as exc:
        return _classify_attr_error(info, "transaction_status", exc)
    except Exception:
        raise RuntimeError(
            "receipt door read refused: connection attribute 'transaction_status' failed"
        ) from None


def _get_autocommit(conn: object) -> object:
    try:
        return conn.autocommit
    except AttributeError as exc:
        return _classify_attr_error(conn, "autocommit", exc)
    except Exception:
        raise RuntimeError(
            "receipt door read refused: connection attribute 'autocommit' failed"
        ) from None


def _tx_status_label(tx_status: object) -> str:
    """Identity-only `TransactionStatus` label (never invokes `repr()`)."""
    if tx_status is _PG_TX_IDLE:
        return "IDLE"
    if tx_status is _PG_TX_INTRANS:
        return "INTRANS"
    if tx_status is _PG_TX_INERROR:
        return "INERROR"
    if tx_status is _PG_TX_ACTIVE:
        return "ACTIVE"
    if tx_status is _PG_TX_UNKNOWN:
        return "UNKNOWN"
    return "invalid"


@contextmanager
def _read_snapshot(conn):
    """Run receipt-door reads in ONE `REPEATABLE READ, READ ONLY` transaction
    when `conn` is a real psycopg connection in `TransactionStatus.IDLE`
    (both `autocommit=False` and `autocommit=True`), returning cleanly to
    `IDLE` (#3309). Preserves caller `INTRANS`; fails closed on
    `INERROR`/`ACTIVE`/`UNKNOWN`/closed/broken/hollow; stays compatible with
    `_MockBase` stubs when `issubclass(type(conn), _MockBase)`."""
    if conn is None:
        raise RuntimeError("receipt door read refused: connection is unavailable")
    is_mock = _is_mock(conn)
    closed = _get_closed(conn)
    if closed is not _MISSING and closed is not False:
        if not (is_mock and _is_mock(closed)):
            raise RuntimeError(
                "receipt door read refused: connection is closed or invalid"
            )
    broken = _get_broken(conn)
    if broken is not _MISSING and broken is not False:
        if not (is_mock and _is_mock(broken)):
            raise RuntimeError(
                "receipt door read refused: connection is broken or invalid"
            )
    autocommit = _get_autocommit(conn)
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (is_mock and _is_mock(autocommit)):
            raise RuntimeError(
                "receipt door read refused: connection autocommit state is invalid"
            )
    if _PgTransactionStatus is None:
        yield
        return
    info = _get_info(conn)
    if info is _MISSING:
        if autocommit is _MISSING:
            yield
            return
        raise RuntimeError("receipt door read refused: connection info is unavailable")
    if info is None:
        raise RuntimeError("receipt door read refused: connection info is unavailable")
    info_is_mock = is_mock and _is_mock(info)
    tx_status = _get_transaction_status(info)
    if info_is_mock and (tx_status is _MISSING or _is_mock(tx_status)):
        yield
        return
    if type(tx_status) is not _PgTransactionStatus:
        raise RuntimeError(
            "receipt door read refused: connection transaction_status is invalid"
        )
    if tx_status is _PG_TX_IDLE:
        if type(autocommit) is not bool and not (is_mock and _is_mock(autocommit)):
            raise RuntimeError(
                "receipt door read refused: connection autocommit state is invalid"
            )
        try:
            tx_fn = conn.transaction
            cursor_fn = conn.cursor
        except Exception:
            raise RuntimeError(
                "receipt door read refused: connection transaction/cursor unavailable"
            ) from None
        if not callable(tx_fn) or not callable(cursor_fn):
            raise RuntimeError(
                "receipt door read refused: connection transaction/cursor not callable"
            )
        with tx_fn():
            with cursor_fn() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    if tx_status is _PG_TX_INTRANS:
        try:
            cursor_fn = conn.cursor
        except Exception:
            raise RuntimeError(
                "receipt door read refused: connection cursor unavailable"
            ) from None
        if not callable(cursor_fn):
            raise RuntimeError(
                "receipt door read refused: connection cursor not callable"
            )
        with cursor_fn() as cur:
            cur.execute("SHOW transaction_isolation")
            row = cur.fetchone()
        if (
            (type(row) is not tuple and type(row) is not list)
            or len(row) == 0
        ):
            raise RuntimeError(
                "receipt door read refused: connection transaction_isolation is invalid"
            )
        isolation = row[0]
        if (
            type(isolation) is not str
            or isolation.lower() not in ("repeatable read", "serializable")
        ):
            raise RuntimeError(
                "receipt door read refused: caller INTRANS transaction must use "
                "REPEATABLE READ or SERIALIZABLE isolation"
            )
        yield
        return
    raise RuntimeError(
        "receipt door read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


def status(conn, tenant_id: str, report_id: str) -> Status | None:
    """Her report's status on this fictional campus, or None — no such
    report here, or a campus that is not fictional. The caller has set the
    session's tenant; this asserts it."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            report_id = _require_canonical_uuid(report_id, field="report_id")
            cur.execute(_STATUS, (tenant_id, report_id))
            row = cur.fetchone()
        if row is None:
            return None
        card_id, base, resolve, returned, owner_ref = row
        if base == "triaged" and returned:
            key = "returned"
        else:
            key = BASE_KEY[base] or RESOLVE_KEY[resolve]
        place = role = None
        seated = SEATED.get(key, "")
        if "{place}" in seated:
            try:
                place = ride_back._place_of(conn, tenant_id, str(card_id))
            except ValueError:   # no lawful place: the draft says it instead
                place = None
        if "{owner role}" in seated:
            role = _role(conn, owner_ref)
        with conn.cursor() as cur:
            contests = appeal.contests(cur, tenant_id=tenant_id,
                                       report_id=report_id)
            folds = key == "not_campus" and appeal.folds_her_next_contest(
                cur, tenant_id=tenant_id, report_id=report_id)
        return Status(key, str(card_id), place, role, contests, folds)


# ── THE PAGE (D-3's server shape; the member design round replaces it) ──────
def _p(sentence: str) -> str:
    return f"<p>{html.escape(sentence)}</p>"


def _drafted(sentence: str) -> str:
    return f"<p>{html.escape(sentence)} <small>{NOT_SEATED}</small></p>"


def _filled(sentence: str, place: str | None, role: str | None) -> str | None:
    """The seated sentence with its slots filled, or None if one cannot."""
    for slot, value in (("{place}", place), ("{owner role}", role)):
        if slot in sentence:
            if value is None:
                return None
            sentence = sentence.replace(slot, value)
    return sentence


def _page(*said: str) -> str:
    return ride_back._html(TITLE, _p(ride_back.SAFETY),
                           f"<h1>{html.escape(TITLE)}</h1>", *said)


def _keepable(words: str) -> str:
    """Her words, re-shown: what the page cannot keep taken out, capped so
    HTML-entity escaping cannot amplify an oversized submission (#3129)."""
    cleaned = words.replace("\x00", "").encode("utf-8", "ignore").decode("utf-8")
    if len(cleaned) * 6 <= _KEEPABLE_MAX_ESCAPED_BYTES:
        return cleaned
    prefix = cleaned[:_KEEPABLE_MAX_ESCAPED_BYTES]
    if len(html.escape(prefix).encode("utf-8")) <= _KEEPABLE_MAX_ESCAPED_BYTES:
        return prefix
    lo, hi = 0, len(prefix)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if len(html.escape(prefix[:mid]).encode("utf-8")) <= _KEEPABLE_MAX_ESCAPED_BYTES:
            lo = mid
        else:
            hi = mid - 1
    return prefix[:lo]


def _why_refused(words: str) -> str:
    """The routine sentence saying why a refused contest was not sent."""
    try:
        session.storable_text(words)
    except ValueError:
        return WHY_UNKEEPABLE
    if not has_visible_character(words):
        return WHY_EMPTY
    if len(words) > 20_000:
        return WHY_TOO_LONG
    return WHY_NOT_SENT


def _form(words: str = "") -> str:
    """The contest form (ruling 261). No `action`: it posts to the page's own
    address, so the receipt is never written into the page. No `<p>`: the
    page's sentences are its paragraphs."""
    return ("<form method=post><label for=why>"
            f"{html.escape(CONTEST_LABEL)}</label> <small>{NOT_SEATED}</small>"
            "<br><textarea id=why name=why required maxlength=20000 rows=3>"
            f"{html.escape(words)}</textarea><br>"
            f"<button type=submit>{html.escape(CONTEST_BUTTON)}"
            "</button></form>")


def _contest_list(contests: tuple[str, ...]) -> str:
    """Her contests when her receipt holds more than one (issue #624): the
    list's name, then one list, an item per contest in the order the door
    received them, each one paragraph — the routine label that tells it
    apart, then that contest's own words and the mark — so keyboard and
    screen reader meet them in order, each with its state as text, nothing
    carried by position or colour alone. The name is shown as the form's
    label is, its mark beside it and outside the name, and the list takes it
    by `aria-labelledby`. A list without numbers of its own: the label
    carries the one number, so no entry reads as "1. Contest 1:"."""
    return (f"<p><span id=contests>{html.escape(CONTEST_LIST)}</span> "
            f"<small>{NOT_SEATED}</small></p><ul aria-labelledby=contests>"
            + "".join(
                f"<li>{_drafted(CONTEST_ENTRY.format(n=n) + ' ' + said)}</li>"
                for n, said in enumerate(contests, 1)) + "</ul>")


def render(st: Status, *, queued: bool = False) -> str:
    """Her status page: the safety line, the title, what it says of her
    report, D11 while it is still open, D12, and the page's mark."""
    if st.key == "returned":
        said = [_p(REENTERED_TRIAGE)]
    else:
        seated = SEATED.get(st.key)
        filled = seated and _filled(seated, st.place, st.role)
        said = [_p(filled)] if filled else []
        # F-2: his first sentence, then the draft's second; issue 1048: never
        # a pointer to a form that would fold her words into her open
        # contest, which leads the page instead (`Status.folds`)
        if (not filled or st.key == "not_campus") and not st.folds:
            said.append(_drafted(DRAFTS[st.key]))
    if len(st.contests) == 1:   # ruling 252: her contest leads, before
        said.insert(0, _drafted(st.contests[0]))   # `returned` too
    elif st.contests:   # issue #624: every contest leads, in a list
        said.insert(0, _contest_list(st.contests))
    if queued:
        said.insert(0, _drafted(CONTEST_QUEUED))
    if st.key in _STILL_OPEN:
        said.append(_drafted(NO_NEED_TO_REPORT_AGAIN))
    said.append(_drafted(ANYONE_WITH_THE_LINK))
    said.append(_form())    # ruling 261: her link may file a contest
    return _page(*said)


def appeal_said(conn, tenant_id: str, appeal_id: str) -> str | None:
    """An un-anchored appeal's words for its own receipt's page, on a
    fictional campus only (as `status`); None otherwise. Its receipt is
    minted only for the person whose appeal opened (`api/app.py::_appeal`),
    so each reads her own appeal and never another's answer."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            appeal_id = _require_canonical_uuid(appeal_id, field="appeal_id")
            cur.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                        "AND synthetic", (tenant_id,))
            if cur.fetchone() is None:
                return None
            return appeal.receipt(cur, tenant_id=tenant_id, appeal_id=appeal_id)


def render_appeal(said: str) -> str:
    """An un-anchored appeal's page: the safety line, the title, what it
    says of her appeal, D12, and the page's mark."""
    return _page(_drafted(said), _drafted(ANYONE_WITH_THE_APPEAL_LINK))


def deflection_page(queued: bool) -> str:
    """The §5.8 deflection for an emergency contest from her receipt page:
    the safety line, the heading, the two deflection sentences, then that
    what she said was received, or, when queued, that it waits in line."""
    return ride_back._html(
        DEFLECTION_HEADING, _p(ride_back.SAFETY),
        f"<h1>{html.escape(DEFLECTION_HEADING)}</h1>",
        *(_drafted(s) for s in DEFLECTION_SAYS),
        _drafted(CONTEST_QUEUED if queued else CONTEST_RECEIVED))


def deflection_refused_page(words: str) -> str:
    """The §5.8 deflection when an emergency-worded contest failed validation:
    911 guidance leads first, then the routine reason nothing was sent, then
    the form with her HTML-escaped keepable words."""
    return ride_back._html(
        DEFLECTION_HEADING, _p(ride_back.SAFETY),
        f"<h1>{html.escape(DEFLECTION_HEADING)}</h1>",
        *(_drafted(s) for s in DEFLECTION_SAYS),
        _p(_why_refused(words)),
        _form(_keepable(words)))


def deflection_unavailable_page() -> str:
    """The §5.8 deflection when the database cannot answer an emergency
    contest: 911 guidance leads first, then the outage sentence (never
    claiming the contest was saved)."""
    return ride_back._html(
        DEFLECTION_HEADING, _p(ride_back.SAFETY),
        f"<h1>{html.escape(DEFLECTION_HEADING)}</h1>",
        *(_drafted(s) for s in DEFLECTION_SAYS),
        _p(UNAVAILABLE))


def refused_page() -> str:
    """The one page for every link that opens nothing here."""
    return _page(_p(REFUSED))


def unavailable_page() -> str:
    """The page when the database cannot answer."""
    return _page(_p(UNAVAILABLE))


def browser_error_page(title: str, *, report_form: bool, unavailable: bool = False) -> str:
    """The ordinary browser fallback with the existing receipt-page guidance."""
    safety = html.escape(ride_back.SAFETY).replace("911", '<a href="tel:911">911</a>', 1)
    return ride_back._html(
        title, f"<p>{safety}</p>", f"<h1>{html.escape(title)}</h1>",
        _p(UNAVAILABLE) if unavailable else "",
        '<p><a href="/">Go to the report form</a></p>' if report_form else "",
    )
