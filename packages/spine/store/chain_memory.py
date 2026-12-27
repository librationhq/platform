"""What this process remembers of one campus's chain, so that the chain step
is SENT what was INSERTed since its last look and not the whole history.

`anchor.checkpoint_tenant` asks two things of the record in every beat: the
tenant root over the whole chain, and whether every row already signed is
still over it. Both follow from the chain read once, from its start, and moved
on by each new row: a Merkle frontier for the tenant and one for each card (64
bytes a level, no row is kept), and the signed rows that are over no root of
the chain.

**WHAT WAS READ IS HELD AGAINST THE ROWS THEMSELVES, IN EVERY LOOK.** In the
snapshot the new rows are read in, the server hashes the columns this module
has read (each event's seq, row_hash and card; each signed row's range and
root) up to where we stand, and sends 32 bytes. They are the hash of what we
read, or the memory is thrown away and the chain is read from its start again
in the same beat, as every beat did before this module. Each column goes into
the hash behind its own length, and a missing one behind a length no column
has (`_fields`), so two different histories never give the same bytes. So a
rewrite at rest is refused in the same beat and in the same words, however it
was made: nothing here asks whether a trigger, a function or a counter was
touched. And in the same statement it counts the events with no bound at all:
as many as were read, or a row is on no page, and nothing is signed.

Signatures are not remembered: a row over no root of the chain is asked for
its token again on every call that owes one, as before.

ponytail: the server still reads every event of the tenant in each look, as
before; what no longer grows is what it sends, and what this process holds and
hashes. An index that carries the three columns, or a stored frontier (each a
migration), would shorten the server's part. One campus per process and one
caller at a time, as `run_forever` is; the memory dies with the process, so a
start costs one reading of every `row_hash`, in pages.
"""
from __future__ import annotations

import hashlib
import heapq
import uuid
from contextlib import closing

try:
    from psycopg import Connection
    from psycopg.pq import TransactionStatus
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    Connection = ()

from packages.spine.store.merkle import leaf_hash, node_hash
from packages.spine.tenancy import assert_session_tenant

#: Events in one page of a reading, signed rows in one fetch.
PAGE = 5000
#: Events in one block of a `ReadHash`: the most the server gathers before it
#: hashes (3.4 MB here), however long the history is.
BLOCK = 50_000
LOWEST = -(2 ** 63)
#: For the transaction it is run in: the names in a statement are PostgreSQL's
#: own functions, operators and types, whatever path the session has.
OWN_NAMES = "SET LOCAL search_path = pg_catalog, pg_temp"


class ReadHash:
    """The hash over every event read so far: of the blocks' hashes. The
    server's side of it is `_EVENTS_HASH`."""

    def __init__(self):
        self.done, self.block = hashlib.sha256(), hashlib.sha256()
        self.events, self.seq = 0, LOWEST
        self.ends: list[int] = []  # the last seq of each full block

    def add(self, seq: int, event: bytes) -> None:
        if self.events and self.events % BLOCK == 0:
            self.done.update(self.block.digest())
            self.block = hashlib.sha256()
            self.ends.append(self.seq)
        self.block.update(event)
        self.events, self.seq = self.events + 1, seq

    def ranges(self) -> tuple[list[int], list[int]]:
        """First and last seq of each block, both in it: from the lowest a
        bigint can be to where we stand, with no seq between two blocks."""
        return [LOWEST, *(end + 1 for end in self.ends)], [*self.ends, self.seq]

    def digest(self) -> bytes:
        done = self.done.copy()
        done.update(self.block.digest())
        return done.digest()


def _fields(*columns: bytes | None) -> bytes:
    """The bytes of a row under a hash: each column behind its own length, -1
    for one that is missing. So the bytes of many rows, one after the other,
    can be cut back into rows and columns in one way only. `_sql_fields`
    writes the same."""
    return b"".join((-1 if c is None else len(c)).to_bytes(4, "big", signed=True)
                    + (c or b"") for c in columns)


def _sql_fields(*columns: str) -> str:
    return " || ".join(f"int4send(coalesce(octet_length({c}), -1)) || "
                       f"coalesce({c}, ''::bytea)" for c in columns)


#: What `ReadHash.digest` is, over `_told`'s bytes of the rows as they stand
#: now. Its parameters: `ReadHash.ranges()`, the tenant.
_EVENTS_HASH = (
    "SELECT sha256(string_agg(h, ''::bytea ORDER BY lo)) FROM "
    "unnest(%s::bigint[], %s::bigint[]) AS b(lo, hi) CROSS JOIN LATERAL "
    "(SELECT sha256(coalesce(string_agg("
    + _sql_fields("int8send(seq)", "row_hash", "uuid_send(card_id)") +
    ", ''::bytea ORDER BY seq), ''::bytea)) AS h "
    "FROM spine.events WHERE tenant_id = %s AND seq >= lo AND seq <= hi) AS x")
