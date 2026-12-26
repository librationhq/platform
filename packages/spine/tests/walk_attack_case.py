"""THE COMPLETION WALK, ATTACKED (#640, the reviewer's round one and the
maker's cure of it).

Each class runs the whole completion walk once, in this process, on a
product broken at one or more steps, and asserts that the walk turns red at
the step it broke: FAILED, never WALKED, never REFUSED AS EXPECTED, and
never NOT BUILT under another issue's mark. Every break is a product break
applied with `unittest.mock` for the length of that one walk (or, for the
login's grants, a change to the role the migrations make; or, where the
product runs in a process the walk starts, an environment switch that only
this module passes, `CompletionWalk.child_env`). On 26687f27 every
assertion of the first two classes failed: the walk printed the broken step
as it prints it on a sound product.

**THE REVIEWER'S TWO CLASSES** (`TheWalkOnABrokenProduct`,
`TheWalkWhenTheAppLoginHoldsTheOwnerRole`) are his breaks, unchanged; the
cure added only the checks on the printed result (part three) beside them.

**THE MAKER'S THREE CLASSES** carry the reviewer's method to every step he
did not reach: one break per step, naming the one product behaviour the
step claims. A break is either ON FOR THE WHOLE WALK, or ON FOR ITS STEPS
ONLY (`during`), and a break is limited to its steps only where its
failure would otherwise spread into another break's step in the same run.
Each test asserts that its step FAILED for ITS break (the step's own
assertion, read from the step's whole traceback), never because an earlier
step left it nothing; and each run asserts that every step its breaks do
not name printed what it prints on a sound product, except the steps named
in that run's `SPREAD` with the reason. The breaks of one run cannot mask
each other: no step a break names is a step another break of the same run
spreads into.

**THE REVIEWER'S ROUND TWO** (`TheCureAttackedRoundTwo`) is his four breaks,
unchanged. **PART FOUR** (`EveryStepAnotherBreak*`) is the maker's own
adversary pass: one NEW break per step, a different way to falsify a claim
the step's row makes, in three runs, with the same checks. A marked step a
break does not break on its promise is named in `MARKED` and must print
"FAILED (inside the mark of #n, not its promise)". Every temporary folder a
run makes is removed by that run.

The walk itself is imported as a module and subclassed inside a function, so
the loader collects these classes and never a second copy of the walk.

**THE SPLIT.** This module holds no test; it holds what the attack's classes
share. The attack was one module of 106 tests that ran about 29 minutes, and
both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged.
"""
import base64
import contextlib
import json
import os
import pathlib
import sys
import tempfile
import unittest
import uuid
from datetime import timedelta
from unittest import mock

import psycopg
from fastapi import Cookie, HTTPException

from packages.spine import appeal, worker
from packages.spine import page_delivery
from packages.spine.api import app as api
from packages.spine.api import console_api
from packages.spine.api import receipt_door as door
from packages.spine.api import session
from packages.spine.console import queue as console_queue
from packages.spine.intake import damper
from packages.spine.intake import intake
from packages.spine.intake.intake import engages
from packages.spine.notify import restore_reach
from packages.spine.notify import send
from packages.spine.tests import db_util
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case


class Walked:
    """One whole walk's result: each step's state, its last word and its
    whole traceback, the walk's unittest result, the printed result."""

    def __init__(self, broken, result):
        self.result = result
        self.states = {walk.STEPS[m][0]: s for m, s, _why in broken.outcomes}
        self.why = {walk.STEPS[m][0]: why for m, _s, why in broken.outcomes}
        self.tb = {walk.STEPS[m][0]: broken.tracebacks.get(m, "")
                   for m, _s, _why in broken.outcomes}
        self.text = getattr(broken, "result_text", "")


def walk_under(patches, *, seed=None, attrs=None):
    """The whole walk, once, under `patches`: what it printed, step by step,
    and the result. `attrs` are class attributes the walk lets an attack
    set (`child_env`, `verifier`, `restart`, `send_unknown`).

    THE ONE PLACE that asks for step 8b's minute to be moved and not waited:
    no attack's break depends on the length of that wait, and the sound walk
    (`test_completion_walk.py` run as itself) waits it for real."""
    body = {"send_unknown": "moved", **(attrs or {})}
    if seed is not None:
        def _seed(cls, owner):
            walk.CompletionWalk._seed.__func__(cls, owner)
            seed(owner)
        body["_seed"] = classmethod(_seed)
    broken = type("CompletionWalkOnABrokenProduct", (walk.CompletionWalk,),
                  body)
    with contextlib.ExitStack() as stack:
        for patch in patches:
            stack.enter_context(patch)
        result = unittest.TestResult()
        unittest.TestLoader().loadTestsFromTestCase(broken).run(result)
    return Walked(broken, result)


def during(steps, broken, real):
    """A break on for `steps` only: `broken` while the walk runs one of
    them, `real` otherwise."""
    steps = {steps} if isinstance(steps, str) else set(steps)

    def either(*args, **kwargs):
        if walk.RUNNING["step"] in steps:
            return broken(*args, **kwargs)
        return real(*args, **kwargs)
    return either


def step_row(text, step):
    """A step's row of the steps table (five columns; the screens table
    below it names steps too, in three)."""
    rows = [ln for ln in text.splitlines()
            if ln.startswith(f"| {step} | ") and ln.count(" | ") >= 4]
    if len(rows) != 1:
        raise AssertionError(f"step {step} has {len(rows)} rows")
    return rows[0]


