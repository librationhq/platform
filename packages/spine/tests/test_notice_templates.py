"""D-086 PIECE 1 — the ratified template store, its selection, and its fill.

The founder's ruling (2026-08-17): *"Ratified templates + the record's facts
— the machine SELECTS a ratified template and FILLS it from the card; it
never authors member-facing prose."*

**WHAT F-D MEASURED AND THIS MODULE HOLDS CLOSED.** `spine.notices` had 13
columns and not one was text a person reads, so a CRITICAL EVACUATION and a
ROUTINE notice were byte-identical on the wire and so were a CONFESSION and
the notice it corrects. Both byte-identities are driven here, end to end,
against a live database — the two facts the selection key was derived from.

**EVERY REFUSAL BELOW WAS DRIVEN RED, NOT PREDICTED.** Each line is a
sabotage that was actually applied to the tree on 2026-08-18, the witness
re-run against a live database, and the failure read back. The verbatim
failure follows each one, because *"a docstring naming a sabotage that was
never run"* is a defect class this campaign has paid for four times:

  ① `every_slot_the_body_names_is_declared` DELETED from 0103 → a body
     naming `{place}` under `slots = {campus}` INSERTS clean.
     `AssertionError: CheckViolation not raised`
  ② `the_body_carries_no_stray_brace` → `CHECK (true)` → `'{campus} }'`
     INSERTs and would render a bare `}`.
     `AssertionError: CheckViolation not raised`
  ③ `a_ratified_text_carries_its_cite` DELETED → a `FOUNDER_RATIFIED` row
     with a NULL cite INSERTs, and the store can no longer say WHICH
     sitting ruled the words it is about to send.
     `AssertionError: CheckViolation not raised`
  ④ `one_template_per_reachable_shape` DELETED → two rows for one shape
     INSERT and `select_and_fill`'s `fetchone()` returns whichever the
     planner reached first.  `AssertionError: UniqueViolation not raised`
  ⑤ the INSERT-only trigger DELETED → the build's words are promoted to
     the founder's by one UPDATE, with no sitting and no release.
     `AssertionError: RaiseException not raised`
     **⚑ THIS ONE CAUGHT ITS OWN WITNESS FIRST.** The original witness
     flipped `authority` ALONE, and with the trigger gone that UPDATE still
     failed — on `a_ratified_text_carries_its_cite`, because a candidate
     carries a NULL cite. It went red for a reason unrelated to its own
     name, and a tree with no trigger would still have read green on the
     forgery that matters: `SET authority = …, cite = …` together, which no
     CHECK on this table refuses. The witness now drives that whole forgery
     first, and only then does the failure above appear.
  ⑥ `compose_notice`'s `select_and_fill` wrapped in `except: (None, None,
     None)` — the literal "fall back to the old wire" cure — → a wordless
     notice persists.  `AssertionError: NoLawfulTemplate not raised`
     **⚑ AND THIS SABOTAGE CAUGHT ITSELF.** The first attempt fell back to
     `slots={}` and was refused by `the_selection_is_whole` before the row
     landed, so the witness reddened on a psycopg error rather than on its
     own assertion — it was measuring the SCHEMA, not the refusal. Only an
     all-NULL fallback reaches the state F-D describes, and that is what is
     driven above. (The schema's tooth is real and is driven separately, by
     `test_the_notice_row_refuses_a_HALF_SET_selection`.)
  ⑦ `if authority != RATIFIED` → `if False:` → `render_body` hands back the
     BUILD's candidate text as if the founder had ruled it.
     `AssertionError: UnratifiedTemplate not raised`
  ⑧ the FILL person-data check DELETED → a graph label carrying a
     real-looking phone number is written into `notices.template_slots`, a
     permanent row with no shred clock.
     `AssertionError: PersonDataInNotice not raised`
  ⑨ the RENDER person-data check DELETED → a template BODY carrying a
     real-looking address renders to the wire.
     `AssertionError: PersonDataInNotice not raised`
  ⑩ `if "{" in out or "}" in out` → `if False:` → a truncated
     `template_slots` renders `Safety notice about {place}.`
     `AssertionError: NoLawfulTemplate not raised`

**THE DOOR'S CURES, DRIVEN THE SAME WAY (2026-08-18).** A door REFUSED this
arc with two HIGH findings and nine lesser; each cure's sabotage was applied
and read back:

  ⑪ **F1 — `release_in_force` ordered by DATE ALONE** (the shipped
     behaviour). His ratified `v1` in force, the NEXT candidate sitting
     lands as `v2`, and `v2` WINS — every sentence he ruled demoted by a
     sheet nobody ruled.
     `AssertionError: 'notice-templates/v2' != 'notice-templates/v1'`
  ⑫ **F2 — `render` back to the iterated `str.replace`**, so a slot VALUE
     containing a brace is re-scanned as a marker and dict order decides
     what a member reads.  `AssertionError: NoLawfulTemplate not raised`
  ⑬ **F3 — `a_cite_names_a_sitting_and_a_date` deleted**, so `cite = 'x'`
     satisfies a FOUNDER_RATIFIED row.
     `AssertionError: CheckViolation not raised`
     **⚑ AND THIS WITNESS FAILED FOR THE WRONG REASON FIRST — the same
     class as ⑤, caught the same way.** All six junk cites reused the
     default `probe` template id, so with the CHECK gone the FIRST insert
     LANDED and the other five reddened on `notice_templates_pkey`. Each
     junk cite now takes its own id AND its own shape.
  ⑭ **F4 — a second production module names the store** (`send.py`).
     `AssertionError: Lists differ: ['send.py', 'templates.py'] !=
     ['templates.py']`
  ⑮ **F6 — the words checked BEFORE the assessment is sealed**, so the
     dead strand this witness measures does not exist.
     `AssertionError: 1 != 2 : the sealed §5.5 assessments`
  ⑯ **F8 — the jsonb coercion restored** (`dict(slots) if not isinstance…`).
     Bare stdlib raises on three of the six shapes alone:
     `TypeError: 'NoneType' object is not iterable` ·
     `ValueError: dictionary update sequence element #0 has length 1; 2 is
     required` · `…has length 6; 2 is required`
  ⑰ **F9 — `the_body_is_bounded` neutered to `CHECK (true)`**, so a
     10,000-character body enters a store whose first wire is SMS.
     `AssertionError: CheckViolation not raised`
  ⑱ **F5 — the FILL person-data check deleted, driven from the `{campus}`
     side**: a `spine.tenants.display_name` carrying a real-looking address
     signs every notice the campus sends. This path existed in code and in
     NO witness until the door asked.
     `AssertionError: PersonDataInNotice not raised`

**AND THE NON-REDUNDANCY OF ⑧ AND ⑨ IS A DRIVEN FACT, NOT A CLAIM.** With
⑧ removed, ⑨'s witness stayed GREEN; with ⑨ removed, ⑧'s witness stayed
GREEN. Each check sees a class of dirt the other structurally cannot: the
fill check sees slot VALUES read from the graph, the render check sees the
TEMPLATE BODY a migration seeded. Dropping either opens a real path.

**WHAT THIS MODULE DOES NOT CLAIM.** The WIRE's own witnesses live with the
wire: since D-086 piece 2 the send sources the signed artifact
(`test_send_worker`) and the approval binds the rendered bytes
(`test_notify_compose`) — this module holds the STORE and the RENDER. The
claim `test_the_candidate_cannot_reach_the_wire` makes is exactly its name —
the ONE function that turns a stored selection into member-facing bytes
refuses a candidate — and since piece 2 that function is also the approval's
own renderer, so the refusal now stands at the signature too.
"""
import hashlib
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    Audience, NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, Recipient,
    dedupe, seal_assessment)
from packages.spine.notify import templates as T_  # noqa: E402
from packages.spine.notify.compose import compose_notice  # noqa: E402
from packages.spine.notify.templates import (  # noqa: E402
    NoLawfulTemplate, PersonDataInNotice, UnratifiedTemplate, render,
    render_body, select_and_fill)
from packages.spine.tests import db_util  # noqa: E402
# **THE ONE PLACE THIS REPO ASSEMBLES REAL-LOOKING PERSON-DATA**, imported
# rather than re-written: `test_fictional_register.py` scans every byte of
# this tree for a non-fictional email or phone, and it caught BOTH of the
# literals this module first used to drive the two person-data checks — the
# static guard doing exactly its job on the module that exists to drive the
# runtime one. `_asm` joins fragments, so the VALUE is dirty at run time and
# the SOURCE carries no match. One home for the technique, beside the
# register's own witnesses.
from packages.spine.tests.test_pii import _asm  # noqa: E402

