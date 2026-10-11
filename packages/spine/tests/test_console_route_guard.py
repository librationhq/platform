# THE CONSOLE'S AUTHORIZATION CENSUS — WHICH HAD NO DECLARATION SITE AT ALL.
#
# Every assertion in this repo that a console route sits behind
# `Depends(require_operator)` is written PER ROUTE, BY NAME, across eight test
# modules. Nothing walked the route table and asserted the property over the
# DERIVED set — so the census was not a list a reader could find and check; it
# was a list that only existed as the sum of what somebody had remembered to
# type. **That is the one finding no superset check can reach, because there
# is no list to check a superset against.**
#
# QG-1 correction, 2026-10-01 / ruling 213: the account below is historical.
# The current session witness is
# `SessionSeamTest.test_every_data_read_requires_a_live_local_witnessed_session`;
# console data exemptions are removed, exactly four bootstrap pairs remain,
# and DOCKETED_OPEN is independently pinned empty. 2026-10-11, QG-1r: was
# "_resolved awaits its maker"; since the QG-1r product commit (the replay of
# 9af00f684) _resolved is made and the four reads are guarded.
#
# The nearest thing this repo had is
# `test_session.py::test_reads_stay_open_no_session_required`, and it is a
# FOUR-ROUTE hand-typed spot-check — two open (`/send-posture`, `/queue`), two
# gated (`/escalations`, the card ledger) — against a surface of 39.
#
# **DRIVEN, 2026-08-30.** A new `POST /api/console/appeals/{appeal_id}/uphold`
# with no guard, taking a typed reason from an unauthenticated caller, was
# planted in `console_api.py`. Twelve console suites plus `test_session.py`
# ran GREEN over it; not one failure named it. Then this module was written,
# and it went RED naming the exact route. The plant was removed and it went
# green again.
#
# **DERIVE, NEVER ENUMERATE** (`test_tenancy_guard.py::EXEMPT`, 2026-08-05).
# The subject below is every route the APP actually serves under
# `/api/console`; `RATIFIED_PUBLIC` and `DOCKETED_OPEN` are the exemptions,
# not the subjects, and every entry carries its own reason.
#
# **WHY THE ROUTE TABLE AND NOT AN `ast` WALK OF `console_api.py`.** Two
# reasons, both measured rather than preferred:
#
#   1. **A FILE IS ITSELF A DECLARED CENSUS.** Measured at this tip by the
#      endpoint's own `__module__`: `console_api.py` holds **32** of the
#      console's **39** routes, `session.py` holds **5** — not four, as the
#      first version of this line said; the login, logout, OIDC start, OIDC
#      callback and `whoami` — and `/api/console/queue` and
#      `/api/console/cards/{card_id}/evidence` are declared with `@app.get`
#      in `app.py` (that module's own header says why they were left there).
#      32 + 5 + 2 = 39. A guard scoped to one file would have cured the
#      enumeration by moving it one level up.
#   2. **A TEXT MATCH IS LEXICAL; THE DEPENDENCY TREE IS SEMANTIC.** FastAPI
#      resolved every route's dependants at import. Asking it catches the
#      guard wherever it is spelled — a parameter default, a decorator's
#      `dependencies=[…]`, or a sub-dependency of either — where
#      `"require_operator" in source` catches a mention in a docstring and
#      misses a guard reached one hop away. This repo has already been bitten
#      by exactly that asymmetry (`test_tenancy_guard.py`'s
#      `_reads_tenant_scoped_set`, whose first version matched file text and
#      minted phantom subjects while missing real ones).
#
# **NO DATABASE, AND NO ENVIRONMENT EITHER.** The route table is built at
# import; nothing here connects, and — MEASURED with `env -u` rather than
# assumed — the app imports with `SPINE_DATABASE_URL` and `SPINE_TENANT_ID`
# both unset, because every `_dsn()` read is lazy. An earlier draft of this
# module seeded them with `os.environ.setdefault` "just in case": that is a
# module-scope mutation of shared process state, and this suite shares a
# process with modules that save and restore that exact variable
# (`test_health_seam.py`). It bought nothing and could only ever cost.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.console_api import router as _console_router  # noqa: E402,E501
from packages.spine.api.session import (  # noqa: E402
    require_operator, router as _session_router)

#: **THE PREFIX IS ASKED OF THE ROUTERS, NEVER TYPED.** ~~`PREFIX =
#: "/api/console"`~~ — RETIRED 2026-08-30. A door named it *"the runner-up
#: census, and the one that already cost"*, and it did: a string typed here
#: is a claim about production that production can move without this file
#: noticing. Both console routers declare their own prefix
#: (`APIRouter(prefix=…)` in `console_api.py` and `session.py`); this reads
#: theirs. If they ever disagree, this set grows to two and the census
#: covers both — which a single typed string could not do.
CONSOLE_PREFIXES = frozenset(
    p for p in (_console_router.prefix, _session_router.prefix) if p)