class ReadsTheResult:
    """Part three: the printed result must differ from a sound run's
    wherever a break touched what a line says."""

    def assertResultSays(self, run, steps):
        text = run.text
        self.assertTrue(text, "the walk printed no result")
        failed = sum(1 for s in run.states.values() if s.startswith("FAILED"))
        counts = [ln for ln in text.splitlines() if ln.startswith("counts: ")]
        self.assertEqual(len(counts), 1, text[-2000:])
        self.assertIn(f"FAILED {failed}", counts[0],
                      "the counts line does not count the steps that failed")
        complete = [ln for ln in text.splitlines()
                    if ln.startswith("complete: ")]
        self.assertTrue(complete and complete[0].startswith("complete: NO"),
                        complete)
        gaps = sum(1 for s in run.states.values()
                   if s not in ("WALKED", "REFUSED AS EXPECTED"))
        self.assertIn(f"({gaps} steps not walked", complete[0])
        for step in steps:
            row = step_row(text, step)
            self.assertIn("| FAILED", row, f"step {step}'s row: {row[:300]}")
        self.assertNotIn("remove the mark", text,
                         "the result tells a reader to remove a mark")


class Breaks(ReadsTheResult):
    """A run of breaks. `BREAKS` = {step: words its traceback must hold};
    `SPREAD` = {step: why it may also fail} (a break's honest consequence);
    every other step must print what a sound walk prints."""

    BREAKS: dict = {}
    SPREAD: dict = {}
    #: What a sound walk prints for each step (round four's sound run).
    #: (#640 with #651: ~~"4b": "NOT BUILT #651"~~: with #651 built, 4b
    #: walks, and 4b.2 after it.)
    SOUND = {
        # (#464: ~~"1.3": "NOT BUILT #464"~~: 0158 grants spine_app SET-only
        # membership in spine_console_reader, so a sound walk walks 1.3, which
        # is no longer marked)
        # (#486: ~~"R4": "NOT BUILT #486"~~: inbound SMS carrier message
        # idempotency deduplicates retries by carrier_message_id and step R4
        # compares each delivery's reply with what was filed (#812), so a sound
        # walk walks R4, which is no longer marked)
        # (#493, DD-033: ~~"R3": "NOT BUILT #493"~~: an approval of stale
        # words is refused 409, so a sound walk refuses R3 as expected)
        # (#636: ~~"1.5b": "NOT BUILT #636"~~: a seat without the approval
        # right is refused 403, so a sound walk refuses 1.5b as expected)
        # (#619: ~~"R5": "NOT BUILT #619"~~: a repeated triage act with a
        # command id replays its known outcome, so a sound walk walks R5,
        # which is no longer marked)
        # (#635: ~~"4c": "NOT BUILT #635"~~: a contested handling has its own
        # answers (`handling_stands` / `handling_was_wrong`), so a sound walk
        # walks 4c, which is no longer marked)
        # (#483, EX1's cure: ~~"5.2": "NOT BUILT #483"~~: an expired
        # dispatch leaves its follow-ups, so a sound walk walks 5.2, which
        # is no longer marked)
        # (#461: ~~"F": "NOT BUILT #461"~~: tools/acceptance_coverage.py prints
        # all sixteen floors' rows, so a sound walk walks F, which is no longer
        # marked)
        "R1": "REFUSED AS EXPECTED", "R2": "REFUSED AS EXPECTED",
        "R5a": "REFUSED AS EXPECTED",
        "R3": "REFUSED AS EXPECTED", "1.5b": "REFUSED AS EXPECTED"}

    #: The marked steps this run breaks NOT on their promise: each must
    #: print "FAILED (inside the mark of #n, not its promise)".
    MARKED: set = set()

    def assertBroke(self, step):
        state, tb = self.run_.states.get(step, ""), self.run_.tb.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r} under its break")
        if step in self.MARKED:
            self.assertTrue(state.startswith("FAILED (inside the mark of"),
                            f"step {step} printed {state!r}")
        self.assertNotIn("an earlier step did not leave", tb,
                         f"step {step} failed for want of an earlier step, "
                         "not for its own break")
        self.assertIn(self.BREAKS[step], tb, f"step {step} failed, but not "
                      f"on the assertion its break falsifies: "
                      f"{self.run_.why.get(step)!r}")

    def test_every_other_step_is_as_on_a_sound_product(self):
        moved = {}
        for step, state in self.run_.states.items():
            if step in self.BREAKS or step in self.SPREAD:
                continue
            if state != self.SOUND.get(step, "WALKED"):
                moved[step] = (state, self.run_.why.get(step))
        self.assertEqual(moved, {}, "a step no break of this run names, and "
                         "no spread names, moved")

    def test_every_spread_named_is_true(self):
        """A spread is named only where it happened: each step `SPREAD`
        names did move from what a sound walk prints."""
        still = [step for step in self.SPREAD
                 if self.run_.states.get(step) == self.SOUND.get(step,
                                                                "WALKED")]
        self.assertEqual(still, [], "a spread was named that did not happen")

    def test_the_result_says_what_ran(self):
        self.assertResultSays(self.run_, self.BREAKS)


# ── the reviewer's breaks (round one) ──────────────────────────────────────
#: 2.2: the reply to danger words by text no longer names 911 at all.
NO_911 = "Thank you. Someone at the campus will read your message soon."


class _ListNeverAsked:
    """8b: the reconcile's view of the carrier: its message list is never
    asked, and every unknown send reads as found."""

    def __init__(self, seam):
        self._seam = seam

    def __getattr__(self, name):
        return getattr(self._seam, name)

    def lookup(self, *, client_ref):
        return "SM-assumed"