T = db_util.TENANT
RELEASE = "meridian-ridge-graph/v0"
STORE = "notice-templates/v0"
#: THE FOUNDER'S RELEASE — the A45 sitting, 2026-08-20. Seated by 0104.
RATIFIED_STORE = "notice-templates/v1"
RATIFIED_CITE = "A45-RAT 2026-08-20"
#: The vault record that ratified the seven, by commit: a byte the
#: database carries that is not in this record is the defect the campaign
#: refuses — presumed shown as confirmed — one layer in. The record lives
#: OUTSIDE this repo (the vault, `1_Truth/decisions/2026-08-20-A45-sitting-
#: the-words-a-frightened-person-reads.md`, commit 0fdd352), so a test that
#: read it would go vacuous on any machine without the vault — the exact
#: class this suite forbids. So the seven ratified bodies are PINNED HERE,
#: copied from the record's fenced blocks, and the pin was verified against
#: the vault's bytes at seating (printed in the landing transcript). CI
#: proves database == pin; the seating proved pin == record.
RATIFIED_RECORD_COMMIT = "0fdd352"
RATIFIED_BODIES = {
    "ordinary.critical": (
        "Safety notice about {place}. Someone may be in danger there right "
        "now, or cut off from where they must be. Open the link in this "
        "message for what is known. If this is an emergency, call 911. "
        "— {campus}"),
    "ordinary.urgent": (
        "Campus notice about {place}. Someone is being harmed by this "
        "today. They cannot get in, get out, or get what they need. Open "
        "the link in this message for what is known. If this is an "
        "emergency, call 911. — {campus}"),
    "ordinary.elevated": (
        "Campus notice about {place}. This is degrading someone's day, "
        "and it will get worse if it waits. Open the link in this message "
        "for what is known. — {campus}"),
    "ordinary.routine": (
        "Campus notice about {place}. Something there should be fixed. "
        "Nobody is being hurt while it waits. Open the link in this message "
        "for what is known. — {campus}"),
    "ordinary.unclassified": (
        "Campus notice about {place}. We have not classed how urgent this "
        "is, so we are telling you now rather than waiting. Open the link "
        "in this message for what is known. If this is an emergency, call "
        "911. — {campus}"),
    "correction.critical": (
        "We told you something wrong, and this corrects it. Read this now. "
        "Someone may be in danger, or cut off from where they must be. Open "
        "the link in this message for what changed. If this is an "
        "emergency, call 911. — {campus}"),
    "correction.urgent": (
        "We told you something wrong, and this corrects it. Read this "
        "today. Someone is being harmed by what we got wrong. Open the link "
        "in this message for what changed. If this is an emergency, call "
        "911. — {campus}"),
}
#: THE INSTRUCTION SLOT'S RELEASE — D-086 piece 2, seated by 0106. The
#: sitting is the SAME (A45 Q1(a), 0fdd352) extended by the fifth council's
#: ruling 4 (937dbb7: band-aware placement, empty=omit), so the cite is the
#: same; the byte source is the RULED build spec `A45_NOTICE_TEMPLATES_v2.md`
#: (founder-held, repo root). Pinned HERE for the same reason the v1 bodies
#: are: CI proves database == pin; the seating proved pin == record.
V2_STORE = "notice-templates/v2"
RATIFIED_BODIES_V2 = {
    "ordinary.critical": (
        "{instruction}Safety notice about {place}. Someone may be in danger "
        "there right now, or cut off from where they must be. Open the link "
        "in this message for what is known. If this is an emergency, call "
        "911. — {campus}"),
    "ordinary.urgent": (
        "Campus notice about {place}. Someone is being harmed by this today. "
        "They cannot get in, get out, or get what they need. "
        "{instruction}Open the link in this message for what is known. If "
        "this is an emergency, call 911. — {campus}"),
    "ordinary.elevated": (
        "Campus notice about {place}. This is degrading someone's day, and it "
        "will get worse if it waits. {instruction}Open the link in this "
        "message for what is known. — {campus}"),
    "ordinary.routine": (
        "Campus notice about {place}. Something there should be fixed. Nobody "
        "is being hurt while it waits. {instruction}Open the link in this "
        "message for what is known. — {campus}"),
    "ordinary.unclassified": (
        "Campus notice about {place}. We have not classed how urgent this is, "
        "so we are telling you now rather than waiting. {instruction}Open the "
        "link in this message for what is known. If this is an emergency, "
        "call 911. — {campus}"),
    "correction.critical": (
        "{instruction}We told you something wrong, and this corrects it. Read "
        "this now. Someone may be in danger, or cut off from where they must "
        "be. Open the link in this message for what changed. If this is an "
        "emergency, call 911. — {campus}"),
    "correction.urgent": (
        "We told you something wrong, and this corrects it. Read this today. "
        "Someone is being harmed by what we got wrong. {instruction}Open the "
        "link in this message for what changed. If this is an emergency, call "
        "911. — {campus}"),
}
#: The two rows whose bodies LEAD with the slot (the council's band-aware
#: placement: the critical bands carry the operator's line FIRST; every
#: other row carries it after the band clause, before the link line).
V2_LEADS = ("ordinary.critical", "correction.critical")
#: Where the schema-teeth probes live, so a control that LANDS never enters
#: the shipped store. Dated 2020 so it can never win `release_in_force`.
PROBE_STORE = "notice-templates/v-probe"
#: The release the render-path fixtures seat their RATIFIED probes in. It
#: exists because A45 RETURNED: until 2026-08-20 `_ratify` could drop a
#: ratified probe straight into the candidate store `v0` — one ratified row
#: made v0 the release in force, and the probes were selected. With his real
#: `v1` seated by 0104 and in force, a probe in v0 is never selected again.
#: So the probes get a release of their own, RATIFIED but dated BEFORE his
#: v1 — so it is NEVER the release in force (authority-first, then recency:
#: his v1 wins) and can never shadow a real draft. The render-path witnesses
#: reach their probe rows through the notice row's explicit
#: `(template_release, template_id)` pointer, which `_notice_on` sets. The
#: one witness that needs a probe IN FORCE (the unresolvable-slot refusal,
#: which goes through `select_and_fill` and cannot name a release) owns its
#: own database — `AnUnresolvableSlotRefuses` — on the same pattern as
#: `NoLawfulWords`. Dated 2020; never a production id.
RATIFIED_PROBE_STORE = "notice-templates/v-probe-ratified"
_NOW = datetime(2026, 8, 17, 4, 0, tzinfo=timezone.utc)

#: The tenant's own name, seeded by 0001 — what `{campus}` resolves to and
#: what signs every candidate body.
CAMPUS = "Meridian Ridge University (synthetic)"

#: 0032's Aspen Hall: `node_type = 'building'`, which is in `prompts.
#: NAMEABLE`. The label is the place word a person would recognise, and it
#: is a campus fact, never person-data.
PLACE_NODE, PLACE_LABEL = "bldg-aspen", "Aspen Hall"

#: A graph label and a template body carrying REAL-LOOKING person-data —
#: assembled (see `_asm` above), never literal. These are the two values the
#: fill check and the render check each have to refuse, and they are outside
#: the fictional register on purpose: `555-01xx` and `@example.edu` are the
#: register and would be let through, which is the control each witness runs
#: beside its refusal.
DIRTY_LABEL = _asm("Call the warden on 617", "-", "555", "-", "8842")
DIRTY_BODY_ADDR = _asm("ops", "@", "notexample", ".edu")
#: A tenant display_name carrying a real-looking address — the `{campus}`
#: resolver's own dirt, which no witness drove until a door asked for it.
DIRTY_CAMPUS = _asm("Meridian Ridge (write ", "reg", "@", "notexample",
                    ".edu", ")")

#: 0032's vertical-transport duty desk: `node_type = 'duty_seat'`, which is
#: `prompts.FURNITURE`. It is a REAL node of the release in force with a
#: perfectly readable label — and it must never be a notice's place, because
#: the same allow-list that excludes it excludes `member_ref`, which IS a
#: person. Driving furniture is how that gate is measured rather than
#: assumed.
SEAT_NODE = "seat-vertical-transport"

#: The seven shapes `compose_notice` can lawfully reach: four bands plus
#: NULL in the ordinary lineage, and the two the harm_correction safety
#: floor admits. Written out rather than computed, because a product
#: comprehension would silently follow the code it is meant to pin.
REACHABLE = (
    (None, False), ("routine", False), ("elevated", False),
    ("urgent", False), ("critical", False),
    ("urgent", True), ("critical", True),
)

#: The three the constructor refuses before any row is written
#: (`compose.URGENCY_FLOOR`), which is why the store carries seven rows and
#: not ten. A template for one of these would be a sentence no notice can
#: ever be.
UNREACHABLE = ((None, True), ("routine", True), ("elevated", True))


