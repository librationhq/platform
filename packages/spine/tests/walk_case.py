"""The completion walk's case, its stand-ins and its report (#640).

Not a test module: `test_completion_walk.py` holds the steps. This file holds
what the steps share and what no step decides: the fictional case (every
name, number and address is fictional: `example.edu`, `555-01xx`, the seeded
synthetic campus of 0032), the stand-in carrier that is every phone and the
pager, the stand-in mail wire, and the one table the module prints. The test
results are the source of truth for the table; this file only renders them.
"""
import os
import pathlib
import subprocess
import threading
import time

from packages.spine.notify.sms import SendRefused

REPO = pathlib.Path(__file__).resolve().parents[3]

#: The case's one campus is the seeded fictional campus (0001, 0032); the
#: seat of another campus is a second fictional campus the fixture adds.
OTHER_TENANT = "00000000-0000-4000-8000-0000000000b2"

#: The access problem: the seeded opener and the desk it routes to (0032).
OPENER = "asset-opener-aspen-w"
DOORS = "seat-doors-access"
PLACE = "Aspen west door opener"
DESK = "Doors and access duty desk"
#: Who her page says has it when routing runs after hours (0032's
#: `backup_to` edge from the doors desk).
AFTER_HOURS_ROLE = "Campus access coordinator"

#: The people. The member reports by web and holds only her receipt; the
#: person in harm's way uses the entrance and holds only her phone.
MEMBER = "walk-member@example.edu"
WITNESS = "walk-witness@example.edu"          # danger words, by web
HARMED = "walk-harmed"                          # in harm's way: reached
REFUSED = "walk-refused"                        # the carrier refuses
STOPPED = "walk-stopped"                        # texted STOP beforehand
PHONE = {HARMED: "+15550171", REFUSED: "+15550172", STOPPED: "+15550173"}
MAIL = {ref: f"{ref}@example.edu" for ref in PHONE}
TEXTER = "+15550174"                            # danger words, by text
PAGER = "+15550175"                             # the on-call's phone

#: The seats, each signing in with her own seat on her own campus (0092 seeds
#: the first three with this password; the fixture seats the fourth and the
#: other campus's one the same way).
PASSWORD = "meridian-sandbox"
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
ASSIGNEE = "r-okafor"
ONCALL = "walk-oncall"
ELSEWHERE = "walk-elsewhere"                    # a seat of another campus

#: The logins. Test-only passwords for test-only logins in the class's own
#: database, as `db/apply_harness.py:972` makes them.
APP_ROLE, APP_PASSWORD = "spine_app", "walk-app-login"
READ_ROLE, READ_PASSWORD = "spine_walk_reader", "walk-read-login"

STAND_INS = (
    "the scripted model (worker.Understanding with a fixed answer per step; "
    "no provider)",
    "the stand-in SMS wire (walk_case.Carrier: every phone of the case)",
    "the stand-in email wire (walk_case.Mail)",
    "the stand-in pager (the on-call roster's phone at the stand-in carrier; "
    "page_delivery over the SMS seam)",
    "the local timestamp authority (openssl, test_proof_export's local TSA)",
    "the stand-in work-order system (the product's own store; closed by the "
    "console route; no CMMS)",
    "an in-process transport (fastapi TestClient over the app object, also "
    "in the restarted API process)",
    "a fixed clock for the worker's beats (test_living_loop.NOW); the routes "
    "and the database run on the real clock",
    "no browser (no screen is exercised; served pages are read as bytes)",
    "the database restart, stood in by terminating every connection the "
    "application's login holds (the walk's maker may run no docker command)",
)


class Carrier:
    """The stand-in carrier: `notify/sms.py`'s protocol and nothing more.
    It is every phone of the case and the on-call's pager, so a test reads a
    person's messages at her own number, the receiving side. No provider, no
    credential and no network behind it."""

    wire = "fake"

    def __init__(self, refuse=(), slow=None):
        self.refuse = set(refuse)
        self.slow = slow          # (endpoint, seconds): a send that lingers
        self.sent = []
        self._lock = threading.Lock()

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        if self.slow and endpoint == self.slow[0]:
            time.sleep(self.slow[1])
        with self._lock:
            self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"

    def phone(self, endpoint):
        """What one phone holds, in order."""
        return [body for e, body, _ in self.sent if e == endpoint]


class Mail:
    """The stand-in email wire (`notify/email.py`'s protocol)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append((endpoint, subject, body, client_ref))
        return f"EM-{client_ref[:8]}"


def commit():
    """The commit the walk ran on, read from the repository itself."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                           capture_output=True, text=True, timeout=30)
        head = r.stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=REPO, capture_output=True, text=True, timeout=30).stdout
        return head + (" (with uncommitted changes)" if dirty.strip() else "")
    except Exception as exc:  # noqa: BLE001 — the report says so
        return f"unknown ({type(exc).__name__})"


def issue_of(doc):
    """The owning issue an expected-failure mark names (`#NNN`), or None."""
    for line in (doc or "").splitlines():
        line = line.strip()
        if line.startswith("EXPECTED_FAILURE:"):
            words = line.split()
            for w in words:
                if w.startswith("#") and w[1:].rstrip(".,;:").isdigit():
                    return w.rstrip(".,;:")
    return None


def render(rows, arrangement):
    """The table: commit, each step's state, its login, and the stand-ins.
    `rows` are (step, title, state, logins, screen) in the order run."""
    out = ["# Completion walk (#640)", "",
           f"commit: {commit()}", "",
           f"arrangement: {arrangement}", "",
           "| step | what | state | under which login | screen | the "
           "run's last word on it |",
           "|---|---|---|---|---|---|"]
    for step, title, state, logins, screen, why in rows:
        why = why.replace("|", "/")
        out.append(f"| {step} | {title} | {state} | {logins} | {screen} | "
                   f"{why} |")
    out += ["", "stand-ins in use:"]
    out += [f"- {s}" for s in STAND_INS]
    counts = {}
    for _s, _t, state, _l, _sc, _w in rows:
        key = state.split(" ")[0] + (" AS EXPECTED" if state.startswith(
            "REFUSED") else (" BUILT" if state.startswith("NOT") else ""))
        counts[key] = counts.get(key, 0) + 1
    out += ["", "counts: " + ", ".join(f"{k} {v}" for k, v in
                                       sorted(counts.items()))]
    return "\n".join(out) + "\n"


def write(text):
    """Print the table; also write it where `WALK_REPORT` names, if set."""
    print("\n" + text, flush=True)
    where = os.environ.get("WALK_REPORT")
    if where:
        with open(where, "w", encoding="utf-8") as f:
            f.write(text)
