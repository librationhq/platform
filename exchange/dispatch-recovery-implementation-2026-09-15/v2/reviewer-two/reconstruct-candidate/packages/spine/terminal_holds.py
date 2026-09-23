"""Parent commit gates; child performers retain their existing child lock order."""
from uuid import UUID
from psycopg.pq import TransactionStatus
from packages.spine.tenancy import assert_session_tenant


def lock_hold_cards(cur, *, tenant_id, card_ids):
    """Lock the complete affected set before multicard writes, in UUID order.

    Single-card child writers take this after their existing child locks and
    before final operator authentication. A parent-locked terminal evaluator
    must not then wait for child locks. Arbitrary unsorted multi-card DML can
    still deadlock and must roll back, never return a successful receipt.
    """
    if cur.connection.info.transaction_status != TransactionStatus.INTRANS:
        raise ValueError('Card hold locks require one enclosing transaction.')
    assert_session_tenant(cur, tenant_id)
    cur.execute('SHOW transaction_isolation')
    if cur.fetchone()[0] != 'read committed':
        raise ValueError('Card hold locks require READ COMMITTED isolation.')
    result={}
    for card in sorted({UUID(str(value)) for value in card_ids}):
        cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                    'AND card_id=%s FOR NO KEY UPDATE',(tenant_id,card))
        if cur.fetchone() is None:
            raise LookupError('No card is readable for this hold action.')
        cur.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending '
                    'FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(tenant_id,card))
        result[str(card)]=cur.fetchone()
    return result