class Store(unittest.TestCase):
    """The schema's own teeth. No python between the sabotage and the CHECK."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            # **THE PROBES GET THEIR OWN RELEASE, and that is a fixture bug
            # this file already made.** Two of the CHECK witnesses below need
            # a control that LANDS (a CHECK refusing everything proves
            # nothing), and those controls were landing in
            # `notice-templates/v0` — so `test_the_SEVEN_shipped_rows` counted
            # eight and `test_the_BODY_is_BOUNDED`'s control collided with the
            # shipped `ordinary.routine` row on the UNIQUE. Probes live here;
            # the shipped store stays exactly as the migration seeded it.
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'notice_templates',"
                "'a witness (test fixture)','2020-01-01','probe rows only')",
                (PROBE_STORE,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _insert(self, **kw):
        row = {"release_id": PROBE_STORE, "template_id": "probe",
               "urgency_key": "routine", "harm_correction": True,
               "slots": ["campus"], "body": "hi {campus}",
               "authority": "BUILD_AUTHORED", "cite": None}
        row.update(kw)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.notice_templates (release_id, template_id,"
                " urgency_key, harm_correction, slots, body, authority, cite)"
                " VALUES (%(release_id)s,%(template_id)s,%(urgency_key)s,"
                "%(harm_correction)s,%(slots)s,%(body)s,%(authority)s,"
                "%(cite)s)", row)

    def test_a_body_naming_an_UNDECLARED_slot_is_refused_at_the_schema(self):
        """The founder's own demand, and the failure it prevents is a
        literal `{place}` arriving on a frightened person's phone."""
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            self._insert(slots=["campus"], body="about {place} — {campus}")
        self.assertIn("every_slot_the_body_names_is_declared",
                      str(caught.exception))

    def test_a_DECLARED_slot_the_body_never_names_is_refused_too(self):
        """Equality, not containment — and the direction is not decoration.
        A row declaring a slot its body never names is a row claiming a fill
        nobody reads, and the fill would resolve a graph label (a database
        read, on the drafting path) to throw it away. The CHECK is one
        expression either way."""
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            self._insert(slots=["campus", "place"], body="hi {campus}")
        self.assertIn("every_slot_the_body_names_is_declared",
                      str(caught.exception))

    def test_a_MIS_CASED_slot_cannot_slip_past_the_extraction(self):
        """The extraction is `[^{}]*`, not `[a-z_]+`. A slot-name regex that
        only matched the expected spelling would let `{Place}` through
        UNEXTRACTED — the CHECK would find nothing to compare and pass,
        while the fill would find no `Place` resolver and the brace would
        render raw."""
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._insert(slots=["campus"], body="hi {campus} {Place}")

    def test_a_STRAY_brace_is_refused(self):
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            self._insert(body="hi {campus} }")
        self.assertIn("the_body_carries_no_stray_brace", str(caught.exception))

    def test_RATIFIED_text_with_no_cite_is_refused_and_so_is_the_reverse(self):
        """Both directions. A ratified sentence with no cite cannot say
        which sitting ruled it; a candidate WEARING a cite is the build
        claiming an authority nobody gave it — the same forgery the console
        sentence guard's third tooth exists for, one store over."""
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._insert(authority="FOUNDER_RATIFIED", cite=None)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._insert(authority="BUILD_AUTHORED", cite="A45-RAT 2026-08-18")

    def test_a_CITE_must_NAME_A_SITTING_AND_A_DATE(self):
        """**A CITE THAT IS FREE TEXT IS AN UNFALSIFIABLE ATTRIBUTION.**
        The paired CHECK only demands that something is there, so `cite = 'x'`
        satisfied it and a ratified row could claim an authority nobody could
        follow. The console sentence guard already holds its cites to a shape
        on the CHROME; these are the words a frightened person reads."""
        # **EACH JUNK CITE GETS ITS OWN id AND ITS OWN SHAPE, and that is
        # not tidiness — the first version of this witness reused the
        # default `probe` id for all six, so with the CHECK removed the
        # FIRST insert LANDED and the other five reddened on
        # `notice_templates_pkey`. It failed for a reason unrelated to its
        # own name, which is the class this campaign keeps paying for.**
        junk = ("x", "A45-RAT", "ratified by the founder",
                "A45-RAT 2026-8-18", "a45-rat 2026-08-18",
                "A45-RAT 2026-08-18 (round 2)")
        shapes = [(u, h) for h in (False, True)
                  for u in ("routine", "elevated", "urgent", "critical",
                            T_.UNCLASSIFIED)]
        for i, bad in enumerate(junk):
            urgency, harm = shapes[i]
            with self.subTest(cite=bad):
                with self.assertRaises(psycopg.errors.CheckViolation) as c:
                    self._insert(template_id=f"cite-junk-{i}",
                                 urgency_key=urgency, harm_correction=harm,
                                 authority="FOUNDER_RATIFIED", cite=bad)
                self.assertIn("a_cite_names_a_sitting_and_a_date",
                              str(c.exception))
        # the control: the real shape lands, or the CHECK is refusing
        # everything and proves nothing
        self._insert(template_id="cite-ok", urgency_key="critical",
                     harm_correction=True, authority="FOUNDER_RATIFIED",
                     cite="A45-RAT 2026-08-18")

    def test_the_BODY_is_BOUNDED(self):
        """`text` is unbounded and the first wire this store feeds is SMS.
        1000 is a sanity bound, not a wire law — stated in the CHECK's own
        comment, along with its ceiling (a slot VALUE can still push the
        RENDERED message past it, which is piece 2's wire to count)."""
        with self.assertRaises(psycopg.errors.CheckViolation) as c:
            self._insert(template_id="too-long", urgency_key="urgent",
                         harm_correction=False,
                         body="x" * 1000 + " {campus}")
        self.assertIn("the_body_is_bounded", str(c.exception))
        # the control at 991 chars — a CHECK that refused everything would
        # pass the assertion above and prove nothing
        self._insert(template_id="just-under", urgency_key="routine",
                     harm_correction=False, body="x" * 982 + " {campus}")

    def test_TWO_templates_for_ONE_shape_are_refused(self):
        """The selection is deterministic AT THE SCHEMA. Two rows for one
        shape would make "which sentence serves this notice" an ORDER BY
        somebody has to remember, and the answer would be arbitrary on the
        day it mattered."""
        with self.assertRaises(psycopg.errors.UniqueViolation) as caught:
            # explicitly against the SHIPPED release — this witness is about
            # colliding with a real row, not with another probe
            self._insert(release_id=STORE, template_id="second-critical",
                         urgency_key="critical", harm_correction=False,
                         body="hi {campus}", slots=["campus"])
        self.assertIn("one_template_per_reachable_shape",
                      str(caught.exception))

    def test_a_CANDIDATE_can_never_be_FLIPPED_to_ratified(self):
        """**THE RATIFICATION MECHANISM IS THE POINT OF THIS TEST.** If
        `authority` were an UPDATE away from FOUNDER_RATIFIED, then "his
        words" would be one statement anybody could type. The store is
        INSERT-only (0005's house function, ENABLE ALWAYS), so his ruling
        can only arrive as a NEW RELEASE — taxonomy law 8 applied to
        sentences.

        **⚑ THE FIRST VERSION OF THIS WITNESS MEASURED THE WRONG GUARD, AND
        THE SABOTAGE DRIVE IS WHAT FOUND IT.** It flipped `authority` ALONE
        — and with the INSERT-only trigger removed that UPDATE still failed,
        on `a_ratified_text_carries_its_cite`, because a candidate carries a
        NULL cite. So the test went red for a reason that had nothing to do
        with the property in its own name, and a tree with no trigger at all
        would have read green on the forgery that matters:
        `SET authority = …, cite = …` **together**, which no CHECK in this
        table refuses. That whole forgery is driven first now, so this
        witness fails if and only if the trigger is gone."""
        with self.conn.cursor() as cur:
            # THE WHOLE FORGERY — authority AND cite in one statement, which
            # is the only shape that gets past every CHECK on this table.
            # The trigger is the sole refusal, so this line isolates it.
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.notice_templates SET authority = "
                            "'FOUNDER_RATIFIED', cite = 'A45-RAT 2026-08-18' "
                            "WHERE template_id = 'ordinary.critical'")
        with self.conn.cursor() as cur:
            # And the half-forgery, kept: it is refused by the trigger FIRST
            # (a statement-level BEFORE trigger runs before any row is
            # checked), so it says the same thing from the other side.
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.notice_templates SET authority = "
                            "'FOUNDER_RATIFIED' WHERE template_id = "
                            "'ordinary.critical'")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("DELETE FROM spine.notice_templates")

    def test_the_SEVEN_shipped_rows_are_ALL_candidates(self):
        """**NOTHING SHIPS UNRATIFIED, PROVEN OVER THE STORE AND NOT OVER
        THE ONE ROW A WITNESS HAPPENED TO LOOK AT.** A45 RETURNED on
        2026-08-20 and this test was edited BY HAND, as its own docstring
        required: the candidate store `v0` stays exactly as seeded — seven
        BUILD_AUTHORED rows, NULL cite, forever — and the ratified store
        `v1` is asserted beside it by `test_the_SEVEN_ratified_rows_are_HIS
        _byte_for_byte`. A ratified release entering the tree was not a
        quiet migration."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_id, authority, cite FROM "
                        "spine.notice_templates WHERE release_id = %s "
                        "ORDER BY template_id", (STORE,))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 7,
                         "the candidate store no longer carries exactly "
                         "the seven reachable shapes")
        for template_id, authority, cite in rows:
            self.assertEqual(authority, "BUILD_AUTHORED", template_id)
            self.assertIsNone(cite, template_id)

    def test_the_SEVEN_ratified_rows_are_HIS_byte_for_byte(self):
        """**THE SEATING IS A CLAIM UNTIL IT IS VERIFIED AGAINST THE
        RECORD.** 0104 says these are the founder's words. This test holds
        the database to the record's bytes (pinned above from the vault
        record's fenced blocks, commit `RATIFIED_RECORD_COMMIT`): every
        shape, the body, the slots, the authority and the cite — seven of
        seven, or the migration carried a byte he did not ratify. The A35
        precedent (18/18 exact) applied to the sentences a member reads."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_id, urgency_key, harm_correction, "
                        "slots, body, authority, cite FROM "
                        "spine.notice_templates WHERE release_id = %s "
                        "ORDER BY template_id", (RATIFIED_STORE,))
            rows = cur.fetchall()
        self.assertEqual(sorted(r[0] for r in rows),
                         sorted(RATIFIED_BODIES),
                         "the ratified store does not carry exactly the "
                         "seven shapes he ruled")
        for template_id, urgency_key, harm, slots, body, authority, cite in rows:
            with self.subTest(shape=template_id):
                self.assertEqual(body, RATIFIED_BODIES[template_id],
                                 "a byte in the database is not in his record")
                self.assertEqual(authority, "FOUNDER_RATIFIED")
                self.assertEqual(cite, RATIFIED_CITE)
                lineage, band = template_id.split(".")
                self.assertEqual(harm, lineage == "correction")
                self.assertEqual(urgency_key, band)
                self.assertEqual(sorted(slots),
                                 ["campus"] if harm else ["campus", "place"],
                                 "the correction rows declare {campus} alone "
                                 "(F-A45-3, measured); the ordinary rows "
                                 "declare both")
        # v1 stays seated FOREVER beside what came after it (the store is
        # INSERT-only); since 0106 the release IN FORCE is v2 — same
        # authority, same sitting, the id tiebreak within the same-day
        # class — and that fact has its own witness below.

    def test_the_SEVEN_v2_rows_are_HIS_byte_for_byte_and_v2_is_IN_FORCE(self):
        """D-086 piece 2's seating (0106), held to the ruled spec's bytes.

        `A45_NOTICE_TEMPLATES_v2.md` is a RULED build spec — the A45
        sitting's Q1(a) extended by the fifth council's ruling 4 — and its
        seven fenced blocks are the byte source. The pin above was copied
        from those blocks; this holds the DATABASE to the pin: body, slots
        (each row declares `instruction`), authority, cite — seven of
        seven. And v2 is the release in force: same authority class as v1,
        same ratification date (one sitting + its council, 2026-08-20), so
        the documented `release_id DESC` tiebreak seats it — with no code
        change, which is `release_in_force`'s own design."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_id, urgency_key, harm_correction, "
                        "slots, body, authority, cite FROM "
                        "spine.notice_templates WHERE release_id = %s "
                        "ORDER BY template_id", (V2_STORE,))
            rows = cur.fetchall()
        self.assertEqual(sorted(r[0] for r in rows),
                         sorted(RATIFIED_BODIES_V2),
                         "the v2 store does not carry exactly the seven "
                         "shapes the council placed the slot into")
        for template_id, urgency_key, harm, slots, body, authority, cite in rows:
            with self.subTest(shape=template_id):
                self.assertEqual(body, RATIFIED_BODIES_V2[template_id],
                                 "a byte in the database is not in the "
                                 "ruled v2 spec")
                self.assertEqual(authority, "FOUNDER_RATIFIED")
                self.assertEqual(cite, RATIFIED_CITE)
                lineage, band = template_id.split(".")
                self.assertEqual(harm, lineage == "correction")
                self.assertEqual(urgency_key, band)
                self.assertEqual(
                    sorted(slots),
                    ["campus", "instruction"] if harm
                    else ["campus", "instruction", "place"],
                    "every v2 row declares the instruction slot beside "
                    "what its v1 row declared")
        self.assertEqual(T_.release_in_force(self.conn), V2_STORE,
                         "v2 is seated but not in force — the words with "
                         "the instruction slot are not the words drafts "
                         "select")

    def test_STRIP_IDENTITY_v2_minus_the_slot_is_v1_byte_for_byte(self):
        """**THE RULING'S OWN CLAUSE — "the v1 words are byte-identical;
        only the slot is added at the ruled position" — RE-PROVED FROM THE
        DATABASE ROWS.** The spec proved it 7/7 over its fenced blocks at
        spec time; this proves it over what the migration actually seated,
        pairing each v2 row with its v1 row and asserting that removing
        `{instruction}` (the fill's empty rendering, per the trailing-space
        rule an empty slot never gets) leaves his ratified v1 body exactly.
        A byte of drift here is a word he did not rule, shipped under his
        cite."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT v2.template_id, v2.body, v1.body "
                "FROM spine.notice_templates v2 "
                "JOIN spine.notice_templates v1 "
                "  ON v1.template_id = v2.template_id "
                " AND v1.release_id = %s "
                "WHERE v2.release_id = %s ORDER BY v2.template_id",
                (RATIFIED_STORE, V2_STORE))
            pairs = cur.fetchall()
        self.assertEqual(len(pairs), 7,
                         "the strip-identity re-proof did not pair all "
                         "seven shapes — a missing row would make this "
                         "witness vacuous on the absent one")
        exact = 0
        for template_id, v2_body, v1_body in pairs:
            with self.subTest(shape=template_id):
                self.assertIn("{instruction}", v2_body,
                              "a v2 row never names the slot it declares")
                self.assertEqual(v2_body.replace("{instruction}", ""),
                                 v1_body,
                                 "stripping the slot did not leave the v1 "
                                 "body byte-for-byte — the migration "
                                 "touched his words")
                exact += 1
        self.assertEqual(exact, 7)

    def test_BAND_AWARE_placement_critical_LEADS_the_rest_follow_the_band(
            self):
        """The fifth council's ruling 4, held structurally on the seated
        rows: the two critical bands LEAD with `{instruction}`; every other
        row carries it AFTER the band clause and BEFORE the link line
        ("Open the link…")."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_id, body FROM "
                        "spine.notice_templates WHERE release_id = %s",
                        (V2_STORE,))
            rows = dict(cur.fetchall())
        # THE EMPTY-EXTRACTION CONTROL (the file's own pattern): a loop
        # over zero rows would hold the ruled placement over nothing and
        # print GREEN.
        self.assertEqual(len(rows), 7,
                         "the v2 store does not carry seven rows, so the "
                         "placement law below would be vacuously held")
        for template_id, body in rows.items():
            with self.subTest(shape=template_id):
                if template_id in V2_LEADS:
                    self.assertTrue(
                        body.startswith("{instruction}"),
                        "a critical row does not lead with the operator's "
                        "line — the ruled placement moved")
                else:
                    idx = body.index("{instruction}")
                    self.assertGreater(
                        idx, 0, "a non-critical row leads with the slot")
                    self.assertTrue(
                        body[idx:].startswith("{instruction}Open the link"),
                        "the slot is not immediately before the link line "
                        "— the ruled placement moved")

    def test_every_REACHABLE_shape_has_exactly_one_row_and_no_other(self):
        """Totality, both ways: the seven reachable shapes are covered, and
        the three the safety floor makes unreachable carry no sentence at
        all. A row for an unreachable shape would be a sentence no notice
        can ever be — dead words in a ratified release."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency_key, harm_correction FROM "
                        "spine.notice_templates WHERE release_id = %s",
                        (STORE,))
            have = {(k, h) for k, h in cur.fetchall()}
        want = {(u or T_.UNCLASSIFIED, h) for u, h in REACHABLE}
        self.assertEqual(have, want)
        for urgency, harm in UNREACHABLE:
            self.assertNotIn((urgency or T_.UNCLASSIFIED, harm), have)


