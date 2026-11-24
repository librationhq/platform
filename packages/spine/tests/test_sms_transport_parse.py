"""#502 slice 1, round two: the loopback transport's reply parser, witnessed on its own.

The parser (`wire_transport._reply` over a `_Reader`) is driven here through a scripted socket and a clock the test
moves, so that the moment the time is spent can be placed exactly between two reads. That moment cannot be placed
on a real socket without a race. Each test names the failure it witnesses:

- the time-spent rule: after the deadline nothing more is waited for and nothing more is parsed, but bytes that
  have already arrived are taken once without waiting, and an answer complete by its framing among them is final;
- the deadline inside the parse: between header lines, between interim answers, between chunks, between trailers;
- linear work: adversarial replies of growing size cost time in proportion to their size, never its square (round
  one's A1-QUADRATIC-HEAD: one 64 KiB header line took 11 s under a lazy regular expression).

No socket, no process, no database. Fictional data only.
"""
import json
import time
import unittest

from packages.spine.notify import wire_transport as wt

SID = "SM" + "0123456789abcdef" * 2
BODY = json.dumps({"sid": SID, "status": "queued"}).encode()
HEAD_CLOSE_DELIMITED = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
HEAD_CHUNKED = b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n"

#: A scripted read that has nothing to give: blocking, it times out; non-blocking, it would block.
NOTHING = object()


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class Script:
    """A socket stand-in: each `recv` hands out the next scripted bytes and may move the clock forward AFTER
    them (time passing while the reader is elsewhere). An empty script, or `NOTHING`, has nothing to give."""

    def __init__(self, clock, steps):
        self.clock, self.steps, self.next = clock, steps, 0
        self.timeout = None

    def settimeout(self, value):
        self.timeout = value

    def recv(self, _n):
        # An index, never `pop(0)`: the stand-in itself must cost the same per read however long the script is.
        step = self.steps[self.next] if self.next < len(self.steps) else (NOTHING, 0.0)
        self.next += 1
        data, advance = step
        if data is NOTHING:
            if self.timeout == 0.0:
                raise BlockingIOError
            raise TimeoutError
        self.clock.now += advance
        return data


def parse(steps, deadline=1.0):
    clock = Clock()
    return wt._reply(wt._Reader(Script(clock, steps), deadline, clock=clock))