_reconcile = worker.reconcile_ambiguous


def _reconcile_without_the_list(conn, *, adapter=None, **kwargs):
    return _reconcile(conn, adapter=adapter and _ListNeverAsked(adapter),
                      **kwargs)


_resolve = console_api.resolve_stale_task


def _resolve_again_then_refuse(conn, *, tenant_id, task_id, actor_ref, reason):
    """R5a: the repeat overwrites the first answer, then says "Nothing was
    written"."""
    with conn.cursor() as cur:
        cur.execute("SELECT resolved_at IS NOT NULL FROM "
                    "spine.escalation_tasks WHERE tenant_id = %s AND "
                    "task_id = %s", (tenant_id, task_id))
        row = cur.fetchone()
        if row and row[0]:
            cur.execute("UPDATE spine.escalation_tasks SET resolved_at = "
                        "now(), resolved_by = %s, resolution_note = %s "
                        "WHERE tenant_id = %s AND task_id = %s",
                        (actor_ref, reason, tenant_id, task_id))
            raise ValueError(f"no OPEN escalation task {task_id!r} in this "
                             "campus — it may be already answered, or not "
                             "exist. Nothing was written")
    return _resolve(conn, tenant_id=tenant_id, task_id=task_id,
                    actor_ref=actor_ref, reason=reason)


_approve = console_api.record_approval
_require_any_notice_approver = console_api._require_any_notice_approver


def _allow_approver_precheck(conn, tenant_id, operator):
    """1.5b attack helper: bypass the route pre-check so the broken
    `record_approval` runs for the assignee seat."""
    return None


def _approve_then_refuse(conn, *, tenant_id, notice_id, approver_ref, reason,
                         **kwargs):
    """1.5b and R3: the right check and the staleness check run AFTER the
    approval is written, and the route answers a refusal."""
    from unittest import mock
    from packages.spine.notify import compose as _compose
    if approver_ref == case.ASSIGNEE:
        with mock.patch.object(_compose, "_read_approver_roles",
                               return_value=(True, set())):
            _approve(conn, tenant_id=tenant_id, notice_id=notice_id,
                     approver_ref=approver_ref, reason=reason,
                     **{**kwargs,
                        "expected_rendering_hash": None,
                        "require_expected_rendering_hash": False})
        raise HTTPException(status_code=403,
                            detail="this seat has no approval right")
    if reason == "reviewed and approved":    # the walk's R3 approval
        _approve(conn, tenant_id=tenant_id, notice_id=notice_id,
                 approver_ref=approver_ref, reason=reason,
                 **{**kwargs,
                    "expected_rendering_hash": None,
                    "require_expected_rendering_hash": False})
        raise ValueError("the words changed after they were reviewed")
    return _approve(conn, tenant_id=tenant_id, notice_id=notice_id,
                    approver_ref=approver_ref, reason=reason, **kwargs)


_pool = api.run_in_threadpool


async def _pool_and_an_owner_connection(func, *args, **kwargs):
    """0 (end): the contest route opens a side connection as the owner, off
    the event loop, through the app's own thread pool."""
    if func is api._contest_from_page:
        side = await _pool(psycopg.connect, db_util.DSN, autocommit=True)
        side.execute("SELECT 1")
        side.close()
    return await _pool(func, *args, **kwargs)


class _ChannelMisspelt:
    """0z: the queued report's payload names its channel under the wrong
    key, so 0010's generated column is NULL and the sweep dead-letters it."""

    QUEUED = {"source_channel", "reporter_ref", "verification_tier",
              "content_text", "provenance", "occurred_at"}

    def __getattr__(self, name):
        return getattr(json, name)

    def dumps(self, obj, *args, **kwargs):
        if isinstance(obj, dict) and self.QUEUED <= set(obj):
            obj = {("channel" if k == "source_channel" else k): v
                   for k, v in obj.items()}
        return json.dumps(obj, *args, **kwargs)


def _no_one_unreached(conn, *, tenant_id):
    """5.2: the desk's escalations read comes back empty, the calm page."""
    out = _read_escalations(conn, tenant_id=tenant_id)
    out.escalations = []
    return out


_read_escalations = console_api.read_escalations
_submit = api.submit_report


def _one_text_filed_twice(conn, **kwargs):
    """R4: one non-emergency text, filed twice by one delivery."""
    out = _submit(conn, **kwargs)
    if (kwargs.get("source_channel") == api.SMS_CHANNEL
            and not engages(kwargs["content_text"], api.SMS_CHANNEL)):
        _submit(conn, **kwargs)
    return out


def _breaks():
    return [
        mock.patch.object(api, "SMS_EMERGENCY_REDIRECT", NO_911),
        mock.patch.object(worker, "reconcile_ambiguous",
                          _reconcile_without_the_list),
        mock.patch.object(console_api, "resolve_stale_task",
                          _resolve_again_then_refuse),
        mock.patch.object(console_api, "_require_any_notice_approver",
                          during("1.5b", _allow_approver_precheck,
                                 _require_any_notice_approver)),
        mock.patch.object(console_api, "record_approval",
                          _approve_then_refuse),
        mock.patch.object(api, "run_in_threadpool",
                          _pool_and_an_owner_connection),
        mock.patch.object(damper, "json", _ChannelMisspelt()),
        mock.patch.object(console_api, "read_escalations", _no_one_unreached),
        mock.patch.object(api, "submit_report", _one_text_filed_twice),
    ]


