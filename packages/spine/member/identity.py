"""Member identity facts (unit MD-1): this module reads facts and opens no
door.

Rulings 144 and 145 make a matched number provenance only, and A21 leaves
the judgement of a contact's freshness to the code door. So nothing here
decides that any fact is enough for anything:

* `normalize_handle` gives a handle its one comparable spelling;
* `contact_on_file` reports that exactly one member holds a live,
  not-opted-out contact row on that endpoint, and returns the row's
  `contact_id` so a later unit can judge its freshness;
* `lifecycle` reports a derived word about the memberships mirror;
* `is_sensitive` classifies a record item, failing closed.

D-3 (`is_sensitive`) and D-5 (`lifecycle`) are DERIVED by investigator 6330
(its design report, §2.6 and §2.7), not ruled: both are open to the checker's
and the founder's correction.

The cursor is duck-typed (psycopg's shape). No third-party import, and
nothing here logs.
"""
import re
from collections.abc import Mapping

from packages.spine.tenancy import assert_session_tenant

_BAD_IN_EMAIL = re.compile(r"[\s\x00-\x1f\x7f]")
_PHONE_PUNCT = re.compile(r"[ ().-]")
_E164 = re.compile(r"\+[0-9]{8,15}")
_NANP_TEN = re.compile(r"[0-9]{10}")
_NANP_ELEVEN = re.compile(r"1[0-9]{10}")


def normalize_handle(raw):
    """The handle's comparable spelling, or None when it is not one.

    Email: exactly one `@`, both sides non-empty, no whitespace or control
    character; the ASCII domain is lowercased and the local part is kept
    byte for byte (RFC 5321 §2.4: the local part MAY be case-sensitive,
    the domain is not — V02).

    Phone: spaces, hyphens, dots and parentheses are removed; `+` and 8-15
    digits is kept as is (E.164). A bare ten digits takes `+1` and eleven
    digits starting `1` take `+` — the NANP reading, DERIVED, not ruled.
    Anything else is None."""
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s:
        return None
    if "@" in s:
        local, _, domain = s.partition("@")
        if (s.count("@") != 1 or not local or not domain
                or _BAD_IN_EMAIL.search(s) or not domain.isascii()):
            # ponytail: an IDN domain is refused, not punycoded; encode it
            # with the stdlib `idna` codec if a fictional campus needs one.
            return None
        return local + "@" + domain.lower()
    digits = _PHONE_PUNCT.sub("", s)
    if _E164.fullmatch(digits):
        return digits
    if _NANP_TEN.fullmatch(digits):
        return "+1" + digits
    if _NANP_ELEVEN.fullmatch(digits):
        return "+" + digits
    return None


def contact_on_file(cur, tenant_id, handle):
    """`(member_ref, contact_id)` when exactly one member holds a live,
    not-opted-out `spine.member_contacts` row on this handle's endpoint;
    None for zero members, for two or more (V01: an endpoint is not unique
    across members, and a binding never depends on row order), and for a
    malformed handle. A fact, not a judgement of freshness.

    ponytail: the endpoint is compared byte for byte with the normalized
    handle, so a stored row is found only in normalized form (E.164, the
    domain lowercased); normalize at the comparison if a writer ever
    stores another spelling."""
    assert_session_tenant(cur, tenant_id)
    endpoint = normalize_handle(handle)
    if endpoint is None:
        return None
    channel = "email" if "@" in endpoint else "sms"
    cur.execute(
        "SELECT member_ref, contact_id FROM spine.member_contacts "
        "WHERE tenant_id = %s AND channel = %s AND endpoint = %s "
        "AND superseded_at IS NULL AND NOT opted_out",
        (tenant_id, channel, endpoint))
    rows = cur.fetchall()
    if len({member for member, _ in rows}) != 1:
        return None
    # one member has at most one live row per channel (0070's
    # contacts_one_live_per_member_channel), so this row is the row.
    member, contact_id = rows[0]
    return member, str(contact_id)


def lifecycle(cur, tenant_id, member_ref):
    """'current', 'departed' or None, over this member's non-superseded
    `spine.memberships` rows (D-5, DERIVED):

    * 'current': some row has `valid_from <= now()` and (`valid_to IS NULL`
      or `valid_to > now()`);
    * 'departed': rows exist and every one has `valid_to <= now()`;
    * None otherwise (no rows, or only rows that start later).

    Reads `valid_from`, `valid_to` and `superseded_at` only, and returns
    only the word (§5.5's anti-locating law)."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT bool_or(valid_from <= now() "
        "               AND (valid_to IS NULL OR valid_to > now())), "
        "       bool_and(valid_to IS NOT NULL AND valid_to <= now()) "
        "FROM spine.memberships "
        "WHERE tenant_id = %s AND member_ref = %s AND superseded_at IS NULL",
        (tenant_id, member_ref))
    current, departed = cur.fetchone()
    if current:
        return "current"
    if departed:
        return "departed"
    return None


#: The marker a record item carries when its audience's criteria read NO
#: declared dependency. Only the literal `False` counts; absent, None or
#: any other value reads as sensitive. Where main's criteria code marks a
#: declared-dependency criterion: the ontology rule `declared_depends_on`
#: (`criteria/expand.py:40`, `:56`, step 4) and the per-person flag
#: `declared` (`criteria/people.py:85`), set True by
#: `union_declared_dependencies` (`criteria/people.py:582`). Whether a
#: sealed notice, delivery or disposition records that its audience used
#: that rule is NOT ESTABLISHED (6330 §2.6), so no producer of this marker
#: exists yet and every record item reads as sensitive until one does.
AUDIENCE_READS_DECLARED = "audience_reads_declared_dependency"

_RECORD_KINDS = frozenset({"notice", "delivery", "disposition"})


def is_sensitive(item):
    """True unless the item is shown not to be (D-3, DERIVED; A17 —
    sensitive coverage is never opened by a code by itself: it takes
    another proofing step, so an unclassifiable item fails closed).

    * `kind == 'declared_dependency'`: True (0054:16, "a disability signal
      by implication").
    * `notice`, `delivery`, `disposition`: False only when the item
      carries `AUDIENCE_READS_DECLARED` set to `False`.
    * Every other case, a non-mapping included: True."""
    if not isinstance(item, Mapping):
        return True
    kind = item.get("kind")
    if kind == "declared_dependency":
        return True
    if kind in _RECORD_KINDS:
        return item.get(AUDIENCE_READS_DECLARED) is not False
    return True
