"""AN ANSWER TO AN UNHANDLED ERROR SAYS THAT ITS CONNECTION ENDS (issue #3924).

After an error that no handler catches, the API answers 500, the framework raises the error again and the server
closes the connection. The answer did not say so, and the client's next request on that connection was lost.

A real server process, a real socket, fictional failures, no database. The client is the standard library's: it sends
the next request on the same connection exactly when the server has not said that the connection ends. On a connection
the server is closing, that request is never answered, however fast or slow either side is: nothing here waits or
sleeps.

NOT COVERED: an error after an answer has begun (its headers are already sent), and an idle connection closed by the
server's own time limit.
"""
import http.client
import socket
import subprocess
import sys
import tempfile
import unittest

FAILING = ("/fictional-failure", "/ask/fictional/failure")  # `/ask` answers its own 500 (`DoorPolicy`)
METHODS = ("GET", "HEAD", "POST")
SERVER = f"""
import socket, sys
import uvicorn
from packages.spine.api.app import app

def fail():
    raise RuntimeError("Fictional failure that nobody handles")

for path in {FAILING}:
    app.add_api_route(path, fail, methods={METHODS})
    app.router.routes.insert(0, app.router.routes.pop())  # before the console's catch-all
uvicorn.Server(uvicorn.Config(app)).run(sockets=[socket.socket(fileno=int(sys.argv[1]))])
"""


class UnhandledErrorConnection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.said = cls.enterClassContext(tempfile.TemporaryFile("w+"))
        with socket.create_server(("127.0.0.1", 0)) as listener:
            cls.port = listener.getsockname()[1]
            cls.server = subprocess.Popen(
                [sys.executable, "-c", SERVER, str(listener.fileno())], pass_fds=[listener.fileno()],
                stdin=subprocess.DEVNULL, stdout=cls.said, stderr=cls.said)
        cls.addClassCleanup(cls.server.wait)
        cls.addClassCleanup(cls.server.kill)

    def answer(self, connection, method, path, accept="*/*"):
        try:
            connection.request(method, path, headers={"Accept": accept})
            answer = connection.getresponse()
            answer.read()
        except (OSError, http.client.HTTPException) as lost:
            self.said.seek(0)
            self.fail(f"{method} {path} got no answer: {lost!r}\nthe server said: {self.said.read()[-2000:]}")
        return answer

    def connect(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=120)
        self.addCleanup(connection.close)
        return connection

    def test_the_request_after_an_unhandled_error_is_answered(self):
        """Red before the cure, every time: `GET /healthz got no answer` after each of the twelve 500s."""
        for path in FAILING:
            for method in METHODS:
                for accept in ("text/html", "application/json"):
                    with self.subTest(path=path, method=method, accept=accept):
                        connection = self.connect()
                        self.assertEqual(self.answer(connection, method, path, accept).status, 500)
                        self.assertEqual(self.answer(connection, "GET", "/healthz").status, 200)

    def test_every_other_answer_keeps_its_connection(self):
        connection = self.connect()
        for path, status in (("/healthz", 200), ("/ask/no/such/page", 404), ("/healthz", 200)):
            answer = self.answer(connection, "GET", path)
            self.assertEqual((answer.status, answer.getheader("Connection")), (status, None), path)


if __name__ == "__main__":
    unittest.main()
