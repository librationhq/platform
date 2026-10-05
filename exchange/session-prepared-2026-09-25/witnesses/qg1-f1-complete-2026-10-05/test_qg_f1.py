"""Independent QG F1 controls. Source-only until a separate qualified dispatch.

The real application and incumbent census are imported; neither is replaced.
The two pathless tests are designated expected-to-fail requirements on a777.
No expectedFailure decorator converts an omitted route into a green result.
"""
import contextlib
import unittest
from types import SimpleNamespace

from packages.spine.tests import test_console_route_guard as guard

from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from starlette.routing import BaseRoute, Match, Mount, Router

MARKER = {"qg_marker": "fictional example.edu bounded probe"}

@contextlib.contextmanager
def route_table(routes):
    """Restore exact ordered route objects and both declaration dictionaries."""
    original = guard.app.router.routes[:]
    lifespan = guard.app.router.lifespan_context
    startup = guard.app.router.on_startup[:]
    shutdown = guard.app.router.on_shutdown[:]
    public = guard.RATIFIED_PUBLIC.copy()
    docket = guard.DOCKETED_OPEN.copy()
    try:
        guard.app.router.routes[:] = routes
        yield
    finally:
        guard.app.router.routes[:] = original
        guard.app.router.lifespan_context = lifespan
        guard.app.router.on_startup[:] = startup
        guard.app.router.on_shutdown[:] = shutdown
        guard.RATIFIED_PUBLIC.clear()
        guard.RATIFIED_PUBLIC.update(public)
        guard.DOCKETED_OPEN.clear()
        guard.DOCKETED_OPEN.update(docket)
        if len(guard.app.router.routes) != len(original) or any(
                a is not b for a, b in zip(guard.app.router.routes, original)):
            raise AssertionError("QG route-table restoration failed")

def leaf(path, *, gated=False):
    router = APIRouter()
    def endpoint():
        return MARKER.copy()
    router.add_api_route(
        path, endpoint, methods=["GET"],
        dependencies=[Depends(guard.require_operator)] if gated else [])
    if len(router.routes) != 1:
        raise AssertionError("APIRouter concrete-leaf prerequisite failed")
    candidate = router.routes[0]
    if candidate.path != path or candidate.dependant is None:
        raise AssertionError("resolved concrete path/dependant prerequisite failed")
    return candidate

class PathlessLeaf(BaseRoute):
    """Actual ASGI serving delegate with dependency metadata but NO path."""
    def __init__(self, candidate):
        self._candidate = candidate
        self.dependant = candidate.dependant
        self.methods = candidate.methods

    def matches(self, scope):
        return self._candidate.matches(scope)

    async def handle(self, scope, receive, send):
        await self._candidate.handle(scope, receive, send)

    def url_path_for(self, name, **path_params):
        return self._candidate.url_path_for(name, **path_params)

class CandidateWrapper(BaseRoute):
    """Serve actual candidates before actual low-priority routes.

    The independent serving table does not change when census metadata is
    deliberately omitted. This is a fixture resolver, never a census copy.
    """
    def __init__(self, candidates, low):
        self.candidates = list(candidates)
        self.low = list(low)
        self._served = Router(routes=self.candidates + self.low)

    def effective_candidates(self):
        return iter(self.candidates)

    def effective_low_priority_routes(self):
        return iter(self.low)

    def matches(self, scope):
        partial = False
        for candidate in self._served.routes:
            match, _ = candidate.matches(scope)
            if match == Match.FULL:
                return Match.FULL, {}
            partial |= match == Match.PARTIAL
        return (Match.PARTIAL if partial else Match.NONE), {}

    async def handle(self, scope, receive, send):
        await self._served(scope, receive, send)

    def url_path_for(self, name, **path_params):
        return self._served.url_path_for(name, **path_params)

