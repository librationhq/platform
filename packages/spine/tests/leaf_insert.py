"""The one statement `store/anchor.py::checkpoint_card` writes a card's leaves
with, word for word, for the tests that stand in for the database.

A stand-in cannot know what a statement does, so it answers this text and no
other: a changed column, order, pairing or `ON CONFLICT` is refused here with
no database. What this text does to real rows is the business of
`test_leaves_in_one_insert`, which holds the product to the same text. DB-free
on purpose."""

LEAF_INSERT = (
    "INSERT INTO spine.card_merkle (tenant_id, card_id, event_id, leaf_hash) "
    "SELECT %s, %s, l.event_id, l.leaf_hash "
    "FROM unnest(%s::uuid[], %s::bytea[]) WITH ORDINALITY "
    "AS l(event_id, leaf_hash, n) ORDER BY l.n ON CONFLICT DO NOTHING")


def leaves_sent(query, params):
    """The rows it sends, `(tenant_id, card_id, event_id, leaf_hash)` in
    order; spaces apart, any other text is refused."""
    if " ".join(query.split()) != LEAF_INSERT:
        raise AssertionError(f"not the leaf statement: {query}")
    tenant_id, card_id, event_ids, leaves = params
    return [(tenant_id, card_id, event_id, bytes(leaf))
            for event_id, leaf in zip(event_ids, leaves, strict=True)]