class _CardFixture(unittest.TestCase):
    """A pristine database and a card with a sealed §5.5 assessment.

    NOT a test case in its own right (it declares no `test_*`), so unittest
    never stands a database up for it. It exists because two classes below
    need the SAME fixture against DIFFERENT stores, and a second copy of
    `_card` is a second thing to keep true.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures ─────────────────────────────────────────────────────
    def _card(self, *, people=8, prefix="tmpl", harm_correction=False):
        """A card with a sealed §5.5 assessment and audience slot 0 — the
        real producer (`seal_assessment`), never a hand-built row."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T, card))
        recipients = tuple(
            Recipient(member_ref=f"{prefix}-{i:02d}",
                      entity_ref=PLACE_NODE,
                      entity_path=((PLACE_NODE, "contains", PLACE_NODE),),
                      relation="residence", source="sis.housing",
                      as_of=_NOW - timedelta(hours=1),
                      membership_ref=hashlib.blake2b(
                          f"{prefix}/{i}".encode(),
                          digest_size=8).hexdigest())
            for i in range(people))
        seal_assessment(
            self.conn,
            audience=dedupe(Audience(
                recipients=recipients, tenant_id=T, card_id=card,
                release_id=RELEASE,
                ontology_release="synthetic-campus-ontology/v0",
                freshness_threshold_seconds=172800,
                thresholds={"depth_bound": 3,
                            "doubt_expansion": {"doubt": False,
                                                "relations": None}})),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING},
            harm_correction=harm_correction)
        return card