#: **THE EXEMPTIONS, EACH WITH ITS REASON — NEVER THE SUBJECTS.** A route is
#: in this dict because someone decided it may answer a caller carrying no
#: session, and the decision is written down here beside it. A route that is
#: merely ungated is NOT in it.
RATIFIED_PUBLIC: dict[str, str] = {
    # ── THE AUTH SEAM ITSELF. These four cannot sit behind the guard they
    #    exist to mint: a login that required a session could never issue
    #    one, and the crossing to an identity provider begins before there
    #    is anything to witness.
    "POST /api/console/session/login":
        "the seam that MINTS the session — gating it makes signing in "
        "impossible; it answers 401 on a bad password, which is the refusal "
        "that belongs to it",
    "POST /api/console/session/logout":
        "drops the cookie; requiring a VALID session to drop one would "
        "strand a browser holding a bad one",
    "GET /api/console/session/oidc/start":
        "§6's SSO hand-off begins before any session exists — it mints the "
        "state and nonce and redirects",
    "GET /api/console/session/oidc/callback":
        "the identity provider's return leg carries the assertion that "
        "BECOMES the session; there is none yet to require",


}

#: **NOT A RATIFICATION. A DOCKET.**
#:
#: This route is open, and its openness was reviewed — but the review's
#: stated basis is narrower than what the route serves, and the gap opened
#: after the sentence that describes it was written.
#:
#: `console_api.py`'s own header states the posture's scope: the open reads
#: are *"aggregates, chain entries and operational facts"*. **A RENDERED
#: NOTICE BODY IS NONE OF THE THREE.** Since D-086 piece 3 (2026-08-21, six
#: days before the review) this read carries `words.body` — the EXACT BYTES
#: `notify/send.py` puts on the wire, taken from the signed artifact
#: untouched — plus `words.instruction` (the operator's own typed line),
#: `approval.approver_ref` and `approval.reason` (the named human who signed
#: and why), `owner_ref`, `recipient_count` (how many people this reaches)
#: and `confession.corrected_literal`. Door H3 checked these against ONE
#: question — does it carry reporter contact — and the answer was correctly
#: no. "No reporter contact" is not "no notice content".
#:
#: **THE SIBLING ONE ROUTE UP IS THE PRECEDENT AND THE WARNING.**
#: `GET /cards/{card_id}/ledger` sat open on the same path shape, behind the
#: same `_conn()`, until a founder ruling gated it on 2026-08-27. That
#: ruling was explicitly reserved to him — the pin test's own words were
#: *"on the founder's plate… not this module's to take"* — so the parallel
#: call here is his too, and this file will not take it either. What this
#: file CAN do is refuse to let the route sit in a list that reads like a
#: clearance.
#:
#: The test below fires in BOTH directions: a route JOINING this docket is a
#: new opening nobody ruled, and a route LEAVING it is the cure landing and
#: this entry going stale. Either is an event a human should be made to see.
# QG-1 / ruling 213: the historical docket above is cured by the candidate;
# no console data exception survives. 2026-10-11, QG-1r: was "Product is
# still red until guarded"; since the QG-1r product commit (the replay of
# 9af00f684), the four reads are guarded.
DOCKETED_OPEN: dict[str, str] = {}


def _under_console(path: str) -> bool:
    return any(path.startswith(p) for p in CONSOLE_PREFIXES)


def _could_reach_console(path: str) -> bool:
    """Could anything served BELOW `path` be a console route? True for a
    mount at `/` or `/api` as well as one at `/api/console/x`."""
    return any(path.startswith(p) or p.startswith(path)
               for p in CONSOLE_PREFIXES)