class WhenTheTimeIsSpent(unittest.TestCase):
    def assertDeadline(self, steps):
        with self.assertRaises(wt.Unknown) as caught:
            parse(steps)
        self.assertEqual(caught.exception.reason, wt.DEADLINE)

    def test_a_close_that_HAS_ARRIVED_completes_a_close_delimited_answer_after_the_deadline(self):
        # Round one's side note: the close had arrived and the answer was thrown away unread.
        reply = parse([(HEAD_CLOSE_DELIMITED, 0.0), (BODY[:10], 2.0), (BODY[10:], 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))

    def test_the_last_bytes_of_a_LENGTH_framed_body_that_have_arrived_complete_it_after_the_deadline(self):
        head = (b"HTTP/1.1 201 Created\r\nContent-Length: " + str(len(BODY)).encode() + b"\r\n\r\n")
        reply = parse([(head, 0.0), (BODY[:10], 2.0), (BODY[10:], 0.0), (NOTHING, 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))

    def test_NOTHING_more_having_arrived_is_no_complete_answer(self):
        self.assertDeadline([(HEAD_CLOSE_DELIMITED, 0.0), (BODY[:10], 2.0), (NOTHING, 0.0)])

    def test_what_arrives_AFTER_the_one_drain_is_not_waited_for_or_read(self):
        # A provider trickling after the deadline: the one drain takes what is there; the trickle after it is
        # never followed, even when it would end in a close.
        steps = [(HEAD_CLOSE_DELIMITED, 0.0), (BODY[:10], 2.0)]
        for i in range(10, len(BODY)):
            steps += [(BODY[i:i + 1], 0.0), (NOTHING, 0.0)]
        steps.append((b"", 0.0))
        self.assertDeadline(steps)

    def test_a_HEAD_still_to_parse_after_the_deadline_is_not_parsed(self):
        head = HEAD_CLOSE_DELIMITED
        self.assertDeadline([(head[:20], 2.0), (head[20:] + BODY, 0.0), (b"", 0.0)])

    def test_INTERIM_answers_are_not_parsed_on_after_the_deadline(self):
        final = b"HTTP/1.1 201 Created\r\n\r\n"
        self.assertDeadline([(b"HTTP/1.1 100 Continue\r\n\r\n", 2.0), (final + BODY, 0.0), (b"", 0.0)])

    def test_CHUNKS_are_not_parsed_on_after_the_deadline(self):
        first, rest = BODY[:5], BODY[5:]
        self.assertDeadline([
            (HEAD_CHUNKED, 0.0),
            (b"5\r\n" + first + b"\r\n", 2.0),
            (f"{len(rest):x}\r\n".encode() + rest + b"\r\n0\r\n\r\n", 0.0), (b"", 0.0)])

    def test_TRAILERS_are_not_parsed_on_after_the_deadline(self):
        self.assertDeadline([
            (HEAD_CHUNKED, 0.0),
            (f"{len(BODY):x}\r\n".encode() + BODY + b"\r\n0\r\n", 0.0),
            (b"X-Trailer: 1\r\n", 2.0), (b"\r\n", 0.0), (b"", 0.0)])

    def test_the_one_drain_is_held_to_the_REPLY_CAP_too(self):
        big = b"y" * (wt.REPLY_LIMIT + 1)
        with self.assertRaises(wt.Unknown) as caught:
            parse([(HEAD_CLOSE_DELIMITED, 0.0), (b"x" * 10, 2.0), (big, 0.0), (b"", 0.0)])
        self.assertEqual(caught.exception.reason, wt.TOO_LARGE)

    def test_a_RESET_is_never_the_far_ends_close(self):
        class Reset(Script):
            def recv(self, n):
                if self.next >= len(self.steps):
                    raise ConnectionResetError
                return super().recv(n)

        clock = Clock()
        with self.assertRaises(wt.Unknown) as caught:
            wt._reply(wt._Reader(Reset(clock, [(HEAD_CLOSE_DELIMITED + BODY, 0.0)]), 1.0, clock=clock))
        self.assertEqual(caught.exception.reason, wt.ENDED)


class TheHeadIsHeldToItsCaps(unittest.TestCase):
    """A cap on lines bounds the work a head can ask for, whatever pattern a later hand writes: beyond it, the
    answer is not a well-formed HTTP reply (ambiguous), even when it carries an accept."""

    def assertMalformed(self, data):
        with self.assertRaises(wt.Unknown) as caught:
            parse([(data, 0.0), (b"", 0.0)], deadline=1e9)
        self.assertEqual(caught.exception.reason, wt.MALFORMED)

    def assertParses(self, data):
        self.assertEqual(parse([(data, 0.0), (b"", 0.0)], deadline=1e9).status, 201)

    def head(self, *fields):
        return (b"HTTP/1.1 201 Created\r\n" + b"".join(f + b"\r\n" for f in fields)
                + b"Content-Length: " + str(len(BODY)).encode() + b"\r\n\r\n" + BODY)

    def test_a_head_line_LONGER_than_its_cap_is_malformed(self):
        pad = b"X-Pad: " + b"a" * (wt.HEAD_LINE - 7)
        self.assertParses(self.head(pad))
        self.assertMalformed(self.head(pad + b"a"))

    def test_MORE_field_lines_than_the_cap_is_malformed(self):
        # The cap counts the Content-Length line this head carries too.
        self.assertParses(self.head(*[b"X-N: 1"] * (wt.HEAD_FIELDS - 1)))
        self.assertMalformed(self.head(*[b"X-N: 1"] * wt.HEAD_FIELDS))

    def test_a_bare_CR_or_LF_inside_a_head_line_is_malformed(self):
        # Another reader could take a bare LF for a line's end and see a different head: never read it as one.
        self.assertParses(self.head(b"X-A: 1", b"X-B: 2"))
        for bare in (b"\n", b"\r"):
            with self.subTest(bare=bare):
                self.assertMalformed(self.head(b"X-A: 1" + bare + b"X-B: 2"))
        self.assertMalformed(b"HTTP/1.1 201 Created\nX: y\r\nContent-Length: 2\r\n\r\n{}")

    def test_a_chunk_size_line_LONGER_than_its_cap_is_malformed(self):
        def chunked(extension):
            line = f"{len(BODY):x}".encode() + extension
            return HEAD_CHUNKED + line + b"\r\n" + BODY + b"\r\n0\r\n\r\n"
        room = wt.CHUNK_LINE - len(f"{len(BODY):x}")
        self.assertParses(chunked(b";" + b"e" * (room - 1)))
        self.assertMalformed(chunked(b";" + b"e" * room))


class TheWorkIsLinear(unittest.TestCase):
    """Each family of adversarial replies is parsed at a size and at sixteen times that size, on the same machine,
    in the same test. Linear work grows about 16-fold; quadratic, about 256-fold. The test allows 64-fold: four
    times linear, a quarter of quadratic. Each size takes the best of several timed rounds of many parses, so a
    busy machine slows both sizes alike and the ratio stays put."""

    GROWTH = 16
    ALLOWED = 64

    @staticmethod
    def _once(steps):
        clock = Clock()
        try:
            wt._reply(wt._Reader(Script(clock, steps), 1e9, clock=clock))
        except wt.Unknown:
            pass

    def _cost(self, steps):
        reps = 1
        while True:  # enough repetitions that one round takes at least 20 ms
            started = time.perf_counter()
            for _ in range(reps):
                self._once(steps)
            if time.perf_counter() - started >= 0.02 or reps >= 4096:
                break
            reps *= 2
        best = float("inf")
        for _ in range(5):
            started = time.perf_counter()
            for _ in range(reps):
                self._once(steps)
            best = min(best, (time.perf_counter() - started) / reps)
        return best

    def assertLinear(self, build, size, allowed=ALLOWED):
        small, big = self._cost(build(size)), self._cost(build(size * self.GROWTH))
        self.assertLess(big / small, allowed,
                        f"{self.GROWTH}x the bytes cost {big / small:.0f}x the time "
                        f"({small * 1e3:.3f} ms -> {big * 1e3:.3f} ms)")

    @staticmethod
    def _reply_with_field(field: bytes):
        return [(b"HTTP/1.1 201 Created\r\n" + field + b"\r\nContent-Length: 2\r\n\r\n{}", 0.0)]

    def test_a_WIDE_value_of_spaces(self):
        self.assertLinear(lambda n: self._reply_with_field(b"X-Pad: a" + b" " * n + b"b"), 500)

    def test_a_WIDE_value_of_tabs(self):
        self.assertLinear(lambda n: self._reply_with_field(b"X-Pad: a" + b"\t" * n + b"b"), 500)

    def test_a_WIDE_value_of_blanks_that_never_ends_in_a_visible_byte(self):
        self.assertLinear(lambda n: self._reply_with_field(b"X-Pad: a" + b" \t" * (n // 2)), 500)

    def test_a_very_LONG_TOKEN_as_a_field_name(self):
        self.assertLinear(lambda n: self._reply_with_field(b"X" * n + b": v"), 500)

    def test_MANY_SHORT_LINES_as_interim_answers(self):
        self.assertLinear(lambda n: [(b"HTTP/1.1 100 Continue\r\n\r\n" * n
                                      + b"HTTP/1.1 201 Created\r\nContent-Length: 2\r\n\r\n{}", 0.0)], 100)

    def test_MANY_CHUNKS_with_NESTED_extensions(self):
        chunk = b'1;a="b;c=d";e;f="g\\"h"\r\nx\r\n'
        self.assertLinear(lambda n: [(HEAD_CHUNKED + chunk * n + b"0\r\n\r\n", 0.0)], 100)

    def test_a_HEAD_that_arrives_ONE_BYTE_AT_A_TIME_is_scanned_once(self):
        # Each search for the head's end resumes where the last stopped; searching from the start on every read
        # would scan a head of n bytes n times. That rescan is fast per byte (the search is native code), so its
        # square shows less steeply than a regular expression's: measured here, 82-fold at this size where the
        # linear search measured 16-fold. This family therefore allows 32-fold, twice linear.
        def trickled(n):
            data = b"HTTP/1.1 201 Created\r\nX-Pad: " + b"a" * n
            return [(data[i:i + 1], 0.0) for i in range(len(data))] + [(b"", 0.0)]
        self.assertLinear(trickled, 3800, allowed=32)


if __name__ == "__main__":
    unittest.main()
