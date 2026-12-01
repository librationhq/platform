"""STOP ALL, a member's texted consent command (ruling 211; issue 532).

Ruling 211: STOP stays per channel (ruling 116), and STOP ALL by text
withholds a member's routine notices on every channel; emergency alerts may
still be sent. Two pieces live here, and the webhook (`api/app.py`,
`sms_inbound`) decides when they run: only when the tripwire and the
reserved-word reading do not engage the text, and only on a fictional campus,
because the reply is a DRAFT sentence the founder has not seated (ruling 201).

`is_stop_all` is a bounded list of forms, never a search inside a message: a
text that reports harm and merely contains the words stays a report.

`stop_all` writes the act. The send side is unchanged: `notify/send.py`'s
`_consent_why` already withholds routine and elevated notices from a contact
row that is `opted_out`, and sends the Q-38 band anyway.
"""
import re

from psycopg.pq import TransactionStatus

from packages.spine.notify.send import record_endpoint_suppression
from packages.spine.tenancy import assert_session_tenant

#: Space, tab, CR, LF and no-break space, and nothing else: `str.split()` and
#: `str.strip()` with no argument also take some 25 other characters.
SEP = " \t\r\n "
_SEP_RUN = re.compile("[" + SEP + "]+")


def is_stop_all(body: str) -> bool:
    """Whether the whole body is the two words STOP and ALL: ASCII letters in
    any letter case, separated and surrounded only by `SEP`, optionally
    ending in one run of `.` and `!`."""
    text = body.strip(SEP).rstrip(".!").strip(SEP)
    words = _SEP_RUN.split(text)
    return (len(words) == 2
            and all(w.isascii() and w.isalpha() for w in words)
            and [w.upper() for w in words] == ["STOP", "ALL"])


#: A NUMBER'S CONSENT TURN (issue 1204): one campus and one SMS number, in a
#: namespace no other lock uses (`sms_consent:`), in the 64-bit form. The
#: campus is the database's canonical text of its uuid; the number is the
#: endpoint exactly as both stores key it.
NUMBER_TURN = ("SELECT pg_advisory_xact_lock(hashtextextended("
               "'sms_consent:' || %s::uuid::text || ':sms:' || %s, 0))")


def take_number_turn(cur, tenant_id: str, endpoint: str) -> None:
    """Wait for this number's turn on this campus, and hold it until the
    caller's transaction ends (issue 1204).

    Each consent act (the STOP words, the START words, STOP ALL) takes it
    first, before it reads or writes `spine.member_contacts` or
    `spine.channel_suppressions`, so two acts on one number apply one at a
    time and both stores read the act that committed last. Refused on a
    cursor outside an open transaction: a transaction-scoped lock taken in
    autocommit ends with its own statement and protects nothing.

    THE ONE LOCK ORDER (for #486's cure, which restructures `_sms_consent`):
    its own wait on a carrier message's identity first, this turn second,
    and nothing after this turn that can wait on another delivery."""
    if cur.connection.info.transaction_status != TransactionStatus.INTRANS:
        raise RuntimeError("a number's consent turn is taken only inside an "
                           "open transaction: in autocommit it would end "
                           "with its own statement")
    cur.execute(NUMBER_TURN, (tenant_id, endpoint))


def stop_all(cur, tenant_id: str, endpoint: str) -> None:
    """Record STOP ALL from `endpoint`, inside the caller's transaction.

    WHO IS STOPPED: every member with a live `sms` row on this endpoint,
    WHATEVER that row's `opted_out` reads. Found that way, and not by
    `_sms_consent`'s `opted_out IS DISTINCT FROM` update, because that finds
    nobody once her SMS row is already opted out by a STOP, and her email
    would then never be stopped.

    WHAT IS WRITTEN: each of her live `sms` and `email` rows that is not yet
    opted out is superseded, then re-inserted opted out with the same channel
    and endpoint (the one-live index refuses the reverse order). A row
    already opted out is left alone, so a repeat writes nothing. The
    endpoint's own SMS suppression is recorded whether or not a member
    matched (Q-37, as STOP does); an email endpoint gets none.

    It takes the number's turn (`take_number_turn`) before it reads either
    store (issue 1204)."""
    assert_session_tenant(cur, tenant_id)
    take_number_turn(cur, tenant_id, endpoint)
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.member_contacts WHERE "
        "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
        "superseded_at IS NULL ORDER BY member_ref", (tenant_id, endpoint))
    for (member_ref,) in cur.fetchall():
        cur.execute(
            "UPDATE spine.member_contacts SET superseded_at = now() WHERE "
            "tenant_id = %s AND member_ref = %s AND channel IN "
            "('sms','email') AND superseded_at IS NULL AND opted_out IS NOT "
            "TRUE RETURNING channel, endpoint", (tenant_id, member_ref))
        for channel, ep in cur.fetchall():
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,%s,%s,'member_sms_stop_all',now(),now(),true)",
                (tenant_id, member_ref, channel, ep))
    record_endpoint_suppression(
        cur, tenant_id=tenant_id, channel="sms", endpoint=endpoint,
        suppressed=True, source="sms_stop_all")
