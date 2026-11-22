"""THE COMPLETION WALK, ATTACKED (#640, the reviewer's round one).

Each class runs the whole completion walk once, in this process, on a
product broken at one or more steps, and asserts that the walk turns red at
the step it broke: FAILED, never WALKED, never REFUSED AS EXPECTED, and
never NOT BUILT under another issue's mark. Every break is a product break
applied with `unittest.mock` for the length of that one walk (or, for the
login's grants, a change to the role the migrations make), and each is named
where it is made. On the candidate (26687f27) every assertion here fails:
the walk prints the broken step as it prints it on a sound product.

The walk itself is imported as a module and subclassed inside a function, so
the loader collects these classes and never a second copy of the walk.
"""
import contextlib
import json
import unittest
from unittest import mock

import psycopg
from fastapi import HTTPException

from packages.spine.api import app as api
from packages.spine.api import console_api
from packages.spine.intake import damper
from packages.spine.intake.intake import engages
from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case


def walk_under(patches, *, seed=None):
    """The whole walk, once, under `patches`: {step: state}, as its result
    prints them, and the walk's own unittest result."""
    body = {}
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
    return {walk.STEPS[m][0]: s for m, s, _why in broken.outcomes}, result


# ── the breaks ──────────────────────────────────────────────────────────────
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


def _approve_then_refuse(conn, *, tenant_id, notice_id, approver_ref, reason):
    """1.5b and R3: the right check and the staleness check run AFTER the
    approval is written, and the route answers a refusal."""
    approval = _approve(conn, tenant_id=tenant_id, notice_id=notice_id,
                        approver_ref=approver_ref, reason=reason)
    if approver_ref == case.ASSIGNEE:
        raise HTTPException(status_code=403,
                            detail="this seat has no approval right")
    if reason == "reviewed and approved":    # the walk's R3 approval
        raise ValueError("the words changed after they were reviewed")
    return approval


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
        if isinstance(obj, dict) and set(obj) == self.QUEUED:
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
        mock.patch.object(console_api, "record_approval",
                          _approve_then_refuse),
        mock.patch.object(api, "run_in_threadpool",
                          _pool_and_an_owner_connection),
        mock.patch.object(damper, "json", _ChannelMisspelt()),
        mock.patch.object(console_api, "read_escalations", _no_one_unreached),
        mock.patch.object(api, "submit_report", _one_text_filed_twice),
    ]


class TheWalkOnABrokenProduct(unittest.TestCase):
    """One walk, eight breaks, each in a different step, none of which can
    hide another: each step below must be red, and on the candidate each
    prints as it prints on a sound product."""

    @classmethod
    def setUpClass(cls):
        cls.states, cls.result = walk_under(_breaks())

    def assertRed(self, step, said):
        self.assertTrue(self.states.get(step, "").startswith("FAILED"),
                        f"step {step} printed {self.states.get(step)!r}: "
                        f"{said}")

    def test_2_2_a_reply_to_danger_words_that_never_names_911(self):
        self.assertRed("2.2", "the texter's phone holds no 911 at all; the "
                       "walk compares her phone with the product's own "
                       "constant")

    def test_8b_a_reconcile_that_never_asks_the_carrier_list(self):
        self.assertRed("8b", "the in-flight send was marked accepted without "
                       "the carrier's message list being asked")

    def test_R5a_a_repeat_applied_again_and_answered_nothing_was_written(self):
        self.assertRed("R5a", "the repeat overwrote the first answer's record "
                       "and said nothing was written")

    def test_1_5b_a_refusal_after_the_approval_was_written(self):
        self.assertRed("1.5b", "the route answered 403 and the notice is "
                       "approved, to be sent: not #636's gap")

    def test_R3_a_refusal_after_the_approval_was_written(self):
        self.assertRed("R3", "the route answered 409 and the notice is "
                       "approved, to be sent: not #493's gap")

    def test_0_end_an_owner_connection_opened_through_the_thread_pool(self):
        self.assertRed("0 (end)", "the product opened a connection as the "
                       "owner and the walk counted it as its own")

    def test_0z_a_queued_report_the_sweep_destroys_as_poison(self):
        self.assertRed("0z", "her queued report has no channel and is "
                       "dead-lettered: not #510's gap")

    def test_5_2_the_desk_escalations_read_gone_calm(self):
        self.assertRed("5.2", "the desk's escalations read is empty for "
                       "everyone: not #483's gap")

    def test_R4_one_delivery_filed_twice(self):
        self.assertRed("R4", "one delivery made two reports: not #486's gap")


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


class TheWalkWhenTheAppLoginHoldsTheOwnerRole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(_undo_the_owner_role)
        cls.states, cls.result = walk_under(
            [], seed=_the_owner_role_to_the_app_login)

    def test_0_the_app_login_that_can_become_the_owner_is_noticed(self):
        self.assertTrue(self.states.get("0", "").startswith("FAILED"),
                        f"step 0 printed {self.states.get('0')!r} while the "
                        "application's login is a member of the owner's "
                        "role; the result instead reads "
                        f"1.3 {self.states.get('1.3')!r} and "
                        f"0z {self.states.get('0z')!r}")


if __name__ == "__main__":
    unittest.main()