def _resolved() -> tuple[list[tuple[str, object, str]],
                         list[tuple[str | None, str]]]:
    """`([(VERB path, dependant | None, shape)], [what could not be
    classified])` for EVERY route the LIVE app serves.

    ~~A descent through `original_router.routes` — the router as it was
    BEFORE it was included — filtered on a typed prefix.~~ RETIRED
    2026-08-30, and it is the direct cause of a FATAL a door drove. An
    included router's routes carry their OWN path, not the path the app
    serves them at, so `include_router(appeals, prefix="/api/console")` put
    `POST /api/console/appeals/{id}/uphold` on the wire, unguarded, while
    this walk saw `/appeals/{id}/uphold` and the prefix filter dropped it.
    Re-driven at this tip against the real app, cookieless: **200
    `{"upheld_by": "whoever asked"}`, census size 39, uphold in census: NO,
    guard suite GREEN.** That is the exact route this module's header says
    it planted and caught.

    **SO THE CENSUS IS TAKEN FROM THE APP'S OWN RESOLVED TABLE.** This
    FastAPI stands an included router in `app.routes` as an
    `_IncludedRouter` wrapper that resolves its routes on demand through
    `effective_candidates()`, applying the include's prefix AND the
    include's `dependencies=[…]` to each one. Measured at this tip:
    `app.routes` holds **17** entries for a surface of **51** — **two**
    wrappers standing in for **37** routes. Asking the wrapper is what makes
    the path the SERVED path and the dependant the SERVED dependant; the
    duck-typed `effective_candidates` test is deliberately not an
    `isinstance` on a private class, so a rename does not silently turn this
    back into the pre-include walk.

    **AND WHAT IT CANNOT CLASSIFY IT REFUSES, LOUDLY.** Three more shapes
    walked past the retired descent, all driven: an `app.mount` sub-app
    (200), a raw Starlette `Route` (200) and a WebSocket (101 with a
    payload). Mounts are descended, raw routes and websockets are counted
    with a `None` dependant — they cannot carry `require_operator`, so they
    read as UNGATED and the totality tooth names them — and anything with no
    path and no routes at all lands in the refusal list rather than being
    dropped.
    """
    # QG-1 / PR-218: census occurrences, not globally unique route objects.
    # These provisional metadata limits refuse unknown remaining reach; they
    # cannot interrupt arbitrary nonreturning resolver code.
    occurrence_limit, depth_limit = 10_000, 256
    rows: list[tuple[str, object, str]] = []
    unknown: list[tuple[str | None, str]] = []
    visits = 0
    exhausted = False

    def verbs(route) -> list[str]:
        # Preserve HEAD/OPTIONS-only routes and the incumbent mixed-verb rule.
        methods = set(getattr(route, "methods", None) or ()) or {"WS"}
        return sorted(methods - {"HEAD", "OPTIONS"} or methods)

    def children(routes, mount: str, ancestry: frozenset[int]) -> bool:
        """Enumerate within the shared budget, without eager materialization.

        Return whether this iterable yielded anything, for opaque mounts.
        """
        nonlocal exhausted
        found = False
        iterator = iter(routes)
        while not exhausted:
            if visits >= occurrence_limit:
                unknown.append((None, "route occurrence budget exhausted; "
                                      "remaining reach is unknown"))
                exhausted = True
                break
            try:
                route = next(iterator)
            except StopIteration:
                break
            found = True
            take(route, mount, ancestry)
        return found

    def take(route, mount: str, ancestry: frozenset[int]) -> None:
        nonlocal visits
        visits += 1
        path = mount + (getattr(route, "path", "") or "")
        shape = type(route).__name__
        if id(route) in ancestry:
            unknown.append((path or None, f"{path} — route ancestry cycle "
                                         f"({shape}); branch cannot be classified"))
            return
        if len(ancestry) >= depth_limit:
            unknown.append((None, "route ancestry depth exhausted; "
                                  "remaining reach is unknown"))
            return
        branch = ancestry | {id(route)}
        if hasattr(route, "effective_candidates"):
            children(route.effective_candidates(), mount, branch)
            if not exhausted:
                children(route.effective_low_priority_routes(), mount, branch)
            return
        dep = getattr(route, "dependant", None)
        if dep is not None:
            # A dependency tree does not locate its leaf. The mount alone
            # cannot establish the child path, even under a console prefix.
            if not getattr(route, "path", None):
                unknown.append(
                    (None, f"{shape} — dependant leaf has no nonempty path; "
                           f"this census cannot say what it serves"))
                return
            for verb in verbs(route):
                rows.append((f"{verb} {path}", dep, shape))
            return
        sub = getattr(route, "routes", None)
        if sub is not None:
            found = children(sub, path, branch)
            if not found and not exhausted and getattr(route, "app", None) is not None:
                unknown.append(
                    (path, f"{path} — an OPAQUE MOUNT ({shape} over "
                           f"{type(route.app).__name__}): it serves paths "
                           f"this census cannot enumerate"))
            return
        if getattr(route, "path", None):
            for verb in verbs(route):
                rows.append((f"{verb} {path}", None, shape))
            return
        unknown.append(
            (None, f"{shape} — no path, no routes and no resolver; this "
                   f"census cannot say what it serves"))

    children(app.routes, "", frozenset())
    return rows, unknown


def _is_gated(dependant) -> bool:
    """Is `require_operator` anywhere in this DEPENDANT tree — the SEMANTIC
    question, asked of the tree FastAPI already built for the route AS
    SERVED.

    **THE INVERSE TRAP, CLOSED BY ASKING THE RIGHT OBJECT.** The shape this
    repo actually uses is `include_router(…, dependencies=[…])`, and the
    retired walk asked the PRE-INCLUDE route, whose own `dependencies` are
    empty — so a route 401ing correctly read as OPEN, and the failure
    message then instructed the reader to write a public ratification for a
    route that refuses the public. The resolved context merges
    `[*include_context.dependencies, *route.dependencies]` before building
    its dependant, so asking it is asking what actually runs.
    """
    if dependant is None:
        return False
    stack, seen = [dependant], set()
    while stack:
        dep = stack.pop()
        if id(dep) in seen:
            continue
        seen.add(id(dep))
        if dep.call is require_operator:
            return True
        stack.extend(dep.dependencies)
    return False