#: Ordered by the id's bytes, which no index is: by the id itself the planner
#: walks its index and fetches a page for every row.
_SIGNED_HASH = (
    "SELECT sha256(coalesce(string_agg("
    + _sql_fields("uuid_send(checkpoint_id)", "int8send(seq_from)",
                  "int8send(seq_to)", "root_hash") +
    ", ''::bytea ORDER BY uuid_send(checkpoint_id)), ''::bytea)) FROM "
    "spine.checkpoints WHERE tenant_id = %s")
#: (the oldest transaction still running, the events we read as they stand
#: now, every signed row as it stands now, the number of events with no bound:
#: as many as were read, or a row was on no page)
_STANDS = ("SELECT pg_snapshot_xmin(pg_current_snapshot())::text, "
           f"({_EVENTS_HASH}), ({_SIGNED_HASH}), "
           "(SELECT count(*) FROM spine.events WHERE tenant_id = %s)")
#: The signed rows of the last look: those older than its oldest transaction,
#: and the younger ones it saw.
_OF_THE_LAST_LOOK = (_SIGNED_HASH + " AND (age(xmin) > age(%s::xid8::xid) OR "
                     "checkpoint_id = ANY(%s::uuid[]))")
#: The first page, and one after a seq.
_EVENTS = tuple("SELECT seq, row_hash, card_id::text FROM spine.events WHERE "
                f"tenant_id = %s {after}ORDER BY seq LIMIT %s"
                for after in ("", "AND seq > %s "))
#: Signed rows, all of them or those INSERTed since the last look (by the
#: row's own transaction, which its writer cannot choose); the last column
#: says that the next look will be given this row again.
_SIGNED = (
    "SELECT checkpoint_id::text, seq_from, seq_to, root_hash, "
    "age(xmin) <= age(%s::xid8::xid) FROM spine.checkpoints "
    "WHERE tenant_id = %s AND (%s::text IS NULL OR "
    "age(xmin) <= age(%s::xid8::xid)) ORDER BY seq_to")


def _tenant_node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x03" + left + right).digest()


def _push(front: list, leaf: bytes, node) -> None:
    """One leaf onto an RFC 6962 frontier: the (size, root) of each perfect
    subtree so far, largest first."""
    size = 1
    while front and front[-1][0] == size:
        leaf, size = node(front.pop()[1], leaf), size * 2
    front.append((size, leaf))


def _root(front: list, node) -> bytes:
    """The root over every leaf pushed: the split `anchor.tenant_root` and
    `merkle.merkle_root` make, folded from the smallest subtree up."""
    acc = front[-1][1]
    for _size, h in reversed(front[:-1]):
        acc = node(h, acc)
    return acc


def _told(seq: int, row_hash: bytes, card) -> bytes:
    """One event as `_EVENTS_HASH` hashes it."""
    return _fields(seq.to_bytes(8, "big", signed=True), row_hash,
                   None if card is None else uuid.UUID(str(card)).bytes)


