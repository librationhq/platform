"""6308 J1 transport-join witnesses (6302 Q6 T2-T8). ALL UNRUN; authored before any run.

Founder ruling F1 (2026-10-25): not-started states read the seated 404
"Command unavailable." on both branches. Root ruling F2: tc.InvalidInput raised
inside a service's handle reads the existing 422 on both branches.

Two kinds of witness live here, labelled per case:
- INTEGRATION: the existing fictional runtime, real HTTP, session, headers and
  PostgreSQL, with the legacy OwnedHoldsService that THC's fixture installs.
- TRANSPORT-ISOLATION: no fixture can build an OwnedAdmissionInstallation
  (6302 P4), so an OwnedReservationHoldsService instance is made without its
  constructor (bypassing HC:268) over a stand-in installation whose only method
  refuses exactly as readiness does today. Everything else (HTTP, session,
  headers, the real handle up to holds_transaction, PostgreSQL connection) is
  real. Nothing here mocks READY or provider success. These witness the
  transport's mapping only; they are not integration evidence for the owned path.
T8 is HELD: it cannot pass while readiness is closed, so it is not collected
(no test_ prefix) rather than skipped or marked expected-failure.
"""
from contextlib import contextmanager
import unittest
import uuid
from unittest import mock
from packages.spine.api import holds_surface,report_surface
from packages.spine.tests import test_command_runtime as rt
from packages.spine.tests import test_holds_commands as thc
from packages.spine.triage import commands as tc
from packages.spine.triage import holds_commands as hc
from packages.spine.triage.holds_reservations import RESERVED_ROUTES

PREFIX='/api/console/holds-command/'
UNAVAILABLE={'code':'COMMAND_UNAVAILABLE','detail':'Command unavailable.'}
INVALID={'code':'INVALID_COMMAND_INPUT','detail':'Invalid command input.'}
UNKNOWN={'code':'COMMAND_OUTCOME_UNKNOWN','detail':'Command outcome unavailable. Recover before deciding again.'}
# Row snapshot of every private table a Holds command or reservation writes (HC SQL).
SNAPSHOT_SQL=(
    "SELECT 'commands',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.triage_commands_private t WHERE t.tenant_id=%s",
    "SELECT 'slots',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.triage_command_slots_private t WHERE t.tenant_id=%s",
    "SELECT 'events',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.triage_command_events_private t WHERE t.tenant_id=%s",
    "SELECT 'sources',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.triage_command_sources_private t WHERE t.tenant_id=%s",
    "SELECT 'reservations',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.holds_reservations_private t WHERE t.tenant_id=%s",
    "SELECT 'task_effects',count(*),md5(coalesce(string_agg(t::text,'|' ORDER BY t::text),'')) FROM spine.holds_command_task_effects_private t WHERE t.tenant_id=%s",
)


class _ClosedReadiness:
    """Stand-in installation: refuses entry with the raw class CAP:813 raises today."""
    def __init__(self,failure=None):self.failure=failure
    @contextmanager
    def holds_transaction(self,conn,*,tenant_id,operation,budget):
        from packages.spine.triage.command_admission_postgres import UnsupportedReadyCatalog
        raise self.failure if self.failure is not None else UnsupportedReadyCatalog()
        yield  # unreachable; makes this a generator for contextmanager


def closed_owned_service(failure=None):
    # ponytail: transport-isolation stand-in that bypasses HC:268; replace with a real
    # owner from a P4 fixture once one can build an OwnedAdmissionInstallation.
    service=hc.OwnedReservationHoldsService.__new__(hc.OwnedReservationHoldsService)
    service.family='holds'
    service.installation=_ClosedReadiness(failure)
    return service


