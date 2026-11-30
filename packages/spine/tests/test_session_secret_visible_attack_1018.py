"""The attack on issue #1018 (a session secret with no visible character is
treated as absent, with one fixed line), round one, by a reviewer who built
none of it.

What held, driven through the public entries with fictional data: with
`SPINE_SESSION_SECRET` set to a value of each class the gate counts as not
visible (Zs, Zl, Zp, Cc, Cf, Co, Cn, and a lone surrogate from a non-UTF-8
byte; twenty values, eight of them at the render callback), a stranger's
MAC under those bytes opened nothing at the operator's signed-in read, her
receipt page, an un-anchored appeal's receipt page, the render callback or
the OIDC callback (which never reached the provider), while a seat signed
in and her own receipt opened. Each of those was red on the base's bytes.
The e-mail stop link (`notify/send.py::_stop_key`) still reads the raw
value, as the change's description says; that limit is not this module's. A visible value still signs every one of
them byte for byte. A fresh process under a blank value writes the one
fixed line and no character of the value; a cookie and a receipt minted in
one process are refused by a fresh one, blank or absent alike, as on main.

What did not hold is one finding, OPEN, below: the per-process key a blank
value now shares with an absent one is made lazily, with no lock, so the
first two signing calls of a process can each make one, and whatever the
first of them signed is dead at once.

Fictional campus and identities only (`example.edu`); no key here is a real
one.
"""
import json
import os
import pathlib
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT = db_util.TENANT
VAR = "SPINE_SESSION_SECRET"
RECEIPT_VARS = ("SPINE_RECEIPT_KEY", "SPINE_RECEIPT_KEY_ACCEPTED")

#: A fresh process: its first two signing calls, made by two acts at once
#: (argv[1], argv[2]: "report" or "sign-in"), each then read back at the
#: door its holder returns to, in the same process. Only
#: `secrets.token_bytes` is held, only when `api/session.py` itself calls
#: it, and only once the two acts have begun (a key made at import passes
#: through): its first caller waits until a second caller is inside it too;
#: the second waits until the first act's request has returned. On the
#: change's bytes the second arrives as soon as its request reaches the
#: signer (about a tenth of a second here); the 15-second bound only lets a
#: cure that serialises the first call (a lock) finish, and never decides a
#: failure.
FRESH = r'''
import json, secrets, sys, threading, uuid
real = secrets.token_bytes
lock, state = threading.Lock(), {"calls": 0}
second_in, release, armed = (threading.Event(), threading.Event(),
                              threading.Event())

def held(n=None):
    caller = sys._getframe(1).f_globals.get("__name__")
    if caller != "packages.spine.api.session" or not armed.is_set():
        return real(n)
    with lock:
        state["calls"] += 1
        me = state["calls"]
    if me == 1:
        second_in.wait(15)
    elif me == 2:
        second_in.set()
        release.wait(120)
    return real(n)

secrets.token_bytes = held
from fastapi.testclient import TestClient
from packages.spine.intake import damper
damper.ADMISSION["unverified_per_window"] = 500
damper.BURST["window_seconds"] = 3600
from packages.spine.api.app import app

out, done = {}, threading.Event()

def act(i, kind):
    client = TestClient(app, raise_server_exceptions=False)
    try:
        if kind == "report":
            tag = uuid.uuid4().hex[:12]
            r = client.post("/api/reports", json={
                "reporter_ref": f"first-{tag}@example.edu",
                "content_text": f"The fictional {tag} hall light is out."})
            out[i] = (kind, r.json().get("receipt"))
        else:
            r = client.post("/api/console/session/login", json={
                "handle": "dean-rivera", "password": "meridian-sandbox"})
            out[i] = (kind, r.cookies.get("spine_operator_session"))
    finally:
        client.close()
        done.set()

threads = [threading.Thread(target=act, args=(i, kind))
           for i, kind in enumerate(sys.argv[1:3])]
armed.set()
for t in threads:
    t.start()
done.wait(240)
release.set()
for t in threads:
    t.join(240)
her = TestClient(app, raise_server_exceptions=False)
answers = []
for kind, minted in out.values():
    if not minted:
        answers.append([kind, None])
    elif kind == "report":
        answers.append([kind, her.get("/r/" + minted).status_code])
    else:
        her.cookies.set("spine_operator_session", minted)
        answers.append([kind, her.get(
            "/api/console/session/whoami").status_code])
        her.cookies.clear()
print(json.dumps({"calls": state["calls"], "answers": answers}))
'''


class FirstSigningCallsAtOnce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": TENANT})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def _fresh(self, value, first, second):
        env = {k: v for k, v in os.environ.items()
               if k not in (VAR, *RECEIPT_VARS)}
        if value is not None:
            env[VAR] = value
        run = subprocess.run([sys.executable, "-c", FRESH, first, second],
                             cwd=REPO, env=env, capture_output=True,
                             timeout=600)
        self.assertEqual(run.returncode, 0,
                         run.stderr.decode(errors="replace")[-3000:])
        return json.loads(run.stdout.decode().splitlines()[-1])

    @unittest.expectedFailure
    def test_OPEN_the_FIRST_two_signing_calls_of_a_process_share_ONE_key(self):
        """OPEN (attack on #1018, round one), under a condition nobody has
        said is supported: a process signing with its per-process key
        (`SPINE_SESSION_SECRET` absent, or, since this change, set with no
        visible character; the product's own line calls that NOT for
        production), whose first two signing calls overlap. `_secret`
        checks `_EPHEMERAL_SECRET is None` and assigns it after
        `secrets.token_bytes(32)`, with no lock (`api/session.py`, lines
        318 and 319), so both calls make a key and the later assignment
        replaces the earlier one. Whatever the first call signed is dead
        from that moment: a member's receipt minted at the report door is
        refused by her own page, for good, and a seat's cookie is refused
        on its first read. Present on main with the variable absent; on
        main a blank value keyed every call by its own bytes (forgeable,
        and race-free), and the change gives it the absent variable's
        behaviour, as its charge requires, race included. Held open by
        construction in a fresh process (`FRESH`): the second maker of the
        key waits until the first one's request has returned.
        EXPECTED_FAILURE: #1018 attack, the per-process session key is made once per process, so two first signing calls at once both sign under the key that stays
        EXPECTED_FAILURE_PATH: packages/spine/api/session.py
        """
        dead = []
        for value, first, second in ((" ", "report", "report"),
                                     ("​", "sign-in", "report"),
                                     (None, "report", "report")):
            said = self._fresh(value, first, second)
            self.assertEqual(len(said["answers"]), 2, f"fixture: {said!r}")
            for kind, status in said["answers"]:
                self.assertIsNotNone(status, f"fixture: no {kind} minted")
                if status != 200:
                    dead.append(f"{'absent' if value is None else 'blank'}"
                                f": a {kind} made at the first instant "
                                f"answers {status}")
        self.assertEqual(dead, [], "made at a process's first signing call "
                         "and dead at once")


if __name__ == "__main__":
    unittest.main()
