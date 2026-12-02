"""ESSENTIAL JOURNEY 2, FAILURE PATH — UNAVAILABLE STAFF: the assignment's
own ack clock, walked for real.

**THE UNIT (the capability ledger's J-2.unavailable, the arm journey 2
leaves out).** `test_journey_2_operator_accepts.py` hands a card to a seat
that never answers and redirects it, but it does not sleep, so the
assignment's own ack clock (`escalation.py`'s ack arm, `assign.
stale_escalated`) never runs out there. Here it does. A report is routed
to Loop Hall's desk; a named dispatcher hands it to a seat on the smallest
clock the assign route takes (`ack_minutes: 1`), and the row's ack clock
is asserted to be exactly that minute; nobody acknowledges; the module
waits on the database's own clock until its `now()` passes the row's
deadline; the worker's beat opens the `assignment_ack` task and the page
lane records a page to the on-call contact; the dispatcher redirects the
hand-off with a reason, and the named human who takes it acknowledges.
Then the night desk answers the ack clock: a seat that is not the card's
assignee, assigner, reassigner, absent seat or reporter, and that none of
the card's staged words and none of its assignment, task or page rows
names before its own answer (asserted); the dispatcher answers the routed
clock ① opened. Each answers under a session older than the
latest sign-in, and each answer's record names the session that gave it.
Journey 2's campus (its `setUpClass`, borrowed whole), ONE class, ONE
method: every beat is campus-wide, so a leg split into its own test would
be walked by another test's beat. What the docstring and comments say of
the product, the register or another file is said of the base, `7d9185ac`.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (journey 2's rule, kept): each
seat acts through an HTTP route that presents a session cookie, except
the two routes that present none: the intake route, which carries the
member's report, and the login route, which mints the cookie; every
machine act is `worker.beat` with the campus's REAL window. This
module's own SQL only READS; journey 2's borrowed `setUpClass` seeds the
campus by SQL. No assignment, task, page or seal is written by hand, no
deadline is moved, and no clock is mocked.

**THE CLOCK IS MIXED, ON PURPOSE (said once):** the beats run at journey
2's story time (after hours by the real window, so the page lane's
window gate is open), while the assignment's clock is real wall time: the
assign route sets `ack_deadline` from its own wall clock plus the minute,
and the ack sweep compares it with the database's `now()`. Routing seals
the routed clock's deadline from the beat's story time `NOW`; the story
then moves its own clock one microsecond past that sealed deadline (read
from the seal) and runs every later beat there, so ①'s routed clock has
breached, once, by that beat whichever clock the sweep compares the sealed
deadline with (issue 1055). ② bounds the route's reading of its own clock:
the row's `assigned_at` must fall inside the assign request on this
process's clock, which is the route's, since the client runs the app in
this process.

**THE LEGS — each asserts the property and the refusal that proves it:**

| leg | property | refusal |
|---|---|---|
| ① the routed card | one beat routes the report, `(active, owner_assigned)`; of that beat and the next, which runs one microsecond past the deadline routing sealed, exactly one opens the routed clock's task (`card_waiting_owner_assigned`) and pages it, once: that task's own page row, read whole, is an unanswered, unsealed `escalation_task` page of the task and the card to the on-call contact on `seam`, sent inside the beat that opened the task by the database's `now()`, its own ack clock 30 minutes; its staged page seal exactly, as written, the routed clock's kind, the row's `page_id`, the product's own rendering of the row's `ack_deadline`, `escalation_task`, the task, the on-call contact, `seam` and `paging.sweep`; the row, the seal and the task's id held as the privacy paragraph below states | the ack legs read tasks by kind (`assignment_ack`) and the breach's page row and seal by subject (the ack task), and arm 1 never pages a task twice, so this task satisfies none of them; ④ answers it by its own id |
| ② the one-minute hand-off | the dispatcher assigns to the seat that never answers with `ack_minutes: 1` (200, `assigned_by` the dispatcher); the row's `ack_deadline - assigned_at` is exactly one minute and its `assigned_at` lies between this process's clock read just before the assign request and just after it returns, both read before anything else reads the row; the database's `now()` is before the row's `ack_deadline` | CONTROLS: a beat at once opens no ack task (`ack_tasks == 0`) and the open clocks list none for the card; one more beat, at the first poll reading within `MARGIN` (10 s) before the deadline, opens no ack task and sends no page, and the open clocks list none: the ack clock does not fire more than 10 s before its deadline |
| ③ the real minute | polled by the database's `now()` until `now() > ack_deadline` (bounded at 90 s from the assign), that deadline being the one minute ② asserted; then ONE beat opens ONE `assignment_ack` task (`ack_tasks == 1`) and records ONE page (`pages_sent == 1`); `stale_pending` is set; `assign.stale_escalated` is staged once, its payload exactly, as written, the first assignment, the absent seat, the kind, the task, the product's own rendering of the row's `ack_deadline` and `escalation.sweep`, and after the next beat it is folded, exactly once, its payload the staged one less `_actor`, as written, which the fold moves to the actor columns; the ack task's own page row, read whole and asserted as ①'s is, sent inside the breach beat; its staged page seal exactly, as written, the kind, the row's `page_id`, the product's own rendering of the row's `ack_deadline`, `escalation_task`, the task, the on-call contact, `seam` and `paging.sweep`; after the next beat the card holds exactly two sealed `page.sent` words, ①'s and this one, each its own staged seal less `_actor`, as written, sealed under `paging.sweep`; each page row and payload this leg reads is held as the privacy paragraph below states, and nothing is claimed of the other reads it names | ONCE: the next beat opens no second task and sends no second page, and exactly one `assignment_ack` task stays open |
| ④ the redirect and the answers | the dispatcher redirects with a typed reason (`reassigned_by` the dispatcher; rows `[(absent, reassigned), (assignee, assigned)]`); the redirect leaves the ack clock open, as built, and the routed clock open; the night desk signs in, then the assignee signs in and acknowledges (200); the night desk answers the ack clock under its own earlier session (200), and the dispatcher answers the routed clock under the desk's (200), so neither answer is given under the latest sign-in, and one comes from the night desk, which none of the card's staged words (the redirect's among them) and none of its assignment, task or page rows names before its own answer; each task's `resolved_by` is the handle of the session that answered it, the night desk's and the dispatcher's | a second answer, the assignee's under her own session, is 409 and leaves `resolved_by` as it was; one more beat opens no ack task on the redirected-away row, whose deadline has passed, and no routed task on the card the assignee acknowledged |

**LEGS NOT WALKED — left out, each with its reason; none is stubbed:**
  * **The page's own ack clock** (`page.stale_escalated`): ①'s and ③'s
    page rows carry it at 30 minutes, and the walk never waits for it: its
    one wait is the assignment's minute, bounded by `BOUND` from the assign.
  * **Page delivery:** the page is recorded on `channel = 'seam'` (the
    on-call contact's channel, which 0120's CHECK on
    `spine.oncall_contacts.channel` holds to `seam`; the page copies it),
    never delivered and never answered here; journey 2 walks the answer.
  * **Seat binding:** any witnessed seat may answer a page addressed to the
    on-call contact; nothing here binds a seat to the page.
  * **The backup seat:** nothing assigns or pages a backup, and the shield
    officer's backup seat does not exist (G-A16-b).
  * **The export and the verifier:** this module runs no export, so it is
    off the verifier's OpenSSL path. Its beats sign anchors with the local
    test authority (`_authority`, `openssl`), and nothing verifies them.

**WHAT THIS CANNOT DO.** The model is a stub (the living loop's
`_confident`); the SMS wire is the living loop's fake.
The row's ack clock is exactly the minute the route was given (② asserts
it), and the poll waits on the database's own clock until `now()` passes
it; what that wait costs in wall time is measured per run, never asserted
here. The route computes the deadline on the host's clock and the sweep
judges it on the database's: if the database's clock runs ahead of the
host's by the minute or more, ② fails at its first clock reading, and if
it runs behind by more than about 30 s, ③'s `BOUND` fails; either clock
case is an environment fault, not a product verdict. (②'s length
assertion and its bound on `assigned_at` both run before its first clock
reading, so a route that sealed the clock short fails at the length, and
a route whose clock was set back to before the request began, which a
deadline sealed already past would need, fails at the bound. What can
still reach that reading is the clock case just named, or a write that
moved the row between ②'s read and that reading: nothing in this module
acts in between, and no beat organ writes the assignment row's
`ack_deadline` at this unit's base.)
The late control refuses, in every run, every ack arm that fires more than
`MARGIN` early on the walked one-minute clock. An arm early by less than
about `MARGIN`, less one poll step (about 1 s) and the late beat's wall,
passes in every run; between the two, the verdict depends on where the poll
reading falls. If the late beat and its clock read end past the deadline, or
no poll reading falls within the margin, the module fails with a TIMING
FAULT, never a pass; a product write that moved `ack_deadline` earlier would
land there too (no beat organ writes the assignment row's `ack_deadline` at
the base), so the label names the likely cause, not a proven one.
That residual is set by the walked one-minute clock: an arm whose
earliness is a share of the clock passes, for example one that fires at
88 % of it, 7.2 s early here and 3.6 minutes early on a 30-minute clock.
Only a database-clock seam in the assign route, a product change, closes
it. Beside it, an arm keyed on a borrowed constant equal to the walked
length (one minute after the hand-off, say, whatever the row's own
clock) is not refused either: a walk with one clock length cannot tell
it from the row's own deadline, and only a second hand-off on a longer
clock would.
The answering session is witnessed against four wrong rules, each of
which this walk tells apart from the session: a fixed handle, the latest
sign-in, the task's responsible party (the current assignee for the ack
clock, the newest assignment's assigner for the routed one), and that
rule swapped. A rule that ignores the presented session yet happens to name
the night desk for the first answer and the dispatcher for the second
(one keyed on the order of the answers, say) is not refused. The answers
are given one at a time, so a route that took the answering handle from
state shared across the process, written from each request's session,
rather than from the request itself, is not refused either: only answers
given at the same moment would tell the two apart, and none are given so
here.
The hand-off's start and its minute are both pinned on the host's clock:
② asserts the row's `assigned_at` inside the assign request on this
process's clock, which is the route's, with no allowance for skew, and
the minute's length beside it, so a route whose clock is set back to
before the request began, or whose minute is short, is refused at ②.
What remains is the two-clock seam named above: the sweep compares the
deadline with the database's `now()`, and the skew cases are environment
faults.
Privacy is claimed of eight records exactly: both escalation page rows,
read whole; ①'s and ③'s staged page seals; the staged ack seal; the
folded ack seal with its two actor columns; and both sealed `page.sent`
words with theirs. Each is held three ways. Every value the walk
determines is pinned whole by an equality. Every clock stamp and
generated id is checked as raw text against the exact form the product
writes: each staged `ack_deadline` is, character for character, the
product's own rendering of its instant; each page row's `sent_at` and
`ack_deadline` is the database's rendering at full width, with at most
six fraction digits, before it is parsed; and each id is a canonical
random uuid where this module first holds it. Then one scan reads every key and
every value of each record, skipping no field, for each resident identifier the
campus's fixtures name (each resident's ref, SMS number and address, the
reporter's address, and every ref and endpoint `spine.member_contacts` holds):
each as written, in any letter case, and each number as its digits alone and as
its last seven digits, with the separators `pii.py`'s two telephone patterns
admit removed, so a number is found in each notation those patterns admit, bare
or after a URI's scheme. The scan decodes nothing, so not every form `pii.py`
recognises is read: a dialling URI grouped by `/` or `%2D`, or an address with
a percent-encoded character, is not. Outside the claim, in plain words: those
forms; an identifier hidden inside a value that already passes those checks, in
an encoding the scan does not read (a resident's number turned into an id's hex
digits by another base, written reversed, or spread across fields); and every
other read this module makes, among them: the console's ledger of the card at
③, which lawfully returns the report's own actor, the reporter's address; ④'s
SQL reads for the night desk, where only a word's literal or a table's name
leaves the database; the console's list of open clocks and the routes' own
responses, read by key (each id taken from them is checked as above); and the
staged rows' and sealed words' other columns, which are not read.

**RED-FIRST — MEASURED on this module's code at its doored head, over main
`7d9185ac`'s product bytes: thirty-five sabotages and one fixture
change, each applied to the tree for one run, the module run, and the
files restored; all thirty-six RED, each at the assertion it targets:**
  * R1, both escalation page seals stage an `ack_deadline` carrying a
    resident's SMS digits, less `+`, after its six fraction digits
    (`paging.py` `_page`; a parse drops them): RED at ①'s staged
    page-seal equality;
  * R1k, R1 keyed on ③'s page alone (`if extra.get("kind") ==
    "assignment_ack":`): RED at ③'s staged page-seal equality;
  * R1a, the ack arm stages the ack seal's `ack_deadline` the same way
    (`escalation.py`): RED at the staged ack-seal equality;
  * R2, each escalation page row inserted with a version-4-valid
    `page_id` whose last group is a resident's SMS digits, zero-padded
    (`paging.py` `_page`): RED at the scan in ①'s page-row read;
  * R3, the ack task inserted with such an id (`escalation.py`
    `open_task`, `assignment_ack` only): RED at the scan of the staged ack
    seal;
  * F1, the open-clocks list returns each task id upper-cased
    (`escalation.py` `read_stale_tasks`): RED at the id check of ①'s
    routed task;
  * S1, the ack arm never selects (`escalation.py`, the ack query's WHERE
    gains `AND false`): RED at ③'s `ack_tasks == 1`;
  * S2, the deadline dropped (`AND a.ack_deadline < now()` removed): RED at
    ②'s control at once;
  * S3, the state filter widened to `a.state IN ('assigned','reassigned')`:
    RED at ④'s last beat, a second task on the redirected-away row;
  * S4, the ack breach never paged (`paging.py` arm 1 gains
    `AND t.kind <> 'assignment_ack'`): RED at ③'s page assertion;
  * P1, P1g and P1h, the ack arm early by 30 s, by `MARGIN` + 5 s and by
    `MARGIN` + 1 s (`a.ack_deadline < now() + interval '30 seconds'`,
    then `'15 seconds'`, then `'11 seconds'`): each RED at ③'s late
    control;
  * P2, the ack arm 20 s late (`- interval '20 seconds'`): RED at ③'s
    `ack_tasks == 1`;
  * P8 and P12, the assign route's clock shortened (`console_api.py`'s
    `timedelta(minutes=body.ack_minutes)` becomes `timedelta(seconds=30 *
    body.ack_minutes)`, then `timedelta(seconds=body.ack_minutes)`): each
    RED at ②'s one-minute assertion;
  * P8b, the assign route's clock set back (`console_api.py`'s `now`
    becomes `datetime.now(timezone.utc) - timedelta(seconds=30)`, the
    minute's length kept): RED at ②'s bound on `assigned_at`;
  * P5B, the staged page seal carries a resident's SMS number (`paging.py`
    `_page` sets an `escalation_task` seal's `contact` from
    `spine.member_contacts`): RED at ①'s staged page-seal equality, the
    first escalation page it reaches;
  * P5Bk, P5B keyed on ③'s page alone (`if extra.get("kind") ==
    "assignment_ack":`): RED at ③'s staged page-seal equality;
  * P13 and P14, ①'s page alone (`_page`, keyed on the routed clock's
    kind) stages as `contact` a resident's SMS number without its leading
    `+`, or another seat's handle: each RED at ①'s staged page-seal
    equality;
  * O6 and P9, every escalation page row answered by a resident's ref
    (`_page` UPDATEs the new row to `acked_at = now()` and `acked_by` the
    first `member_ref` in `spine.member_contacts`; or its INSERT writes
    the row born so answered): each RED at ①'s page row;
  * O6k, O6 for the `assignment_ack` page only: RED at ③'s page row;
  * P10, the fold seals `page.sent` with its `contact` replaced by a
    resident's SMS endpoint (`store/fold.py`): RED at the sealed
    `page.sent` equality;
  * P6 and P6b, the resolve route records a fixed handle (`actor_ref=
    "r-okafor"`, then `"dean-rivera"`) instead of the session's: each RED
    at ④'s `resolved_by` per task;
  * P6c, P6d and P6e, the resolve route records a handle it does not take
    from the session: the task's responsible party read from the database
    (the current assignee for an `assignment_ack` task, else the newest
    assignment's `assigned_by`), the latest sign-in in the process
    (`session.py`'s `login` keeps it in a module global), or the two
    derivations swapped: each RED at ④'s `resolved_by` per task;
  * P7, the redirect closes the open ack task (`assign/store.py`
    `reassign`): RED at ④'s "the redirect changed the open ack clock";
  * O1, the ack seal gains a `card_id` key (`escalation.py`): RED at ③'s
    staged ack seal equality;
  * O3, the fold drops `ack_deadline` from the sealed ack word
    (`store/fold.py`): RED at the folded ack seal equality;
  * O5, the redirect also closes the routed task (`assign/store.py`
    `reassign`): RED at ④'s "the routed clock is not open at ④";
  * O4b, the routed arm admits an acknowledged card and an acknowledged
    assignment (`escalation.py`, both clauses): RED at ④'s last beat's
    routed count;
  * K3r, a fixture change rather than a product sabotage: the redirect's
    reason ends with the night desk handing the corridor on: RED at ④'s
    read of the card's records for the night desk, naming
    `assign.reassigned`.
The scan of ①'s page row is the first assertion that a resident's digits
inside a format-valid page id reach (R2), and the scan of the staged ack
seal the first that such digits in the ack task's id reach (R3); ③'s
page row's scan is the first for its own page id alone. The scans of
the two staged page seals, the folded ack seal and the sealed words are
backstops: each of their values is a fixture, a value already scanned,
as written, or the product's rendering of a stamp already scanned, so no
hunk here turns one red first.

**Not sabotaged, so not measured here:** the one page per subject (0120's
unique constraint), the one open task per kind (0115's partial unique
index), and the resolve route's 409, with `resolved_by` left as it was
after it; the upper side of ②'s bound on `assigned_at` (a route clock
set ahead); ②'s and the late control's
`_open == []` (neither can fire first: a beat that opens a task also
counts it); the page rows' key sets, their 30-minute clocks and their
`sent_at` bounds; the count of sealed `page.sent` words; the floor of ④'s
read for the night desk (exactly one staged `assign.reassigned`), and
its three row reads (the assignment, task and page rows; only its
staged-words read is reached, by K3r); the three distinct sessions;
ONCE's counts and `stale_pending`; the redirect's, the acknowledgment's
and both answers' 200s; the backstop scans (the two staged page seals',
the folded ack seal's and the sealed words', which no hunk reaches
first); ③'s page row's scan; the id checks of the card, the assignment
and the ack task (F1 is refused first at ①'s routed task); each page
row's raw checks of `sent_at` and `ack_deadline` (no hunk here makes
the database write either stamp in another form, as a change of the
column's type would); and each page row's raw check of `page_id` (no
hunk here inserts a page id that is not a canonical version-4 uuid, as
an explicit id of another version would; R2's ids are canonical
version-4 uuids).
"""
import json
import pathlib
import re
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api.session import SESSION_COOKIE  # noqa: E402
# The register's own telephone patterns; `SEPARATORS` is matched by hand.
from packages.spine.pii import FICTIONAL_LOCAL_PHONE, PHONE  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_2_operator_accepts as j2  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.window import assemble_window  # noqa: E402

