"""THE COMMON CAMPUS ENCLOSURE (ACT-0), with one declared capability so far.

**WHAT IS COMMON, AND WHAT IS NOT YET.** `require_enclosure` reads the
campus's own row for every capability `CAPABILITIES` declares, and today that
is `ride_back.terminal` alone. The older readings of the same column stay
their own. In Python: `ride_back._fictional` (through `askable`: approve,
send, a YES, the housekeeping's withdraw, `attestation_refusal`),
`ride_back.receivable`'s join and `ride_back._LIVE_TOKEN` (a sent ask's page
and answers),
`triage/handoff.py::_fictional` and `claim_handoff`'s operator join (the
governed handoff). In the database: 0127's handoff guards. Routing the two
`_fictional` readings through this function as thin domain wrappers (the
ACT-0 plan's §B §6.1) is the named upgrade, and the joins after them. It was
not taken in the first cut: each `_fictional` body is already as short as a
wrapper would be, and each would need a capability of its own declared here
(door 4880 A3).

**THE RULES** (the ACT-0 plan's §B §1, rules 1–4 and 7). An aborted
transaction is refused first, by name (a `ValueError`): no statement runs in
one, and the guard below would misname it an unreadable tenant id (door 4881
A5). Then the trusted connection's tenant context is asserted, through the one
guard (`tenancy.assert_session_tenant`; a private copy of that law is what
`test_tenancy_guard` refuses). The capability and its purpose must be declared
in `CAPABILITIES`, or `DeclarationError`. The campus is read from
`spine.tenants.synthetic` in the database, never from a request, and anything
but `True` refuses `not_fictional`. A refusal names the capability, the
purpose and a code — never a value.

**WHY A PURPOSE CAN HOLD THE ROW.** A check made and then let go is a check a
flip can slip past: the terminal selected a card on a fictional campus, the
campus was flipped, and the close committed anyway (the witness's E2). A
purpose declared `True` reads the row `FOR SHARE` and so must run inside an
open transaction on the cursor's connection (`transaction_required`
otherwise): an `UPDATE spine.tenants SET synthetic = …` then waits until the
caller's act commits or rolls back, and the act sees the campus as it stands
under that lock (E3). A `False` purpose is a plain read and holds nothing,
which is what a selection made on an autocommit cursor needs.

**ON A CONNECTION THAT IS NOT AUTOCOMMIT** `transaction_required` cannot
fire: the guard's own `SELECT` opens the implicit transaction, so the check
finds one open (door 4881 A5). The lock claim still holds there — the `FOR
SHARE` stays until the caller commits or rolls back that transaction.

**WHAT IT DOES NOT DO.** Real-campus capabilities (rule 5) wait on ACT-1's
trusted evidence, so none is declared; the inventory, its generator and the
activation sheet are a later unit's.
"""
from __future__ import annotations

from psycopg.pq import TransactionStatus

from packages.spine.tenancy import assert_session_tenant

#: capability -> purpose -> does that purpose hold the campus row `FOR SHARE`
#: until its caller's transaction ends.
# ponytail: one capability with one gate (`synthetic is True`); ACT-1's
# real-campus evidence adds gates per capability when its storage lands, and
# the owner/gate data an inventory reads lands with that inventory.
CAPABILITIES = {
    "ride_back.terminal": {
        # a plain read: `ride_back.closable`'s, and the terminal's own
        # before it (`worker._terminal`, which names a refusal)
        "terminal_select": False,
        "terminal_commit": True,   # the terminal's close, under the lock
    },
}


class DeclarationError(LookupError):
    """A capability or purpose `CAPABILITIES` does not declare: a caller's
    mistake, refused before anything is read about the campus."""


class EnclosureRefused(Exception):
    """The act may not run on this campus now. `code` is `not_fictional` or
    `transaction_required`; the sentence carries names only."""

    def __init__(self, code: str, capability: str, purpose: str):
        super().__init__(f"{capability} ({purpose}): {code}")
        self.code = code


def require_enclosure(cur, *, tenant_id: str, capability: str,
                      purpose: str) -> None:
    """Return quietly when `capability`'s `purpose` may run on `tenant_id`'s
    campus now; raise `ValueError` (the one tenant guard's), `DeclarationError`
    or `EnclosureRefused` otherwise."""
    # ValueError, the guard's own class, so `closable` (which answers `{}`
    # only to `EnclosureRefused`) never reads an aborted transaction as an
    # empty campus. The guard's text is the one law's and stays as it is.
    if cur.connection.info.transaction_status == TransactionStatus.INERROR:
        raise ValueError(f"{capability} ({purpose}): this transaction is "
                         "aborted; roll it back before asking the enclosure")
    assert_session_tenant(cur, tenant_id)
    try:
        holds = CAPABILITIES[capability][purpose]
    except KeyError:
        raise DeclarationError(
            f"no enclosure is declared for {capability!r} / {purpose!r}"
        ) from None
    if holds and (cur.connection.info.transaction_status
                  != TransactionStatus.INTRANS):
        raise EnclosureRefused("transaction_required", capability, purpose)
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s"
                + (" FOR SHARE" if holds else ""), (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        raise EnclosureRefused("not_fictional", capability, purpose)