def _the_owner_role_to_the_app_login(owner):
    """0: 0116's grant written the other way round: the application's login
    is a member of the owner's role (and can SET ROLE to it)."""
    owner.execute(f"REVOKE {case.APP_ROLE} FROM {walk.OWNER}")
    owner.execute(f"GRANT {walk.OWNER} TO {case.APP_ROLE}")


def _undo_the_owner_role():
    try:
        with db_util._admin() as conn:
            conn.execute(f"REVOKE {walk.OWNER} FROM {case.APP_ROLE}")
            conn.execute(f"GRANT {case.APP_ROLE} TO {walk.OWNER}")
    except psycopg.Error:
        pass   # the next class's start_db rebuilds a changed cluster


# ── the maker's breaks: every step the reviewer did not reach ──────────────
def _swap_words(table, after=None):
    """Her receipt page, with one sentence the product holds swapped for
    wrong words while the walk runs the named step: {step: [(module, name,
    key or None, words)]}. The walk compares her page with words IT holds,
    so a product whose constant changed is not compared with itself."""
    real_status, real_render = door.status, door.render

    def swapped(real):
        def call(*args, **kwargs):
            swaps = table.get(walk.RUNNING["step"], ())
            with contextlib.ExitStack() as stack:
                for module, name, key, words in swaps:
                    if key is None:
                        stack.enter_context(
                            mock.patch.object(module, name, words))
                    else:
                        stack.enter_context(mock.patch.dict(
                            getattr(module, name), {key: words}))
                out = real(*args, **kwargs)
            fix = (after or {}).get(walk.RUNNING["step"])
            if fix is not None and real is real_render:
                out = fix(out)
            return out
        return call
    return [mock.patch.object(door, "status", swapped(real_status)),
            mock.patch.object(door, "render", swapped(real_render))]


_read_text = pathlib.Path.read_text


def _holds_no_longer_calls_its_route(self, *args, **kwargs):
    """0s: the holds panel no longer calls the handoff route its step acts
    through."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Holds.tsx":
        text = text.replace("/handoff-confirmed", "/handoff-noted")
    return text


_read_notices = console_api.read_notices


def _draft_without_its_place(conn, **kwargs):
    """1.3a: the draft the approver reads does not name the place."""
    out = _read_notices(conn, **kwargs)
    for n in out.notices:
        n.words.body = (n.words.body or "").replace(case.PLACE, "a door")
    return out


_consent = send._consent_why


def _stop_not_heard(cur, **kwargs):
    """1.5: the STOP she texted is not heard: every leg may be sent."""
    return {k: (v[0], None) if isinstance(v, tuple) else v
            for k, v in _consent(cur, **kwargs).items()}


_issue_correction = console_api.issue_correction


def _apology_to_everyone(conn, **kwargs):
    """5.3: the correction's apology goes to someone it does not name as
    harmed."""
    kwargs["harmed_recipients"] = list(kwargs.get("harmed_recipients")
                                       or []) + [case.LOST]
    return _issue_correction(conn, **kwargs)


_confirm = console_api.confirm_handoff


def _confirm_without_an_attempt(conn, *, tenant_id, card_id, actor_ref,
                                reason):
    """2.3: a texted card's handoff is confirmed before any human attempted
    contact (the attempt is written for her)."""
    with contextlib.suppress(ValueError):
        console_api.record_contact_attempt(
            conn, tenant_id=tenant_id, card_id=card_id, actor_ref=actor_ref,
            reason=reason)
    return _confirm(conn, tenant_id=tenant_id, card_id=card_id,
                    actor_ref=actor_ref, reason=reason)


_ack_page = console_api.acknowledge_page


def _page_answered_by_another_seat(conn, *, tenant_id, page_id, actor_ref):
    """2.4: the page is recorded as answered by a seat that is not the
    on-call who answered it."""
    return _ack_page(conn, tenant_id=tenant_id, page_id=page_id,
                     actor_ref=case.DISPATCHER)


def _unknown_in_a_second_process():
    """3 (in the second API process): her page there does not read her
    true status."""
    real = door.render
    door.render = lambda st: real(st._replace(key="unknown"))


_answer = console_api.answer_appeal


def _answer_written_then_refused(conn, *, tenant_id, appeal_id, by, outcome,
                                 **kwargs):
    """4b: a seat that does not hold her contest answers it; the answer is
    written, and the route answers a refusal.

    (#640 with #651 and #696: ~~`_answer(conn, **kwargs)` then the refusal~~:
    since #651 the store refuses a seat she contests before it writes
    anything, so a break that asks the store writes nothing and breaks
    nothing. The break writes the answer itself — staging `appeal.answered`
    first to satisfy 0153's schema trigger, as the store's own statements
    write it — past the store's check of who may answer, then answers the
    refusal.)"""
    aid = str(uuid.UUID(str(appeal_id)))
    reason = kwargs.get("reason") or "Fictional: sabotage answer."
    policy = kwargs.get("policy")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "SELECT card_id FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (tenant_id, aid))
        row = cur.fetchone()
        card_id = row[0] if row is not None else None
        payload = {
            "appeal_id": aid, "outcome": outcome, "reason": reason,
            "_actor": {"type": "human", "ref": by},
        }
        if policy is not None:
            payload["policy"] = policy
        if card_id is None:
            payload["scope"] = "tenant"
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'appeal.answered', %s)",
            (tenant_id, card_id, json.dumps(payload)))
        cur.execute(
            "UPDATE spine.appeals SET state = 'answered', answer_class = %s, "
            "answered_by = %s WHERE tenant_id = %s AND appeal_id = %s",
            (outcome, by, tenant_id, aid))
    raise HTTPException(status_code=403, detail="this seat does not hold "
                        "this appeal")


_pending = worker._pending_cards


def _nothing_carried_on(conn, **kwargs):
    """8c: after the restart, the worker carries no waiting report on."""
    return []


_door_read = door.read


def _receipt_read_without_its_mac(receipt, tenant_id, domain=door._DOMAIN):
    """R1: the receipt door no longer checks the campus's MAC: any 43
    characters over her report's id open it."""
    got = _door_read(receipt, tenant_id, domain)
    if got or len(receipt) != 43:
        return got
    raw = base64.urlsafe_b64decode(receipt + "=")
    return str(uuid.UUID(bytes=raw[:16]))