class HoldsTransportJoinTest(rt._RuntimeFixtureCustody,unittest.TestCase):
    """Borrows THC's fixture methods; does not re-run THC's test methods."""
    setUpClass=thc.HoldsPostgresTest.__dict__['setUpClass']
    add_operator=thc.HoldsPostgresTest.add_operator
    login=thc.HoldsPostgresTest.login
    new_client=thc.HoldsPostgresTest.new_client
    connection=thc.HoldsPostgresTest.connection
    setUp=thc.HoldsPostgresTest.setUp
    card=thc.HoldsPostgresTest.card
    intent=thc.HoldsPostgresTest.intent

    def proof(self):
        return self.client.get('/api/console/session/whoami').headers[report_surface.HEADER]

    def post(self,route,*,body=None,content=None,headers=None,status,expect=None):
        if headers is None:headers={report_surface.HEADER:self.proof()}
        if content is None:response=self.client.post(PREFIX+route,json=body,headers=headers)
        else:response=self.client.post(PREFIX+route,content=content,headers=headers)
        self.assertEqual(response.status_code,status,response.text)
        self.assertEqual(response.headers.get('cache-control'),'no-store')
        self.assertEqual(response.headers.get('referrer-policy'),'no-referrer')
        if expect is not None:self.assertEqual(response.json(),expect)
        return response

    def snapshot(self):
        rows=[]
        with self.conn.cursor() as cur:
            for statement in SNAPSHOT_SQL:
                cur.execute(statement,(self.tenant,));rows.append(cur.fetchone())
        return rows

    def owned_bodies(self):
        """Bodies the parse step accepts, for each owned route that needs no token."""
        card=self.card(overlay='engaged',reports=True);command=str(uuid.uuid4())
        return {'reserve':{'card_id':card,'operation':'contact-attempt'},
                'execute':self.intent('contact-attempt',card)|{'command_id':command},
                'recover':{'card_id':card},
                'discover':{},
                'cancel':{'card_id':card,'command_id':command},
                'acknowledge':{'card_id':card,'command_id':command}}

    def test_t2_reserved_routes_at_the_legacy_service_are_unavailable_without_effect(self):
        """INTEGRATION. F1(b): a reserved route at the legacy service reads 404, no row moves.

        Sabotage: restore TR's single isinstance gate (reserved routes then reach the
        legacy handle, whose route check raises InvalidInput -> 422, or the old 503).
        Covers reserve only: prepare-reserved and close-reserved bodies need a decodable
        reservation_token, and an undecodable one is refused at parse (T5) first.
        """
        self.assertIsInstance(self.app.state.holds_command_service,hc.OwnedHoldsService)
        card=self.card(overlay='engaged',reports=True);before=self.snapshot()
        self.post('reserve',body={'card_id':card,'operation':'contact-attempt'},status=404,expect=UNAVAILABLE)
        self.assertEqual(self.snapshot(),before)

    def test_t3_every_owned_route_with_readiness_closed_reads_unavailable(self):
        """TRANSPORT-ISOLATION. F1(a): raw UnsupportedReadyCatalog reads 404, no row moves.

        Sabotage: drop the exact-type readiness mapping (old 503) and this goes red.
        prepare-reserved and close-reserved are not reached (token bodies; see T2).
        """
        bodies=self.owned_bodies()
        self.app.state.holds_command_service=closed_owned_service()
        before=self.snapshot()
        for route,body in bodies.items():
            with self.subTest(route=route):
                self.post(route,body=body,status=404,expect=UNAVAILABLE)
        self.assertEqual(self.snapshot(),before)

    def test_t3b_plain_service_unavailable_stays_outcome_unknown(self):
        """TRANSPORT-ISOLATION. A ServiceUnavailable that is not the raw readiness class keeps the 503.

        Sabotage: widen the readiness mapping to isinstance(tc.ServiceUnavailable) and this goes red.
        """
        body=self.owned_bodies()['recover']
        self.app.state.holds_command_service=closed_owned_service(tc.ServiceUnavailable())
        self.post('recover',body=body,status=503,expect=UNKNOWN)

    def test_t4_legacy_prepare_at_the_owned_service_reads_unavailable(self):
        """TRANSPORT-ISOLATION. F1(b): legacy /prepare at the owned service reads 404, not 503."""
        card=self.card(overlay='engaged',reports=True)
        self.app.state.holds_command_service=closed_owned_service()
        before=self.snapshot()
        self.post('prepare',body=self.intent('contact-attempt',card),status=404,expect=UNAVAILABLE)
        self.assertEqual(self.snapshot(),before)

    def test_t4b_invalid_input_inside_handle_reads_invalid_on_both_branches(self):
        """TRANSPORT-ISOLATION. F2: tc.InvalidInput raised by handle reads 422 (handle patched to raise it).

        Sabotage: move `except tc.InvalidInput` below `except Exception`, or delete it: red.
        """
        bodies=self.owned_bodies()
        with mock.patch.object(self.app.state.holds_command_service,'handle',side_effect=tc.InvalidInput()):
            self.post('recover',body=bodies['recover'],status=422,expect=INVALID)
        owned=closed_owned_service()
        self.app.state.holds_command_service=owned
        with mock.patch.object(owned,'handle',side_effect=tc.InvalidInput()):
            self.post('recover',body=bodies['recover'],status=422,expect=INVALID)

    def test_t4c_no_or_foreign_service_reads_unavailable(self):
        """INTEGRATION. F1(b): no service or a wrong service type reads 404 on every route."""
        card=self.card(overlay='engaged',reports=True)
        for installed in (None,object()):
            self.app.state.holds_command_service=installed
            for route,body in (('recover',{'card_id':card}),('reserve',{'card_id':card,'operation':'contact-attempt'})):
                with self.subTest(installed=type(installed).__name__,route=route):
                    self.post(route,body=body,status=404,expect=UNAVAILABLE)

    def test_t5_reserved_body_malformations_and_the_cap_read_invalid(self):
        """INTEGRATION. Reserved bodies parse only through parse_reserved_request; the 16384 cap holds."""
        card=self.card(overlay='engaged',reports=True);command=str(uuid.uuid4())
        bad={'reserve':({},{'card_id':card},{'card_id':card,'operation':'not-an-operation'},
                        {'card_id':'not-a-uuid','operation':'contact-attempt'},
                        {'card_id':card,'operation':'contact-attempt','extra':1}),
             'prepare-reserved':({'card_id':card,'operation':'contact-attempt','claims':{'reason':'Fictional human action.'},
                                  'command_id':command,'reservation_token':'not-a-token'},),
             'close-reserved':({'card_id':card,'command_id':command},
                               {'card_id':card,'command_id':command,'reservation_token':'not-a-token'})}
        for route,cases in bad.items():
            for body in cases:
                with self.subTest(route=route,body=body):
                    self.post(route,body=body,status=422,expect=INVALID)
        for route in RESERVED_ROUTES:
            with self.subTest(route=route,cap=16385):
                self.post(route,content=b' '*16385,headers={report_surface.HEADER:self.proof(),'content-type':'application/json'},
                          status=422,expect=INVALID)
            with self.subTest(route=route,duplicate_key=True):
                self.post(route,content=('{"card_id":"%s","card_id":"%s","operation":"contact-attempt"}'%(card,card)).encode(),
                          headers={report_surface.HEADER:self.proof(),'content-type':'application/json'},status=422,expect=INVALID)

    def test_t6_new_paths_get_the_sign_in_rewrite_and_headers(self):
        """INTEGRATION. A 401 on each new path is rewritten (APP:140-141) and carries no-store headers.

        Sabotage: leave RESERVED_ROUTES out of PATHS and the rewrite/headers vanish: red.
        """
        jar=dict(self.client.cookies)
        self.client.cookies.clear()
        try:
            for route in RESERVED_ROUTES:
                with self.subTest(route=route):
                    self.post(route,body={},headers={},status=401,expect={'code':'AUTH_REQUIRED','detail':'Sign in required.'})
        finally:
            self.client.cookies.update(jar)

    def test_t7_context_header_refusals_read_unavailable_on_both_branches(self):
        """F1(c). Missing, both, duplicate, empty or malformed context headers read 404, no row moves.

        Legacy branch: INTEGRATION. Owned branch: TRANSPORT-ISOLATION.
        Sabotage: drop `except holds_admission.AdmissionUnavailable` (old 503): red.
        """
        bodies=self.owned_bodies();proof=self.proof()
        shapes={'none':[],'both':[(report_surface.HEADER,proof),(holds_surface.HEADER,proof)],
                'duplicate':[(report_surface.HEADER,proof),(report_surface.HEADER,proof)],
                'empty':[(report_surface.HEADER,'')],'malformed':[(report_surface.HEADER,'Z'*64)]}
        legacy=self.app.state.holds_command_service
        for label,installed in (('legacy',legacy),('owned',closed_owned_service())):
            self.app.state.holds_command_service=installed
            before=self.snapshot()
            for shape,headers in shapes.items():
                with self.subTest(branch=label,shape=shape):
                    self.post('recover',body=bodies['recover'],headers=headers,status=404,expect=UNAVAILABLE)
            self.assertEqual(self.snapshot(),before)

    def held_t8_positive_reservation_flow(self):
        """HELD (6302 P1): cannot pass while readiness is categorically closed (CAP:807-813).

        Not collected. Activation is renaming it test_t8_... once a real owner exists.
        Requires a real OwnedReservationHoldsService in app.state; no stand-in.
        """
        service=self.app.state.holds_command_service
        self.assertIs(type(service),hc.OwnedReservationHoldsService)
        card=self.card(overlay='engaged',reports=True)
        reserved=self.post('reserve',body={'card_id':card,'operation':'contact-attempt'},status=200).json()
        self.assertEqual(set(reserved),{'command_id','card_id','operation','reservation_token'})
        prepared=self.post('prepare-reserved',body=self.intent('contact-attempt',card)|{
            'command_id':reserved['command_id'],'reservation_token':reserved['reservation_token']},status=200).json()
        self.assertEqual(prepared['outcome'],'prepared')
        executed=self.post('execute',body=self.intent('contact-attempt',card)|{'command_id':reserved['command_id']},status=200).json()
        self.assertEqual(executed['outcome'],'committed')
        other=self.card(overlay='engaged',reports=True)
        fence=self.post('reserve',body={'card_id':other,'operation':'contact-attempt'},status=200).json()
        closed=self.post('close-reserved',body={'card_id':other,'command_id':fence['command_id'],
                                               'reservation_token':fence['reservation_token']},status=200).json()
        self.assertTrue(closed.get('creation_fenced') is True or 'outcome' in closed)


if __name__=='__main__':
    unittest.main()
