"""6270 successor of6278 HTTP/session/PG witnesses; ALL UNRUN.

No old test-class inheritance or selector/verifier/receipt doubles. Explicit
existing fictional runtime/genesis and its sticky cleanup custody are reused.
This source adds no manual worker/thread/process or separate resource factory.
The existing TestClient/threadpool/PG/SQLite/Docker lifetimes remain unqualified.
"""
import hashlib
from pathlib import Path
import unittest
import uuid
from unittest import mock

from packages.spine.api import holds_commands as transport
from packages.spine.api import holds_surface, report_surface, session
from packages.spine.tests import test_holds_commands as old_holds
from packages.spine.tests import test_command_runtime as rt
from packages.spine.triage import commands as tc, holds_commands as hc
from packages.spine.triage import holds_admission, release


PREFIX = '/api/console/holds-command/'
UNKNOWN = {'code': 'COMMAND_OUTCOME_UNKNOWN',
           'detail': 'Command outcome unavailable. Recover before deciding again.'}
UNAVAILABLE = {'code': 'COMMAND_UNAVAILABLE', 'detail': 'Command unavailable.'}

# Fail before DB startup if composed with old/mixed production or fixture bytes.
# These are source identities, never native acceptance or source adoption.
SOURCE_PINS = (
    (transport, 'adf0844ec1930c9523ac0a8a9aef7b02810c0ed9ba59bef59def5d76b8617a43'),
    (tc, '0aafd692598e3bb6ec9b08a0f312e377152a4913400cc9b5ea06f007c5cf5521'),
    (hc, '0cfd90ad3398523188525da4534587e3a615d50f1e9ced5f6a1af40f9cf6e4b6'),
    (old_holds, '974a0aa2e6e11756ad5040a8ec3ac383745467beb42c8cd4753e9e0bd1016843'),
    (rt, '6e3fa63e76d5a5c542256a333de60f24851cf102b3ad97bdb52ef8f77c054ff9'),
    (rt._http, '7b247a7fa5cdfb6ce8ca581a07eb0b5ee8240efcfcce07cb77e527a7cfb3c276'),
    (rt.db_util, '1e3a21c611776d44fc2b2b7d042119e48dcd4b5d11da9f3e39263dda5cc70b8d'),
    (session, '077c6084e2043ddd8881cab84312fbeebe87c64ab1b29082d56d2ec282635fec'),
    (holds_surface, 'ee95bbe15a915e380d0192471c441a8e9b947cda10bf8c34f82dc9992d451d8f'),
    (report_surface, '7fab3457d53243444b6a5eb3cf6ca18bda69c263afdcdb4131144276140a9b00'),
    (holds_admission, '8c41bd822154ff071c57d3479b86b64757b26d8893817c69b9935c7b6c52ac67'),
    (release, '4e73cccdc481298316decaecd88a92f115d6b87782b6de065280e2f1928df859'),
)