T1, NOW, DISPATCHER, ABSENT, ASSIGNEE, ONCALL = (
    j2.T1, j2.NOW, j2.DISPATCHER, j2.ABSENT, j2.ASSIGNEE, j2.ONCALL)
ACK = "assignment_ack"
#: Journey 2's third seat. Its `setUpClass` seeds it active, and only
#: journey 2's own method marks it left, which this module never runs, so
#: here it is an active, witnessed seat. It is not the card's assignee,
#: assigner, reassigner, absent seat or reporter, and ④ asserts that none
#: of the card's staged words and none of its assignment, task or page rows
#: names it before its own answer, whose record then names it.
NIGHT = j2.LEFT
#: `spine.pages`' fifteen columns at this unit's base (twelve from 0120,
#: three from the page-retirement migration, #1066), so a page row read
#: whole refuses a column not named.
PAGE_COLUMNS = {"page_id", "tenant_id", "subject_kind", "subject_id",
                "card_id", "contact_ref", "channel", "sent_at",
                "ack_deadline", "acked_at", "acked_by", "stale_sealed_at",
                "retired_at", "retired_by", "retired_act"}
#: The database's `now()`, read through a tenant-bound row of the card.
DB_NOW = ("SELECT now() FROM spine.cards WHERE tenant_id = %s AND "
          "card_id = %s")