class SelectionAndFill(_CardFixture):
    """The reader against the SHIPPED store: which sentence, what fills it,
    and what refuses."""

    # ── the two byte-identities F-D measured ─────────────────────────
    def test_a_CRITICAL_and_a_ROUTINE_notice_no_longer_read_alike(self):
        """**THE FINDING'S OWN HEADLINE, DRIVEN END TO END.** F-D measured
        one f-string with no urgency in it: *"a CRITICAL EVACUATION and a
        ROUTINE notice are BYTE-IDENTICAL on the wire."* Two real drafts,
        two real selections, two different sentences — and the assertion is
        on the RENDERED BYTES, not on the template ids, because equal ids
        with equal text would satisfy a weaker test and change nothing for
        the person holding the phone."""
        crit = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="crit"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="critical")
        routine = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="routine"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="routine")
        bodies = {}
        for label, notice in (("critical", crit), ("routine", routine)):
            with self.conn.cursor() as cur:
                cur.execute("SELECT template_id, template_slots FROM "
                            "spine.notices WHERE notice_id = %s", (notice,))
                template_id, slots = cur.fetchone()
                cur.execute("SELECT body FROM spine.notice_templates WHERE "
                            "release_id = %s AND template_id = %s",
                            (STORE, template_id))
                bodies[label] = render(cur.fetchone()[0], slots)
        self.assertNotEqual(
            bodies["critical"], bodies["routine"],
            "a critical notice and a routine notice still say the same "
            "thing — F-D's first byte-identity is not closed")
        for label, body in bodies.items():
            self.assertIn(PLACE_LABEL, body, label)
            self.assertIn(CAMPUS, body, label)
        self.assertIn("911", bodies["critical"],
                      "the critical band's candidate does not carry the "
                      "standing emergency line")

    def test_a_CONFESSION_and_the_notice_it_corrects_no_longer_read_alike(
            self):
        """F-D's SECOND byte-identity: *"a CONFESSION is BYTE-IDENTICAL to
        the notice it corrects (harm_correction selects the lineage, the
        cascade and the floor — it never touches the words)."* It touches
        them now, and it is the lineage that does it: the same card, the
        same urgent band, two different sentences."""
        card = self._card(prefix="conf")
        self._card_correction_snapshot(card)
        ordinary = compose_notice(
            self.conn, tenant_id=T, card_id=card, audience_idx=0,
            owner_ref="ops-lead", entities=[PLACE_NODE], urgency="urgent")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,1)", (T, card))
        confession = compose_notice(
            self.conn, tenant_id=T, card_id=card, audience_idx=1,
            owner_ref="dean-rivera", entities=[], urgency="urgent",
            harm_correction=True)
        picked = {}
        for label, notice in (("ordinary", ordinary),
                              ("confession", confession)):
            with self.conn.cursor() as cur:
                cur.execute("SELECT template_id FROM spine.notices WHERE "
                            "notice_id = %s", (notice,))
                picked[label] = cur.fetchone()[0]
        self.assertNotEqual(picked["ordinary"], picked["confession"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT body FROM spine.notice_templates WHERE "
                        "release_id = %s AND template_id = %s",
                        (STORE, picked["confession"]))
            body = cur.fetchone()[0]
        self.assertIn("wrong", body,
                      "the correction's candidate does not say that we told "
                      "them something wrong — a confession that reads like a "
                      "notice is the identity this closes")

    def _card_correction_snapshot(self, card):
        """A second sealed snapshot in the harm_correction lineage, so a
        confession drafted on this card has an audience of its own kind
        (`compose_notice` refuses a draft that could never be approved)."""
        recipients = (Recipient(
            member_ref="harmed-01", entity_ref=PLACE_NODE,
            entity_path=((PLACE_NODE, "contains", PLACE_NODE),),
            relation="residence", source="sis.housing",
            as_of=_NOW - timedelta(hours=1), membership_ref="c0ffee"),)
        seal_assessment(
            self.conn,
            audience=dedupe(Audience(
                recipients=recipients, tenant_id=T, card_id=card,
                release_id=RELEASE,
                ontology_release="synthetic-campus-ontology/v0",
                freshness_threshold_seconds=172800,
                thresholds={"depth_bound": 3,
                            "doubt_expansion": {"doubt": False,
                                                "relations": None}})),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING},
            harm_correction=True)

    # ── totality ─────────────────────────────────────────────────────
    def test_EVERY_reachable_shape_selects_and_fills(self):
        """Total, driven rather than reasoned: all seven shapes resolve to a
        template and a complete slot set. A shape that raised here would be
        a card the machine can draft and cannot word."""
        for urgency, harm in REACHABLE:
            with self.subTest(urgency=urgency, harm_correction=harm):
                sel = select_and_fill(
                    self.conn, tenant_id=T,
                    entities=[] if harm else [PLACE_NODE],
                    urgency=urgency, harm_correction=harm)
                # HIS release is the one in force — v2 since 0106 (same
                # sitting's authority, the instruction slot placed); a
                # draft that selected from the candidate store would be a
                # draft nothing can render.
                self.assertEqual(sel.release_id, V2_STORE)
                self.assertEqual(sel.slots["campus"], CAMPUS)
                # The instruction is NEVER a fill-time slot: it lives on
                # the notice row itself (the operator's typed line) and
                # fills at render. A `Selection` that carried it would be
                # a draft freezing a line nobody typed yet.
                self.assertNotIn("instruction", sel.slots)
                if not harm:
                    self.assertEqual(sel.slots["place"], PLACE_LABEL)
                else:
                    self.assertNotIn("place", sel.slots)

    def test_the_fill_is_DETERMINISTIC(self):
        """Same card, same answer, every time — the property piece 2's
        `artifact_hash` will rest on. Ten passes rather than two, because a
        row-order dependency in the label read would show up as an
        occasional difference, not a reliable one."""
        first = select_and_fill(self.conn, tenant_id=T,
                                entities=[PLACE_NODE], urgency="urgent",
                                harm_correction=False)
        for _ in range(10):
            again = select_and_fill(self.conn, tenant_id=T,
                                    entities=[PLACE_NODE], urgency="urgent",
                                    harm_correction=False)
            self.assertEqual(first, again)
            self.assertEqual(T_.as_json(first.slots), T_.as_json(again.slots))

    # ── the refusals ─────────────────────────────────────────────────
    # (the UNRESOLVABLE-slot refusal moved to `AnUnresolvableSlotRefuses`
    #  on 2026-08-20: it must put a probe release IN FORCE to drive
    #  `select_and_fill`, and since A45 returned that would shadow his v1
    #  for every later witness in this class — so it owns its database.)

    def test_a_PLACE_slot_with_no_entity_or_TWO_entities_refuses(self):
        """§5.1's U3 gate resolves a confident card to exactly one entity.
        A body that named one place while the notice covered two would be a
        false record; one that named a place from an empty list would be the
        machine inventing the only fact it carries."""
        for entities in ([], [PLACE_NODE, "bldg-cedar"]):
            with self.subTest(entities=entities):
                with self.assertRaises(NoLawfulTemplate) as caught:
                    select_and_fill(self.conn, tenant_id=T,
                                    entities=entities, urgency="routine",
                                    harm_correction=False)
                self.assertIn("entities", str(caught.exception))

    def test_ROUTING_FURNITURE_is_never_a_notices_place(self):
        """**THE GATE THAT KEEPS A PERSON OUT OF A MEMBER'S MESSAGE.**
        `seat-vertical-transport` is a real node of the release in force
        with a perfectly readable label. It is refused because
        `prompts.NAMEABLE` is an ALLOW-LIST, and the same list excludes
        `member_ref` — the ontology's own `{"lifecycle": "runtime_only",
        "opaque": true}` type, which IS a person. Driving the furniture is
        how that is measured; driving `member_ref` directly would need a
        node the seed does not carry, and the gate does not distinguish
        between the ten types it excludes."""
        with self.assertRaises(NoLawfulTemplate) as caught:
            select_and_fill(self.conn, tenant_id=T, entities=[SEAT_NODE],
                            urgency="routine", harm_correction=False)
        self.assertIn("NAMEABLE", str(caught.exception))

    def test_a_PERSON_SHAPED_graph_label_is_refused_BEFORE_it_persists(self):
        """**THE FILL CHECK, DRIVEN AGAINST A REAL ROW.** A graph label
        carrying a real-looking phone number never reaches
        `notices.template_slots` — a column with no shred clock anywhere in
        the schema. The register is `pii.non_fictional_pii`'s, shared with
        the repo-wide source scan and the pipeline's precondition, so one
        regex changed is changed for all three.

        **AND THE FICTIONAL CONTROL IS THE HALF THAT PROVES IT IS NOT A
        BLANKET REFUSAL**: `555-0142` is the register, and a label carrying
        it fills cleanly."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,'synthetic-campus-ontology/v0',%s,'building',%s,"
                "'asserted_fact','{}')",
                (T, RELEASE, "bldg-leak", DIRTY_LABEL))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,'synthetic-campus-ontology/v0',%s,'building',%s,"
                "'asserted_fact','{}')",
                (T, RELEASE, "bldg-fiction", "Desk 555-0142, Aspen Hall"))
        with self.assertRaises(PersonDataInNotice) as caught:
            select_and_fill(self.conn, tenant_id=T, entities=["bldg-leak"],
                            urgency="routine", harm_correction=False)
        self.assertEqual(caught.exception.kinds, ["phone"])
        self.assertNotIn("617", str(caught.exception),
                         "the refusal echoed the value it exists to keep out "
                         "of a log")
        clean = select_and_fill(self.conn, tenant_id=T,
                                entities=["bldg-fiction"], urgency="routine",
                                harm_correction=False)
        self.assertEqual(clean.slots["place"], "Desk 555-0142, Aspen Hall")

    def test_a_PERSON_SHAPED_template_BODY_is_refused_at_render(self):
        """**THE SECOND CHECK, AND IT IS NOT THE FIRST ONE AGAIN.** No fill
        check can ever see this: the dirt is in the TEMPLATE, seeded by a
        migration, and the slot values are spotless. Dropping the render
        check leaves this path wide open while every fill witness stays
        green — which is what makes the two non-redundant rather than
        defence in depth."""
        self._ratify("probe.dirty-body",
                     f"reach us at {DIRTY_BODY_ADDR} — {{campus}}",
                     ["campus"], shape=("elevated", True))
        card = self._card(prefix="dirty")
        notice = self._notice_on(card, "probe.dirty-body",
                                 {"campus": CAMPUS})
        with self.assertRaises(PersonDataInNotice) as caught:
            render_body(self.conn, tenant_id=T, notice_id=notice)
        self.assertEqual(caught.exception.kinds, ["email"])
        self.assertNotIn("notexample", str(caught.exception))

    def test_the_CANDIDATE_cannot_reach_the_wire(self):
        """**`render_body` IS THE ONLY FUNCTION THAT TURNS A STORED
        SELECTION INTO MEMBER-FACING BYTES, AND IT REFUSES THE BUILD'S
        WORDS.** The seven rows of the candidate store `v0` are
        BUILD_AUTHORED forever (INSERT-only); since A45 returned the seven
        rows of HIS `v1` are FOUNDER_RATIFIED and render. That is the state
        D-086 asks for: *"the words themselves never ship unratified,
        exactly as the mind's did not."* — and now, the words that ship are
        his.

        Written as a claim about the FUNCTION rather than about what
        happens to be wired: `send.py` sends no body today either, and a
        witness resting on that would go vacuous the hour piece 2 lands."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="cand"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="critical")
        # A45 RETURNED (2026-08-20): a real draft now selects HIS ratified
        # v1, so this witness RE-POINTS rather than dies (E19.7) — the row is
        # moved onto the CANDIDATE store's row for the same shape, which is
        # exactly what a stale pointer, a mis-seated release, or a forged
        # selection would produce. The claim under test is unchanged: the
        # BUILD's words cannot become member-facing bytes, by the function.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET template_release = %s "
                        "WHERE notice_id = %s", (STORE, notice))
        with self.assertRaises(UnratifiedTemplate) as caught:
            render_body(self.conn, tenant_id=T, notice_id=notice)
        self.assertIn("BUILD_AUTHORED", str(caught.exception))
        self.assertIn("A45", str(caught.exception),
                      "the refusal does not name the sitting that would "
                      "lift it, so a reader cannot tell what is owed")
        # and the CONTROL, in the same method so the pair cannot drift: the
        # same shape from HIS release renders — the refusal is about the
        # authority of the words, never about the shape or the card.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET template_release = %s "
                        "WHERE notice_id = %s", (RATIFIED_STORE, notice))
        body = render_body(self.conn, tenant_id=T, notice_id=notice)
        self.assertEqual(body, render(RATIFIED_BODIES["ordinary.critical"],
                                      {"campus": CAMPUS, "place": PLACE_LABEL}),
                         "his ratified critical body did not render byte-"
                         "for-byte from a real draft")

    def test_a_RATIFIED_template_DOES_render(self):
        """The control. Without it the refusal above would be satisfied by a
        `render_body` that raises on everything."""
        self._ratify("probe.ratified", "All clear at {campus}.",
                     ["campus"], shape=(T_.UNCLASSIFIED, True))
        card = self._card(prefix="rat")
        notice = self._notice_on(card, "probe.ratified",
                                 {"campus": CAMPUS})
        self.assertEqual(
            render_body(self.conn, tenant_id=T, notice_id=notice),
            f"All clear at {CAMPUS}.")

    def test_a_slot_VALUE_can_never_BECOME_a_slot_marker(self):
        """**THE INJECTION A DOOR DROVE, HELD FROM BOTH DIRECTIONS.**

        `render` used to loop `str.replace` over the slots, feeding each
        substitution's OUTPUT into the next iteration's scan. So a slot VALUE
        containing a brace was re-read as a marker, and **which direction it
        went depended on dict order** — on the one string a frightened person
        reads. One-pass `re.sub` substitutes each marker in the ORIGINAL body
        exactly once and never re-scans what it wrote.

        Both directions are driven because only one of them fires under any
        given ordering, and a witness that drove the lucky one would pass
        against the defect."""
        # ① the campus name carries a place marker (alphabetically first)
        with self.assertRaises(NoLawfulTemplate) as c1:
            render("notice — {campus}",
                   {"campus": "Evil {place} College", "place": PLACE_LABEL})
        self.assertIn("brace", str(c1.exception))
        # ② the place carries a campus marker (alphabetically second)
        with self.assertRaises(NoLawfulTemplate) as c2:
            render("about {place} — {campus}",
                   {"place": "Evil {campus} Hall", "campus": CAMPUS})
        self.assertIn("brace", str(c2.exception))
        # ③ and the ORDER-INDEPENDENCE itself: a value that merely LOOKS
        #    like a marker for a slot NOT in the map is refused the same
        #    way, rather than surviving because nothing matched it.
        with self.assertRaises(NoLawfulTemplate):
            render("{campus}", {"campus": "Evil {nosuch} College"})
        # the control — a clean value still renders, so ① and ② are not a
        # blanket refusal of every fill.
        self.assertEqual(render("about {place} — {campus}",
                                {"place": PLACE_LABEL, "campus": CAMPUS}),
                         f"about {PLACE_LABEL} — {CAMPUS}")

    def test_a_DIRTY_display_name_is_refused_at_the_fill(self):
        """**THE `{campus}` HALF OF THE FILL CHECK, WHICH NO WITNESS DROVE
        UNTIL A DOOR ASKED.** Both resolvers run the same
        `pii.non_fictional_pii`, and every person-data witness in this file
        pointed at the GRAPH LABEL — so the tenant-row path was covered by
        code and by nothing else. `spine.tenants.display_name` is the one
        per-campus word in every body; a real-looking address in it would
        sign every notice this campus sends."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT display_name FROM spine.tenants WHERE "
                        "tenant_id = %s", (T,))
            original = cur.fetchone()[0]
            cur.execute("UPDATE spine.tenants SET display_name = %s WHERE "
                        "tenant_id = %s", (DIRTY_CAMPUS, T))
        try:
            with self.assertRaises(PersonDataInNotice) as caught:
                select_and_fill(self.conn, tenant_id=T,
                                entities=[PLACE_NODE], urgency="routine",
                                harm_correction=False)
            self.assertEqual(caught.exception.kinds, ["email"])
            self.assertIn("campus", str(caught.exception))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET display_name = %s "
                            "WHERE tenant_id = %s", (original, T))

    def test_render_body_is_TOTAL_over_its_JSONB_column(self):
        """**SIX SHAPES, EACH REFUSED BY NAME.** `template_slots` is `jsonb`
        on an UPDATE-able table and `the_selection_is_whole` only counts
        non-NULLs, so it cannot see inside. `render_body` used to carry
        `dict(slots) if not isinstance(slots, dict) else slots` — a coercion
        whose only job was to ACCEPT what should be refused, and which raised
        a bare `TypeError`/`ValueError` from inside a stdlib call on every
        one of these. The coercion is deleted; `_slot_map` refuses and names
        the shape."""
        # `render_body` refuses an UNRATIFIED row BEFORE it looks at the
        # slot shape — the right order (the graver refusal first), and the
        # reason this witness rides a ratified fixture rather than a shipped
        # candidate. `_ratify` is idempotent so it may share one with
        # `test_a_RATIFIED_template_DOES_render`; the store has exactly three
        # shapes free of the shipped seven.
        self._ratify("probe.ratified", "All clear at {campus}.",
                     ["campus"], shape=(T_.UNCLASSIFIED, True))
        notice = self._notice_on(self._card(prefix="jsonb"), "probe.ratified",
                                 {"campus": CAMPUS})
        shapes = [("null", "null"), ("string", '"just text"'),
                  ("array", '["campus"]'), ("number", "42"),
                  ("boolean", "true"),
                  ("object with a non-text value", '{"campus": 7}')]
        for name, raw in shapes:
            with self.subTest(shape=name):
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET template_slots = "
                                "%s::jsonb WHERE notice_id = %s",
                                (raw, notice))
                with self.assertRaises(NoLawfulTemplate) as caught:
                    render_body(self.conn, tenant_id=T, notice_id=notice)
                # the refusal names the ROW, so an operator knows which one
                # was written wrong
                self.assertIn(notice, str(caught.exception))

    def test_render_REFUSES_a_leftover_brace(self):
        """`render` is pure and total. 0103's CHECK makes this unreachable
        through the store — but `slots` arrives from a jsonb column on an
        UPDATE-able table, and the day a hand truncates one the alternative
        to this refusal is a member reading a literal brace."""
        with self.assertRaises(NoLawfulTemplate):
            render("about {place} — {campus}", {"campus": CAMPUS})
        self.assertEqual(render("plain words", {}), "plain words")

    def test_render_body_refuses_a_notice_that_carries_NO_selection(self):
        """A notice drafted before 0103 has three NULL columns. It must not
        be dressed in a generic line — the whole finding is that a generic
        line is what a critical evacuation was getting."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="null"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="routine")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET template_release = NULL, "
                        "template_id = NULL, template_slots = NULL "
                        "WHERE notice_id = %s", (notice,))
        with self.assertRaises(NoLawfulTemplate) as caught:
            render_body(self.conn, tenant_id=T, notice_id=notice)
        self.assertIn("no template selection", str(caught.exception))

    def test_the_notice_row_refuses_a_HALF_SET_selection(self):
        """The three columns move together or not at all. A notice naming a
        template with no slots would render a brace; one carrying slots and
        no template has values for a sentence nobody can find."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="half"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="routine")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                cur.execute("UPDATE spine.notices SET template_slots = NULL "
                            "WHERE notice_id = %s", (notice,))
            self.assertIn("the_selection_is_whole", str(caught.exception))

    def test_the_notice_row_refuses_a_template_that_does_not_EXIST(self):
        """The FK into an INSERT-only release is what makes a sealed
        selection resolvable forever — the same property taxonomy law 8
        gives a historical card."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="fk"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="routine")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.ForeignKeyViolation):
                cur.execute("UPDATE spine.notices SET template_id = "
                            "'invented' WHERE notice_id = %s", (notice,))

    # ── helpers ──────────────────────────────────────────────────────
    def _notice_on(self, card, template_id, slots):
        """Draft, then point the row at a fixture template. The DRAFT is
        real (`compose_notice`, its own selection, its own guards); only the
        row's template pointer is moved — to the fixture's own ratified
        release (see `RATIFIED_PROBE_STORE`), because since A45 returned the
        in-force release is HIS and the probes must not shadow it."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=card, audience_idx=0,
            owner_ref="ops-lead", entities=[PLACE_NODE], urgency="routine")
        with self.conn.cursor() as cur:
            # the pointer is (release, template_id) — `render_body` joins on
            # `template_release`, so a probe seated in RATIFIED_PROBE_STORE is
            # only reachable if the row names that release too.
            cur.execute("UPDATE spine.notices SET template_release = %s, "
                        "template_id = %s, template_slots = %s "
                        "WHERE notice_id = %s",
                        (RATIFIED_PROBE_STORE, template_id, T_.as_json(slots),
                         notice))
        return notice

    def _ratify(self, template_id, body, slots, *, shape):
        """Seat a FOUNDER_RATIFIED row so the render path can be driven at
        all. A fixture, and it says so: the shipped store carries seven
        candidates and `render_body` refuses every one of them, which is
        the property under test three methods down.

        **`shape` IS AN ARGUMENT BECAUSE THE STORE REFUSED THE LAZY
        VERSION.** The first draft of this helper hard-coded
        `('routine', true)` and the second fixture hit
        `one_template_per_reachable_shape` — the UNIQUE doing exactly its
        job. The three fixtures therefore sit on the three shapes
        `URGENCY_FLOOR` makes UNREACHABLE, so none of them can ever be
        selected by a real draft and none of them shadows a shipped row.

        Nothing is cleaned up afterwards and that is not laziness: the
        store is INSERT-only with `ENABLE ALWAYS`, so a fixture row cannot
        be deleted by anything short of a new database. Every witness names
        its own template id, so no test reads another's fixture."""
        urgency, harm = shape
        with self.conn.cursor() as cur:
            # the probes' own RATIFIED release, dated EARLIER than his v1 (see the
            # constant). ON CONFLICT: `spine.releases` is INSERT-only, so the
            # first fixture creates it and every later one finds it.
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'notice_templates',"
                "'a witness (test fixture — ratified probes)','2020-01-01',"
                "'ratified probe rows only, reached by pointer; dated before "
                "his v1 so it is never in force') "
                "ON CONFLICT DO NOTHING", (RATIFIED_PROBE_STORE,))
            cur.execute(
                "INSERT INTO spine.notice_templates (release_id, template_id,"
                " urgency_key, harm_correction, slots, body, authority, cite)"
                " VALUES (%s,%s,%s,%s,%s,%s,'FOUNDER_RATIFIED',"
                "'A45-RAT 2026-08-18') ON CONFLICT DO NOTHING",
                (RATIFIED_PROBE_STORE, template_id, urgency, harm, slots,
                 body))