class HoldsAdmissionIntegrationTest(rt._RuntimeFixtureCustody, unittest.TestCase):
    # Borrow only fixture/helper functions. No old test method enters this MRO.
    add_operator = rt.CommandRuntimePostgresTest.add_operator
    login = rt.CommandRuntimePostgresTest.login
    new_client = rt.CommandRuntimePostgresTest.new_client
    connection = rt.CommandRuntimePostgresTest.connection
    card = old_holds.HoldsPostgresTest.card
    intent = old_holds.HoldsPostgresTest.intent
    stages = old_holds.HoldsPostgresTest.stages
    private_command_snapshot = old_holds.HoldsPostgresTest.private_command_snapshot

    @classmethod
    def setUpClass(cls):
        cls._check_runtime_custody()
        for module, expected in SOURCE_PINS:
            actual = hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
            if actual != expected:
                raise AssertionError('exact6272/6261 source composition required: ' + module.__name__)
        rt.CommandRuntimePostgresTest.setUpClass.__func__(cls)

    def setUp(self):
        # Existing helper selects explicit v2 fictional input, calls actual
        # durable genesis, opens actual lifespan/runtime and logs in over HTTP.
        # Its profile-document patch supplies fixture input, not subject success.
        old_holds.HoldsPostgresTest.setUp(self)
        self.assertIsInstance(self.holds, hc.OwnedHoldsService)
        self.assertNotIn(session.require_operator, self.app.dependency_overrides)

    def credentials(self, client=None):
        client = self.client if client is None else client
        response = client.get('/api/console/session/whoami')
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn(report_surface.HEADER, response.headers)
        self.assertIn(holds_surface.HEADER, response.headers)
        fictional = [(report_surface.HEADER, response.headers[report_surface.HEADER])]
        operator = [(holds_surface.HEADER, response.headers[holds_surface.HEADER])]
        self.assertNotEqual(fictional[0][1], operator[0][1])
        return fictional, operator

    def request(self, route, body, headers, *, status=200, client=None):
        client = self.client if client is None else client
        # A list of pairs keeps repeated/empty occurrences through HTTPX/ASGI.
        response = client.post(PREFIX + route, json=body, headers=headers)
        self.assertEqual(response.status_code, status, response.text)
        self.assertEqual(response.headers.get('cache-control'), 'no-store')
        self.assertEqual(response.headers.get('referrer-policy'), 'no-referrer')
        if status == 503:
            self.assertEqual(response.json(), UNKNOWN)
        elif status == 404:
            self.assertEqual(response.json(), UNAVAILABLE)
        return response.json()

    def prepare_contact(self):
        card = self.card(overlay='engaged', reports=True)
        intent = self.intent('contact-attempt', card)
        fictional, operator = self.credentials()
        prepared = self.request('prepare', intent, fictional)
        self.assertEqual(prepared['outcome'], 'prepared')
        return card, intent | {'command_id': prepared['command_id']}, prepared, operator

    def overlay(self, card):
        row = self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                                (self.tenant, card)).fetchone()
        self.assertIsNotNone(row)
        return row[0]

    def assert_contact_effect(self, card, command):
        self.assertEqual(self.overlay(card), 'contact_attempted')
        stages = self.stages(command)
        self.assertEqual([row[1] for row in stages], ['redirect.contact_attempted'])
        row = self.conn.execute(
            "SELECT count(*) FROM spine.triage_command_events_private e "
            "JOIN spine.event_staging s USING(tenant_id,staging_id) "
            "WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed' "
            "AND s.card_id=%s AND s.literal='redirect.contact_attempted' "
            "AND s.payload->>'operator_command_id'=%s",
            (self.tenant, command, card, command)).fetchone()
        self.assertEqual(row, (1,))

    def test_closed_header_union_refuses_before_command_acquisition_with_real_auth(self):
        fictional, operator = self.credentials()
        cases = (
            [], [(report_surface.HEADER, '')], [(holds_surface.HEADER, '')],
            [(report_surface.HEADER, 'bad')], [(holds_surface.HEADER, 'A' * 64)],
            fictional + fictional, operator + operator, fictional + operator,
        )
        # Transparent acquisition spy delegates to the retained ORIGINAL if
        # called. No fake connection, selector or verifier result is supplied.
        original = transport._conn
        with mock.patch.object(transport, '_conn', wraps=original) as acquisition:
            for index, headers in enumerate(cases):
                with self.subTest(case=index, header_occurrences=len(headers)):
                    # F1 (founder, 2026-10-25): a context-header refusal is a not-started
                    # state and reads the seated 404 "Command unavailable.", not the 503.
                    self.request('discover', {}, headers, status=404)
            acquisition.assert_not_called()
            cookie = self.client.cookies.get(session.SESSION_COOKIE)
            self.client.cookies.clear()
            try:
                unauthenticated = self.client.post(PREFIX + 'discover', json={}, headers=operator)
                self.assertEqual(unauthenticated.status_code, 401, unauthenticated.text)
                acquisition.assert_not_called()
            finally:
                self.client.cookies.set(session.SESSION_COOKIE, cookie)
        # Positive control reaches the SAME actual acquisition and service.
        with mock.patch.object(transport, '_conn', wraps=original) as acquisition:
            self.assertEqual(self.request('discover', {}, operator),
                             {'commands': [], 'next_command_id': None})
            self.assertEqual(acquisition.call_count, 1)

    def test_operator_context_cannot_create_schema1_or_leave_slot_map_effect(self):
        card = self.card(overlay='engaged', reports=True)
        _, operator = self.credentials()
        intent = self.intent('contact-attempt', card)
        self.request('prepare', intent, operator, status=503)
        self.assertEqual(self.overlay(card), 'engaged')
        for table in ('triage_command_slots_private', 'triage_commands_private',
                      'holds_command_task_effects_private', 'event_staging'):
            count = self.conn.execute('SELECT count(*) FROM spine.' + table +
                                      ' WHERE tenant_id=%s AND card_id=%s',
                                      (self.tenant, card)).fetchone()
            self.assertEqual(count, (0,), table)
        for table in ('triage_command_binding_private', 'triage_command_sources_private',
                      'triage_command_events_private'):
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.' + table +
                                              ' WHERE tenant_id=%s', (self.tenant,)).fetchone(),
                             (0,), table)
        # Same real credential is valid for current empty owner discovery.
        self.assertEqual(self.request('discover', {}, operator)['commands'], [])

    def test_operator_context_cannot_first_perform_and_preparation_survives(self):
        card, body, prepared, operator = self.prepare_contact()
        before = self.private_command_snapshot(prepared['command_id'])
        self.request('execute', body, operator, status=503)
        self.assertEqual(self.private_command_snapshot(prepared['command_id']), before)
        self.assertEqual(self.overlay(card), 'engaged')
        self.assertEqual(self.stages(prepared['command_id']), [])
        recovered = self.request('recover', {'card_id': card, 'command_id': prepared['command_id']}, operator)
        self.assertEqual(recovered, prepared)

    def test_fictional_context_reaches_real_contact_performer_and_commits_once(self):
        card, body, prepared, _ = self.prepare_contact()
        fictional, _ = self.credentials()
        # Observe the real call boundary without replacing performer behavior.
        # The SMS effect alone would also pass if forwarding were omitted.
        original = release.record_contact_attempt
        with mock.patch.object(release, 'record_contact_attempt', wraps=original) as performed:
            committed = self.request('execute', body, fictional)
            self.assertEqual(committed, prepared | {'outcome': 'committed'})
            self.assertEqual(performed.call_count, 1)
            forwarded = performed.call_args.kwargs['scope_context']
            self.assertIs(type(forwarded), report_surface.ScopeContext)
            self.assertEqual(forwarded.proof, fictional[0][1])
            self.assertEqual(forwarded.cookie, self.client.cookies.get(session.SESSION_COOKIE))
            self.assertEqual(forwarded.operator_id, self.operator)
            self.assert_contact_effect(card, prepared['command_id'])
            self.assertEqual(self.request('execute', body, fictional), committed)
            self.assertEqual(performed.call_count, 1)
            self.assert_contact_effect(card, prepared['command_id'])

    def test_operator_final_controls_replay_ack_and_cancel_do_not_reperform(self):
        card, body, prepared, _ = self.prepare_contact()
        fictional, operator = self.credentials()
        committed = self.request('execute', body, fictional)
        exact = {'card_id': card, 'command_id': prepared['command_id']}
        self.assertEqual(self.request('discover', {}, operator)['commands'], [committed])
        self.assertEqual(self.request('recover', exact, operator), committed)
        self.assertEqual(self.request('execute', body, operator), committed)
        self.assert_contact_effect(card, prepared['command_id'])
        self.assertEqual(self.request('acknowledge', exact, operator), committed)
        self.assertEqual(self.request('discover', {}, operator)['commands'], [])
        self.assertEqual(self.request('recover', exact, operator), committed)
        self.assert_contact_effect(card, prepared['command_id'])
        card2, _, pending, operator = self.prepare_contact()
        exact2 = {'card_id': card2, 'command_id': pending['command_id']}
        cancelled = pending | {'outcome': 'cancelled'}
        self.assertEqual(self.request('cancel', exact2, operator), cancelled)
        self.assertEqual(self.request('recover', exact2, operator), cancelled)
        self.assertEqual(self.overlay(card2), 'engaged')
        self.assertEqual(self.stages(pending['command_id']), [])
        row = self.conn.execute("SELECT count(*) FROM spine.triage_command_events_private "
                                "WHERE tenant_id=%s AND command_id=%s AND event_kind='cancelled'",
                                (self.tenant, pending['command_id'])).fetchone()
        self.assertEqual(row, (1,))

    def test_retired_context_and_foreign_owner_cannot_recover_or_discover_action(self):
        card, body, prepared, stale_operator = self.prepare_contact()
        fictional, _ = self.credentials()
        committed = self.request('execute', body, fictional)
        exact = {'card_id': card, 'command_id': prepared['command_id']}
        cookie = self.client.cookies.get(session.SESSION_COOKIE)
        # Real committed directory change, no signer/verifier patch or race.
        self.conn.execute("UPDATE spine.operators SET display_name='Changed Fictional Operator' "
                          "WHERE tenant_id=%s AND operator_id=%s", (self.tenant, self.operator))
        self.request('recover', exact, stale_operator, status=503)
        self.request('discover', {}, stale_operator, status=503)
        _, current = self.credentials()
        self.assertEqual(self.client.cookies.get(session.SESSION_COOKIE), cookie)
        self.assertNotEqual(current, stale_operator)
        self.assertEqual(self.request('recover', exact, current), committed)
        other_id = str(uuid.uuid4())
        self.add_operator(other_id, 'other.fictional.holds.operator')
        other_client = self.new_client()  # Existing ExitStack owns its close.
        self.login(other_client, operator=other_id, handle='other.fictional.holds.operator')
        _, foreign = self.credentials(other_client)
        self.request('recover', exact, foreign, status=404, client=other_client)
        self.assertEqual(self.request('discover', {}, foreign, client=other_client)['commands'], [])
        self.assertEqual(self.request('recover', exact, current), committed)
        self.assert_contact_effect(card, prepared['command_id'])


# No main/discovery/run entry. All six methods and every native dependency UNRUN.