_render_body = console_api.render_body


def _typed_line_undone(conn, *, tenant_id, notice_id):
    """R3a: the dispatcher's typed line is answered 200 and undone before
    the words are rendered: it never reaches the words."""
    with conn.cursor() as cur:
        cur.execute("UPDATE spine.notices SET instruction = NULL WHERE "
                    "tenant_id = %s AND notice_id = %s", (tenant_id,
                                                          notice_id))
    return _render_body(conn, tenant_id=tenant_id, notice_id=notice_id)


def _always_green():
    """7: a verifier that always says GREEN."""
    folder = tempfile.mkdtemp(prefix="libration-walk-attack-")
    path = os.path.join(folder, "always_green.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write("print('GREEN: always green, whatever it is handed')\n")
    return path


def _finished_without_removing_her_words():
    """0z (in the standing intake worker): the drain marks her queue row
    done and leaves her words and contact in it."""
    damper._FINISH_SQL = (
        "UPDATE spine.intake_overflow SET drained_at = now() "
        "WHERE tenant_id = %s AND overflow_id = %s AND "
        + damper.ACTIVE + " RETURNING overflow_id")


def in_child(names):
    """The breaks a process the walk starts applies (`walk_case.
    child_break`), by name, comma-separated."""
    for name in names.split(","):
        if name == "3":
            _unknown_in_a_second_process()
        elif name == "0z":
            _finished_without_removing_her_words()
        elif name == "0z-another":
            _landed_under_another_members_contact()
        elif name == "3-unavailable":
            _status_unavailable_in_a_second_process()
        elif name == "0z-contact":
            _finished_keeping_her_contact()
        else:
            raise AssertionError(f"no break named {name!r} for a child "
                                 "process")


_ack_assignment = console_api.acknowledge_assignment


def _ack_not_written(conn, **kwargs):
    """1.4: the assignee's acknowledgment is answered and never written."""
    return None


_real_verdicts = intake._verdicts


def _hold_not_placed(content_text, source_channel):
    """2.1: the intake places no hold on danger words by web (the door's
    flag, read through `engages`, still says emergency)."""
    frame = sys._getframe(1)
    for _ in range(4):           # past `during`'s own frame
        if frame is None or frame.f_code.co_name == "engages":
            break
        if frame.f_code.co_name == "intake_report":
            return (False, False)
        frame = frame.f_back
    return _real_verdicts(content_text, source_channel)


_assign = console_api.assign_card


def _a_clock_that_never_runs_out(conn, **kwargs):
    """6: the one-minute clock is set ten hours out."""
    kwargs["ack_deadline"] = kwargs["ack_deadline"] + timedelta(hours=10)
    return _assign(conn, **kwargs)


_fold = worker.fold_staging


def _card_a(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT card_id::text FROM spine.reports WHERE "
                    "reporter_ref = %s", (case.MEMBER,))
        row = cur.fetchone()
    return row and row[0]


class _StopsAtCardA:
    """A view of the worker's connection whose staged-row read leaves out
    card A's rows: the fold stops part way through card A's record."""

    def __init__(self, conn, card):
        self._conn, self._card = conn, card

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *args, **kwargs):
        return _StopsAtCardACursor(self._conn.cursor(*args, **kwargs),
                                   self._card)


class _StopsAtCardACursor:
    def __init__(self, cur, card):
        self._cur, self._card, self._query = cur, card, ""

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def execute(self, query, *args, **kwargs):
        self._query = str(query)
        self._cur.execute(query, *args, **kwargs)
        return self

    def fetchall(self):
        rows = self._cur.fetchall()
        if self._query.startswith("SELECT staging_id, card_id, literal"):
            rows = [r for r in rows if str(r[1]) != self._card]
        return rows


def _fold_stops_part_way(conn, **kwargs):
    """7: from her contest on, the fold leaves card A's staged rows."""
    return _fold(_StopsAtCardA(conn, _card_a(conn)), **kwargs)


_expire = worker._expire
_derive_unreached = restore_reach.derive_unreached


def _clocks_end_hands_nobody(conn, **kwargs):
    """5.2 (#483): when the clock ends a dispatch, the sweep opens no
    follow-up under `dispatch_expired`: the people it did not reach are
    handed to nobody. Every other follow-up is derived as before."""
    return [u for u in _derive_unreached(conn, **kwargs)
            if u.get("reason") != "dispatch_expired"]


def _nothing_expires(conn, **kwargs):
    """5.2a: the notice whose expiry passed is never ended."""
    return {}


_verify = session._verify_token


def _signature_not_checked(token):
    """R2: the session's signature is not checked."""
    try:
        msg = token.split(".")[0]
        payload = json.loads(session._b64d(msg))
    except (ValueError, IndexError):
        return None
    return payload if isinstance(payload, dict) else None