class TheInstructionSlot(_CardFixture):
    """A45 Q1(a) + the fifth council's ruling 4, driven on real drafts.

    The operator's typed line lives on `spine.notices.instruction` — a
    COLUMN, because the console field is piece 3 — and fills `{instruction}`
    at RENDER, per the ruled fill: the typed text plus ONE trailing space if
    non-empty, the empty string if NULL, so an empty slot leaves his v1
    bytes untouched (no double space, no blank line). The schema's CHECK is
    0083's covenant-point class one column over: a line a human can be held
    to — visible, bounded, no control characters, spaces lawful.
    """

    #: A lawful typed line (fictional register; sentences, spaces lawful).
    LINE = "Use the north stair."

    def _drafted(self, *, urgency, harm=False, prefix="ins"):
        """A real draft of the shape, its notice_id — via the production
        constructor, so the selection is v2 (the release in force)."""
        card = self._card(prefix=f"{prefix}-{urgency or 'un'}-{int(harm)}",
                          harm_correction=harm)
        return compose_notice(
            self.conn, tenant_id=T, card_id=card, audience_idx=0,
            owner_ref="ops-lead", entities=[] if harm else [PLACE_NODE],
            urgency=urgency, harm_correction=harm)

    def _type(self, notice_id, line):
        """The operator types a line into a DRAFT (pre-approval — lawful;
        the console write path is piece 3, so tests write the column the
        way the well will)."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET instruction = %s "
                        "WHERE notice_id = %s", (line, notice_id))

    def _row(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_id, template_slots FROM "
                        "spine.notices WHERE notice_id = %s", (notice_id,))
            return cur.fetchone()

    def test_a_TYPED_line_LEADS_a_critical_and_FOLLOWS_the_band_elsewhere(
            self):
        """The ruled placement, on rendered bytes: row 1 leads with the
        line; row 2 carries it after the band clause and before the link
        line. Byte-exact against the v1 rendering with the line inserted at
        exactly the ruled position — nothing else may move."""
        crit = self._drafted(urgency="critical", prefix="lead")
        self._type(crit, self.LINE)
        template_id, slots = self._row(crit)
        self.assertEqual(template_id, "ordinary.critical")
        v1 = render(RATIFIED_BODIES[template_id], slots)
        self.assertEqual(
            render_body(self.conn, tenant_id=T, notice_id=crit),
            f"{self.LINE} {v1}",
            "a critical's typed line does not LEAD the body with one "
            "trailing space — the ruled fill or placement moved")

        urg = self._drafted(urgency="urgent", prefix="band")
        self._type(urg, self.LINE)
        template_id, slots = self._row(urg)
        self.assertEqual(template_id, "ordinary.urgent")
        v1 = render(RATIFIED_BODIES[template_id], slots)
        self.assertEqual(
            render_body(self.conn, tenant_id=T, notice_id=urg),
            v1.replace("they need. Open the link",
                       f"they need. {self.LINE} Open the link"),
            "an urgent's typed line is not after the band clause and "
            "before the link line — the ruled placement moved")

    def test_an_EMPTY_slot_renders_his_v1_bytes_for_all_SEVEN(self):
        """The council's empty=omit clause, total: a NULL instruction
        renders every reachable shape BYTE-IDENTICAL to its v1 rendering —
        never a blank, never a double space. This is the fill's half of the
        strip-identity the store witness proves at rest."""
        exact = 0
        for urgency, harm in REACHABLE:
            with self.subTest(urgency=urgency, harm_correction=harm):
                notice = self._drafted(urgency=urgency, harm=harm,
                                       prefix="empty")
                template_id, slots = self._row(notice)
                self.assertEqual(
                    render_body(self.conn, tenant_id=T, notice_id=notice),
                    render(RATIFIED_BODIES[template_id], slots),
                    "an empty instruction did not leave the v1 bytes — "
                    "the omission rule broke on this shape")
                exact += 1
        self.assertEqual(exact, 7)

    def test_the_CHECK_refuses_a_line_nobody_could_be_held_to(self):
        """0083's covenant-point class, one column over, at the SCHEMA:
        blank (zero-width) lines, control characters, the empty string and
        an unbounded paste are refused where they would otherwise persist;
        a real sentence LANDS (the control), and clearing back to NULL is
        lawful — the column is nullable because the line is optional."""
        notice = self._drafted(urgency="critical", prefix="check")
        for bad, why in (("   ", "zero-width: spaces only"),
                         ("", "empty string"),
                         ("evacuate\x07now", "a control character"),
                         ("x" * 513, "unbounded")):
            with self.subTest(refused=why):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    self._type(notice, bad)
        self._type(notice, self.LINE)  # the control: a sentence lands
        self._type(notice, None)      # and NULL clears it
        with self.conn.cursor() as cur:
            cur.execute("SELECT instruction FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            self.assertIsNone(cur.fetchone()[0])

    def test_a_BRACE_in_the_typed_line_is_refused_at_the_fill(self):
        """`a slot VALUE can never BECOME a slot marker` — the one-pass
        render's law, extending to the operator's line unchanged: a typed
        `{place}` is never substituted (one pass, never re-scanned) and the
        leftover brace REFUSES rather than sends."""
        notice = self._drafted(urgency="critical", prefix="brace")
        self._type(notice, "go to {place} now.")
        with self.assertRaises(NoLawfulTemplate):
            render_body(self.conn, tenant_id=T, notice_id=notice)

    def test_a_DIRTY_typed_line_is_refused_at_RENDER(self):
        """The outbound person-data lint covers the typed text where it
        becomes member-facing bytes: `render_body`'s finished-body scan —
        the same check that catches a dirty template — catches a dirty
        instruction. (The draft-side lint over the typed text rides the
        console's write path, which is piece 3's; until then the render
        check is the one non-vacuous gate, and it is driven here.)"""
        notice = self._drafted(urgency="critical", prefix="dirty")
        self._type(notice, _asm("call me on 617", "-", "555", "-", "8842"))
        with self.assertRaises(PersonDataInNotice):
            render_body(self.conn, tenant_id=T, notice_id=notice)


class AnUnresolvableSlotRefuses(_CardFixture):
    """**THE RESOLVER SET IS CLOSED.** A future release that mints a slot this
    build has no fact for must refuse the draft BY NAME — not render a brace,
    and not quietly drop the slot.

    **ITS OWN DATABASE, AND A45 IS WHY.** This witness drives
    `select_and_fill`, which reads the release IN FORCE and cannot be told
    another (a caller may not name the template — that is the function's
    law). To be selected, the probe release must outrank his `v1`, which
    means a LATER ratified release; and `spine.releases` is INSERT-only with
    `ENABLE ALWAYS`, so once seated it would be in force for every later
    witness in the class — every real draft would select a release with no
    `ordinary.*` rows. It lived inside `SelectionAndFill` until 2026-08-20,
    when his real v1 landed and the shadowing became real. Same pattern as
    `NoLawfulWords`.
    """
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('notice-templates/v-unknown-slot',"
                "'notice_templates','a witness (test fixture)','2099-01-01',"
                "'one row declaring a slot no resolver fills')")
            cur.execute(
                "INSERT INTO spine.notice_templates (release_id, template_id,"
                " urgency_key, harm_correction, slots, body, authority, cite)"
                " VALUES ('notice-templates/v-unknown-slot','probe.unknown-slot',"
                "'routine',true,ARRAY['campus','weather'],"
                "'hi {weather} — {campus}','FOUNDER_RATIFIED',"
                "'A45-RAT 2026-08-18')")

    def test_the_probe_release_is_the_one_in_force(self):
        """The control: without it the refusal below could be the reader
        never having found the fixture release."""
        self.assertEqual(T_.release_in_force(self.conn),
                         "notice-templates/v-unknown-slot")

    def test_a_template_declaring_an_UNRESOLVABLE_slot_refuses(self):
        with self.assertRaises(NoLawfulTemplate) as caught:
            select_and_fill(self.conn, tenant_id=T, entities=[],
                            urgency="routine", harm_correction=True)
        self.assertIn("weather", str(caught.exception))


class NoLawfulWords(_CardFixture):
    """A shape the release in force does not cover, and what must happen.

    **IT OWNS ITS OWN DATABASE, AND THE STORE IS WHY.** This witness needs a
    template release that is MISSING a shape, which means seating one that
    outranks `notice-templates/v0` — and `spine.releases` is INSERT-only
    with `ENABLE ALWAYS`, so nothing can put it back afterwards. The first
    draft of this test seated the release inside `SelectionAndFill` and
    cleaned up in a `finally: DELETE FROM spine.releases`, which the trigger
    refuses: the cleanup would have raised, the release would have stayed,
    and **every later witness in that class would have been measuring an
    empty store** while the failure was reported as a teardown error. A
    fresh database is the only honest cleanup an immutable release has.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # A LATER release than 0103's, so `release_in_force`'s
        # `ratified_at DESC` picks it — the same rule 0039/Q-17 ruled for
        # every other release in the system, exercised rather than
        # asserted. It carries SIX of the seven reachable shapes and
        # deliberately not `critical`/ordinary: a release that covers
        # everything can never show what an uncovered shape does, which is
        # how a refusal branch becomes decorative.
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('notice-templates/v-gap',"
                "'notice_templates','a witness (test fixture)','2099-01-01',"
                "'six of seven shapes — the critical ordinary band is "
                "deliberately absent')")
            for urgency, harm in REACHABLE:
                key = urgency or T_.UNCLASSIFIED
                if (urgency, harm) == ("critical", False):
                    continue
                cur.execute(
                    "INSERT INTO spine.notice_templates (release_id, "
                    "template_id, urgency_key, harm_correction, slots, body, "
                    "authority, cite) VALUES ('notice-templates/v-gap',%s,%s,"
                    "%s,ARRAY['campus'],%s,'FOUNDER_RATIFIED',"
                    "'A45-RAT 2026-08-18')",
                    (f"gap.{key}.{harm}", key, harm,
                     f"a {key} notice from {{campus}}"))

    def test_the_LATER_release_is_the_one_in_force(self):
        """The control. Without it every refusal below could be explained by
        the reader never having found the fixture release at all."""
        self.assertEqual(T_.release_in_force(self.conn),
                         "notice-templates/v-gap")

    def test_an_UNCOVERED_shape_REFUSES_and_compose_notice_persists_NOTHING(
            self):
        """**THE REFUSAL IS THE WHOLE POINT: IT MUST NOT FALL BACK.** The
        lawful-looking alternative — draft anyway and let `send.py`'s literal
        carry it — is precisely the state F-D measured, where a critical
        evacuation and a routine notice were byte-identical. So a card whose
        shape has no ratified sentence gets NO NOTICE.

        **THE CLAIM IS SCOPED TO `compose_notice`, and it used to be wider
        than the code.** This function's transaction rolls back whole — no
        notice, no staged event. It says NOTHING about what the ORCHESTRATOR
        above it has already committed, because `assess_and_draft` seals a
        §5.5 assessment in its own transaction first. That path is measured,
        exactly, in `test_the_PRODUCTION_PATH_leaves_a_DEAD_STRAND_and_names_
        it` below."""
        with self.assertRaises(NoLawfulTemplate) as caught:
            select_and_fill(self.conn, tenant_id=T, entities=[PLACE_NODE],
                            urgency="critical", harm_correction=False)
        self.assertIn("critical", str(caught.exception))
        self.assertIn(
            "v-gap", str(caught.exception),
            "the refusal does not name the release that is missing the "
            "sentence — an operator reading the beat's failure line cannot "
            "tell which ratification is owed")

        card = self._card(prefix="uncovered")
        with self.assertRaises(NoLawfulTemplate):
            compose_notice(self.conn, tenant_id=T, card_id=card,
                           audience_idx=0, owner_ref="ops-lead",
                           entities=[PLACE_NODE], urgency="critical")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE card_id = "
                        "%s", (card,))
            self.assertEqual(
                cur.fetchone()[0], 0,
                "a wordless notice persisted — the refusal must roll the "
                "draft back whole")
            # The proof event stages in the SAME transaction as the draft
            # (§5.7 atomicity), so a rolled-back draft must leave no
            # `notice.drafted` behind either. A staged event for a notice
            # that does not exist is a record of something that is not so.
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'notice.drafted'",
                        (card,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the rolled-back draft left a notice.drafted "
                             "event staged for a notice that never existed")

    def test_the_PRODUCTION_PATH_leaves_a_DEAD_STRAND_and_names_it(self):
        """**WHAT THE REFUSAL ACTUALLY LEAVES BEHIND, THROUGH THE REAL
        ORCHESTRATOR — and it is larger than the direct-call witness above
        measures.**

        `compose_notice` rolls its own transaction back whole. But
        `assess_and_draft` does FIVE of §5.5's steps FIRST, each committing
        on its own (its own docstring: *"not atomic across producers (F6):
        `seal_assessment` and `compose_notice` each commit their own
        transaction"*). So when the words are refused, the assessment has
        already been sealed and the audience slot already seated. A door was
        right that the previous witness's claim — "the draft rolls back
        whole" — was true of the FUNCTION and not of the PATH.

        The strand is SOUND and it is asserted here rather than described:
        an `impact_snapshot` (INSERT-only, an auditable §5.5 determination in
        its own right), an `audiences` slot 0, **NO notice**, and **NO
        `notice.drafted` event** — the two things whose existence would be a
        record of something that is not so. And it is DEAD, not a loop: the
        card stays where the beat found it, and `_pending_cards` — which
        selects `base = 'received'` — does not pick it up again.
        """
        from packages.spine.notify.draft import assess_and_draft
        from packages.spine.worker import _pending_cards

        card = self._card(prefix="strand")
        with self.conn.cursor() as cur:
            for i in range(4):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T, f"strand-{i:02d}", PLACE_NODE,
                     _NOW - timedelta(days=30), _NOW - timedelta(hours=1),
                     _NOW))

        with self.assertRaises(NoLawfulTemplate):
            assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[PLACE_NODE], owner_ref="ops-lead",
                             now=_NOW, urgency="critical")

        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE card_id=%s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], 0, "a wordless notice")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'notice.drafted'",
                        (card,))
            self.assertEqual(cur.fetchone()[0], 0, "an event for no notice")
            # what DOES survive, asserted exactly rather than tolerated
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 2,
                             "the sealed §5.5 assessments (this card's "
                             "fixture one, plus the one this refused pass "
                             "sealed before reaching the words)")
            cur.execute("SELECT count(*) FROM spine.audiences WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "triaged",
                             "the refusal moved the card, which no part of "
                             "this path is entitled to do")
        # DEAD, not a loop: the understanding organ never sees it again.
        self.assertNotIn(
            card, [c for c, _refs in _pending_cards(self.conn, tenant_id=T,
                                                    limit=50)],
            "the strand is back on the understanding queue, so the beat "
            "would re-seal an assessment for it on every pass")

    def test_the_COVERED_shapes_still_draft(self):
        """The control that keeps the refusal above a MEASUREMENT. Without
        it, a `select_and_fill` that raised on everything would pass."""
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="covered"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="urgent")
        self.assertEqual(
            render_body(self.conn, tenant_id=T, notice_id=notice),
            f"a urgent notice from {CAMPUS}")