#: The bound on the real minute, in seconds from the assign.
BOUND = 90
#: The late control's margin, in seconds of the database's clock: one more
#: beat is taken at the first poll reading that puts `now()` within MARGIN
#: of the deadline, so an ack arm early by more than MARGIN is refused.
#: The beat and the clock read after it must both land before the deadline.
#: On the macOS host this was written on, the six beats of one run took
#: 0.047-0.328 s each and the poll reads about once a second; on a heavily
#: loaded host the late control's TIMING FAULT has fired. ponytail: a fixed
#: margin; the residual (an arm early by up to about MARGIN) closes only
#: with a database-clock seam in the assign route.
MARGIN = 10
#: Every member identifier this campus's fixtures name: each resident's
#: ref, SMS number and address, and the reporter's address. `_screen` adds
#: every ref and endpoint `spine.member_contacts` holds, so a seed this
#: list misses is screened too.
MEMBERS = (*loop.EP, *loop.EP.values(), *loop.MAIL.values(), j2.REPORTER)
#: A generated id as the product writes it: a version-4 uuid, rendered
#: canonically (lower-case hex, full width) by `str()`, psycopg and
#: `to_jsonb` alike; each id M checks comes from `gen_random_uuid()`.
UUID4 = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
#: A `timestamptz` as `to_jsonb` writes it: the session's offset, the
#: fraction's trailing zeros trimmed, no fraction on a whole second, and
#: never more than six fraction digits, so a parse after this drops nothing.
STAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?[+-]\d{2}:\d{2}")
#: Every separator `pii.PHONE` and `pii.FICTIONAL_LOCAL_PHONE` admit
#: (whitespace, `+`, `.`, `-`, parentheses), matched to them by hand: with
#: them removed, a number's digits are found in each notation they admit,
#: bare or after a URI's scheme; a URI grouped by `/` or `%2D` is not read.
SEPARATORS = re.compile(r"[\s+.\-()]")