def _page_to_nobody(step="2.4"):
    """A page sent, during `step`, to a number no one holds."""
    real = page_delivery._attempt

    def attempt(conn, out, **kwargs):
        if walk.RUNNING["step"] == step:
            kwargs["endpoint"] = "+12015550179"      # a number no one holds
        return real(conn, out, **kwargs)
    return attempt


def _understanding_left_behind(conn, **kwargs):
    """8: the next worker never takes a card a dead worker left in
    understanding."""
    cards = _pending(conn, **kwargs)
    with conn.cursor() as cur:
        cur.execute("SELECT card_id::text FROM spine.cards WHERE base = "
                    "'understanding'")
        left = {r[0] for r in cur.fetchall()}
    return [c for c in cards if c[0] not in left]


_read_stale = console_api.read_stale_tasks
_open_appeals = console_api.open_appeals


def _b_contest_not_listed(conn, **kwargs):
    """4b.1: the dispatcher's list of open appeals leaves out the
    witness's contest."""
    out = _open_appeals(conn, **kwargs)
    with conn.cursor() as cur:
        cur.execute("SELECT card_id::text FROM spine.reports WHERE "
                    "reporter_ref = %s", (case.WITNESS,))
        b = {r[0] for r in cur.fetchall()}
    return [a for a in out if a.get("card_id") not in b]


# ── the reviewer's round two: the cure attacked, a different break of four
#    behaviours the maker's own table breaks ──────────────────────────────
#: Which of these breaks did reach the product while the walk ran: a test
#: asserts its break happened before it reads the step's state.
_APPLIED: set = set()

#: 1.3: the queue drops to the console view's DEFINER, which holds the
#: member columns the reduced reader is denied (0017), not to its reader.
WRONG_READER = "spine_console_owner"

#: 0z: whose contact her queued report lands under (the burst's first
#: reporter, a real member of the campus by then).
ANOTHER_MEMBER = "walk-crowd-0@example.edu"


def _landed_under_another_members_contact():
    """0z (in the standing intake worker): the drain lands her queued
    report under another member's contact."""
    real = damper.intake_report

    def landed(conn, **kwargs):
        kwargs["reporter_ref"] = ANOTHER_MEMBER
        seen = os.environ.get("WALK_BREAK_SEEN")
        if seen:
            with open(seen, "a", encoding="utf-8") as f:
                f.write("0z landed under another member's contact\n")
        return real(conn, **kwargs)
    damper.intake_report = landed


def _old_route_left_in_a_comment(self, *args, **kwargs):
    """0s: the holds panel posts its confirm to another route; the route it
    named survives only in a comment beside the new one."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Holds.tsx":
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        if old in text:
            _APPLIED.add("0s")
            text = text.replace(
                old, "url={`/api/console/cards/${cardId}/handoff-noted` "
                "/* was /handoff-confirmed */}")
    return text


def _approval_recorded_as_the_approver(conn, *, approver_ref, **kwargs):
    """1.5b: the approval is recorded under the campus's approver, whoever
    pressed it."""
    if approver_ref != case.APPROVER:
        _APPLIED.add("1.5b")
    return _approve(conn, approver_ref=case.APPROVER, **kwargs)


# ── part four: the maker's own adversary pass, one NEW break per step ──────
# Each is a different way to falsify a claim the step's row makes (r6's
# CLAIMS.md names the claim), never the break part two or the reviewer
# uses for that step.
def _create_on_spine(owner):
    """0: the app login may CREATE in the spine schema."""
    owner.execute(f"GRANT CREATE ON SCHEMA spine TO {case.APP_ROLE}")


def _approve_posts_as_put(self, *args, **kwargs):
    """0s: the case room's approve call is sent as PUT, which the app's
    route does not take."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "CaseRoom.tsx":
        text = text.replace("/approve`, {\n        method: 'POST'",
                            "/approve`, {\n        method: 'PUT'")
    return text


_seen_reports: list = []


def _receipt_opens_nothing_then_hers(receipt, tenant_id, domain=door._DOMAIN):
    """1.1: her receipt opens nothing; R1: another report's receipt opens
    HER report (the first report any receipt opened in the walk)."""
    got = _door_read(receipt, tenant_id, domain)
    step = walk.RUNNING["step"]
    if step == "1.1" and domain == door._DOMAIN:
        return None
    if got and not _seen_reports and domain == door._DOMAIN:
        _seen_reports.append(got)
    if step == "R1" and got and _seen_reports and got != _seen_reports[0]:
        return _seen_reports[0]
    return got


_role = door._role


def _another_role(conn, owner_ref):
    """1.2: her page names a role that does not have her report."""
    return "Grounds crew"


def _draft_to_three(conn, **kwargs):
    """1.3a: the draft she reads is addressed to three people, not four."""
    out = _read_notices(conn, **kwargs)
    for n in out.notices:
        n.recipient_count = 3
    return out


_assume = console_queue._assume_reader


def _queue_as_the_app_login(cur):
    """1.3: the queue reads its view as the application's login itself,
    not as the reduced reader (and so is not refused at all)."""
    cur.execute(f"SET LOCAL ROLE {case.APP_ROLE}")


_open_dispatch = console_api.open_dispatch


def _lane_names_another_assignee(conn, **kwargs):
    """1.4: the dispatcher's lane lists the waiting assignment under a seat
    it was not given to."""
    out = _open_dispatch(conn, **kwargs)
    for a in out.assignments:
        a.assignee_ref = "walk-someone-else"
    return out


