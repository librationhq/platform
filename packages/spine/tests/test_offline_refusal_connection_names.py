"""Attack witness for #822 at ecff9c61 (fictional): a declared refusal whose record carries the name the
runner seals for a connection failure of the shipped client is contradicted, whatever the exception's family.

`refusal_attribution` reserves "`type(exc).__name__` of an exception from the connection", and the runner
seals exactly that name for any exception the call raises (`pipeline._await_round`, the wire's failure).
The shipped streaming client raises some of these outside the OSError and HTTPException families.
Nothing here leaves the machine: one fails before name resolution, the other against a local listener.
"""
import socket
import unittest

from packages.spine.tests.test_offline_declared_refusal import grade, note
from packages.spine.understand.client import ANTHROPIC, stream_call


def shipped_connection_failure(host, port, headers):
    """The name the runner would seal for the shipped client's failure at this connection."""
    try:
        stream_call(host=host, port=port, path="/v1/messages", headers=headers, body={},
                    on_progress=lambda: None, first_progress_seconds=1.0, hard_timeout_seconds=2.0,
                    adapter=ANTHROPIC, tls=False)
    except Exception as exc:  # noqa: BLE001 - the runner seals type(exc).__name__ for any of these
        return type(exc).__name__
    raise AssertionError("the fictional connection did not fail")


class ShippedConnectionFailureNames(unittest.TestCase):
    def setUp(self):
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(self.listener.close)

    def test_a_refusal_carrying_a_shipped_connection_failure_name_is_contradicted(self):
        port = self.listener.getsockname()[1]
        for why, spelling in (
                ("a provider key read with its trailing newline",
                 shipped_connection_failure("127.0.0.1", port, {"x-api-key": "fictional-not-a-key\n"})),
                ("a provider host with an empty label",
                 shipped_connection_failure("a..example.edu", 443, {}))):
            with self.subTest(why=why, detail=spelling):
                self.assertEqual(grade(note(spelling)), "failed")


if __name__ == "__main__":
    unittest.main()