def console_routes() -> list[tuple[str, bool]]:
    """`("VERB /path", is it gated)` for EVERY row of every console route
    the app SERVES, derived, in the order the walk meets them.

    ~~A dict, `"VERB /path" -> is it gated`~~ — RETIRED 2026-09-26 (bypass
    door 4606's A1). The LAST row with a key won, while Starlette serves the
    FIRST route that matches: an ungated `GET /api/console/dup-words`
    followed by a gated twin read as gated, and live, in memory, answered
    `-> 200 · words in body: True` with this suite GREEN. Every row is kept
    now: the totality tooth counts each one, and
    `shadowed_console_routes()` names a key served twice.
    """
    # ponytail: a caller that looks one key up takes `dict()` of this, which
    # keeps the LAST row: lossless while the shadowed-duplicate test is
    # green, and the very reading it refuses. Take the first row per key
    # instead if a lookup must read what is served while that test is red.
    rows, _unknown = _resolved()
    return [(key, _is_gated(dep)) for key, dep, _shape in rows
            if _under_console(key.split(" ", 1)[1])]


def shadowed_console_routes() -> list[str]:
    """Every console `"VERB /path"` that more than one served route answers
    to, each row named with its gating in walk order: the first is the one
    Starlette serves; the rest sit behind it and never run."""
    # ponytail: walk order stands for serving order. That holds for
    # `app.routes` and an include's candidates; a low-priority route (a
    # router's `frontend()`, none in this app today) is served after every
    # other route but met inline, so its "served" label could be wrong while
    # the refusal stands. Key identity only: a twin spelled `{a}`/`{b}`, or
    # reached through a catch-all, is another key; every row still counts in
    # the totality tooth, so neither hides an ungated route, but neither is
    # named here. Ask each route's own `matches()` to name those.
    by_key: dict[str, list[bool]] = {}
    for key, gated in console_routes():
        by_key.setdefault(key, []).append(gated)
    word = {True: "gated", False: "UNGATED"}
    return [f"{key} — served: {word[seen[0]]}; shadowed behind it, never "
            f"served: {', '.join(word[g] for g in seen[1:])}"
            for key, seen in sorted(by_key.items()) if len(seen) > 1]


def unclassifiable_console_shapes() -> list[str]:
    """Everything the walk met and could not turn into a route — kept only
    where it could actually carry console surface."""
    _rows, unknown = _resolved()
    return sorted(why for where, why in unknown
                  if where is None or _could_reach_console(where))