class Chain:
    """The chain as far as it was read, and the signed rows held against it."""

    def __init__(self, tenant_id: str = ""):
        self.tenant_id = tenant_id
        self.first = self.seq = None      # the chain's first and last seq
        self.read_hash = ReadHash()       # over `_told` of every event
        self.front: list = []             # the tenant tree
        self.cards: dict = {}             # card: [its last seq, its tree]
        self.starts: dict = {}            # seq of a card's first event: card
        self.wrong: dict = {}             # signed rows over no root of it
        self.ahead: dict = {}             # signed rows that end past the head
        self.signed = b""                 # `_SIGNED_HASH` at the last look
        self.since: str | None = None     # rows older than this were seen,
        self.seen: set = set()            # and these younger ones
        self.unusable: str | None = None  # a row_hash no tree can hold
        self.held = 0                     # events the store holds, all of them

    def root(self) -> bytes:
        """`anchor.tenant_root` over every event of the chain."""
        if self.unusable is not None:
            raise ValueError(self.unusable)
        return _root(self.front, _tenant_node)

    def unmatched(self) -> list[tuple]:
        """The signed rows that are neither a tenant row nor a card's own,
        `(checkpoint_id, seq_from, seq_to, root_hash)`, newest first."""
        rows = [(k, *r) for k, r in self.wrong.items()]
        rows += [(k, *r) for k, r in self.ahead.items() if not self._fits(*r)]
        return sorted(rows, key=lambda r: (-r[2], r[1], r[0]))

    def take(self, events, rows) -> bool:
        """New events, `(seq, row_hash, card_id)` by seq, and new signed rows
        by seq_to, in one pass: each row is held against the chain up to its
        own seq_to. False when a row ends before what is remembered: only a
        reading from the start can tell."""
        rows = iter(rows)
        row = next(rows, None)
        for event in events:
            while row is not None and row[2] < event[0]:
                if not self._hold(*row):
                    return False
                row = next(rows, None)
            self._add(*event)
        while row is not None:
            if self.seq is None or row[2] > self.seq:
                self.ahead[row[0]] = row[1:]  # the next event may change it
            elif not self._hold(*row):
                return False
            row = next(rows, None)
        return True

    def _add(self, seq: int, row_hash: bytes, card) -> None:
        if self.first is None:
            self.first = seq
        if len(row_hash) != 32 and self.unusable is None:
            self.unusable = (f"row_hashes[{sum(n for n, _h in self.front)}] "
                             "must be an exact 32-byte bytes digest")
        self.seq = seq
        _push(self.front, hashlib.sha256(b"\x02" + row_hash).digest(),
              _tenant_node)
        if card is None:
            return
        if card not in self.cards:
            self.cards[card], self.starts[seq] = [seq, []], card
        self.cards[card][0] = seq
        _push(self.cards[card][1], leaf_hash(row_hash), node_hash)

    def _hold(self, name: str, lo: int, hi: int, root: bytes) -> bool:
        fits = self._fits(lo, hi, root)
        if fits is False:
            self.wrong[name] = (lo, hi, root)
        return fits is not None

    def _fits(self, lo: int, hi: int, root: bytes) -> bool | None:
        """Is this a tenant row or a card's own, over the chain up to `hi`?
        None: `hi` lies before what is remembered."""
        last, front = self.cards.get(self.starts.get(lo), (None, None))
        if last is not None and last <= hi and _root(front, node_hash) == root:
            return True
        if lo != self.first:
            return None if last is not None and hi < last else False
        if self.seq <= hi:
            return _root(self.front, _tenant_node) == root
        return None

    # ── the reading ──────────────────────────────────────────────────────
    def read(self, conn, cur) -> bool:
        """What was INSERTed since the last look, or all of it on the first.
        False when what was read is not what the store holds now."""
        fresh, t = self.seq is None, self.tenant_id
        cur.execute(_STANDS, (*self.read_hash.ranges(), t, t, t))
        snapshot, events, signed, self.held = cur.fetchone()
        if not fresh and (events is None
                          or bytes(events) != self.read_hash.digest()):
            return False
        if self.since is not None and bytes(signed) != self.signed:
            cur.execute(_OF_THE_LAST_LOOK, (t, self.since, list(self.seen)))
            if bytes(cur.fetchone()[0]) != self.signed:
                return False
        ahead, self.ahead = self.ahead, {}
        with closing(self._signed(conn, snapshot, bytes(signed))) as rows:
            if not self.take(self._events(cur), heapq.merge(
                    sorted(((k, *r) for k, r in ahead.items()),
                           key=lambda r: r[2]), rows, key=lambda r: r[2])):
                return False
        self.signed = bytes(signed)
        return self.read_hash.events == self.held

    def _events(self, cur):
        after = () if self.seq is None else (self.seq,)
        while True:
            cur.execute(_EVENTS[len(after)], (self.tenant_id, *after, PAGE))
            page = cur.fetchall()
            for seq, row_hash, card in page:
                row_hash = bytes(row_hash)
                self.read_hash.add(seq, _told(seq, row_hash, card))
                yield seq, row_hash, card
            if len(page) < PAGE:
                return
            after = page[-1][:1]

    def _signed(self, conn, snapshot: str, now: bytes):
        if now == self.signed:
            return  # no row is new, and none has changed
        since, seen, self.since, self.seen = self.since, self.seen, snapshot, set()
        with conn.cursor(name="chain_memory_signed_rows") as cur:
            cur.itersize = PAGE
            cur.execute(_SIGNED, (snapshot, self.tenant_id, since, since))
            for name, lo, hi, root, again in cur:
                if again:
                    self.seen.add(name)
                if name not in seen:
                    yield name, lo, hi, bytes(root)


_CHAIN: dict[str, Chain] = {}


def forget() -> None:
    """The next look reads the chain from its start."""
    _CHAIN.clear()


def look(conn, tenant_id: str) -> Chain | None:
    """The campus's chain as it stands now, or None where it cannot be had
    this way (inside a caller's own transaction, or on a stand-in)."""
    if not isinstance(conn, Connection) or (
            conn.info.transaction_status != TransactionStatus.IDLE):
        return None
    chain = _CHAIN.pop(tenant_id, None)
    forget()  # one campus; and half a look is no memory
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        cur.execute(OWN_NAMES)
        # before the snapshot: a table emptied or rewritten between the
        # question and the reading would read as an empty one. Events first,
        # as the migrations that changed both tables took them
        cur.execute("LOCK TABLE spine.events, spine.checkpoints IN ACCESS "
                    "SHARE MODE")
        assert_session_tenant(cur, tenant_id)
        if chain is None or not chain.read(conn, cur):
            chain = Chain(tenant_id)
            if not chain.read(conn, cur):
                raise ValueError(
                    f"{chain.read_hash.events} events were read and the store "
                    f"holds {chain.held}, so nothing is signed over them")
    _CHAIN[tenant_id] = chain
    return chain
