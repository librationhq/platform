*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
p=w/'packages/spine/tests/test_writer_order.py'
s=p.read_text().replace('from packages.spine.tests.test_lifecycle import Lifecycle, NOW, T1','from packages.spine.tests import test_lifecycle as lifecycle_fixture\n\nNOW, T1 = lifecycle_fixture.NOW, lifecycle_fixture.T1').replace('Lifecycle.', 'lifecycle_fixture.Lifecycle.')
p.write_text(s)
p=w/'packages/spine/notify/locking.py'
p.write_text('''"""Parent-first notice locking inside the caller's existing short transaction."""
from typing import NamedTuple

from packages.spine.tenancy import assert_session_tenant


class LockedNotice(NamedTuple):
    card_id: str
    audience_idx: int
    harm_correction: bool
    state: str
    approval_id: object
    base: str
    protect: str


def lock_notice_parent(cur, *, tenant_id: str, notice_id: str) -> LockedNotice:
    """Locate, lock the readable parent, then lock and validate its child.

    The caller owns the transaction and retains both locks through its CAS
    and seals. The unlocked locator authorizes nothing. A moved identity
    refuses instead of retrying a human act against another parent.
    """
    assert_session_tenant(cur, tenant_id)
    cur.execute("SELECT card_id, audience_idx, harm_correction FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s", (tenant_id, notice_id))
    locator = cur.fetchone()
    if locator is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this tenant")
    cur.execute("SELECT base, protect FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, locator[0]))
    parent = cur.fetchone()
    if parent is None:
        raise LookupError(f"no parent for notice {notice_id!r} is readable in this tenant")
    cur.execute("SELECT card_id, audience_idx, harm_correction, state, approval_id "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s "
                "FOR NO KEY UPDATE", (tenant_id, notice_id))
    child = cur.fetchone()
    if child is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this tenant")
    if child[:3] != locator:
        raise ValueError(f"notice {notice_id!r} changed identity while acquiring its parent")
    return LockedNotice(str(child[0]), *child[1:], *parent)
''')
p=w/'packages/spine/notify/compose.py';s=p.read_text()
s=s.replace('from packages.spine.notify.freeze import _refuse_under_freeze','from packages.spine.notify.freeze import _refuse_under_freeze\nfrom packages.spine.notify.locking import lock_notice_parent')
s=s.replace('cur.execute("SELECT card_id, audience_idx, state, harm_correction "','cur.execute("SELECT card_id, audience_idx, state, harm_correction, approval_id "',1)
s=s.replace('str(row[0]), row[1], row[2], row[3])','str(row[0]), row[1], row[2], row[3])\n        prior_approval_id = row[4]',1)
a='''        cur.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s "
                    "AND notice_id = %s FOR NO KEY UPDATE",
                    (tenant_id, notice_id))
        cur.execute("SELECT base, protect FROM spine.cards WHERE "
                    "tenant_id = %s AND card_id = %s FOR NO KEY UPDATE",
                    (tenant_id, card_id))
        base, protect = cur.fetchone()'''
b='''        # PR-38 corrects that historical notice-first order: every writer
        # takes the parent before the notice. Derivation stays outside this
        # short transaction; its identity and ceremony are rechecked here.
        try:
            locked = lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id)
        except LookupError as exc:
            raise ValueError(str(exc)) from exc
        if (locked.card_id, locked.audience_idx, locked.harm_correction,
                locked.state, locked.approval_id) != (
                card_id, audience_idx, harm_correction, state, prior_approval_id):
            raise ValueError(f"notice {notice_id!r} changed under this approval")
        base, protect = locked.base, locked.protect'''
assert a in s;s=s.replace(a,b,1);p.write_text(s)
p=w/'packages/spine/notify/lifecycle.py';s=p.read_text().replace('from packages.spine.reasons import has_visible_character','from packages.spine.notify.locking import lock_notice_parent\nfrom packages.spine.reasons import has_visible_character')
a='''            assert_session_tenant(cur, tenant_id)
            # THE CAS DISCIPLINE'''
b='''            assert_session_tenant(cur, tenant_id)
            # PR-38: retain the parent before taking any child write lock.
            # The locator is revalidated; the CAS still owns lawful state
            # refusal and the missing notice still raises LookupError.
            lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id)
            # THE CAS DISCIPLINE'''
assert a in s;s=s.replace(a,b,1);p.write_text(s)
p=w/'packages/spine/notify/reassess.py';s=p.read_text();needle='from packages.spine.notify.lifecycle import complete_protect';assert needle in s;s=s.replace(needle,needle+'\nfrom packages.spine.notify.locking import lock_notice_parent')
a='''            if classification in ("invalidated", "retouch"):
                # THE CAS'''
b='''            if classification in ("invalidated", "retouch"):
                # PR-38: assessment remains outside the parent lock. Its
                # baseline must still be this notice's current ceremony.
                try:
                    locked = lock_notice_parent(cur, tenant_id=tenant_id,
                                                notice_id=notice_id)
                except LookupError as exc:
                    raise ValueError(str(exc)) from exc
                if (locked.card_id != str(card_id) or locked.harm_correction
                        or locked.state != "approved"
                        or str(locked.approval_id) != str(baseline_approval)):
                    raise ValueError(f"notice {notice_id!r} changed under this reassessment")
                # THE CAS'''
assert a in s;s=s.replace(a,b,1).replace('# Lock order notice (the CAS above), then card, as the rest.','# Historical order was notice then card; PR-38 holds the\n                # parent before the CAS and through this nested evaluation.')
p.write_text(s)
p=w/'packages/spine/notify/draft.py';s=p.read_text().replace('from packages.spine.notify.compose import compose_notice','from packages.spine.notify.compose import OFF_SPAN, compose_notice')
a='''    with conn.cursor() as cur:
        # The notice hangs off an audience slot; the assessment IS what
        # defines slot 0 for this card, so ensure it exists.
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s,%s,0) ON CONFLICT DO NOTHING", (tenant_id, card_id))
    # The audience row exists, so the card may now say it is guiding it.
    _estimate_and_guide(conn, tenant_id=tenant_id, card_id=card_id,
                        audiences=1)'''
b='''    # PR-38: the earlier assessment and later composition remain separate
    # acts. Seat and applicable protect movement now commit together while
    # holding the real parent, so a completed/terminal winner owes no new slot.
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT base, protect FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, card_id))
        parent = cur.fetchone()
        if parent is None:
            raise ValueError(f"no card {card_id!r} in this tenant")
        cur.execute("SELECT status FROM spine.audiences WHERE tenant_id = %s "
                    "AND card_id = %s AND audience_idx = 0", (tenant_id, card_id))
        slot = cur.fetchone()
        if slot is None and (parent[0] in OFF_SPAN
                             or parent[1] == Protect.PROTECT_COMPLETE.value):
            raise ValueError(f"card {card_id!r} has ended this audience track; no new duty is seated")
        # Existing served/discharged slots and lawful guiding/triaged reruns
        # retain their status. This does not invent an active-only guard.
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s,%s,0) ON CONFLICT DO NOTHING", (tenant_id, card_id))
        _estimate_and_guide(conn, tenant_id=tenant_id, card_id=card_id,
                            audiences=1)'''
assert a in s;s=s.replace(a,b,1)
needle='    acts = {a.name: a for a in actions(max_audiences=audiences)}'
s=s.replace(needle,'    # PR-38 narrows the four-transaction history above: nonempty seating\n    # and this move are one transaction; assessment and composition remain\n    # separate. Zero-audience behavior is unchanged.\n'+needle,1);p.write_text(s)