class TheRatifiedReleaseIsNeverDemoted(_CardFixture):
    """**A CANDIDATE RELEASE MAY NOT UN-SEAT RATIFIED WORDS.**

    The door's HIGH finding, and the shape of the defect matters: this is not
    a corner case, it is **the next thing that happens after A45 returns —
    and A45 RETURNED on 2026-08-20, so ① below is his REAL release.**
    He rules, `notice-templates/v1` lands FOUNDER_RATIFIED and goes in force.
    Then the second sitting is drafted — a sheet of candidates, exactly as v0
    is today — and under a date-only order that sheet WON. Every sentence he
    had ratified would have been demoted by a sheet nobody had ruled: a
    critical draft would select the candidate row and die at `render_body`,
    and any shape the sheet did not yet cover would refuse outright.
    (Since 0106 his REAL `v2` — the instruction slot, D-086 piece 2 — is the
    newest ratified release, so the candidate sheet this class seats is the
    sitting after THAT: a `v3` nobody has ruled.)

    Its own database, because `spine.releases` is INSERT-only with
    `ENABLE ALWAYS` — a release seated to drive this can never be taken back
    out, and a `finally` that tried would raise inside teardown while leaving
    every later witness measuring the wrong store.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with cls.conn.cursor() as cur:
            # ① HIS release — REAL since 2026-08-20. This class used to seat
            #    a rehearsal `notice-templates/v1` here with invented bodies;
            #    0104 now seats the real one (A45-RAT 2026-08-20) and the
            #    rehearsal's name collided with it on the PK. The rehearsal
            #    became the witness: nothing is seated for ①, and the
            #    precondition is ASSERTED rather than manufactured.
            cur.execute("SELECT count(*) FROM spine.notice_templates WHERE "
                        "release_id = %s AND authority = 'FOUNDER_RATIFIED'",
                        (RATIFIED_STORE,))
            assert cur.fetchone()[0] == 7, (
                "his v1 is not seated — 0104 did not apply, and this class "
                "would be measuring a rehearsal")
            # …and his REAL v2 (0106) — asserted for the same reason: the
            # rehearsal that used to be seated HERE under that name became
            # real, exactly as v1's did, and the collision is the witness.
            cur.execute("SELECT count(*) FROM spine.notice_templates WHERE "
                        "release_id = %s AND authority = 'FOUNDER_RATIFIED'",
                        (V2_STORE,))
            assert cur.fetchone()[0] == 7, (
                "his v2 is not seated — 0106 did not apply, and this class "
                "would be measuring the wrong newest-ratified release")
            # ② THE NEXT CANDIDATE SITTING — later, and nobody has ruled it.
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('notice-templates/v3',"
                "'notice_templates','BUILD (unratified — the A46 candidates "
                "await the founder)','2026-09-01','the next sheet')")
            for urgency, harm in REACHABLE:
                key = urgency or T_.UNCLASSIFIED
                cur.execute(
                    "INSERT INTO spine.notice_templates (release_id, "
                    "template_id, urgency_key, harm_correction, slots, body, "
                    "authority, cite) VALUES ('notice-templates/v3',%s,%s,%s,"
                    "ARRAY['campus'],%s,'BUILD_AUTHORED',NULL)",
                    (f"cand.{key}.{harm}", key, harm,
                     f"a NEWER candidate {key} sentence from {{campus}}"))

    def test_authority_outranks_recency_but_is_not_a_PIN_to_one_release(
            self):
        """The cure and its control, in ONE method and in that order.

        **THEY WERE TWO METHODS AND THE SPLIT WAS THE BUG.** The control
        seats a NEWER RATIFIED release, `spine.releases` is INSERT-only so it
        can never be taken back out, and unittest runs methods
        alphabetically — so `test_a_NEWER…` ran FIRST, left v3 in force, and
        the demotion witness read v3 where it expected v1 and failed. A
        witness whose meaning depends on the alphabet is not a witness. The
        sequence that matters is written down instead of implied.
        """
        # ① the cure: his newest ratified (v2 since 0106) outranks the
        #    LATER candidate v3
        self.assertEqual(T_.release_in_force(self.conn),
                         V2_STORE,
                         "a candidate release dated later than his RATIFIED "
                         "ones is in force — every sentence he ruled has "
                         "been demoted by a sheet nobody has ruled")
        # ② the control, and it is what keeps ① from being a pin to v2:
        #    authority is the FIRST key, not the only one. Among releases
        #    carrying his words, recency still decides — so his NEXT sitting
        #    takes over with no code change, which is 0103's own promise.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('notice-templates/v4',"
                "'notice_templates','founder (A47)','2026-10-01','his next')")
            cur.execute(
                "INSERT INTO spine.notice_templates (release_id, template_id,"
                " urgency_key, harm_correction, slots, body, authority, cite)"
                " VALUES ('notice-templates/v4','his2.critical','critical',"
                "false,ARRAY['campus'],'his SECOND critical from {campus}',"
                "'FOUNDER_RATIFIED','A47-RAT 2026-10-01')")
        self.assertEqual(T_.release_in_force(self.conn),
                         "notice-templates/v4",
                         "authority became a PIN rather than the first sort "
                         "key — his next ratified sitting cannot take over")

    def test_a_CRITICAL_draft_still_gets_HIS_words_and_they_RENDER(self):
        """End to end, because `release_in_force` returning the right string
        proves nothing on its own: the draft must select from his release and
        `render_body` must hand back his sentence — which it can only do if
        the row it reached is FOUNDER_RATIFIED. Since 0106 "his sentence" is
        v2's (the instruction slot placed, A45-RAT 2026-08-20), pinned in
        `RATIFIED_BODIES_V2`, and with no line typed it renders his v1
        bytes exactly — the council's empty=omit clause."""
        # STATED, not inherited: the method above seats a v4 that would
        # legitimately displace v2, and it sorts after this one. If that ever
        # changes, this fails loudly here rather than somewhere downstream.
        self.assertEqual(T_.release_in_force(self.conn),
                         V2_STORE,
                         "this witness's precondition is gone — some other "
                         "method in this class seated a release first")
        notice = compose_notice(
            self.conn, tenant_id=T, card_id=self._card(prefix="ratwins"),
            audience_idx=0, owner_ref="ops-lead", entities=[PLACE_NODE],
            urgency="critical")
        with self.conn.cursor() as cur:
            cur.execute("SELECT template_release, template_id FROM "
                        "spine.notices WHERE notice_id = %s", (notice,))
            release, template_id = cur.fetchone()
        self.assertEqual(release, V2_STORE)
        self.assertEqual(template_id, "ordinary.critical")
        rendered = render_body(self.conn, tenant_id=T, notice_id=notice)
        self.assertEqual(
            rendered,
            render(RATIFIED_BODIES_V2["ordinary.critical"],
                   {"campus": CAMPUS, "place": PLACE_LABEL,
                    "instruction": ""}),
            "a critical draft did not get HIS ratified sentence, rendered")
        self.assertEqual(
            rendered,
            render(RATIFIED_BODIES["ordinary.critical"],
                   {"campus": CAMPUS, "place": PLACE_LABEL}),
            "the empty slot did not leave his v1 bytes — the omission "
            "rule broke on the shape a frightened person reads first")