class F1IndependentControls(unittest.TestCase):
    def serve(self, path, *, guarded=False):
        # TestClient enters the real app lifespan; requests use its ASGI transport.
        # Startup/shutdown and their source/runtime effects require qualification.
        with TestClient(guard.app) as client:
            answer = client.get(path)
        self.assertEqual(answer.status_code, 401 if guarded else 200,
                         "real serving prerequisite failed")
        if not guarded:
            self.assertEqual(answer.json(), MARKER)
        return answer

    def refusal_tooth(self):
        guard.TheConsoleAuthorizationCensusIsDerived(
            "test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED"
        ).test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED()

    def pathless_requirement(self, routes, served_path):
        with route_table(routes):
            self.serve(served_path)
            rows, unknown = guard._resolved()
            self.assertNotIn("GET " + served_path, [row[0] for row in rows],
                             "fixture no longer exercises unresolved location")
            self.assertTrue(
                guard.unclassifiable_console_shapes(),
                "QG F1: actual served pathless dependant leaf silently omitted")
            self.assertTrue(unknown, "explicit unresolved census entry required")
            with self.assertRaises(AssertionError):
                self.refusal_tooth()

    def test_real_serving_and_concrete_ungated_census_positive(self):
        path = "/api/console/qg-owned-positive"
        with route_table([leaf(path)]):
            self.serve(path)
            self.assertEqual(guard.console_routes(), [("GET " + path, False)])
            self.assertEqual(guard.unclassifiable_console_shapes(), [])

    def test_F1_root_pathless_dependant_is_explicitly_refused(self):
        path = "/api/console/qg-owned-root"
        opaque = PathlessLeaf(leaf(path))
        self.assertFalse(hasattr(opaque, "path"))
        self.pathless_requirement([opaque], path)

    def test_F1_mount_prefix_is_not_child_location_evidence(self):
        opaque = PathlessLeaf(leaf("/qg-owned-inherited"))
        mounts = [Mount("/api", routes=[
            Mount("/console", routes=[opaque])])]
        self.assertFalse(hasattr(opaque, "path"))
        self.pathless_requirement(mounts, "/api/console/qg-owned-inherited")

    def test_F1_root_empty_string_location_is_explicitly_refused(self):
        path = "/api/console/qg-owned-root-empty_string"
        opaque = PathlessLeaf(leaf(path))
        opaque.path = ''
        self.assertTrue(hasattr(opaque, "path"))
        self.assertEqual(opaque.path, '')
        self.pathless_requirement([opaque], path)

    def test_F1_root_none_location_is_explicitly_refused(self):
        path = "/api/console/qg-owned-root-none"
        opaque = PathlessLeaf(leaf(path))
        opaque.path = None
        self.assertTrue(hasattr(opaque, "path"))
        self.assertEqual(opaque.path, None)
        self.pathless_requirement([opaque], path)

    def test_F1_inherited_empty_string_location_is_explicitly_refused(self):
        opaque = PathlessLeaf(leaf("/qg-owned-inherited-empty_string"))
        opaque.path = ''
        self.assertTrue(hasattr(opaque, "path"))
        self.assertEqual(opaque.path, '')
        mounts = [Mount("/api", routes=[
            Mount("/console", routes=[opaque])])]
        self.pathless_requirement(mounts, "/api/console/qg-owned-inherited-empty_string")

    def test_F1_inherited_none_location_is_explicitly_refused(self):
        opaque = PathlessLeaf(leaf("/qg-owned-inherited-none"))
        opaque.path = None
        self.assertTrue(hasattr(opaque, "path"))
        self.assertEqual(opaque.path, None)
        mounts = [Mount("/api", routes=[
            Mount("/console", routes=[opaque])])]
        self.pathless_requirement(mounts, "/api/console/qg-owned-inherited-none")

    def test_actual_include_resolver_and_dependency_remain_positive(self):
        probe = APIRouter()
        path = "/api/console/qg-owned-resolver"
        @probe.get("/qg-owned-resolver")
        def endpoint():
            return MARKER.copy()
        original = guard.app.router.routes[:]
        with route_table(original):
            guard.app.include_router(probe, prefix="/api/console",
                                     dependencies=[Depends(guard.require_operator)])
            appended = guard.app.router.routes[len(original):]
            self.assertTrue(appended, "include resolver prerequisite empty")
            self.assertTrue(any(hasattr(r, "effective_candidates")
                                for r in appended),
                            "selected FastAPI resolver supplier mismatch")
            with route_table(appended):
                self.serve(path, guarded=True)
                self.assertEqual(guard.console_routes(), [("GET " + path, True)])
                self.assertEqual(guard.unclassifiable_console_shapes(), [])

    def test_nonempty_low_priority_serving_census_and_omission_restoration(self):
        main_path = "/api/console/qg-owned-main"
        low_path = "/api/console/qg-owned-low"
        wrapper = CandidateWrapper([leaf(main_path, gated=True)], [leaf(low_path)])
        with route_table([wrapper]):
            def exact():
                self.assertEqual(guard.console_routes(),
                                 [("GET " + main_path, True),
                                  ("GET " + low_path, False)])
            self.serve(main_path, guarded=True)
            self.serve(low_path)
            exact()
            original = wrapper.low
            try:
                wrapper.low = []
                self.serve(low_path)  # serving is independent of census metadata
                with self.assertRaises(AssertionError):
                    exact()
            finally:
                wrapper.low = original
            exact()

    def test_low_priority_duplicate_occurrences_keep_shadow_refusal(self):
        path = "/api/console/qg-owned-low-duplicate"
        wrapper = CandidateWrapper([leaf(path)], [leaf(path, gated=True)])
        with route_table([wrapper]):
            self.serve(path)  # first ungated occurrence actually serves
            self.assertEqual(guard.console_routes(),
                             [("GET " + path, False), ("GET " + path, True)])
            self.assertTrue(any(path in s for s in guard.shadowed_console_routes()))
            original = wrapper.low
            try:
                wrapper.low = []
                self.serve(path)
                self.assertEqual(guard.shadowed_console_routes(), [])
            finally:
                wrapper.low = original
            self.assertTrue(any(path in s for s in guard.shadowed_console_routes()))

    def test_shared_nested_mounts_preserve_each_occurrence(self):
        concrete = leaf("/probe")
        routes = [Mount("/public", routes=[Mount("/nested", routes=[concrete])]),
                  Mount("/api", routes=[Mount("/console", routes=[concrete])])]
        with route_table(routes):
            self.serve("/public/nested/probe")
            self.serve("/api/console/probe")
            rows, unknown = guard._resolved()
            self.assertEqual([r[0] for r in rows],
                             ["GET /public/nested/probe", "GET /api/console/probe"])
            self.assertEqual(unknown, [])
            self.assertEqual(guard.console_routes(), [("GET /api/console/probe", False)])

    def test_non_console_opaque_reach_is_excluded_but_unknown_reach_refuses(self):
        # Concrete assets-only mount is outside the console's derived reach.
        outside = Mount("/assets", app=lambda scope, receive, send: None)
        with route_table([outside]):
            self.assertEqual(guard.unclassifiable_console_shapes(), [])
        unknown = SimpleNamespace()
        with route_table([unknown]):
            self.assertTrue(guard.unclassifiable_console_shapes())
            with self.assertRaises(AssertionError):
                self.refusal_tooth()

    def test_low_priority_cycle_refuses_without_losing_sibling(self):
        path = "/api/console/qg-owned-cycle-sibling"
        wrapper = CandidateWrapper([leaf(path)], [])
        wrapper.low = [wrapper]
        with route_table([wrapper]):
            self.serve(path)
            rows, unknown = guard._resolved()
            self.assertEqual([r[0] for r in rows], ["GET " + path])
            self.assertTrue(any("cycle" in why.lower() for _, why in unknown))
            with self.assertRaises(AssertionError):
                self.refusal_tooth()

    def test_lazy_low_priority_visit_budget_refuses_remaining_reach(self):
        yielded = []
        class BudgetWrapper(CandidateWrapper):
            def effective_low_priority_routes(self):
                for i in range(10050):
                    yielded.append(i)
                    yield SimpleNamespace(path=f"/api/console/qg-owned-budget-{i}",
                                          methods={"GET"})
        wrapper = BudgetWrapper([], [])
        with route_table([wrapper]):
            _, unknown = guard._resolved()
            self.assertGreater(len(yielded), 0)
            self.assertLess(len(yielded), 10050)
            self.assertTrue(any("budget" in why.lower() for _, why in unknown))
            with self.assertRaises(AssertionError):
                self.refusal_tooth()

    def test_depth_cut_refuses_and_restoration_recovers_positive(self):
        root = SimpleNamespace(path="/api/console", routes=[])
        tip = root
        for _ in range(300):
            child = SimpleNamespace(path="/level", routes=[])
            tip.routes.append(child)
            tip = child
        tip.routes.append(SimpleNamespace(path="/leaf", methods={"GET"}))
        with route_table([root]):
            _, unknown = guard._resolved()
            self.assertTrue(any("depth" in why.lower() for _, why in unknown))
            with self.assertRaises(AssertionError):
                self.refusal_tooth()
        path = "/api/console/qg-owned-depth-restored"
        with route_table([leaf(path)]):
            self.serve(path)
            self.assertEqual(guard.console_routes(), [("GET " + path, False)])
            self.assertEqual(guard.unclassifiable_console_shapes(), [])

    def test_route_and_exemption_restoration_on_assertion_failure(self):
        original = guard.app.router.routes[:]
        lifespan = guard.app.router.lifespan_context
        startup = guard.app.router.on_startup[:]
        shutdown = guard.app.router.on_shutdown[:]
        public = guard.RATIFIED_PUBLIC.copy()
        docket = guard.DOCKETED_OPEN.copy()
        try:
            with route_table([leaf("/api/console/qg-owned-restore")]):
                guard.RATIFIED_PUBLIC["GET /api/console/qg-owned-restore"] = "fixture"
                guard.DOCKETED_OPEN["GET /api/console/qg-owned-other"] = "fixture"
                raise AssertionError("deliberate cleanup-path assertion")
        except AssertionError as exc:
            self.assertEqual(str(exc), "deliberate cleanup-path assertion")
        self.assertEqual(guard.RATIFIED_PUBLIC, public)
        self.assertEqual(guard.DOCKETED_OPEN, docket)
        self.assertEqual(len(guard.app.router.routes), len(original))
        self.assertTrue(all(a is b for a, b in zip(guard.app.router.routes, original)))
        self.assertIs(guard.app.router.lifespan_context, lifespan)
        self.assertEqual(guard.app.router.on_startup, startup)
        self.assertEqual(guard.app.router.on_shutdown, shutdown)
