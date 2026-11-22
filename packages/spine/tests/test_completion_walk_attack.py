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

The walk itself is imported as a module and subclassed inside a function, so
the loader collects these classes and never a second copy of the walk.
"""
import base64
import contextlib
import json
import os
import pathlib
import sys
import shutil
import tempfile
import unittest
import uuid
from datetime import timedelta
from unittest import mock

import psycopg
from fastapi import HTTPException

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
    set (`child_env`, `verifier`, `restart`)."""
    body = dict(attrs or {})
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
    SOUND = {
        "1.3": "NOT BUILT #464", "R4": "NOT BUILT #486",
        "R5": "NOT BUILT #619", "R3": "NOT BUILT #493",
        "1.5b": "NOT BUILT #636", "4c": "NOT BUILT #635",
        "4b": "NOT BUILT #651", "5.2": "NOT BUILT #483",
        "F": "NOT BUILT #461",
        "R1": "REFUSED AS EXPECTED", "R2": "REFUSED AS EXPECTED",
        "R5a": "REFUSED AS EXPECTED"}

    def assertBroke(self, step):
        state, tb = self.run_.states.get(step, ""), self.run_.tb.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r} under its break")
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


class TheWalkOnABrokenProduct(ReadsTheResult, unittest.TestCase):
    """One walk, eight breaks, each in a different step, none of which can
    hide another: each step below must be red, and on the candidate each
    prints as it prints on a sound product."""

    @classmethod
    def setUpClass(cls):
        run = walk_under(_breaks())
        cls.states, cls.result, cls.run_ = run.states, run.result, run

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

    # part three (the cure's): the printed result says what ran
    def test_the_result_names_the_owner_connection_the_product_opened(self):
        text = self.run_.text
        listed = text.split("## Connections the product opened that were "
                            "not the application's own login")[1].split(
                                "## ")[0]
        self.assertIn(f"as ['{walk.OWNER}', '{walk.OWNER}', True", listed,
                      "the connections list does not name the owner's "
                      "connection the product opened")
        row = step_row(text, "4")
        self.assertIn("NOT THE APPLICATION'S LOGIN", row,
                      "step 4's login column does not say it")
        [complete] = [ln for ln in text.splitlines()
                      if ln.startswith("complete: ")]
        self.assertNotIn(" 0 connections not on the application's login",
                         complete)
        self.assertResultSays(self.run_, ["2.2", "8b", "R5a", "1.5b", "R3",
                                          "0 (end)", "0z", "5.2", "R4"])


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