class OnlyReader(unittest.TestCase):
    """**THE "ONLY MODULE THAT READS THE STORE" CLAIM, HELD BY A SCAN.**

    `understand/taxonomy.py` states the same discipline for the taxonomy as
    PROSE — *"THE VOCABULARY IS DATA, AND THIS IS THE ONLY MODULE THAT READS
    IT"* — and prose is a convention. A door was right that this module's own
    claim was wider than anything checked. It is checked now.

    **THE SCAN'S RESIDUAL, DISCLOSED BY NAME rather than implied away:** it
    matches source TEXT, so a query assembled from fragments, the table
    reached through a view, or `psql` at a console are all outside it; and
    the TEST package is exempt by construction, because the witnesses must
    seat and read fixture rows to drive anything. What it CAN do — and the
    only thing it claims — is make a SECOND production reader impossible to
    add silently.
    """

    #: Production only. `packages/spine/tests` is exempt (above), and so is
    #: `db/`, which is where the store is DEFINED.
    ROOT = pathlib.Path(__file__).resolve().parents[1]

    def _production_sources(self):
        found = [p for p in sorted(self.ROOT.rglob("*.py"))
                 if "tests" not in p.parts and "__pycache__" not in p.parts]
        # THE EMPTY-EXTRACTION CONTROL: a walk that found nothing would
        # report no second reader and print exactly what a clean tree does.
        self.assertGreater(len(found), 30,
                           "the production walk collapsed, so this law would "
                           "be passing over an empty tree")
        return found

    def test_ONE_production_module_names_the_store(self):
        namers = sorted(p.name for p in self._production_sources()
                        if "spine.notice_templates" in p.read_text())
        self.assertEqual(
            namers, ["templates.py"],
            "a second production module names spine.notice_templates. The "
            "selection rule is one UNIQUE and one WHERE, and a second "
            "spelling of it is how 'which sentence serves this notice' "
            "starts to have two answers")

    def test_ONE_production_module_reads_a_template_BODY(self):
        """The load-bearing half of the narrowed claim: if no other
        production module can reach `body`, every production path to
        member-facing bytes goes through `render_body` and meets its
        refusal — whatever `render` itself does or does not check."""
        readers = sorted(p.name for p in self._production_sources()
                         if "t.body" in p.read_text()
                         or "SELECT body" in p.read_text())
        self.assertEqual(readers, ["templates.py"])


if __name__ == "__main__":
    unittest.main()
