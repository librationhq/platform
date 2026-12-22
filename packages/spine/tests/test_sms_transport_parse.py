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
#: A scripted read the far end answers with a reset.
RESET = object()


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
        if data is RESET:
            raise ConnectionResetError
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

    def test_a_CLOSE_that_arrives_ALONE_after_the_deadline_completes_a_close_delimited_answer(self):
        # The stated rule: a close-delimited body is complete at the far end's close. Here every byte of the body
        # arrived before the deadline and the close alone after it; the one drain finds the close, and the answer
        # is final (round two's reviewer, C24).
        reply = parse([(HEAD_CLOSE_DELIMITED, 0.0), (BODY, 2.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))

    def test_a_RESET_met_by_the_drain_after_the_deadline_is_never_a_close(self):
        # A close-delimited body cut by a reset is not complete, past the deadline as before it (C11).
        with self.assertRaises(wt.Unknown) as caught:
            parse([(HEAD_CLOSE_DELIMITED, 0.0), (BODY, 2.0), (RESET, 0.0)])
        self.assertEqual(caught.exception.reason, wt.ENDED)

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

    def test_a_HEAD_still_to_parse_after_the_deadline_drains_buffered_body_or_fails_deadline(self):
        # #3321: already-arrived body + EOF in the kernel buffer complete via the single non-blocking drain;
        # when nothing further has arrived, the drain still fails closed with DEADLINE.
        reply = parse([(HEAD_CLOSE_DELIMITED, 2.0), (BODY, 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))
        self.assertDeadline([(HEAD_CLOSE_DELIMITED, 2.0), (NOTHING, 0.0)])

    def test_a_HEAD_and_BODY_already_arrived_at_the_deadline_complete_through_the_drain(self):
        head = HEAD_CLOSE_DELIMITED
        reply = parse([(head[:20], 2.0), (head[20:] + BODY, 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))

    def test_INTERIM_answers_after_the_deadline_drain_buffered_final_or_fail_deadline(self):
        final = b"HTTP/1.1 201 Created\r\n\r\n"
        reply = parse([(b"HTTP/1.1 100 Continue\r\n\r\n", 2.0), (final + BODY, 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))
        self.assertDeadline([(b"HTTP/1.1 100 Continue\r\n\r\n", 2.0), (NOTHING, 0.0)])

    def test_CHUNKS_after_the_deadline_drain_buffered_rest_or_fail_deadline(self):
        first, rest = BODY[:5], BODY[5:]
        reply = parse([
            (HEAD_CHUNKED, 0.0),
            (b"5\r\n" + first + b"\r\n", 2.0),
            (f"{len(rest):x}\r\n".encode() + rest + b"\r\n0\r\n\r\n", 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))
        self.assertDeadline([
            (HEAD_CHUNKED, 0.0),
            (b"5\r\n" + first + b"\r\n", 2.0),
            (NOTHING, 0.0)])

    def test_TRAILERS_after_the_deadline_drain_buffered_end_or_fail_deadline(self):
        reply = parse([
            (HEAD_CHUNKED, 0.0),
            (f"{len(BODY):x}\r\n".encode() + BODY + b"\r\n0\r\n", 0.0),
            (b"X-Trailer: 1\r\n", 2.0), (b"\r\n", 0.0), (b"", 0.0)])
        self.assertEqual((reply.status, reply.body), (201, BODY))
        self.assertDeadline([
            (HEAD_CHUNKED, 0.0),
            (f"{len(BODY):x}\r\n".encode() + BODY + b"\r\n0\r\n", 0.0),
            (b"X-Trailer: 1\r\n", 2.0), (NOTHING, 0.0)])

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

    def test_a_STATUS_CODE_is_three_digits_and_then_a_space(self):
        # `2010` is not 201 and `4000` is not 400 (C16).
        self.assertParses(self.head())
        for line in (b"HTTP/1.1 2010 Created", b"HTTP/1.1 4000 Bad", b"HTTP/1.1 201x", b"HTTP/1.1 201\tCreated"):
            with self.subTest(line=line):
                self.assertMalformed(line + self.head()[len(b"HTTP/1.1 201 Created"):])

    def test_a_FIELD_NAME_is_a_token(self):
        # A name with a space, a leading blank (an obsolete fold) or a blank before its colon is not a token, and
        # is malformed rather than read under another name: it could otherwise hide or change the framing (C14).
        for field in (b"Content Type: x", b" X-A: 1", b"\tX-A: 1", b"X-A : 1", b"Transfer-Encoding : chunked"):
            with self.subTest(field=field):
                self.assertMalformed(self.head(field))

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


class CountingBuffer(bytearray):
    """The reader's buffer, counting what each search for a line's end must examine: from where the search starts
    to the end of the match, or to the end of the buffer when there is none. A count, not a time: it cannot flake."""

    def __init__(self):
        super().__init__()
        self.examined = 0
        self.searches = 0

    def find(self, sub, start=0, *args):
        at = super().find(sub, start, *args)
        self.searches += 1
        self.examined += (at + len(sub) - start) if at >= 0 else max(0, len(self) - start)
        return at


def one_byte_at_a_time(data: bytes):
    return [(data[i:i + 1], 0.0) for i in range(len(data))] + [(b"", 0.0)]


class TheSearchIsCountedNotTimed(unittest.TestCase):
    """THE PROPERTY, AS A COUNT. Each reply arrives one byte per read, the shape that makes a search from the start
    cost the square of the head. The bytes the searches examine must stay within four times the reply's length
    (each search after a read examines the new byte and the three before it; measured exactly here: at most 4x),
    and the buffer must be the same object at the end: extended in place, never rebuilt by copying."""

    LIMIT = 4

    def assertScannedOnce(self, data: bytes):
        clock = Clock()
        reader = wt._Reader(Script(clock, one_byte_at_a_time(data)), 1e9, clock=clock)
        buffer = reader.buf = CountingBuffer()
        try:
            wt._reply(reader)
        except wt.Unknown:
            pass
        self.assertIs(reader.buf, buffer, "the reply's buffer was rebuilt, not extended in place")
        self.assertGreater(buffer.searches, 0)  # not vacuous: the searches were counted
        self.assertLessEqual(buffer.examined, self.LIMIT * len(data),
                             f"{len(data)} bytes made the searches examine {buffer.examined}")

    def test_a_HEAD_that_never_ends(self):
        self.assertScannedOnce(b"HTTP/1.1 201 Created\r\nX-Pad: " + b"a" * 4000)

    def test_MANY_INTERIM_answers(self):
        self.assertScannedOnce(b"HTTP/1.1 100 Continue\r\n\r\n" * 300
                               + b"HTTP/1.1 201 Created\r\nContent-Length: 2\r\n\r\n{}")

    def test_MANY_CHUNKS_with_NESTED_extensions(self):
        chunk = b'1;a="b;c=d";e;f="g\\"h"\r\nx\r\n'
        self.assertScannedOnce(HEAD_CHUNKED + chunk * 300 + b"0\r\n\r\n")

    def test_a_WIDE_header_value(self):
        self.assertScannedOnce(b"HTTP/1.1 201 Created\r\nX-Pad: a" + b" " * 7000
                               + b"b\r\nContent-Length: 2\r\n\r\n{}")


class TheWorkIsLinear(unittest.TestCase):
    """THE WORK INSIDE ONE LINE, AS A TIME, where no count reaches: splitting, partitioning, stripping and checking
    a field are native calls, and a pattern that backtracks (round one's) spends its time inside one of them. Each
    family is parsed at a size and at sixteen times that size, in the same test; linear work grows about 16-fold,
    round one's pattern grew about 250-fold.

    **ON THE THREAD'S CPU CLOCK (`time.thread_time`), NEVER THE WALL CLOCK.** Round two's reviewer measured the
    wall clock failing this test on a loaded machine with no fault in the parser (A3): while the larger size ran,
    other processes took the CPU, and the wall clock counted their time as the parser's. The thread's CPU clock
    counts only the time this thread ran, so another process's load does not enter the ratio. Each allowance below
    is set from measurement, idle and under load (the pull request's table), with headroom over the largest ratio
    seen."""

    GROWTH = 16
    #: Each family's allowance, from measurement on the thread's CPU clock: 30 runs idle and 30 under load (ten
    #: copies of the measurement at once beside twelve CPU burners, on ten cores). Largest ratio seen, idle /
    #: loaded: spaces 2.21 / 3.52, tabs 2.15 / 3.97, blanks 4.93 / 8.22, token 3.69 / 5.52, trickled 16.19 /
    #: 23.24. Each allowance is about three to four times the largest seen under load, and far below round one's
    #: pattern (about 250-fold on spaces and tabs).
    ALLOWED = {"spaces": 16, "tabs": 16, "blanks": 32, "token": 16, "trickled": 64}

    @staticmethod
    def _once(steps):
        clock = Clock()
        try:
            wt._reply(wt._Reader(Script(clock, steps), 1e9, clock=clock))
        except wt.Unknown:
            pass

    def _cost(self, steps):
        reps = 1
        while True:  # enough repetitions that one round takes at least 20 ms of this thread's CPU
            started = time.thread_time()
            for _ in range(reps):
                self._once(steps)
            if time.thread_time() - started >= 0.02 or reps >= 4096:
                break
            reps *= 2
        best = float("inf")
        for _ in range(5):
            started = time.thread_time()
            for _ in range(reps):
                self._once(steps)
            best = min(best, (time.thread_time() - started) / reps)
        return best

    def ratio(self, build, size):
        return self._cost(build(size * self.GROWTH)) / self._cost(build(size))

    def assertLinear(self, family, build, size):
        small, big = self._cost(build(size)), self._cost(build(size * self.GROWTH))
        self.assertLess(big / small, self.ALLOWED[family],
                        f"{self.GROWTH}x the bytes cost {big / small:.0f}x the CPU time "
                        f"({small * 1e3:.3f} ms -> {big * 1e3:.3f} ms)")

    @staticmethod
    def _reply_with_field(field: bytes):
        return [(b"HTTP/1.1 201 Created\r\n" + field + b"\r\nContent-Length: 2\r\n\r\n{}", 0.0)]

    FAMILIES = {
        "spaces": (lambda n: TheWorkIsLinear._reply_with_field(b"X-Pad: a" + b" " * n + b"b"), 500),
        "tabs": (lambda n: TheWorkIsLinear._reply_with_field(b"X-Pad: a" + b"\t" * n + b"b"), 500),
        "blanks": (lambda n: TheWorkIsLinear._reply_with_field(b"X-Pad: a" + b" \t" * (n // 2)), 500),
        "token": (lambda n: TheWorkIsLinear._reply_with_field(b"X" * n + b": v"), 500),
        "trickled": (lambda n: one_byte_at_a_time(b"HTTP/1.1 201 Created\r\nX-Pad: " + b"a" * n), 3800),
    }

    def test_a_WIDE_value_of_spaces(self):
        self.assertLinear("spaces", *self.FAMILIES["spaces"])

    def test_a_WIDE_value_of_tabs(self):
        self.assertLinear("tabs", *self.FAMILIES["tabs"])

    def test_a_WIDE_value_of_blanks_that_never_ends_in_a_visible_byte(self):
        self.assertLinear("blanks", *self.FAMILIES["blanks"])

    def test_a_very_LONG_TOKEN_as_a_field_name(self):
        self.assertLinear("token", *self.FAMILIES["token"])

    def test_a_HEAD_that_arrives_ONE_BYTE_AT_A_TIME_is_scanned_once(self):
        # The property is witnessed by count (`TheSearchIsCountedNotTimed`). This timing test stays because round
        # two's reviewer drives it by name through `_cost` and this module's `time` (their A3 test); on the CPU
        # clock it passes theirs unchanged.
        self.assertLinear("trickled", *self.FAMILIES["trickled"])


if __name__ == "__main__":
    unittest.main()