class TheConsoleAuthorizationCensusIsDerived(unittest.TestCase):
    def test_EVERY_console_route_is_gated_except_the_named_exemptions(self):
        """**THE TOTALITY TOOTH.** The eight per-route modules make the list
        CORRECT; only this makes it COMPLETE.

        A new console route arrives gated, or it arrives with its name and
        its reason written into one of the two dicts above. There is no
        third way.

        ~~*"and no way at all for it to arrive unnoticed"*~~ — that sentence
        was false FOUR WAYS when it was written, and the sibling below is
        what makes it true rather than a claim. Driven at this tip against
        the real app, each plant in its own process: a prefixed
        `include_router` (**200**), an `app.mount` sub-app (**200**), a raw
        Starlette `Route` (**200**) and a WebSocket (**101, payload
        delivered**) were all served and all invisible, with this suite
        GREEN over every one. The census is taken from the app's own
        resolved table now, and what it cannot classify it refuses out loud.
        """
        ungated = sorted(k for k, gated in console_routes() if not gated)
        declared = sorted(set(RATIFIED_PUBLIC) | set(DOCKETED_OPEN))
        self.assertEqual(
            declared, ungated,
            "the set of console routes answering a caller with NO SESSION "
            "is not the set anybody declared. A route in the left column "
            "and not the right is a declaration that has gone stale; a "
            "route in the right column and not the left is an opening "
            "nobody ruled — write its name and its reason into "
            "RATIFIED_PUBLIC, or put the guard on it (a name in the right "
            "column twice is two routes on one key: "
            "test_a_SHADOWED_DUPLICATE_route_is_REFUSED names them)")

    def test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED(self):
        """**THE REFUSAL TOOTH — a census that cannot classify a shape must
        SAY SO, never drop it.**

        The retired walk dropped every shape it did not understand without a
        word: three of the four escapes above were exactly that. This walks
        the same table and collects what it could not turn into a route,
        keeping the ones that could carry console surface — an opaque mount
        at `/`, at `/api`, or under the console prefix itself, and anything
        with no path at all, which could be mounted anywhere.

        `/assets` (a `Mount` over `StaticFiles`) is opaque too and is
        correctly NOT here: no console path can begin with it and it cannot
        begin with a console path. That is a derived reach test, not a name
        on a list.
        """
        self.assertEqual(
            [], unclassifiable_console_shapes(),
            "the app serves something this census cannot enumerate, and it "
            "sits where console surface could live. A guard that quietly "
            "skips what it does not understand reports a fully-gated "
            "console while an unguarded route answers beside it — which is "
            "how a mounted sub-app, a raw Starlette route and a WebSocket "
            "all walked past the first version of this file. Either teach "
            "the walk this shape or gate it another way and record that "
            "here")

    def test_a_route_gated_ON_THE_INCLUDE_reads_as_GATED(self):
        """**THE INVERSE TRAP, PINNED — and it is the shape this repo
        actually uses.**

        `include_router(…, dependencies=[Depends(require_operator)])` puts
        the guard on the INCLUDE, not on the route. The retired walk asked
        the pre-include route object, whose own `dependencies` are empty, so
        such a route would have read as OPEN while answering 401 — and the
        totality tooth's failure message would then have instructed the
        reader to *"write its name and its reason into RATIFIED_PUBLIC"*, a
        false public ratification for a route that refuses the public. **A
        guard that produces a wrong record is worse than one that produces
        none.**

        Both console routers already carry a prefix through an include, so
        the resolution path this depends on is exercised by all 37 of their
        routes; this asserts the DEPENDENCY half of the same resolution on a
        router built here, which is the half no production include uses
        today and the one that would fail silently.
        """
        from fastapi import APIRouter, Depends
        probe = APIRouter()

        @probe.get("/inverse-trap-probe")
        def _probe() -> dict:
            return {}

        original_routes = app.router.routes[:]
        original_lifespan = app.router.lifespan_context
        original_startup = app.router.on_startup[:]
        original_shutdown = app.router.on_shutdown[:]
        try:
            app.include_router(probe, prefix=sorted(CONSOLE_PREFIXES)[0],
                               dependencies=[Depends(require_operator)])
            served = dict(console_routes())
            key = (sorted(CONSOLE_PREFIXES)[0] + "/inverse-trap-probe")
            self.assertIn(
                f"GET {key}", served,
                "a route included with router-level dependencies is not in "
                "the census at all — the walk is not reading the app's "
                "resolved table")
            self.assertTrue(
                served[f"GET {key}"],
                "a route whose guard sits on the INCLUDE reads as OPEN. It "
                "answers 401; this census would have it publicly ratified")
        finally:
            app.router.routes[:] = original_routes
            app.router.lifespan_context = original_lifespan
            app.router.on_startup[:] = original_startup
            app.router.on_shutdown[:] = original_shutdown

    def test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census(self):
        """**THE VERB STARLETTE ADDS IS DROPPED; A ROUTE MADE OF NOTHING
        ELSE IS NOT** (door 4550's A15, 2026-09-25).

        `verbs()` drops HEAD and OPTIONS beside another verb because a
        Starlette `Route` adds HEAD beside GET (FastAPI's schema pages are
        such routes), and a row per added verb would pin nothing a reader
        declared. It used to drop them from EVERY route, so a route whose
        only method was one of them yielded no row at all: the door's D17,
        `@app.api_route("/api/console/reports/{report_id}",
        methods=["OPTIONS"])`, served a card's words to a caller with no
        session — live-probed `-> 200 · words served: True` — while this
        suite ran GREEN. Three such routes are built here, ungated under
        the console prefix, and each must reach the census by every verb
        it has, as ungated, which is what the totality tooth then refuses.
        """
        prefix = sorted(CONSOLE_PREFIXES)[0]
        probes = {f"{prefix}/verb-probe-{'-'.join(v).lower()}": v
                  for v in (["OPTIONS"], ["HEAD"], ["HEAD", "OPTIONS"])}

        def _probe() -> dict:
            return {}

        for path, methods in probes.items():
            app.add_api_route(path, _probe, methods=methods)
        try:
            served = dict(console_routes())
            for path, methods in probes.items():
                for verb in methods:
                    with self.subTest(route=f"{verb} {path}"):
                        self.assertIs(
                            served.get(f"{verb} {path}"), False,
                            "a session-less route whose only methods are "
                            "HEAD and/or OPTIONS is not in the census as "
                            "ungated — it answers a caller with no session "
                            "and the totality tooth cannot see it")
        finally:
            app.router.routes[:] = [r for r in app.router.routes
                                    if getattr(r, "path", None)
                                    not in probes]

    def test_a_SHADOWED_DUPLICATE_route_is_REFUSED(self):
        """**TWO ROUTES ON ONE "VERB /path": STARLETTE SERVES THE FIRST, AND
        THE CENSUS MUST NOT READ THE OTHER** (bypass door 4606's A1,
        2026-09-26).

        The census was a dict, so the LAST row with a key won. The door
        planted an ungated `GET /api/console/dup-words` and a gated twin
        after it: the app served the words to a caller with no session while
        this suite ran GREEN, reading the twin that never runs. Every row is
        kept now, and a key served twice is refused here by name, whatever
        its gating. The control builds that exact pair in memory first, so
        the refusal cannot pass by seeing nothing.
        """
        from fastapi import Depends
        path = sorted(CONSOLE_PREFIXES)[0] + "/shadow-probe"

        def _probe() -> dict:
            return {}

        app.add_api_route(path, _probe, methods=["GET"])
        app.add_api_route(path, _probe, methods=["GET"],
                          dependencies=[Depends(require_operator)])
        try:
            self.assertEqual(
                [f"GET {path} — served: UNGATED; shadowed behind it, never "
                 "served: gated"],
                [s for s in shadowed_console_routes() if path in s],
                "an ungated route with a gated twin behind it is not named "
                "— the census can read the twin that never runs")
        finally:
            app.router.routes[:] = [r for r in app.router.routes
                                    if getattr(r, "path", None) != path]
        self.assertEqual(
            [], shadowed_console_routes(),
            "a console route is served twice on one \"VERB /path\". "
            "Starlette runs only the FIRST; the rest never run, and a census "
            "that reads one of them is reading a route nobody reaches. "
            "Delete the twin, or give it its own path")

    def test_the_DOCKET_is_not_a_ratification(self):
        """**IT FIRES IN BOTH DIRECTIONS, ON PURPOSE.**

        A route JOINING the docket is a new ungated read of person-bearing
        content. A route LEAVING it is the founder's ruling landing — and
        this entry going stale, which is the failure mode
        `test_console_panel_sentences.py`'s shell docket already names: *"a
        standing exemption for a sentence that is gone is a hole waiting for
        the next one"*.

        **THE ROUTE NAME IS TYPED TWICE, AND THAT IS THE MECHANISM RATHER
        THAN AN OVERSIGHT** — said here because a reader who cannot tell
        which copy is the census is right to distrust both. `DOCKETED_OPEN`
        is the SUBJECT: it is what the totality tooth reads and what a
        reader consults. The literal below is a TRIPWIRE ON EDITING IT, and
        it works only by being a second copy: the totality tooth goes green
        again the moment somebody adds a new opening to the dict, because
        the dict is one of the two sides it compares. This is the only
        assertion in the file that a quiet edit to the dict cannot satisfy
        by itself.
        """
        self.assertEqual(
            [],
            sorted(DOCKETED_OPEN),
            "the docket of ungated console reads has MOVED. This is not a "
            "list to edit quietly: read DOCKETED_OPEN's reason, then either "
            "record the new opening with its own or delete the cured entry")


    def test_only_the_EXACT_FOUR_bootstrap_pairs_are_public(self):
        self.assertEqual(set(RATIFIED_PUBLIC), {
            "POST /api/console/session/login", "POST /api/console/session/logout",
            "GET /api/console/session/oidc/start",
            "GET /api/console/session/oidc/callback"})

    def test_public_and_docket_pins_REFUSE_quiet_data_exemptions(self):
        probe="GET /api/console/qg-exemption-probe"
        try:
            RATIFIED_PUBLIC[probe]="a planted unapproved data exemption"
            with self.assertRaises(AssertionError):
                self.test_only_the_EXACT_FOUR_bootstrap_pairs_are_public()
        finally:
            RATIFIED_PUBLIC.pop(probe,None)
        try:
            DOCKETED_OPEN[probe]="a planted opening"
            with self.assertRaises(AssertionError):
                self.test_the_DOCKET_is_not_a_ratification()
        finally:
            DOCKETED_OPEN.pop(probe,None)
        for bootstrap in tuple(RATIFIED_PUBLIC):
            reason=RATIFIED_PUBLIC.pop(bootstrap)
            try:
                with self.assertRaises(AssertionError):
                    self.test_only_the_EXACT_FOUR_bootstrap_pairs_are_public()
            finally:
                RATIFIED_PUBLIC[bootstrap]=reason

    def _qg_routes(self, routes, check):
        original=app.router.routes[:]
        original_lifespan=app.router.lifespan_context
        original_startup=app.router.on_startup[:]
        original_shutdown=app.router.on_shutdown[:]
        original_public=RATIFIED_PUBLIC.copy()
        original_docket=DOCKETED_OPEN.copy()
        try:
            app.router.routes[:]=routes
            check()
        finally:
            app.router.routes[:]=original
            app.router.lifespan_context=original_lifespan
            app.router.on_startup[:]=original_startup
            app.router.on_shutdown[:]=original_shutdown
            RATIFIED_PUBLIC.clear()
            RATIFIED_PUBLIC.update(original_public)
            DOCKETED_OPEN.clear()
            DOCKETED_OPEN.update(original_docket)

    def _qg_shared_mounts(self, order, *, guarded=False, nested=False):
        from fastapi import FastAPI,Depends
        from fastapi.testclient import TestClient
        from starlette.routing import Mount
        child=FastAPI()
        dependencies=[Depends(require_operator)] if guarded else []
        @child.get('/probe',dependencies=dependencies)
        def probe():
            return {"qg_marker":"fictional probe"}
        paths=['/public/probe','/api/console/probe']
        if nested:
            branches=[Mount('/public',routes=[Mount('/nested',app=child)]),
                      Mount('/api',routes=[Mount('/console',app=child)])]
            paths=['/public/nested/probe','/api/console/probe']
        else:
            branches=[Mount(prefix,app=child) for prefix in order]
        client=TestClient(app)
        def check():
            for path in paths:
                answer=client.get(path)
                self.assertEqual(answer.status_code,401 if guarded else 200,
                                 "shared mount serving prerequisite failed")
                if not guarded:
                    self.assertEqual(answer.json(),{"qg_marker":"fictional probe"})
            rows,unknown=_resolved()
            keys=[key for key,_,_ in rows]
            self.assertIn('GET /api/console/probe',keys,
                          'QG-1 shared console occurrence was silently omitted')
            for path in paths:
                self.assertEqual(keys.count('GET '+path),1)
            self.assertEqual(dict(console_routes())['GET /api/console/probe'],guarded)
            self.assertEqual(unknown,[])
        self._qg_routes(branches,check)

    def test_QG_M1_shared_subapp_PUBLIC_first_is_censused_in_both_contexts(self):
        self._qg_shared_mounts(['/public','/api/console'])

    def test_QG_M2_shared_subapp_CONSOLE_first_keeps_public_occurrence(self):
        self._qg_shared_mounts(['/api/console','/public'])

    def test_QG_M3_nested_mounts_keep_the_effective_console_context(self):
        self._qg_shared_mounts([],nested=True)

    def test_QG_M4_guarded_shared_child_keeps_its_resolved_dependency(self):
        self._qg_shared_mounts(['/public','/api/console'],guarded=True)

    def test_QG_M5_repeated_same_route_occurrence_reaches_shadow_refusal(self):
        from starlette.routing import Route
        from starlette.responses import JSONResponse
        leaf=Route('/api/console/qg-duplicate',
                   endpoint=lambda request:JSONResponse({"probe":True}))
        def check():
            self.assertEqual(len(console_routes()),2,
                             'QG-1 duplicate occurrence was deduplicated')
            self.assertTrue(shadowed_console_routes())
        self._qg_routes([leaf,leaf],check)

    def test_QG_C1_route_list_cycle_refuses_and_keeps_noncyclic_sibling(self):
        from types import SimpleNamespace
        leaf=SimpleNamespace(path='/leaf',methods={'GET'})
        branch=SimpleNamespace(path='/api/console',routes=[])
        branch.routes[:]=[branch,leaf]
        def check():
            rows,unknown=_resolved()
            self.assertIn('GET /api/console/leaf',[r[0] for r in rows])
            self.assertTrue(any('cycle' in why.lower() for _,why in unknown),
                            'QG-1 route-list cycle was silently suppressed')
            self.assertTrue(unclassifiable_console_shapes())
        self._qg_routes([branch],check)

    def test_QG_C2_resolver_cycle_has_an_explicit_refusal(self):
        class Resolver:
            def effective_candidates(self):
                return iter([self])
            def effective_low_priority_routes(self):
                return iter(())
        def check():
            _,unknown=_resolved()
            self.assertTrue(any('cycle' in why.lower() for _,why in unknown),
                            'QG-1 resolver cycle was silently suppressed')
            self.assertTrue(unclassifiable_console_shapes())
        self._qg_routes([Resolver()],check)

    def test_QG_F1_visit_exhaustion_stops_enumeration_and_REFUSES_partial_rows(self):
        from types import SimpleNamespace
        yielded=[]
        class Resolver:
            def effective_candidates(self):
                for i in range(10050):
                    yielded.append(i)
                    yield SimpleNamespace(path=f'/api/console/probe-{i}',
                                          methods={'GET'})
            def effective_low_priority_routes(self):
                return iter(())
        def check():
            _,unknown=_resolved()
            self.assertLess(len(yielded),10050,
                            'QG-1 exhausted resolver was eagerly enumerated')
            self.assertTrue(any('budget' in why.lower() for _,why in unknown))
            self.assertTrue(unclassifiable_console_shapes())
        self._qg_routes([Resolver()],check)

    def test_QG_F2_depth_exhaustion_REFUSES_without_silent_truncation(self):
        from types import SimpleNamespace
        root=SimpleNamespace(path='/api/console',routes=[])
        tip=root
        for _ in range(300):
            child=SimpleNamespace(path='/level',routes=[])
            tip.routes.append(child)
            tip=child
        tip.routes.append(SimpleNamespace(path='/leaf',methods={'GET'}))
        def check():
            _,unknown=_resolved()
            self.assertTrue(any('depth' in why.lower() for _,why in unknown),
                            'QG-1 ancestry exhaustion has no depth refusal')
            self.assertTrue(unclassifiable_console_shapes())
        self._qg_routes([root],check)


    def test_totality_REFUSES_new_openings_stale_exemptions_and_missing_bootstrap(self):
        from starlette.routing import Route
        from starlette.responses import JSONResponse
        from fastapi import APIRouter,Depends
        baseline=[]
        for pair in RATIFIED_PUBLIC:
            verb,path=pair.split(' ',1)
            baseline.append(Route(path,endpoint=lambda request:JSONResponse({}),
                                  methods=[verb]))
        probe='GET /api/console/qg-new-opening'
        leaf=Route(probe.split(' ',1)[1],
                   endpoint=lambda request:JSONResponse({"probe":True}))
        def check():
            self.test_EVERY_console_route_is_gated_except_the_named_exemptions()
            app.router.routes.append(leaf)
            with self.assertRaises(AssertionError):
                self.test_EVERY_console_route_is_gated_except_the_named_exemptions()
            try:
                RATIFIED_PUBLIC[probe]='planted unapproved exception'
                self.test_EVERY_console_route_is_gated_except_the_named_exemptions()
                with self.assertRaises(AssertionError):
                    self.test_only_the_EXACT_FOUR_bootstrap_pairs_are_public()
            finally:
                RATIFIED_PUBLIC.pop(probe,None)
            app.router.routes.pop()
            missing=next(iter(RATIFIED_PUBLIC))
            reason=RATIFIED_PUBLIC.pop(missing)
            try:
                with self.assertRaises(AssertionError):
                    self.test_EVERY_console_route_is_gated_except_the_named_exemptions()
            finally:
                RATIFIED_PUBLIC[missing]=reason
            guarded=APIRouter()
            @guarded.get('/qg-new-opening',dependencies=[Depends(require_operator)])
            def guarded_probe():
                return {}
            app.include_router(guarded,prefix='/api/console')
            try:
                RATIFIED_PUBLIC[probe]='stale exemption after gating'
                with self.assertRaises(AssertionError):
                    self.test_EVERY_console_route_is_gated_except_the_named_exemptions()
            finally:
                RATIFIED_PUBLIC.pop(probe,None)
        self._qg_routes(baseline,check)

    def test_the_WALK_IS_NOT_VACUOUS(self):
        """**THE EMPTY WITNESS, REFUSED FROM BOTH SIDES.**

        A walk that reached no route would report an empty ungated set and
        pass the tooth above with a green tick meaning *"I looked at nothing
        at all"* — and a walk whose `_is_gated` always answered True would do
        the same. Both are pinned: the count has a floor, and one route known
        to be gated and one known to be open are named as controls.

        The floor is deliberately far below today's 39; it exists to catch
        collapse, not to pin the surface. **It is exactly the shape that
        failed in `test_fictional_register.py`** — a `> 90` floor that let
        seven whole trees vanish, and then a `> 400` floor with 33% of slack
        that let the same sabotage through a second time — so what actually
        carries the weight here is the two named controls plus the two
        siblings above, and the floor is only the backstop. It is a floor
        and not a set difference because, unlike a file tree, there is no
        second independent expression of "the routes this app serves": the
        app IS the only source. The controls are what stand in for one.
        """
        routes = dict(console_routes())
        self.assertGreater(
            len(routes), 25,
            "the route walk is reaching almost nothing. MEASURED at this "
            "tip rather than guessed: `app.routes` holds 17 entries for a "
            "surface of 51, because TWO `_IncludedRouter` wrappers stand in "
            "for 37 routes and resolve them on demand through "
            "`effective_candidates()`. If that resolver has been renamed or "
            "has stopped being asked, this walk sees the wrappers and not "
            "their routes, and every assertion above is being made about an "
            "empty set")
        self.assertTrue(
            routes.get("GET /api/console/escalations"),
            "a route this repo GATED by ruling (R3, 2026-08-12) reads as "
            "ungated — `_is_gated` has stopped seeing the dependency tree")
        self.assertFalse(
            routes.get("POST /api/console/session/login", True),
            "the login seam reads as GATED — `_is_gated` is answering True "
            "for everything, and the tooth above is vacuous")

    def test_no_exemption_OUTLIVES_the_route_it_was_written_for(self):
        """An exemption for a route that no longer exists is a hole waiting
        for the next route to take that name."""
        served = {key for key, _gated in console_routes()}
        for name in sorted(set(RATIFIED_PUBLIC) | set(DOCKETED_OPEN)):
            with self.subTest(route=name):
                self.assertIn(
                    name, served,
                    "an exemption names a console route the app does not "
                    "serve. Delete it — a standing carve-out for something "
                    "that is gone will be inherited by whatever arrives at "
                    "that path next")

    def test_every_exemption_carries_a_REASON(self):
        """An exemption list without reasons is the declared census again,
        wearing a different name."""
        for name, why in (RATIFIED_PUBLIC | DOCKETED_OPEN).items():
            with self.subTest(route=name):
                self.assertGreater(
                    len(why.split()), 8,
                    f"{name} is exempt with no reason a reader can weigh")


if __name__ == "__main__":
    unittest.main()
