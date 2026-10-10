# THE HUMAN'S SEAT, arc 1 — the operator session seam + the acting-plane
# guard, witnessed against the REAL migration-zero DB (the test_api.py Docker
# protocol: a live TestClient over the live store, run sequentially).
#
# THE COVENANT THIS FILE HOLDS: "a named human always in the loop" is true only
# if the name is one the SYSTEM WITNESSED. Every test here is a way that could
# be false — a route acting with no session, an operator named by the request
# body, a forged or tampered token — and the assertion is that it is refused.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402
import uuid  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
# SESSION_COOKIE/mint_token are pure module constants + a stdlib signer — no
# import-time env read — so importing them here (before the app) is safe.
from packages.spine.api.session import SESSION_COOKIE, mint_token  # noqa: E402

#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: A different signing key than the suite's, for the sabotage witness.
OTHER_SECRET = "a-different-secret-entirely"



# QG-1: independent endpoint inventory, real clock, real directory and handler spies.
def qg_refusal_matrix(case, client, card, tenant, sign_in, *, sensitive=(),
                      present_card=True):
    import time
    from contextlib import ExitStack
    from unittest import mock
    import psycopg
    from packages.spine.api import app as api, console_api, session

    prefix = f"/api/console/cards/{card}"
    newly_guarded = (prefix + "/notices", "/api/console/queue",
                     prefix + "/evidence", "/api/console/send-posture")
    all_reads = (*newly_guarded, "/api/console/health",
                 "/api/console/escalations", "/api/console/quarantine",
                 prefix + "/ledger", prefix + "/ledger/as-recorded"
                 "?recorded_before=2026-09-01T00:00:00Z",
                 "/api/console/stale", prefix + "/late-disposition",
                 prefix + "/holds", prefix + "/export",
                 "/api/console/dispatch",
                 f"/api/console/emergency-handoff/artifacts/{card}",
                 "/api/console/emergency-handoffs?limit=1",
                 prefix + "/emergency-handoff", "/api/console/session/whoami")
    case.assertEqual(len(all_reads), 18)
    client.cookies.clear()
    flat = client.get("/api/console/session/whoami").json()
    sign_in()
    identity = client.get("/api/console/session/whoami")
    case.assertEqual(identity.status_code, 200)
    case.assertEqual(identity.json()["tenant_id"], tenant)
    seated = identity.json()["operator_id"]
    disabled = str(uuid.uuid4())
    with psycopg.connect(db_util.DSN, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute("INSERT INTO spine.operators (operator_id,tenant_id,"
                        "handle,display_name,password_hash,active) VALUES "
                        "(%s,%s,%s,'QG fictional inactive seat',"
                        "crypt('qg-fixture',gen_salt('bf')),false)",
                        (disabled,tenant,'qg-inactive-'+disabled))
    now = int(time.time())
    credentials = (("absent", None, 0), ("malformed", "not-a-token", 0),
        ("invalid-signature", mint_token(seated,tenant) + "x", 0),
        ("expired", mint_token(seated,tenant,
             now=now-session.SESSION_TTL_SECONDS-60), 0),
        ("foreign-tenant", mint_token(seated,
             "00000000-0000-4000-8000-0000000000ff"), 0),
        ("missing-seat", mint_token(str(uuid.uuid4()),tenant), 1),
        ("disabled-seat", mint_token(disabled,tenant), 1))
    for cause, token, directory_reads in credentials:
        routes = all_reads if cause == "absent" else newly_guarded
        for path in routes:
            with case.subTest(qg_credential=cause, qg_path=path):
                client.cookies.clear()
                if token is not None:
                    client.cookies.set(SESSION_COOKIE,token)
                with ExitStack() as stack:
                    directory = stack.enter_context(mock.patch.object(
                        session,"_conn",wraps=session._conn))
                    protected = [stack.enter_context(mock.patch.object(
                        module,"_conn",wraps=module._conn))
                        for module in (api,console_api)]
                    readers = [stack.enter_context(mock.patch.object(
                        module,name,wraps=getattr(module,name)))
                        for module,name in ((api,"read_queue"),
                            (api,"read_evidence"),(console_api,"read_notices"),
                            (console_api,"read_send_posture"))]
                    response = client.get(path)
                    case.assertEqual(response.status_code,401,
                                     "QG-1 protected read admitted "+cause)
                    case.assertEqual(response.json(),flat)
                    for value in (*sensitive, seated, disabled):
                        case.assertNotIn(value,response.text)
                    case.assertEqual(directory.call_count,directory_reads)
                    case.assertEqual([p.call_count for p in protected],[0,0])
                    case.assertEqual([p.call_count for p in readers],[0]*4)
    client.cookies.clear()
    for path in newly_guarded:
        with case.subTest(qg_supplied_identity=path):
            response=client.request("GET",path,
                params={"operator_id":seated,"handle":"ops-lead"},
                json={"operator_id":seated,"tenant_id":tenant})
            case.assertEqual(response.status_code,401,
                             "body/query identity created authority")
    sign_in()
    case.assertEqual(client.get("/api/console/session/whoami").status_code,200)
    for path in newly_guarded:
        response=client.get(path)
        expected=200 if present_card or not path.endswith('/notices') else 404
        case.assertEqual(response.status_code,expected,
                         "authentic operator control failed")
    client.cookies.clear()
    for path in newly_guarded:
        with case.subTest(qg_session_removed=path):
            case.assertEqual(client.get(path).status_code,401,
                             "removed browser session retained read authority")


def qg_seed_operator(conn, tenant):
    """A complete active fictional seat for a custom-tenant HTTP control."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        cur.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,"
                    "password_hash,active) VALUES (%s,'qg-witness',"
                    "'QG fictional operator',crypt(%s,gen_salt('bf')),true) "
                    "ON CONFLICT (tenant_id,handle) DO NOTHING", (tenant,PW))


def qg_login(case, client):
    client.cookies.clear()
    os.environ["SPINE_SESSION_SECRET"]="test-session-secret"
    response=client.post("/api/console/session/login",
                        json={"handle":"qg-witness","password":PW})
    case.assertEqual(response.status_code,200)
    case.assertEqual(client.get("/api/console/session/whoami").status_code,200)

class SessionSeamTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        # A FIXED secret so the signing is deterministic and the sabotage test
        # can swap it. Unset, the module would sign with an ephemeral per-run
        # key — fine in production intent, useless for a repeatable witness.
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        # Each test starts with no session in the jar — the login flow tests
        # earn their cookie; the refusal tests must not inherit one.
        self.client.cookies.clear()
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"

    def _sign_in(self, handle="dean-rivera", password=PW):
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": password})
        return r

    def _whoami_with(self, token):
        # Set the crafted token as the ONLY cookie on the client (never merged
        # with a jar cookie of the same name — the ambiguity the per-request
        # form is deprecated for). Clear after so nothing leaks to the next test.
        self.client.cookies.clear()
        self.client.cookies.set(SESSION_COOKIE, token)
        try:
            return self.client.get("/api/console/session/whoami")
        finally:
            self.client.cookies.clear()

    # ── the acting-plane guard refuses without a session ────────────────────
    def test_whoami_REFUSES_without_a_session(self):
        # The first protected surface, with no cookie. The guard raises 401 and
        # the message is FLAT — it does not say whether the session was absent,
        # expired, or forged (a varying answer is an oracle).
        r = self.client.get("/api/console/session/whoami")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"])
        # no enumeration: the refusal names no operator and no id space.
        self.assertNotIn("dean-rivera", r.text)

    # ── with a valid session it carries the WITNESSED operator ──────────────
    def test_login_then_whoami_carries_the_operator(self):
        r = self._sign_in()
        self.assertEqual(r.status_code, 200, r.text)
        # login itself set a cookie the client now carries.
        self.assertIn(SESSION_COOKIE, r.cookies)
        who = self.client.get("/api/console/session/whoami")
        self.assertEqual(who.status_code, 200, who.text)
        body = who.json()
        self.assertEqual(body["handle"], "dean-rivera")
        self.assertEqual(body["display_name"], "Dean Rivera")
        # the seat the masthead renders is the SERVER's composed identity claim.
        self.assertIn("Dean Rivera", body["seat"])

    # ── the operator is a DIRECTORY name, never a client-supplied string ─────
    def test_the_operator_is_the_directory_name_not_a_body_string(self):
        self._sign_in(handle="dean-rivera")
        # A forged operator smuggled in a body AND a query, on a valid session.
        # The guard reads ONLY the signed cookie — the forgery is ignored and
        # the witnessed operator is still the session's.
        who = self.client.request(
            "GET", "/api/console/session/whoami?handle=ops-lead&operator_id=x",
            json={"handle": "ops-lead",
                  "operator_id": str(uuid.uuid4()),
                  "display_name": "Someone Else"})
        self.assertEqual(who.status_code, 200, who.text)
        self.assertEqual(who.json()["handle"], "dean-rivera",
                         "the witnessed operator must come from the session, "
                         "never from a name the request supplied")

    # ── a forged / tampered token is refused (the signing bites) ────────────
    def test_a_tampered_token_is_refused(self):
        token = self._sign_in().cookies[SESSION_COOKIE]
        msg, sig = token.split(".")
        # flip the last char of the SIGNATURE → HMAC mismatch → refused.
        bad_sig = sig[:-1] + ("A" if sig[-1] != "A" else "B")
        self.assertEqual(self._whoami_with(f"{msg}.{bad_sig}").status_code, 401,
                         "a tampered signature must refuse")
        # flip a char of the PAYLOAD (the signature no longer covers it).
        bad_msg = ("A" if msg[0] != "A" else "B") + msg[1:]
        self.assertEqual(self._whoami_with(f"{bad_msg}.{sig}").status_code, 401,
                         "a tampered payload must refuse")

    def test_a_NON_ASCII_signature_refuses_and_does_NOT_raise(self):
        # F1 (auth panel B3) at the guard that fronts the WHOLE acting plane:
        # `_verify_token` compared the cookie's signature with
        # `hmac.compare_digest`, which raises TypeError the instant a `str`
        # holds a non-ASCII code point — a 500 where the contract promises one
        # flat refusal. A client controls the cookie, so this is reachable by
        # anyone. Asserted at the function (deterministic — no transport
        # re-encoding of the byte): it must RETURN None, never raise. RED-first:
        # revert `oidc.ct_eq` to `hmac.compare_digest` → this ERRORS with
        # TypeError instead of refusing.
        from packages.spine.api.session import _verify_token
        self.assertIsNone(_verify_token("bWFsaWNl.café☠"),
                          "a non-ASCII signature must be a flat None, not a "
                          "raised TypeError that becomes a 500")

    def test_the_constant_time_compare_is_TOTAL_over_every_str(self):
        """The verify-door's F-1: `ct_eq` must accept EVERY `str` there is.

        Its first cure used `surrogateescape`, which round-trips only
        U+DC80-U+DCFF — so a high surrogate still raised `UnicodeEncodeError`
        and the flat-refusal promise had a hole in it. The hole was not
        client-reachable (Starlette's latin-1 / errors="replace" decoding
        cannot emit a surrogate), which is exactly why it is worth pinning: the
        promise rested on a decoder this repo does not own, one codec change
        away from a 500 on the guard that fronts the whole acting plane.
        `surrogatepass` encodes every str, so the promise is `ct_eq`'s own.
        RED-first: revert to `surrogateescape` → the high-surrogate cases raise
        instead of refusing."""
        from packages.spine.api.oidc import ct_eq
        for s in ("a\ud800", "a\udbff", "a\udc00", "a\udc80", "a\udfff",
                  "café☠", "\ufffd", "\x00", "plain"):
            with self.subTest(s=repr(s)):
                self.assertFalse(ct_eq(s, "b"), "a mismatch must be False")
                self.assertTrue(ct_eq(s, s), "and equality must still hold")

    def test_the_signing_bites_when_the_SECRET_is_sabotaged(self):
        # Mint a real token, then change the signing secret out from under it.
        # A token signed with one key does not verify under another — the whole
        # point of signing. Restore the key so the suite stays deterministic.
        token = self._sign_in().cookies[SESSION_COOKIE]
        self.addCleanup(os.environ.__setitem__,
                        "SPINE_SESSION_SECRET", "test-session-secret")
        os.environ["SPINE_SESSION_SECRET"] = OTHER_SECRET
        self.assertEqual(self._whoami_with(token).status_code, 401,
                         "a token signed under the old secret must not verify "
                         "under a new one")

    # ── a well-signed token over a seat that is not in the directory ────────
    def test_a_signed_token_for_an_unknown_operator_is_refused(self):
        # The DIRECTORY is the authority, not the token: a perfectly valid
        # signature over an operator id that no row backs resolves to nobody.
        ghost = mint_token(str(uuid.uuid4()), db_util.TENANT)
        self.assertEqual(self._whoami_with(ghost).status_code, 401)

    def test_a_cross_tenant_token_is_refused(self):
        # A token minted for another campus is not this seat's — the console is
        # bound to SPINE_TENANT_ID and a foreign tid never reaches a row read.
        #
        # **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        # (kept, annotated, never weakened):** that a foreign-tid token is
        # REFUSED — and the seat lookup refuses it anyway, because
        # `_SEAT_SELECT` filters on this console's own tenant and a random
        # uuid backs no row here. Deleting `if token_tenant != tenant_id`
        # left this GREEN. The half the leg exists for — "checked BEFORE the
        # connection so a cross-tenant token costs nothing and cannot probe"
        # — is held by
        # `test_a_cross_tenant_token_NEVER_REACHES_THE_DATABASE` below.
        foreign = mint_token(str(uuid.uuid4()),
                             "00000000-0000-4000-8000-0000000000ff")
        self.assertEqual(self._whoami_with(foreign).status_code, 401)

    def test_a_cross_tenant_token_NEVER_REACHES_THE_DATABASE(self):
        """**THE ISOLATING WITNESS: the tenant leg is about WHERE the
        refusal happens, and only a call-count can see that.**
        `_resolve_operator` says it out loud — *"Checked BEFORE the
        connection so a cross-tenant token costs nothing and cannot
        probe"* — and the sibling above cannot tell a refusal at the
        tenant check from one at the row read, because both answer the
        same flat 401.

        WHY THE PLACE MATTERS: this guard fronts the whole acting plane
        and takes its only input from an attacker-controlled cookie. A
        foreign token that reaches a connection turns an unauthenticated
        request into a database round-trip — a free amplification lever,
        and a timing channel that answers "is this id seated here?" from
        outside.

        THE POSITIVE CONTROL IS WHAT MAKES IT ISOLATING: a SAME-tenant
        ghost token — identical in every way except the `tid` — MUST
        reach the connection. Without it the assertion would also pass on
        a guard that never touched the database at all.

        RED-first (2026-08-14): with the tenant leg deleted the foreign
        token opens a connection and the first count is 1.
        """
        from unittest import mock

        from packages.spine.api import session as session_mod

        real_conn, calls = session_mod._conn, []

        def _counting_conn(*a, **kw):
            calls.append(1)
            return real_conn(*a, **kw)

        foreign = mint_token(str(uuid.uuid4()),
                             "00000000-0000-4000-8000-0000000000ff")
        native = mint_token(str(uuid.uuid4()), db_util.TENANT)
        with mock.patch.object(session_mod, "_conn", _counting_conn):
            self.assertEqual(self._whoami_with(foreign).status_code, 401)
            self.assertEqual(
                calls, [],
                "a token for ANOTHER campus reached the database — the "
                "acting-plane guard let an unauthenticated cookie buy a "
                "connection, which is the probe the leg exists to refuse")
            self.assertEqual(self._whoami_with(native).status_code, 401)
            self.assertEqual(
                len(calls), 1,
                "the SAME-tenant ghost did not reach the database either — "
                "so the assertion above proves nothing about the tenant leg")

    def test_an_EXPIRED_session_token_is_refused(self):
        """**THE EXPIRY LEG OF `_verify_token`, WHICH ITS OWN DOCSTRING
        CLAIMS AND NOTHING WITNESSED.** *"the signed payload, or None for
        anything not currently valid — a wrong signature, a tampered
        payload, a malformed token, or an EXPIRED one."* Measured
        2026-08-14: weakening `exp < time.time()` out of that check left
        every test in this module GREEN.

        WHAT IT COSTS: a session is a bearer credential. Without the
        expiry leg a cookie captured once — a shared machine, a stale
        browser profile, a log line — is a seat FOREVER, and every
        "a named human approved this" downstream is signed by whoever
        holds it. The TTL is the only thing that ever ends a session that
        was never logged out.

        THE ISOLATION IS THE PAIR: the same real, seated operator, the
        same signing secret, the same everything — one token minted NOW
        (must be accepted) and one minted a full TTL + a minute ago (must
        be refused). The only difference between the two calls is the
        clock.

        RED-first (2026-08-14): with the expiry comparison removed the
        stale token answers 200.
        """
        import base64
        import json
        import time

        from packages.spine.api.session import SESSION_TTL_SECONDS

        # a REAL seated operator, taken from the session the server itself
        # minted — a fabricated id would be refused by the directory and
        # the witness would prove nothing about the clock.
        r = self._sign_in()
        self.assertEqual(r.status_code, 200, r.text)
        msg = r.cookies[SESSION_COOKIE].split(".")[0]
        seated = json.loads(base64.urlsafe_b64decode(
            msg + "=" * (-len(msg) % 4)))["op"]

        now = int(time.time())
        fresh = mint_token(seated, db_util.TENANT, now=now)
        self.assertEqual(
            self._whoami_with(fresh).status_code, 200,
            "the control token was refused — the refusal below would then "
            "prove nothing about the expiry")
        stale = mint_token(seated, db_util.TENANT,
                           now=now - SESSION_TTL_SECONDS - 60)
        self.assertEqual(
            self._whoami_with(stale).status_code, 401,
            "an EXPIRED session token was accepted — a cookie captured "
            "once would be a seat forever, and every approval it signs "
            "would name a human who was not there")

    def test_the_session_cookie_is_HTTPONLY_and_SAMESITE_STRICT(self):
        """**THE COOKIE'S OWN FLAGS, claimed in three docstrings and
        witnessed by nothing.** `session.py` says it twice — *"HttpOnly
        (below), so page script can neither read nor exfiltrate it"* and
        *"the cookie is set HttpOnly + SameSite=strict"* — and the flow
        cookie's `lax` is contrasted with it as a deliberate difference.
        Measured 2026-08-14: setting `httponly=False, samesite="none"`
        left every test in this module GREEN.

        WHAT IT COSTS: without HttpOnly, any script that ever runs on the
        console origin reads the seat's bearer credential; without
        SameSite=strict, any other site can drive a state-changing
        console act in a signed-in operator's browser — the approve
        route, the freeze switch — with the operator never seeing it.
        Those are the two acts this system's whole covenant is built on
        being a NAMED HUMAN'S OWN.

        Asserted on the raw `Set-Cookie` header rather than the cookie
        jar, because the jar keeps the value and discards exactly the
        attributes this test is about.
        """
        r = self._sign_in()
        self.assertEqual(r.status_code, 200, r.text)
        raw = [v for k, v in r.headers.items()
               if k.lower() == "set-cookie" and v.startswith(SESSION_COOKIE)]
        self.assertEqual(len(raw), 1,
                         f"login did not set exactly one {SESSION_COOKIE} "
                         f"cookie: {raw}")
        # **TOKENS, NOT A SUBSTRING (the door's F7, 2026-08-14).** The
        # first cut used `assertIn` against the raw header, so
        # `path=/anything` satisfied `"path=/"` and a narrowed cookie
        # would have passed unnoticed. Splitting on ';' compares whole
        # attributes, which is what the law is about.
        attrs = [a.strip().lower() for a in raw[0].split(";")]
        self.assertIn("httponly", attrs,
                      "the session cookie is readable by page script — an "
                      "XSS anywhere on this origin is the operator's seat")
        self.assertIn("samesite=strict", attrs,
                      "the session cookie rides cross-site requests — a "
                      "third-party page could drive an approval or the "
                      "freeze switch in a signed-in operator's browser")
        self.assertIn("path=/", attrs,
                      f"the session cookie is not scoped to the whole "
                      f"origin — a narrowed Path silently un-authenticates "
                      f"every route outside it: {attrs}")

    def test_a_validly_signed_token_with_a_NON_UUID_op_refuses_FLAT_not_500(self):
        # The auth door's F1: a signed `op` is not a well-formed one. A non-UUID
        # op would reach operator_id's uuid column as InvalidTextRepresentation
        # — a 500 out of the guard whose contract is "None is the ONLY failure
        # signal, turned into the one flat 401". It fails closed, but T1 SSO
        # mints the SAME token from an IdP subject plausibly not a spine UUID,
        # so it must refuse FLAT here. RED at d0f2089 (500); GREEN with the
        # UUID parse in _resolve_operator.
        r = self._whoami_with(mint_token("not-a-uuid", db_util.TENANT))
        self.assertEqual(r.status_code, 401,
                         "a signed non-UUID op did not refuse flat — it must "
                         "be None (401), never a 500 that names the shape of "
                         "the failure and breaks the guard's one-signal rule")

    # ── the login refuses forgery and is an anti-oracle ─────────────────────
    def test_login_body_cannot_smuggle_an_identity(self):
        # extra="forbid": a login body that also asserts an operator_id/tenant
        # is refused outright — the client asserts a handle and a secret, never
        # an identity.
        r = self.client.post("/api/console/session/login",
                             json={"handle": "dean-rivera", "password": PW,
                                   "operator_id": str(uuid.uuid4())})
        self.assertEqual(r.status_code, 422,
                         "the login must refuse a body that asserts identity")

    def test_login_is_an_anti_oracle(self):
        # An unknown handle and a wrong password answer BYTE-FOR-BYTE alike, so
        # login cannot be walked as a directory of who exists.
        unknown = self.client.post("/api/console/session/login",
                                   json={"handle": "nobody-here",
                                         "password": PW})
        wrong_pw = self.client.post("/api/console/session/login",
                                    json={"handle": "dean-rivera",
                                          "password": "not-the-password"})
        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(wrong_pw.status_code, 401)
        self.assertEqual(unknown.json()["detail"], wrong_pw.json()["detail"],
                         "a known-vs-unknown handle must be indistinguishable")

    def test_the_password_is_actually_verified(self):
        # The seeded seat with the seeded password signs in; the same seat with
        # the wrong password does not. The bcrypt compare is load-bearing.
        good = self._sign_in("ops-lead", PW)
        bad = self._sign_in("ops-lead", "wrong")
        self.assertEqual(good.status_code, 200, good.text)
        self.assertEqual(bad.status_code, 401)

    # QG-1 / ruling 213: every console data read requires the local session;
    # existing reader shields and member routes retain their own boundaries.
    def test_every_data_read_requires_a_live_local_witnessed_session(self):
        qg_refusal_matrix(self,self.client,str(uuid.uuid4()),db_util.TENANT,
                          self._sign_in,present_card=False)

    def test_logout_clears_the_cookie(self):
        self._sign_in()
        # signed in now:
        self.assertEqual(
            self.client.get("/api/console/session/whoami").status_code, 200)
        out = self.client.post("/api/console/session/logout")
        self.assertEqual(out.status_code, 200)
        # the browser's copy is cleared; the client jar no longer carries it.
        self.assertNotIn(SESSION_COOKIE, self.client.cookies)
        self.assertEqual(
            self.client.get("/api/console/session/whoami").status_code, 401)


class MalformedSessionMessageTest(unittest.TestCase):
    """D1: real parser/dependency refusal, without DB or HTTP setup.

    Surrogates below are pure Python-string controls, not HTTP reach evidence.
    Authentication functions stay real; only forbidden downstream work is spied.
    """

    # Meridian Ridge, the fictional 0001 seed, written as a literal: this pure
    # class builds no database, so it must not read db_util (test_suite_integrity's
    # database-class law counts any `.TENANT` read as a database read).
    FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"

    MESSAGE_CASES = (
        ("latin1", "caf\u00e9"),
        ("greek", "\u03bb"),
        ("replacement", "\ufffd"),
        ("high_surrogate_pure_string", "\ud800"),
        ("low_surrogate_pure_string", "\udfff"),
    )

    def _assert_flat_refusal(self, value):
        from unittest.mock import patch
        from fastapi import HTTPException
        from packages.spine.api import session

        with patch.object(session, "_resolve_operator",
                          side_effect=AssertionError("directory work forbidden")) as directory, \
                patch.object(session, "_conn",
                             side_effect=AssertionError("connection work forbidden")) as connection:
            try:
                with self.assertRaises(HTTPException) as missing:
                    session.require_operator(session=None)
                with self.assertRaises(HTTPException) as refused:
                    session.require_operator(session=value)
                self.assertEqual(missing.exception.status_code, 401)
                self.assertEqual(
                    (refused.exception.status_code, refused.exception.detail,
                     refused.exception.headers),
                    (missing.exception.status_code, missing.exception.detail,
                     missing.exception.headers),
                )
            finally:
                directory.assert_not_called()
                connection.assert_not_called()

    def test_non_ascii_message_returns_none(self):
        from packages.spine.api import session
        for label, message in self.MESSAGE_CASES:
            with self.subTest(case=label):
                self.assertIsNone(session._verify_token(message + ".x"))

    def test_non_ascii_message_dependency_refuses_before_directory(self):
        for label, message in self.MESSAGE_CASES:
            with self.subTest(case=label):
                self._assert_flat_refusal(message + ".x")

    def test_valid_minted_token_preserves_claims(self):
        from packages.spine.api import session
        operator = "00000000-0000-4000-8000-000000000002"
        token = session.mint_token(operator, self.FICTIONAL_TENANT)
        payload = session._verify_token(token)
        self.assertIsInstance(payload, dict)
        self.assertEqual(set(payload), {"op", "tid", "iat", "exp"})
        self.assertEqual(payload["op"], operator)
        self.assertEqual(payload["tid"], self.FICTIONAL_TENANT)
        self.assertIsInstance(payload["iat"], int)
        self.assertIsInstance(payload["exp"], int)
        self.assertEqual(payload["exp"] - payload["iat"], session.SESSION_TTL_SECONDS)

    def test_ascii_malformed_and_invalid_signature_refuse(self):
        from packages.spine.api import session
        token = session.mint_token("00000000-0000-4000-8000-000000000002",
                                   self.FICTIONAL_TENANT)
        message, signature = token.split(".")
        changed = ("A" if signature[0] != "A" else "B") + signature[1:]
        cases = (("empty", ""), ("one_part", "not-a-token"),
                 ("three_parts", "a.b.c"),
                 ("invalid_signature", message + "." + changed))
        for label, value in cases:
            with self.subTest(case=label):
                self.assertIsNone(session._verify_token(value))
                self._assert_flat_refusal(value)

    def test_non_ascii_signature_refuses(self):
        from packages.spine.api import session
        token = session.mint_token("00000000-0000-4000-8000-000000000002",
                                   self.FICTIONAL_TENANT)
        message = token.split(".")[0]
        for label, signature in (("latin1", "caf\u00e9"),
                                 ("high_surrogate_pure_string", "\ud800")):
            with self.subTest(case=label):
                value = message + "." + signature
                self.assertIsNone(session._verify_token(value))
                self._assert_flat_refusal(value)


if __name__ == "__main__":
    unittest.main()