def needles(identifiers):
    """Each resident identifier as (form, needle, separators removed?),
    never printed: every identifier as written, matched in any letter case
    (an address in any case, and the `mailto:`, `sms:` and `tel:` URIs that
    contain one); and, for each one the register reads as a telephone
    number, its digits alone and its last seven (the fiction's local
    number). A ref or an address has no digits-alone form."""
    out = []
    for ident in sorted(set(identifiers)):
        data = ident.encode("utf-8", "surrogatepass")  # as pii.py reads
        phone = PHONE.search(data) or FICTIONAL_LOCAL_PHONE.search(data)
        kind = ("a resident's number" if phone else
                "an address" if "@" in ident else "a ref")
        out.append((f"{kind}, as written in any case", ident.casefold(),
                    False))
        if phone:
            digits = re.sub(r"\D", "", ident)
            # No short needle: one of under seven digits would match noise.
            assert len(digits) >= 7, "a seeded number has under seven digits"
            out.append((f"{kind}, digits alone", digits, True))
            out.append((f"{kind}, its last seven digits", digits[-7:], True))
    return out


# ponytail: a raw-text substring scan, so an identifier re-encoded inside a
# value that already passes the pins (another base, reversed, split across
# fields) is outside it, as the privacy paragraph says; the upgrade is a
# decoder per encoding, which cannot converge. By chance, a random id or
# stamp holds a seeded number's last seven digits with odds of about 2.6e-6
# a run per number (six distinct ids x 26 seven-character windows x 16**-7
# = 5.8e-7, plus five distinct stamps x 4 seven-digit windows x 1e-7 =
# 2e-6), about 1e-5 a run for four numbers; such a hit is red, never green.
def scan(record, forms, at="record"):
    """Every (field, form) where a needle lies inside ONE field's raw text:
    each key and each value, recursively; never the value itself, and a key
    that matches is named by its position."""
    def found(text):
        low, bare = text.casefold(), SEPARATORS.sub("", text)
        return [f for f, n, sep in forms if n in (bare if sep else low)]
    if isinstance(record, dict):
        hits = []
        for i, (k, v) in enumerate(record.items()):
            named = found(str(k))
            here = f"{at}.<key {i}>" if named else f"{at}.{k}"
            hits += [(f"{here} (the key)", f) for f in named]
            hits += scan(v, forms, here)
        return hits
    if isinstance(record, list):
        return [h for i, v in enumerate(record)
                for h in scan(v, forms, f"{at}[{i}]")]
    text = record if isinstance(record, str) else json.dumps(record)
    return [(at, f) for f in found(text)]