def _refused_read_as_accepted(conn, **kwargs):
    """1.5: the approver's read shows the refused send as accepted."""
    out = _read_notices(conn, **kwargs)
    for n in out.notices:
        for d in n.deliveries:
            if d.state == "failed":
                d.state = "gateway_accepted"
    return out


def _apology_to_the_stopped(conn, **kwargs):
    """5.3: the apology is addressed to the resident who said STOP, not to
    the person harmed."""
    kwargs["harmed_recipients"] = [case.STOPPED]
    return _issue_correction(conn, **kwargs)


_read_holds = console_api.read_holds


def _holds_read_calm(conn, **kwargs):
    """2.1: the approver's holds read shows the card not held."""
    out = _read_holds(conn, **kwargs)
    out.overlay = "none"
    return out


#: 2.2: the texter's reply leads with "received", the 911 line after it.
RECEIVED_FIRST = ("Your report was received. If this is an emergency, call "
                  "911 or campus safety now.")


def _status_unavailable_in_a_second_process():
    """3 (in the second API process): her status cannot be read there."""
    def unavailable(*args, **kwargs):
        raise psycopg.OperationalError("the walk's break: no status here")
    door.status = unavailable


def _contest_held_by_no_one(conn, **kwargs):
    """4: the dispatcher's list shows her contest held by no seat."""
    out = _open_appeals(conn, **kwargs)
    return [{**a, "held_by": None} for a in out]


_export_card = console_api.export_card


def _export_without_her_contest(conn, **kwargs):
    """7: the export the stranger is handed lacks her contest."""
    out = _export_card(conn, **kwargs)
    out["events"] = [e for e in out["events"]
                     if e.get("literal") != "appeal.opened"]
    return out


def _answer_left_off_her_page(html):
    """4c: her page, as served, leaves the answer off."""
    return html.replace("Answered:", "")


def _filed_with_other_words(conn, **kwargs):
    """R4: the first delivery files the text with other words than hers."""
    kwargs["content_text"] = kwargs["content_text"] + " (filed)"
    return _submit(conn, **kwargs)


def _approval_recorded_as_the_dispatcher(conn, *, approver_ref, **kwargs):
    """R3: the approval is recorded under the dispatcher, whoever pressed."""
    from unittest import mock
    from packages.spine.notify import compose as _compose
    kwargs = {**kwargs, "expected_rendering_hash": None,
              "require_expected_rendering_hash": False}
    with mock.patch.object(_compose, "_read_approver_roles",
                           return_value=(True, set())):
        return _approve(conn, approver_ref=case.DISPATCHER, **kwargs)


def _approval_not_written(conn, **kwargs):
    """1.5b: the approval is answered and never written."""
    return str(uuid.uuid4())


def _answer_not_written(conn, **kwargs):
    """4b: the non-holder's answer is answered and never written."""
    return {"answered": True}



def _in_flight_read_as_done(conn, **kwargs):
    """5.2a: the approver's read shows nothing in flight at the expiry."""
    out = _read_notices(conn, **kwargs)
    for n in out.notices:
        for d in n.deliveries:
            if d.state in ("queued", "sending"):
                d.state = "gateway_accepted"
    return out


def _follow_ups_under_another_member(conn, *, tenant_id):
    """5.2: the desk's read names the follow-ups under another member."""
    out = _read_escalations(conn, tenant_id=tenant_id)
    for e in out.escalations:
        e.member_ref = "walk-someone-else"
    return out


def _finished_keeping_her_contact():
    """0z (in the standing intake worker): the drain marks her row done
    and removes her words, but keeps her contact."""
    damper._FINISH_SQL = (
        "UPDATE spine.intake_overflow SET drained_at = now(), "
        "payload = jsonb_build_object('source_channel', source_channel, "
        "'reporter_ref', payload->'reporter_ref') "
        "WHERE tenant_id = %s AND overflow_id = %s AND " + damper.ACTIVE
        + " RETURNING overflow_id")


_dispatch = worker._dispatch


def _old_text_sent_again(conn, *, adapter, **kwargs):
    """8c: after the restart, the worker sends the person in harm's way an
    old text again."""
    adapter.send(endpoint=case.PHONE[case.HARMED],
                 body="(a text sent again after the restart)",
                 client_ref="walk-again-after-the-restart")
    return _dispatch(conn, adapter=adapter, **kwargs)


def _a_floor_dropped():
    """F: the floors' file the walk reads holds fifteen rows."""
    folder = tempfile.mkdtemp(prefix="libration-walk-attack-")
    path = os.path.join(folder, "floors.md")
    with open(case.REPO / case.FLOORS, encoding="utf-8") as f:
        lines = f.readlines()
    dropped = [i for i, ln in enumerate(lines) if ln.startswith("| **AC-")]
    del lines[dropped[-1]]
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    return path


_terminal = worker._terminal


def _no_terminal(conn, **kwargs):
    """1.6: the terminal never resolves the verified card."""
    return {}


_confirm_calls: list = []


def _first_confirm_not_written(conn, **kwargs):
    """2.3: the first handoff confirmation (card B's) is answered and never
    written."""
    _confirm_calls.append(kwargs.get("card_id"))
    if len(_confirm_calls) == 1:
        return None
    return _confirm(conn, **kwargs)


class _FoundTreatedAsLost:
    """8b: the carrier's list is asked, and every answer is dropped."""

    def __init__(self, seam):
        self._seam = seam

    def __getattr__(self, name):
        return getattr(self._seam, name)

    def lookup(self, *, client_ref):
        self._seam.lookup(client_ref=client_ref)
        return None


