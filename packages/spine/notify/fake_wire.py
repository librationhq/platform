"""The code door's one wire, and it is a fake (unit MD-3; founder ruling A9:
interfaces plus local fakes, no account touched).

`FakeWire.send` sends nothing anywhere. It appends one tuple to `OUTBOX`, an
in-memory deque that lives and dies with the process, and returns a
reference. It never logs, never opens a socket, and holds no credential.

It refuses a campus that is not fictional: built for a tenant whose
`spine.tenants.synthetic` is false, `send` raises `SendRefused` and appends
nothing. The real wire's own unit replaces this one by its own act.
"""
from __future__ import annotations

import collections
import uuid

from packages.spine.notify.provider import SendRefused
from packages.spine.tenancy import assert_session_tenant

#: The in-memory outbox: (endpoint, subject, body, client_ref, ref).
# ponytail: bounded at 1000 so a long-lived process cannot grow it without
# end; a test reads it right after the send.
OUTBOX: collections.deque = collections.deque(maxlen=1000)


class FakeWire:
    #: Declared, never defaulted (`notify/sms.py`'s rule for `wire`).
    wire = "fake"

    def __init__(self, cur, tenant_id):
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                    (tenant_id,))
        row = cur.fetchone()
        self._fictional = bool(row and row[0])

    def send(self, *, endpoint, body, client_ref, subject=None) -> str:
        if not self._fictional:
            raise SendRefused("a campus that is not fictional")
        ref = f"fake-{uuid.uuid4()}"
        OUTBOX.append((endpoint, subject, body, client_ref, ref))
        return ref