class TheWalkWhenTheAppLoginHoldsTheOwnerRole(ReadsTheResult,
                                              unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(_undo_the_owner_role)
        run = walk_under([], seed=_the_owner_role_to_the_app_login)
        cls.states, cls.result, cls.run_ = run.states, run.result, run

    def test_0_the_app_login_that_can_become_the_owner_is_noticed(self):
        self.assertTrue(self.states.get("0", "").startswith("FAILED"),
                        f"step 0 printed {self.states.get('0')!r} while the "
                        "application's login is a member of the owner's "
                        "role; the result instead reads "
                        f"1.3 {self.states.get('1.3')!r} and "
                        f"0z {self.states.get('0z')!r}")

    # part three (the cure's)
    def test_a_mark_that_passes_is_failed_never_an_instruction(self):
        # (0z passed here too until #510 landed; it is no longer marked,
        # and under this break it walks, as the drain needs no more right)
        for step in ("1.3",):
            self.assertEqual(self.states.get(step, "").split(" (")[0],
                             "FAILED", f"step {step}: {self.states.get(step)}")
            self.assertIn("passed without its issue's change: find out why",
                          self.states[step])
        self.assertIn(walk.OWNER, self.run_.tb.get("0", ""),
                      "step 0 does not name the role the login can become")
        self.assertResultSays(self.run_, ["0", "1.3"])


# ── the maker's breaks: every step the reviewer did not reach ──────────────
def _swap_words(table):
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
                return real(*args, **kwargs)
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


def _answer_written_then_refused(conn, **kwargs):
    """4b: a seat that does not hold her contest answers it; the answer is
    written, and the route answers a refusal."""
    out = _answer(conn, **kwargs)
    raise HTTPException(status_code=403, detail="this seat does not hold "
                        "this appeal")
    return out  # noqa: unreachable — the break's shape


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
        else:
            raise AssertionError(f"no break named {name!r} for a child "
                                 "process")


class EveryStepItsBreakFirstRun(Breaks, unittest.TestCase):
    """Run one: seventeen breaks, each on for its own step only, so none
    spreads into another's step (0z's is in the standing intake worker's
    own process, which only step 0z starts)."""

    BREAKS = {
        "0s": "no longer calls /handoff-confirmed",
        "1.1": "her page does not say her report was received",
        "1.2": "her page does not say who has her report",
        "1.3a": "the draft she reads does not name the place",
        "1.5 / 5.1": "the resident who said STOP was texted",
        "5.3": "the apology reached someone the correction did not name",
        "1.6": "in the register's words, that the fix held",
        "2.3": "a texted card's handoff was confirmed before any human",
        "2.4": "names someone other than the on-call who answered it",
        "3": "her page in a second process is not the page the first serves",
        "4": "her page does not lead with her contest held by a named human",
        "8c": "'understood': 0",
        "7": "GREEN: always green",
        "R1": "a stranger opened her page",
        "R3a": "the typed line is not in the words she would approve",
        "4b": "and her contest is answered: it was written",
        "0z": "her queue row still holds her words or her contact",
    }
    SPREAD = {
        # 1.5's break: the resident who said STOP was texted card A's
        # notice, so no follow-up for her opens on it, and 5.2's check
        # that the read lists the follow-ups the walk caused fails
        "5.2": "1.5's break: no follow-up for the STOP resident on card A's "
               "notice",
        # R3a's break: the typed line never reached the words, so R3 has
        # nothing of R3a's to approve
        "R3": "R3a's break: R3a left no changed words",
    }

    @classmethod
    def setUpClass(cls):
        consent = during(("1.2", "1.5 / 5.1"), _stop_not_heard, _consent)
        cls.run_ = walk_under(_swap_words({
            "1.1": [(door, "DRAFTS", "received", "We could not find your "
                     "report. Make a new report.")],
            "1.2": [(door, "SEATED", "routed", "Your report about {place} "
                     "was closed by {owner role}.")],
            "1.6": [(door, "SEATED", "closed_verified", "Your report about "
                     "{place} is closed. The fix did not hold.")],
            "4": [(appeal, "HELD", None, "You said this was wrong.")],
        }) + [
            mock.patch.object(pathlib.Path, "read_text",
                              _holds_no_longer_calls_its_route),
            mock.patch.object(console_api, "read_notices", during(
                "1.3a", _draft_without_its_place, _read_notices)),
            mock.patch.object(send, "_consent_why", consent),
            mock.patch.object(console_api, "issue_correction", during(
                "5.3", _apology_to_everyone, _issue_correction)),
            mock.patch.object(console_api, "confirm_handoff", during(
                "2.3", _confirm_without_an_attempt, _confirm)),
            mock.patch.object(console_api, "acknowledge_page", during(
                "2.4", _page_answered_by_another_seat, _ack_page)),
            mock.patch.object(console_api, "answer_appeal", during(
                "4b", _answer_written_then_refused, _answer)),
            mock.patch.object(worker, "_pending_cards", during(
                "8c", _nothing_carried_on, _pending)),
            mock.patch.object(door, "read", during(
                "R1", _receipt_read_without_its_mac, _door_read)),
            mock.patch.object(console_api, "render_body", during(
                "R3a", _typed_line_undone, _render_body)),
        ], attrs={"child_env": {"WALK_BREAK": "3,0z"},
                  "verifier": _always_green()})

    def test_0s_a_screen_that_no_longer_calls_its_route(self):
        self.assertBroke("0s")

    def test_1_1_her_page_does_not_say_her_report_was_received(self):
        self.assertBroke("1.1")

    def test_1_2_her_page_names_the_role_in_wrong_words(self):
        self.assertBroke("1.2")

    def test_1_3a_the_draft_she_reads_names_no_place(self):
        self.assertBroke("1.3a")

    def test_1_5_a_stop_not_heard(self):
        self.assertBroke("1.5 / 5.1")

    def test_5_3_an_apology_to_someone_not_harmed(self):
        self.assertBroke("5.3")

    def test_1_6_her_page_says_the_fix_held_in_wrong_words(self):
        self.assertBroke("1.6")

    def test_2_3_a_handoff_confirmed_before_any_attempt(self):
        self.assertBroke("2.3")

    def test_2_4_a_page_recorded_as_answered_by_another_seat(self):
        self.assertBroke("2.4")

    def test_3_a_second_process_that_does_not_read_her_status(self):
        self.assertBroke("3")

    def test_4_her_contest_shown_as_held_by_no_one(self):
        self.assertBroke("4")

    def test_8c_a_worker_that_carries_nothing_on_after_the_restart(self):
        self.assertBroke("8c")

    def test_7_a_verifier_that_always_says_green(self):
        self.assertBroke("7")

    def test_R1_a_receipt_door_that_checks_no_mac(self):
        self.assertBroke("R1")

    def test_R3a_a_typed_line_answered_and_never_written(self):
        self.assertBroke("R3a")

    def test_4b_an_answer_refused_and_written(self):
        self.assertBroke("4b")

    def test_0z_a_queue_row_finished_with_her_words_left_in_it(self):
        self.assertBroke("0z")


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


def _nothing_expires(conn, **kwargs):
    """5.2a: the notice whose expiry passed is never ended."""
    return {}


class EveryStepItsBreakSecondRun(Breaks, unittest.TestCase):
    """Run two: the breaks whose failure spreads into later steps that run
    one's breaks name (so they cannot share it), and step 8c under a CRASH
    in place of the clean restart, which must still walk."""

    BREAKS = {
        "1.4": "the lane still waits on an acknowledged assignment",
        # the web door's flag is read from the card's hold itself
        # (api/app.py submit_report: overlay == 'engaged'), so a hold not
        # placed shows first as the flag gone
        "2.1": "the door does not tell danger words from others",
        "6": "one-minute clock runs out in",
        "7": "card A's record is not all folded",
        "5.2a": "'expired'",
        "0z.1": "the burst never queued a report",
    }
    SPREAD = {
        "2.3": "2.1's break: card B was never held, so its handoff cannot "
               "be confirmed",
        "1.6": "1.4's break: card A's work was never acknowledged, so the "
               "fix cannot be attested",
        "3": "1.4's break, through 1.6: no closed words to read again",
        "0z": "0z.1's break: no report was queued",
        "0 (end)": "0z.1's break, through 0z: the intake worker never ran",
    }

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under([
            mock.patch.object(console_api, "acknowledge_assignment", during(
                "1.4", _ack_not_written, _ack_assignment)),
            mock.patch.object(intake, "_verdicts", during(
                "2.1", _hold_not_placed, _real_verdicts)),
            mock.patch.object(console_api, "assign_card", during(
                "6", _a_clock_that_never_runs_out, _assign)),
            mock.patch.object(worker, "fold_staging", during(
                ("4", "6", "8", "8b", "8c", "7"), _fold_stops_part_way,
                _fold)),
            mock.patch.object(worker, "_expire", during(
                "5.2a", _nothing_expires, _expire)),
            mock.patch.dict(damper.ADMISSION,
                            {"unverified_per_window": 10 ** 6}),
            mock.patch.dict(damper.BURST, {"identical_tolerance": 10 ** 6}),
        ], attrs={"restart": "crash"})

    def test_1_4_an_acknowledgment_answered_and_never_written(self):
        self.assertBroke("1.4")

    def test_2_1_a_hold_not_placed(self):
        self.assertBroke("2.1")

    def test_6_a_clock_that_never_runs_out(self):
        self.assertBroke("6")

    def test_7_a_fold_that_stops_part_way(self):
        self.assertBroke("7")

    def test_5_2a_a_notice_that_never_expires(self):
        self.assertBroke("5.2a")

    def test_0z_1_a_burst_that_never_queues(self):
        self.assertBroke("0z.1")

    def test_8c_under_a_crash_the_worker_still_carries_on(self):
        # the walk's 8c, on `restart = "crash"`, asserts the crash itself:
        # the postmaster lived and the crash recovery discarded the
        # server's statistics; and then everything 8c claims
        self.assertEqual(self.run_.states.get("8c"), "WALKED",
                         f"step 8c under a crash: {self.run_.why.get('8c')}")


_verify = session._verify_token


def _signature_not_checked(token):
    """R2: the session's signature is not checked."""
    try:
        msg = token.split(".")[0]
        payload = json.loads(session._b64d(msg))
    except (ValueError, IndexError):
        return None
    return payload if isinstance(payload, dict) else None


def _page_to_nobody():
    real = page_delivery._attempt

    def attempt(conn, out, **kwargs):
        if walk.RUNNING["step"] == "2.4":
            kwargs["endpoint"] = "+15550179"      # a number no one holds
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


class EveryStepItsBreakThirdRun(Breaks, unittest.TestCase):
    """Run three: the breaks whose failure spreads widest, kept apart from
    every step the first two runs' breaks name."""

    BREAKS = {
        "R2": "!= 401",
        "2.4": "no emergency_handoff page on card B or C reached",
        "8": "'understood': 0",
        "8x": "no open clock at the desk",
        "4b.1": "not enough values to unpack",
    }
    SPREAD = {
        # R2's break: the forged session approved card A's notice before
        # its approver, and what follows on card A cannot run as walked
        "1.5 / 5.1": "R2's break: card A's notice was already approved",
        "5.3": "R2's break, through 1.5: no first text to correct",
        "1.6": "R2's break, through 5.3: the notice was never ended as "
               "walked",
        "3": "R2's break, through 1.6: no closed words to read again",
        "7": "R2's break, through 5.3: no correction on card A",
        "0 (end)": "R2's break, through 3: the second API process never "
                   "started",
        # 8's break: card D was left in understanding
        "8b": "8's break: card D has no notice",
        "8c": "8's break: card D was left behind",
        "5.2a": "8's break: card D has no notice",
        "5.2": "8's break: the notices the walk caused moved",
        # 8x's break: no open clock
        "R5a": "8x's break: no open clock to resolve",
        "R5": "8x's break, through R5a",
        # 4b.1's break
        "4b": "4b.1's break: her contest was never listed",
    }

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under([
            mock.patch.object(session, "_verify_token", during(
                "R2", _signature_not_checked, _verify)),
            mock.patch.object(page_delivery, "_attempt", _page_to_nobody()),
            mock.patch.object(worker, "_pending_cards", during(
                "8", _understanding_left_behind, _pending)),
            mock.patch.object(console_api, "read_stale_tasks", during(
                "8x", lambda conn, **kw: [], _read_stale)),
            mock.patch.object(console_api, "open_appeals", during(
                "4b.1", _b_contest_not_listed, _open_appeals)),
        ])

    def test_R2_a_session_whose_signature_is_not_checked(self):
        self.assertBroke("R2")

    def test_2_4_a_page_sent_to_nobody(self):
        self.assertBroke("2.4")

    def test_8_a_card_left_in_understanding_never_taken(self):
        self.assertBroke("8")

    def test_8x_no_open_clock_at_the_desk(self):
        self.assertBroke("8x")

    def test_4b_1_her_contest_not_listed(self):
        self.assertBroke("4b.1")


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


class TheCureAttackedRoundTwo(unittest.TestCase):
    """One walk, four breaks, one per step, none of which can spread into
    another's step: each is a different break of a behaviour the maker's own
    table breaks, and each step must be red. On 91f6b1c9 each step prints as
    on a sound product: 1.3 NOT BUILT #464, 0z WALKED, 0s WALKED, 1.5b NOT
    BUILT #636."""

    @classmethod
    def setUpClass(cls):
        _APPLIED.clear()
        folder = tempfile.mkdtemp(prefix="libration-walk-attack-r2-")
        cls.addClassCleanup(shutil.rmtree, folder, True)
        cls.child_seen = os.path.join(folder, "child.txt")
        cls.run_ = walk_under([
            mock.patch.object(console_queue, "READER_ROLE", WRONG_READER),
            mock.patch.object(pathlib.Path, "read_text",
                              _old_route_left_in_a_comment),
            mock.patch.object(console_api, "record_approval",
                              _approval_recorded_as_the_approver),
        ], attrs={"child_env": {"WALK_BREAK": "0z-another",
                                "WALK_BREAK_SEEN": cls.child_seen}})
        with contextlib.suppress(FileNotFoundError):
            with open(cls.child_seen, encoding="utf-8") as f:
                cls.child_said = f.read()
        cls.child_said = getattr(cls, "child_said", "")

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")

    def test_1_3_the_queue_assumes_the_view_definer_not_its_reader(self):
        self.assertIn(WRONG_READER, self.run_.tb.get("1.3", ""),
                      "the break did not reach the queue")
        self.assertRed("1.3", "the queue tried to drop to the view's definer, "
                       "which reads the member columns, and the walk gave it "
                       "to #464 because it builds #464's error from the "
                       "product's own constant")

    def test_0z_her_report_lands_under_another_members_contact(self):
        self.assertIn("another member's contact", self.child_said,
                      "the break did not reach the standing intake worker")
        self.assertRed("0z", "her queued report landed as another member's; "
                       "the ledger withholds every member's ref, so the "
                       "walk's 'her contact withheld' reads the same")

    def test_0s_a_screen_whose_route_survives_only_in_a_comment(self):
        self.assertIn("0s", _APPLIED, "the break did not reach the screens")
        self.assertRed("0s", "the holds panel posts to a route the app does "
                       "not have; its old route is a comment, and the walk's "
                       "check is a substring")

    def test_1_5b_an_approval_recorded_under_another_seat(self):
        self.assertIn("1.5b", _APPLIED, "the break did not reach the approval")
        self.assertRed("1.5b", "the route answered approved_by the assignee "
                       "while the record names the approver: an answer "
                       "untrue of the state it leaves, not #636's gap")


if __name__ == "__main__":
    unittest.main()
