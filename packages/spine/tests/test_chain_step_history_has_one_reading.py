"""The bytes the chain step hashes say one history only (`store/chain_memory`).

What the worker has read is held against the rows as they stand by one hash
over many rows, so that hash must separate its columns and its rows:

  * different histories give different bytes;
  * the bytes can be cut back into the rows they were made of.

No database: that the server writes the same bytes is
`test_chain_step_reads_what_is_new_pg`'s to show."""
import pathlib
import random
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.store import chain_memory  # noqa: E402


def i8(n: int) -> bytes:
    return n.to_bytes(8, "big", signed=True)


def i4(n: int) -> bytes:
    return n.to_bytes(4, "big", signed=True)


def history(rnd, rows: int) -> list:
    """Events as the chain step reads them: (seq, row_hash, card or None)."""
    seq, out = rnd.randrange(1, 5), []
    for _ in range(rows):
        out.append((seq, rnd.randbytes(rnd.choice((32, 32, 32, 0, 16, 48))),
                    rnd.choice((None, str(uuid.UUID(bytes=rnd.randbytes(16)))))))
        seq += rnd.choice((1, 1, 2, 9))
    return out


def pairs(rnd, rows: int):
    """Pairs of different histories of so many rows, by a seed."""
    for i in range(rows):
        plain = history(rnd, rows)
        seq, h, _card = plain[i]
        sixteen = rnd.randbytes(16)
        card = str(uuid.UUID(bytes=sixteen))
        yield (plain[:i] + [(seq, h + sixteen, None)] + plain[i + 1:],
               plain[:i] + [(seq, h, card)] + plain[i + 1:])
        yield (plain[:i] + [(seq, h, None)] + plain[i + 1:],
               plain[:i] + [(seq, h, str(uuid.UUID(int=0)))] + plain[i + 1:])
        if i + 1 == rows:
            continue
        after, g, last = plain[i + 1]
        told = b"" if last is None else uuid.UUID(last).bytes
        for held in (h + i8(after) + g, h + i8(after) + i4(len(g)) + g,
                     h + i4(-1) + i4(8) + i8(after) + i4(len(g)) + g):
            yield (plain[:i] + [(seq, h, None), (after, g, last)] + plain[i + 2:],
                   plain[:i] + [(seq, held, last)] + plain[i + 2:])
            yield (plain[:i] + [(seq, h, None), (after, g, last)] + plain[i + 2:],
                   plain[:i] + [(seq, held + told, None)] + plain[i + 2:])
        four, rest = rnd.randbytes(4), rnd.randbytes(rnd.choice((0, 16, 32)))
        size = 16 + len(rest)
        yield (plain[:i] + [(seq, h, None), (after, four + i8(after) + i4(size)
                                             + rest, card)] + plain[i + 2:],
               plain[:i] + [(seq, h, str(uuid.UUID(bytes=i8(after) + i4(size)
                                                   + four))),
                            (after, rest + sixteen, None)] + plain[i + 2:])


def told(rows) -> bytes:
    return b"".join(chain_memory._told(*row) for row in rows)


class TheBytesSayOneHistory(unittest.TestCase):
    def test_different_histories_give_different_bytes(self):
        asked = 0
        for seed in range(200):
            rnd = random.Random(3970 + seed)
            for one, other in pairs(rnd, rnd.randint(1, 6)):
                self.assertNotEqual(one, other)
                self.assertNotEqual(told(one), told(other), f"seed {seed}")
                asked += 1
        self.assertGreater(asked, 3000)

    def test_the_bytes_can_be_cut_back_into_their_rows(self):
        for seed in range(200):
            rnd = random.Random(4970 + seed)
            for rows in (history(rnd, rnd.randint(1, 9)),
                         *(p for pair in pairs(rnd, 3) for p in pair)):
                said, columns = told(rows), []
                while said:
                    size = int.from_bytes(said[:4], "big", signed=True)
                    self.assertGreaterEqual(size, -1)
                    columns.append(None if size < 0 else said[4:4 + size])
                    said = said[4 + max(size, 0):]
                self.assertEqual(rows, [
                    (int.from_bytes(s, "big", signed=True), h,
                     None if c is None else str(uuid.UUID(bytes=c)))
                    for s, h, c in zip(*[iter(columns)] * 3, strict=True)])


if __name__ == "__main__":
    unittest.main()