class UnavailableStaff(unittest.TestCase):
    # Journey 2's campus and reads, and the living loop's sign-in, report,
    # authority and teardown, reused whole.
    setUpClass = j2.OperatorAccepts.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _beat = j2.OperatorAccepts._beat
    _card = j2.OperatorAccepts._card
    _assignments = j2.OperatorAccepts._assignments
    _sealed = j2.OperatorAccepts._sealed
    _post_as = j2.OperatorAccepts._post_as
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _authority = loop.LivingLoop._authority

    # ── the reads a witness is allowed ──────────────────────────────────
    def _read(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, (T1, *args))
            return cur.fetchall()

    def _open(self, card_id, kind):
        """The card's open clocks of one kind, by the console's own (gated)
        read, under whatever cookie the client holds."""
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        return [t["task_id"] for t in r.json()["tasks"]
                if t["card_id"] == card_id and t["kind"] == kind]

    def _clock(self, assignment_id):
        """The database's `now()`, the row's `ack_deadline`, and whether the
        first is past the second, in one statement."""
        [row] = self._read(
            "SELECT now(), ack_deadline, now() > ack_deadline FROM "
            "spine.assignment_states WHERE tenant_id = %s AND "
            "assignment_id = %s", assignment_id)
        return row

    def _staged(self, card_id, literal):
        return [p for (p,) in self._read(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s ORDER BY staging_seq",
            card_id, literal)]

    def _screen(self, record, what):
        """The scan of one record in the claim, run after its equalities:
        every field, for `MEMBERS` and every ref and endpoint in
        `spine.member_contacts`, read now, in every form `needles` makes.
        A failure names the field and the form, never the value."""
        seeded = {*MEMBERS, *(v for row in self._read(
            "SELECT member_ref, endpoint FROM spine.member_contacts "
            "WHERE tenant_id = %s") for v in row)}
        self.assertEqual(scan(record, needles(seeded)), [],
                         f"{what} carries a resident identifier (field, form)")

    def _raw(self, what, value, form):
        """A clock stamp or generated id, checked as raw text against the
        exact form the product writes, whole, before anything parses it.
        The typed reads (`_clock`, `DB_NOW`, the interval and `assigned_at`)
        return typed columns, not text, so this does not apply to them."""
        self.assertTrue(isinstance(value, str) and form.fullmatch(value),
                        f"{what} is not raw text in the exact form written")

    def _page_row(self, leg, subject_id, card_id, lo, hi):
        """One escalation page row, read WHOLE (`to_jsonb`, so a column
        added later fails the key set instead of going unread): `page_id`,
        `sent_at` and `ack_deadline` checked as raw text in the form the
        database writes; every value but `page_id`, which the caller pins
        against the page's staged seal, is
        asserted, the timestamps bounded, then the row screened. `lo` and
        `hi` are the database's `now()` read on either side of the beat
        that paged it."""
        [(row,)] = self._read(
            "SELECT to_jsonb(p) FROM spine.pages p WHERE p.tenant_id = %s "
            "AND p.subject_id = %s", subject_id)
        self.assertEqual(set(row), PAGE_COLUMNS, f"{leg}: the row's columns")
        self._raw(f"{leg}: the row's page_id", row["page_id"], UUID4)
        for k in ("sent_at", "ack_deadline"):
            self._raw(f"{leg}: the row's {k}", row[k], STAMP)
        self.assertEqual(
            {k: v for k, v in row.items()
             if k not in ("page_id", "sent_at", "ack_deadline")},
            {"tenant_id": T1, "subject_kind": "escalation_task",
             "subject_id": subject_id, "card_id": card_id,
             "contact_ref": ONCALL, "channel": "seam", "acked_at": None,
             "acked_by": None, "stale_sealed_at": None, "retired_at": None,
             "retired_by": None, "retired_act": None},
            f"{leg}: the row is not an unanswered, unsealed page of this "
            f"task to the on-call contact on seam")
        sent, due = (datetime.fromisoformat(row[k])
                     for k in ("sent_at", "ack_deadline"))
        self.assertEqual(due - sent, timedelta(minutes=30),
                         f"{leg}: the page's own ack clock is not the 30 "
                         f"minutes oncall_page_ack sets")
        self.assertTrue(lo <= sent <= hi, f"{leg}: the page was not sent "
                        f"inside the beat that paged it: {lo} <= {sent} "
                        f"<= {hi}")
        self._screen(row, f"{leg}'s row")
        return row

    # ── THE MORNING NOBODY ANSWERS ──────────────────────────────────────
    def test_an_UNANSWERED_HAND_OFF_BREACHES_ITS_OWN_ACK_CLOCK_and_a_NAMED_DISPATCHER_REDIRECTS_IT(  # noqa: E501
            self):
        self.sign, _, _ = self._authority()
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(NOW), "after_hours",
                         "the story's 07:00 is not before the desk opens")

        # ── ① THE ROUTED CARD. One beat routes it; the story's clock then
        # passes the deadline routing sealed (read from the seal) and stays
        # past it for every later beat. Of routing's beat and the beat past
        # the deadline, exactly one opens the routed clock's task and pages
        # it, once (journey 2's ②): routing's own beat when the sweep
        # compares the sealed deadline with the database's `now()`, the beat
        # past it when the sweep compares it with the beat's clock (issue
        # 1055).
        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        self._raw("the intake route's card id", card, UUID4)
        [[b1_lo]] = self._read(DB_NOW, card)
        b1 = self._beat(loop._confident)
        [[b1_hi]] = self._read(DB_NOW, card)
        self.assertEqual(self._card(card), ("active", "owner_assigned"))
        later = loop.past_the_sealed_ack_deadline(self.conn, card)
        [[beyond_lo]] = self._read(DB_NOW, card)
        beyond = self._beat(now=later)
        [[beyond_hi]] = self._read(DB_NOW, card)
        self.assertEqual(
            sorted((b["stale"]["routed_tasks"], b["page"]["pages_sent"])
                   for b in (b1, beyond)), [(0, 0), (1, 1)],
            f"the routed clock was not opened and paged ONCE, on one beat, "
            f"by routing's beat or by the beat past the sealed deadline: "
            f"{b1} {beyond}")
        # The database's `now()` on either side of the beat that paged.
        [(paged_lo, paged_hi)] = [(lo, hi) for b, lo, hi in (
            (b1, b1_lo, b1_hi), (beyond, beyond_lo, beyond_hi))
            if b["stale"]["routed_tasks"]]
        self._sign_in(DISPATCHER)
        desk = self.client.cookies.get(SESSION_COOKIE)
        routes = self._open(card, "card_waiting_owner_assigned")
        self.assertEqual(len(routes), 1, routes)
        [routed] = routes
        self._raw("the open clocks' routed task id", routed, UUID4)
        page1 = self._page_row("①'s routed page", routed, card, paged_lo,
                               paged_hi)
        # ①'s staged page seal, pinned by value as ③'s is, every value as
        # written: its `ack_deadline` character for character the product's
        # own rendering (`isoformat()`) of the row's instant, whose text has
        # passed `STAMP`, so that parse drops nothing.
        [paged1] = [p for p in self._staged(card, "page.sent")
                    if p["subject_id"] == routed]
        self.assertEqual(
            paged1,
            {"kind": "card_waiting_owner_assigned",
             "page_id": page1["page_id"],
             "subject_kind": "escalation_task", "subject_id": routed,
             "contact": ONCALL, "channel": "seam",
             "ack_deadline": datetime.fromisoformat(
                 page1["ack_deadline"]).isoformat(),
             "_actor": {"type": "system_job", "ref": "paging.sweep"}},
            "①'s staged page seal is not exactly its page row and the "
            "routed clock, as written")
        # A backstop: every value is pinned above to a scanned or fixture one.
        self._screen(paged1, "①'s staged page seal")
        self.assertEqual(self._open(card, ACK), [])

        # ── ② THE HAND-OFF, ON THE SMALLEST CLOCK THE ROUTE TAKES.
        # The host's clock on either side of the request: the client runs
        # the app in this process, so the route's own clock is this one.
        asked = datetime.now(timezone.utc)
        handed = self._post_as(desk, f"/api/console/cards/{card}/assign",
                               {"assignee_ref": ABSENT, "ack_minutes": 1})
        answered = datetime.now(timezone.utc)
        assigned_at = time.monotonic()
        self.assertEqual(handed.status_code, 200, handed.text)
        self.assertEqual(handed.json()["assigned_by"], DISPATCHER)
        first = handed.json()["assignment_id"]
        self._raw("the assign route's assignment id", first, UUID4)
        # The row's own clock, read before anything else reads it: a
        # deadline-length fault is refused here, never on the poll, and so
        # is a start the route did not stamp inside the request.
        [(granted, started)] = self._read(
            "SELECT ack_deadline - assigned_at, assigned_at FROM "
            "spine.assignment_states WHERE tenant_id = %s AND "
            "assignment_id = %s", first)
        self.assertEqual(granted, timedelta(minutes=1),
                         "the row's ack clock is not the one minute the "
                         "dispatcher set (ack_minutes: 1)")
        self.assertTrue(asked <= started <= answered,
                        f"the row's assigned_at {started} is not inside the "
                        f"assign request, {asked} to {answered} on this "
                        f"process's clock: the hand-off's start was not "
                        f"stamped when it was made, or the host's wall "
                        f"clock stepped during the request (an environment "
                        f"fault)")
        db_now, deadline, past = self._clock(first)
        self.assertFalse(past, f"the database's now() {db_now} is already "
                               f"past the route's ack_deadline {deadline}: "
                               f"the host and database clocks disagree by "
                               f"more than the minute (an environment "
                               f"fault), or a write moved the row after "
                               f"the read above; a route that sealed a "
                               f"deadline already past would have failed "
                               f"the length or the bound first")
        control = self._beat(now=later)
        self.assertEqual(control["stale"]["ack_tasks"], 0,
                         f"an ack task opened at the beat right after the "
                         f"assign: the arm fired before its deadline, or "
                         f"the database's clock runs so far ahead of the "
                         f"host's that the deadline passed within that "
                         f"beat (an environment fault): {control['stale']}")
        self.assertEqual(self._open(card, ACK), [],
                         "an assignment_ack task is open before the minute")

        # ── ③ THE REAL MINUTE, on the database's own clock.
        # ponytail: a real wait, about 60 s of this module's wall; the
        # upgrade is a database-clock seam in the assign route (a product
        # change, not this module's), after which no test need sleep.
        late = None
        while not past:
            if time.monotonic() - assigned_at > BOUND:
                self.fail(f"the database's now() {db_now} did not pass the "
                          f"ack_deadline {deadline} within {BOUND} s of the "
                          f"assign")
            if late is None and deadline - db_now <= timedelta(
                    seconds=MARGIN):
                # THE LATE CONTROL: one beat inside the last MARGIN s. It
                # proves something only if it ended before the deadline.
                late = self._beat(now=later)
                db_now, deadline, past = self._clock(first)
                if past:
                    self.fail(f"TIMING FAULT, not a verdict: the late "
                              f"control beat ended at the database's now() "
                              f"{db_now}, past the ack_deadline {deadline}: "
                              f"a beat outlasted the {MARGIN} s margin, or "
                              f"a write moved ack_deadline earlier, so the "
                              f"control proves nothing")
                self.assertEqual(
                    (late["stale"]["ack_tasks"], late["page"]["pages_sent"]),
                    (0, 0), f"the ack clock fired at the late beat, inside "
                            f"the last {MARGIN} s before its deadline: "
                            f"{late['stale']} {late['page']}")
                self.assertEqual(self._open(card, ACK), [],
                                 "an assignment_ack task is open after the "
                                 "late beat, before its deadline")
            time.sleep(1)
            db_now, deadline, past = self._clock(first)
        if late is None:
            self.fail(f"TIMING FAULT, not a verdict: no clock reading fell "
                      f"within {MARGIN} s before the ack_deadline "
                      f"{deadline}, so the late control never ran")
        breach = self._beat(now=later)
        breached_by = self._clock(first)[0]
        self.assertEqual(breach["stale"]["ack_tasks"], 1,
                         f"the minute passed and the ack arm opened no task: "
                         f"{breach['stale']}")
        self.assertEqual(breach["page"]["pages_sent"], 1,
                         f"the ack breach was not paged: {breach['page']}")
        [task] = self._open(card, ACK)
        self._raw("the open clocks' ack task id", task, UUID4)
        [[pending]] = self._read("SELECT stale_pending FROM spine.cards "
                                 "WHERE tenant_id = %s AND card_id = %s",
                                 card)
        self.assertTrue(pending)
        # Every value as written; its `ack_deadline` character for character
        # the product's rendering of the row's deadline, read typed by
        # `_clock` on the class connection the sweep's beat uses.
        [seal] = self._staged(card, "assign.stale_escalated")
        self.assertEqual(
            seal,
            {"assignment_id": first, "assignee": ABSENT, "kind": ACK,
             "task_id": task, "ack_deadline": deadline.isoformat(),
             "_actor": {"type": "system_job", "ref": "escalation.sweep"}},
            "the ack seal is not exactly the breach, as written")
        self._screen(seal, "the staged ack seal")
        # The breach's page: read from the poll's last reading, which saw
        # the deadline pass, to the reading right after the breach beat.
        page = self._page_row("③'s ack page", task, card, db_now, breached_by)
        # As ①'s: every value as written, the deadline the product's own
        # rendering of the row's instant.
        [paged] = [p for p in self._staged(card, "page.sent")
                   if p["subject_id"] == task]
        self.assertEqual(
            paged,
            {"kind": ACK, "page_id": page["page_id"],
             "subject_kind": "escalation_task", "subject_id": task,
             "contact": ONCALL, "channel": "seam",
             "ack_deadline": datetime.fromisoformat(
                 page["ack_deadline"]).isoformat(),
             "_actor": {"type": "system_job", "ref": "paging.sweep"}},
            "the staged page seal is not exactly its page row and the "
            "breach, as written")
        # A backstop: every value is pinned above to a scanned or fixture one.
        self._screen(paged, "③'s staged page seal")

        # ONCE: the next beat neither re-opens nor re-pages; after it, the
        # staged word is folded, exactly once.
        again = self._beat(now=later)
        self.assertEqual((again["stale"]["ack_tasks"],
                          again["page"]["pages_sent"]), (0, 0),
                         f"a second beat re-clocked or re-paged: {again}")
        self.assertEqual(self._open(card, ACK), [task])
        self.assertEqual(len(self._sealed(card, "assign.stale_escalated")), 1)
        [(actor_type, actor_ref, folded)] = self._read(
            "SELECT actor_type, actor_ref, payload FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND "
            "literal = 'assign.stale_escalated'", card)
        # The fold moves `_actor` to the two actor columns and seals the
        # rest of the staged payload as it was (store/fold.py, fold_staging).
        # As written, so it inherits the staged seal's pinned deadline.
        self.assertEqual(
            (actor_type, actor_ref, folded),
            ("system_job", "escalation.sweep",
             {k: v for k, v in seal.items() if k != "_actor"}),
            "the folded event is not the staged seal less its actor")
        # A backstop: each value equals a scanned or fixture one.
        self._screen({"actor_type": actor_type, "actor_ref": actor_ref,
                      "payload": folded}, "the folded ack seal")
        # Both pages' words, sealed: one per escalation page (①'s routed
        # task and this ack task), each its own staged seal less `_actor`.
        staged = {p["subject_id"]: p for p in self._staged(card, "page.sent")}
        sealed = self._read(
            "SELECT actor_type, actor_ref, payload FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND literal = 'page.sent'", card)
        self.assertEqual(sorted(p["subject_id"] for _, _, p in sealed),
                         sorted([routed, task]),
                         "the card's sealed pages are not one per escalation "
                         "page")
        # As written, so each inherits its staged seal's pinned deadline.
        for actor_type, actor_ref, word in sealed:
            self.assertEqual(
                (actor_type, actor_ref, word),
                ("system_job", "paging.sweep",
                 {k: v for k, v in staged[word["subject_id"]].items()
                  if k != "_actor"}),
                "a sealed page.sent is not its staged seal less its actor")
            # A backstop: each value equals a scanned or fixture one.
            self._screen({"actor_type": actor_type, "actor_ref": actor_ref,
                          "payload": word}, "a sealed page.sent")

        # ── ④ THE REDIRECT, THE ACCEPTANCE, AND TWO ANSWERS UNDER OLDER
        # SESSIONS.
        moved = self._post_as(
            desk, f"/api/console/assignments/{first}/reassign",
            {"assignee_ref": ASSIGNEE, "ack_minutes": 30,
             "reason": "ops-lead never answered the one-minute hand-off; "
                       "the dispatcher hands the corridor on"})
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json()["reassigned_by"], DISPATCHER)
        self.assertEqual(self._assignments(card),
                         [(ABSENT, "reassigned"), (ASSIGNEE, "assigned")])
        self.assertEqual(self._open(card, ACK), [task],
                         "the redirect changed the open ack clock")
        # ①'s routed clock is still open: only `resolve_stale_task` closes
        # a task.
        self.assertEqual(self._open(card, "card_waiting_owner_assigned"),
                         [routed], "the routed clock is not open at ④")
        # THREE SESSIONS. The night desk signs in and keeps its session;
        # then the assignee signs in, so her sign-in is the latest when
        # the night desk and the dispatcher answer under older sessions.
        self._sign_in(NIGHT)
        night = self.client.cookies.get(SESSION_COOKIE)
        self._sign_in(ASSIGNEE)
        mine = self.client.cookies.get(SESSION_COOKIE)
        self.assertEqual(len({desk, night, mine} - {None, ""}), 3,
                         "the dispatcher's, the night desk's and the "
                         "assignee's sessions are not three distinct ones")
        accepted = self.client.post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            f"/acknowledge", json={})
        self.assertEqual(accepted.status_code, 200, accepted.text)
        # Before its own answer, none of the card's staged words (every
        # literal; each sealed word is folded from one) and none of its
        # assignment, task or page rows names the night desk, by handle or
        # by the words this module calls it. Matched in SQL, so only a
        # word's literal or a table's name leaves the database. The floor:
        # the redirect's word is among the words read.
        self.assertEqual(
            [w for (w,) in self._read(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s", card)].count("assign.reassigned"), 1,
            "the card's staged words do not hold its one redirect")
        seat = (NIGHT, "night desk")
        named = [w for sql in (
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND (strpos(payload::text, %s) > 0 OR "
            "strpos(lower(payload::text), %s) > 0) ORDER BY staging_seq",
            "SELECT 'assignment_states' FROM spine.assignment_states x "
            "WHERE x.tenant_id = %s AND x.card_id = %s AND "
            "(strpos(to_jsonb(x)::text, %s) > 0 OR "
            "strpos(lower(to_jsonb(x)::text), %s) > 0)",
            "SELECT 'escalation_tasks' FROM spine.escalation_tasks x "
            "WHERE x.tenant_id = %s AND x.card_id = %s AND "
            "(strpos(to_jsonb(x)::text, %s) > 0 OR "
            "strpos(lower(to_jsonb(x)::text), %s) > 0)",
            "SELECT 'pages' FROM spine.pages x WHERE x.tenant_id = %s AND "
            "x.card_id = %s AND (strpos(to_jsonb(x)::text, %s) > 0 OR "
            "strpos(lower(to_jsonb(x)::text), %s) > 0)",
        ) for (w,) in self._read(sql, card, *seat)]
        self.assertEqual(named, [], f"before the night desk answers, these "
                                    f"records of the card name it: {named}")
        # The night desk now answers the ack clock, and its answer's record
        # names it; the dispatcher answers the routed clock. A handle the
        # route does not take from the presented session (a fixed one, the
        # latest sign-in, or either task's responsible party) cannot match
        # both records.
        clock = f"/api/console/stale/{task}/resolve"
        watch = self._post_as(
            night, clock, {"reason": "the night desk answers the lapsed "
                                     "hand-off; the corridor has a named "
                                     "owner now"})
        self.assertEqual(watch.status_code, 200, watch.text)
        routing = self._post_as(
            desk, f"/api/console/stale/{routed}/resolve",
            {"reason": "the corridor is handed on by name; the routing "
                       "clock is answered"})
        self.assertEqual(routing.status_code, 200, routing.text)
        why = {"reason": "the corridor is mine; I am walking to the panel"}
        self.assertEqual(self._post_as(mine, clock, why).status_code, 409)
        self.assertEqual(dict(self._read(
            "SELECT task_id::text, resolved_by FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND task_id IN (%s, %s)", routed, task)),
            {routed: DISPATCHER, task: NIGHT},
            "an answer is not recorded under the session that gave it")
        last = self._beat(now=later)
        self.assertEqual(last["stale"]["ack_tasks"], 0,
                         f"the redirected-away row breached again: "
                         f"{last['stale']}")
        self.assertEqual(last["stale"]["routed_tasks"], 0,
                         f"the routed clock re-opened on a card whose "
                         f"assignee acknowledged: {last['stale']}")
        self.assertEqual(self._open(card, ACK), [])


if __name__ == "__main__":
    unittest.main()