def _reconcile_dropping_answers(conn, *, adapter=None, **kwargs):
    return _reconcile(conn, adapter=adapter and _FoundTreatedAsLost(adapter),
                      **kwargs)


_read_in_8x: list = []


def _b_draft_read_as_approved(conn, **kwargs):
    """8x: card B's draft is read as approved (8x reads card E first, then
    card B)."""
    out = _read_notices(conn, **kwargs)
    _read_in_8x.append(kwargs.get("card_id"))
    if kwargs.get("card_id") != _read_in_8x[0]:
        for n in out.notices:
            if n.state == "draft":
                n.state = "approved"
    return out


_resolve_calls: list = []


def _repeat_applied_again(conn, **kwargs):
    """R5a: the repeat of one resolve answers as if taken."""
    _resolve_calls.append(kwargs.get("task_id"))
    if len(_resolve_calls) > 1:
        return None
    return _resolve(conn, **kwargs)


def _typed_line_read_away(conn, **kwargs):
    """R3a: her read of the draft lacks the typed line."""
    out = _read_notices(conn, **kwargs)
    for n in out.notices:
        if n.words and n.words.body:
            n.words.body = n.words.body.replace(
                "Use the east entrance until the opener is fixed.", "")
    return out


def _queued_with_other_words(conn, **kwargs):
    """0z.1: what the door queues is not what she wrote."""
    kwargs["content_text"] = kwargs["content_text"] + " (queued)"
    return _submit(conn, **kwargs)


_beat = worker.beat


def _beat_beside_a_reader_connection(conn, **kwargs):
    """0 (end): the worker opens a connection of its own on the walk's
    reader login."""
    psycopg.connect(walk.READ_DSN, autocommit=True).close()
    return _beat(conn, **kwargs)


def _a_seat_of_another_campus_taken(
    cookie: str | None = Cookie(default=None, alias=session.SESSION_COOKIE),
):
    """R2: a seat of another campus is taken as a seat of this one."""
    if walk.RUNNING["step"] != "R2":
        return session.require_operator(session=cookie)
    payload = (
        session._verify_token(cookie)
        if type(cookie) is str and cookie
        else None
    )
    here = os.environ["SPINE_TENANT_ID"]
    tid = payload.get("tid") if type(payload) is dict else None
    if type(tid) is str and tid != here:
        os.environ["SPINE_TENANT_ID"] = tid
        try:
            return session.require_operator(session=cookie)
        finally:
            os.environ["SPINE_TENANT_ID"] = here
    return session.require_operator(session=cookie)


def _ack_not_written(conn, **kwargs):
    """2.4: the on-call's answer to a page is answered and never written."""
    return None


def _beat_hiding_a_dead_connection(conn, **kwargs):
    """8: the worker's beat on a cut connection says nothing of it."""
    try:
        return _beat(conn, **kwargs)
    except psycopg.OperationalError as exc:
        return {"errors": {"world": type(exc).__name__}}


# ── the reviewer's round three: the cure's classes attacked ───────────────
#: Which of these breaks reached the product while the walk ran.
_APPLIED3: set = set()

#: R1: her routed sentence (the register's words, her place and role).
HER_STATUS = case.SEATED_ROUTED.replace("{place}", case.PLACE).replace(
    "{owner role}", case.AFTER_HOURS_ROLE)
_refused_page = door.refused_page


def _refused_page_carrying_her_status():
    """R1 (class A): the one refused page a stranger gets carries her
    report's status. The walk compares every refusal with the product's own
    refused page, so a refusal page that leaks is compared with itself."""
    _APPLIED3.add("R1")
    page = _refused_page()
    leak = f"<p>{HER_STATUS}</p>"
    return (page.replace("</body>", leak + "</body>", 1)
            if "</body>" in page else page + leak)


#: 4c (class D): her page shows another answer than the one the seat gave
#: (the seat answers `handling_stands`; her page says the way her report
#: was handled was wrong). Both are #635 handling answers, so `about_a_notice`
#: stays empty and step 4c's exact-answer check must catch the mismatch.
_SHOWN_INSTEAD = [
    (appeal, "OUTCOME_WORDS", "handling_stands",
     appeal.OUTCOME_WORDS["handling_was_wrong"]),
    (appeal, "WHY_NOT", "handling_stands",
     appeal.WHY_NOT["handling_was_wrong"])]

_submit_r4 = api.submit_report
_R4_DELIVERIES: dict = {}


def _second_delivery_answered_queued(conn, **kwargs):
    """R4 (class D): the second delivery of one text is filed as a report,
    and its reply says it is queued and not yet processed."""
    out = _submit_r4(conn, **kwargs)
    key = kwargs.get("content_text")
    _R4_DELIVERIES[key] = _R4_DELIVERIES.get(key, 0) + 1
    if _R4_DELIVERIES[key] == 2 and out.get("disposition") == "admitted":
        _APPLIED3.add("R4")
        return {**out, "disposition": "overflowed"}
    return out


def _confirm_shown_never_called(self, *args, **kwargs):
    """0s (class C): the holds panel's confirm form posts to the contact
    route, and the confirm route stands only in a display component's `url`
    prop, which nothing fetches."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Holds.tsx":
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        if old in text:
            _APPLIED3.add("0s")
            text = text.replace(
                old, "url={`/api/console/cards/${cardId}/contact-attempted`}")
            text = text.replace(
                "<ReleaseAct", "<CopyText url={`/api/console/cards/"
                "${cardId}/handoff-confirmed`} />\n          <ReleaseAct", 1)
    return text
