"""The migration law-lint — D-019's RLS law as a gate (G-5, migration zero).

Landed through v1.20's governed door. Stdlib text-level enforcement of the
laws a server isn't needed to check; the LIVE apply harness (real PostgreSQL
via the recorded Docker protocol, Live rule 2026-07-18) is 0002's named
precondition — this lint is the floor, never the substitute, and says so.

The laws it holds today:
  L1  every CREATE TABLE in spine.* either carries tenant_id or is an
      enumerated GLOBAL control table;
  L2  every non-global table has ENABLE + FORCE ROW LEVEL SECURITY and at
      least one CREATE POLICY;
  L3  migration files are gaplessly numbered and each records itself in
      spine.schema_migrations;
  L4  seeds are fictional-only (@example.edu / 555-01xx registers; the
      demo's PII law carried per D-009) — no real-looking person-data;
  L5  no INSERT carries an inline email/phone outside the fictional
      registers;
  L6  from 0008 forward, the ENUMERATED weakening spellings cannot land
      unreviewed — a tripwire over known shapes, NOT a proof that
      nothing was weakened (see the note above `_WEAKENING`; the
      isolation law's real proof is behavioural, in the apply harness).
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.sqltext import strip_comments  # noqa: E402

MIGRATIONS = sorted(
    (pathlib.Path(__file__).resolve().parents[3] / "db/migrations").glob("*.sql"))

#: GLOBAL control tables — no tenant rows, no person data, ever. Additions to
#: this list are law changes: reviewed, never convenient.
#: event_literals added at 0002 (the closed vocabulary is schema-global data).
#: The six release tables added at 0005 — PLATFORM VOCABULARY per the
#: in-file tenancy decision (ratified v0 contracts; tenant release-PINNING
#: is tenant-scoped later, the vocabulary itself is not).
#: provider_health added at 0066 (founder ruling Q-14) — the model-provider
#: circuit breaker is an UPSTREAM-DEPENDENCY fact shared across every tenant,
#: carries no person-data, and the circuit being open is not one campus's
#: private state. A tenant_id here would be a lie about what the row is; RLS
#: would hide a global outage from the very surface that must elevate the 911
#: line. Reviewed, not convenient.
#: NOT HERE, and the Q-25 door is the reason: 0083's
#: `spine.send_freeze_episodes` carries a tenant_id, so listing it would
#: have unpoliced every CAMPUS's episodes in order to publish the platform's
#: own. It is RLS'd like any tenant table and carries one named second
#: policy for its global rows — the reviewed law change is seated in
#: db/apply_harness.py (step 3b), where the predicate is pinned.
GLOBAL_TABLES = {
    "spine.emergency_handoff_settings",  # PR83: fixed GLOBAL provisional version data only

    # 0085 (Q-20 seeded): the six send classes — platform reference rows.
    "spine.send_classes",
    "spine.schema_migrations", "spine.event_literals",
    "spine.releases", "spine.taxonomy_leaves", "spine.taxonomy_vocab",
    "spine.ontology_types", "spine.verification_map",
    "spine.verification_params", "spine.provider_health",
    # send_policy added at 0067 (Q-22): PLATFORM policy rows (the ratified
    # E9.2 cap, the global send-freeze flag) — no tenant rows, no person
    # data; the per-campus kill switch is the TENANT-SCOPED
    # tenant_send_freeze, RLS'd like every tenant table. Reviewed, not
    # convenient.
    "spine.send_policy",
    # notice_templates added at 0103 (founder ruling D-086, 2026-08-17):
    # the member-facing SENTENCES, as a ratified release. Global for the
    # same reason the six 0005 release tables are — these are the
    # founder's words, PLATFORM VOCABULARY, not a campus's content — and
    # the one per-campus word in every body, the institution's own name,
    # is a SLOT (`{campus}` ← spine.tenants.display_name) rather than a
    # column. NO PERSON DATA, ever: the store holds template text and
    # slot NAMES, never a value; the resolved values live on
    # spine.notices.template_slots, which is tenant-scoped and RLS'd like
    # every other column on that row. Reviewed, not convenient.
    "spine.notice_templates",
    # ai_model_routing + ai_model_prices added at 0105 (founder ruling
    # D-094, 2026-08-20): per-step model choice and per-(provider, model)
    # prices as FOUNDER-RATIFIED ROWS — platform configuration the founder
    # ratifies, the same class as send_policy (0067) and provider_health
    # (0066). No tenant rows (one route serves every campus until per-tenant
    # pinning exists), and NO PERSON DATA, ever: a provider name, a vendor
    # model id, a version label, a price, a cite. Reviewed, not convenient.
    "spine.ai_model_routing", "spine.ai_model_prices",
}

_CREATE = re.compile(
    r"CREATE TABLE\s+(?P<name>[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\s*\((?P<body>.*?)\);",
    re.IGNORECASE | re.DOTALL)

#: F-3's COUNTING TRIPWIRE (slice-1 door review): every occurrence of any
#: CREATE-TABLE shape must be classifiable by the strict parser above —
#: IF NOT EXISTS, quoted identifiers, unqualified names, CTAS, SELECT INTO,
#: UNLOGGED, and partition children are all shapes the lint cannot verify,
#: so their mere presence REFUSES the file rather than passing invisibly.
_ANY_CREATE = re.compile(
    r"CREATE\s+(?:GLOBAL\s+|LOCAL\s+|TEMPORARY\s+|TEMP\s+|UNLOGGED\s+)*TABLE",
    re.IGNORECASE)
_SELECT_INTO = re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.IGNORECASE)

#: L6 — THE WEAKENING TRIPWIRE (0008's doors, P2-3 then F1).
#:
#: **READ THIS BEFORE TRUSTING IT: L6 IS A TRIPWIRE OVER ENUMERATED
#: SPELLINGS, NOT A PROOF THAT NOTHING WAS WEAKENED.** The first version
#: of this law said "a forward migration may not weaken a law invisibly",
#: and that sentence was false — a door wrote five real weakenings that
#: passed it, including `ALTER POLICY tenant_isolation ON spine.reports
#: USING (true)`, which nulls tenant isolation while every lint AND the
#: live harness printed GREEN. Two spellings of the very ALTER…TYPE this
#: law was written to catch also slipped past (`ALTER priority TYPE …`
#: with COLUMN omitted; `SET DATA TYPE`). A regex will always lose that
#: arms race, so the ISOLATION law is proven where it can be proven — in
#: `db/apply_harness.py`, which now asserts every non-global policy's
#: EXPRESSION and reads two tenants' rows back out of `spine.reports`.
#: L6's job is narrower and worth keeping: it makes the COMMON weakening
#: spellings impossible to land silently.
#:
#: Migration zero (0001–0007) is the ratified baseline — it re-keys
#: constraints by design — and is exempt BY NAME, never by pattern. From
#: 0008 FORWARD every listed shape must be enumerated here, which makes
#: landing one an explicit, reviewed edit to this test rather than a line
#: nobody sees in a migration. Same discipline GLOBAL_TABLES already
#: carries: additions are law changes, reviewed, never convenient. The
#: reviewer's bar for an entry: the weakened law is re-witnessed in
#: db/apply_harness.py by the mechanism that replaces it, `named=`.
MIGRATION_ZERO = {"0001", "0002", "0003", "0004", "0005", "0006", "0007"}
#: version → the shapes it carries, each one a REVIEWED law change. The
#: entries here are STRENGTHENINGS that happen to wear a flagged shape,
#: which is the tripwire working: it flags, a human rules, the reason is
#: written down. It does not judge intent, and it must not.
ALLOWED_WEAKENINGS: dict[str, list[str]] = {
    # PR83/PR87: 0127 restates events.card_scope (two exact tenant artifact
    # literals only) and pages_subject_kind_check (+ emergency_handoff).
    # Re-witnessed in db/apply_harness.py: named="card_scope",
    # named="eh_artifact_event_shape", named="pages_subject_kind_check".
    # Each negative has a complete-row lawful positive; no parser change.
    "0127": ["DROP CONSTRAINT", "DROP CONSTRAINT"],

    # 0009 re-defines spine.current_tenant() to be resolution-proof
    # (schema-qualified body + pinned search_path) after the fourth door
    # hijacked the old one without touching a byte of its source. The
    # anchor's new body and its proconfig are pinned in
    # db/apply_harness.py, which is the re-witness this list demands.
    "0009": ["CREATE OR REPLACE FUNCTION", "ALTER FUNCTION"],
    # 0070 consolidates the one-commit-old spine.deliveries INTO the
    # RATIFIED spine.delivery_projections (0006) — the D1 door's F5: a
    # parallel per-recipient truth beside the incumbent that carries
    # §5.6a's honesty ceiling. `DROP CONSTRAINT` re-ADDs the state CHECK
    # in the same statement pair WIDENED by queued/sending (pre-wire
    # honesty) + carrier_delivered (the DLR hand-off fact, distinct from
    # confirmed_read); the CEILING clause is untouched and re-witnessed
    # live in db/apply_harness.py (named=delivery_honesty_ceiling, which
    # still runs, + named=delivery_projections_state_check for the widened
    # list). `DROP TABLE` kills 0069's spine.deliveries before any real
    # row ever lived in it — the reverse direction (dropping the RATIFIED
    # table) would be refused on sight.
    "0070": ["DROP CONSTRAINT", "DROP TABLE"],
    # 0113 re-states the §5.1a(iv) floor view (0022's text whole) with
    # ONE addition: the founder-minted tenth cause `card_deadline`
    # (D-135, 2026-08-26) joins the outage clause under the same
    # gated/half-DAG guard. In production the card's 4.5s clock beats
    # every other budget, so hang outages seal the tenth cause — the
    # first ~4 LEP cards of every hang outage would lose the floor
    # without it (the D-135 door's F1; the same hole a prior door
    # closed for `transport_error`). A REVIEWED law change: doored,
    # founder-ruled, re-witnessed LIVE in db/apply_harness.py (the
    # 0113 probes: gated card_deadline floors TRUE, ungated honors the
    # guard FALSE — the assert-shaped re-witness, 0009's precedent) and
    # pinned by test_triage's trigger-set tripwire, which FIRED on this
    # exact widening and re-seated citing 0113.
    "0113": ["CREATE OR REPLACE VIEW"],
    # 0071 REPLACES two guard FUNCTIONS and re-creates one trigger — the
    # exact shape this list exists for (a replaced body can hijack a
    # guard without touching its call site, which is how the fourth door
    # got in). Both replacements STRENGTHEN: the delivery guard moves
    # from `BEFORE UPDATE OF state` (one column) to the WHOLE TUPLE
    # (endpoint immutable, receipt fills once, plus the same edge list),
    # and the contacts guard gains resurrection + future-dating refusals
    # on top of its supersede-only rule. The DROP TRIGGER is required to
    # re-create it at the wider scope; nothing is un-guarded for an
    # instant that a transaction can observe (both run inside the
    # migration's own BEGIN). Re-witnessed LIVE in db/apply_harness.py by
    # the refusals' OWN WORDS: named="all history, not fields" (the
    # endpoint law — 0072 later replaced this body AND its sentence, and
    # since the harness applies EVERY migration a probe must name what
    # refuses TODAY), named="fills once and never moves" (with the lawful
    # first fill proven between the two refusals — that sentence 0072
    # kept), named="already superseded and is closed" (the contacts body,
    # which 0072 never touched).
    #
    # **THIS ENTRY CARRIED THREE NAMES THAT NEVER EXISTED IN ANY TREE,
    # AND THEN A COMMIT CLAIMED THEY WERE FIXED WHILE THEY SAT HERE
    # UNTOUCHED.** Three rounds of one door: the 0070 entry, then this
    # one, then a false claim of having cured this one — the scripted
    # edit missed its anchor, printed success, and the claim went into
    # the record. `0044_the_cure_recreated_its_own_defect_one_field_over`
    # names the class; the discipline that actually stops it is smaller
    # than the lesson: **a citation is checkable by grep — grep it.**
    "0071": ["DROP TRIGGER", "CREATE OR REPLACE FUNCTION",
             "CREATE OR REPLACE FUNCTION"],
    # 0072 replaces the delivery guard body ONCE MORE, and for the
    # gravest reason in this campaign so far: 0071's "whole tuple"
    # compared TWO of twelve columns, so `channel` was rewritable and
    # §5.6a's honesty ceiling fell in two statements (channel→in_app,
    # then state→confirmed_read: an SMS row claiming a human read it,
    # with the phone number still in `endpoint`). The replacement
    # INVERTS the list — it names the five columns that MAY change and
    # freezes every other, so a column added later is immutable until
    # someone deliberately widens it. Re-witnessed live in
    # db/apply_harness.py by the refusal's own words:
    # named="all history, not fields" (the two-step bypass, refused at
    # step one).
    "0072": ["CREATE OR REPLACE FUNCTION"],
    # 0073 replaces BOTH bodies, and the delivery one is here because **the
    # entry above describes a property 0072's code did not have.** It says
    # the replacement "INVERTS the list — it names the five columns that MAY
    # change and freezes every other, so a column added later is immutable
    # until someone deliberately widens it." 0072's body then compared the
    # SEVEN FROZEN COLUMNS BY NAME, so a column added later was in fact
    # freely mutable — the exact opposite. The claim was untestable while no
    # new column existed; D2 adds three, and the convenient reading (they
    # are silently mutable, which is what the open-recording wants) is why
    # the gap had to be found BEFORE the columns landed. 0073's body does
    # the compare in jsonb — `to_jsonb(NEW) - mutable` against
    # `to_jsonb(OLD) - mutable` — so the inversion is real and structural:
    # every column that is not named mutable is frozen, including every
    # column added after today. It STRENGTHENS on every axis except the
    # TWO keys it deliberately opens (`first_opened_at`, `open_count` —
    # renamed by 0074; both needed for the notice page's fetch record, and
    # they carry their own fills-once / forward-only laws in the same
    # body). The mutable list goes 5 → 7. **THIS SENTENCE SAID "THREE KEYS"
    # AND THEN NAMED TWO** — in the one document whose job is to state
    # exactly what a schema weakening opened, and the third a reader would
    # supply is `page_token`, the column this slice exists to FREEZE.
    # The contacts replacement pays D1's docketed residual: 0072 built the
    # `as_of > now()` half of 0050's freshness law and not the
    # `as_of > mirrored_at` half, so a source could be recorded as having
    # told us something before it believed it.
    # Re-witnessed LIVE in db/apply_harness.py by the refusals' OWN WORDS:
    # named="all history, not fields" ON `page_token` — a column that did
    # not exist when any enumeration was written, which is the only probe
    # that can prove an inversion rather than a longer list;
    # named="never re-dated" (the first open fills once),
    # named="counted forward only" (opens never decrement), and
    # named="as-of after it was mirrored" (the contacts half — its sentence
    # was reworded so the cited fragment sits on ONE line of the migration:
    # a `named=` split across two SQL literals still matches the RUNTIME
    # error, but a citation a reviewer cannot grep is half a citation).
    "0073": ["CREATE OR REPLACE FUNCTION", "CREATE OR REPLACE FUNCTION"],
    # 0074 replaces the delivery guard ONE more time, for a reason that is
    # not a schema property at all but an HONESTY property: the mutable
    # list has to name the columns, and 0074 RENAMES them.
    # `first_opened_at`/`open_count` became `first_fetched_at`/
    # `fetch_count` because **0073 shipped the word its own Q-27 rules
    # out** — "not `opened` (a handset or carrier PREFETCH fetches links
    # with no human present), not `read`" — on a row that also carries
    # `recipient_ref` and `endpoint`, so the schema read "this named person
    # opened it, N times." iOS and Android fetch link previews ON RECEIPT;
    # a forwarded notice mints a fetch per stranger. Nothing consumes the
    # columns and no row of real person-data has ever existed, so the
    # window to name them for what they can prove was now.
    # NOT A WEAKENING IN ANY OTHER RESPECT: the mutable list stays at
    # SEVEN, the jsonb inversion is byte-for-byte 0073's, the edge list is
    # unchanged, and both fills-once / forward-only laws survive under the
    # new names. The two RENAME acts are not weakening shapes and are not
    # listed here; only the function replacement is.
    # Re-witnessed LIVE in db/apply_harness.py by the SAME four probes.
    # TWO were re-aimed at the renamed columns; the `page_token` and
    # contacts probes were not, because neither column was renamed. Their cited words are unchanged
    # because the refusal SENTENCES did not move: named="all history, not
    # fields" ON `page_token`, named="never re-dated",
    # named="counted forward only".
    "0074": ["CREATE OR REPLACE FUNCTION"],
    # 0075 replaces the delivery guard to open ONE key — `deferred_until`,
    # the clock a quiet-hours hold and a cascade wait are measured
    # against. The mutable list goes 7 → 8; the jsonb inversion, the edge
    # list, the receipt law, and both fetch laws are unchanged.
    # It also STRENGTHENS in the same body, which is why the net is not a
    # weakening at all: **a deferral may be lifted or brought forward and
    # never pushed back.** Without that, a worker that re-defers on every
    # pass is an indefinite hold wearing a clock's clothes, and canon
    # (ARCHITECTURE.md:781-782) already named that shape — "an indefinite
    # visible hold is a drop with a dashboard entry, and this machine does
    # not take that trade for anyone".
    # The migration's OTHER function, `a_timezone_must_be_real`, is a
    # plain `CREATE FUNCTION` and is deliberately NOT in this list:
    # nothing exists to replace, and spelling it the replacing way would
    # enter a weakening that did not happen.
    # Re-witnessed LIVE in db/apply_harness.py by the refusals' OWN WORDS:
    # named="never pushed back" (the new deferral law, with the lawful
    # lift proven first so the refusal cannot be mistaken for a column
    # that never accepts a write), and named="all history, not fields" —
    # still refusing on `page_token`, which proves the inversion survived
    # the widening.
    # The DROP CONSTRAINT is 0068's `send_policy_value_is_typed`, dropped
    # only to be re-added WIDER in the next statement, inside the same
    # BEGIN. **THE GUARD REFUSED MY SEEDS AND IT WAS RIGHT TO**: it is an
    # ALLOWLIST pairing every policy_key with the SHAPE of its value, so a
    # key nobody has typed cannot be written — and I wrote the two window
    # seeds without reading it. Extending it is the lawful path; the two
    # new key shapes are typed as strictly as the two old ones, carry
    # 0068's two-valued `?` presence test (a CHECK that evaluates to NULL
    # ADMITS the row — that is how `{"forzen": true}` once slipped), and
    # additionally REGEX-PIN the times to a real 24-hour clock so
    # `{"start": "9pm"}` cannot reach the send worker. Nothing that was
    # refused before is admitted now: the old two arms are byte-identical.
    "0075": ["DROP CONSTRAINT", "CREATE OR REPLACE FUNCTION"],
    # 0076's DROP CONSTRAINT is the same declared act as 0075's, for the
    # same reason one key over: the founder's Q-28 ruling (10-second
    # prefetch suppression) needs a `page_fetch_suppression` policy row,
    # and `send_policy_value_is_typed` is an ALLOWLIST that refuses any
    # key nobody has typed — which is its job. Dropped and re-added WIDER
    # in the same BEGIN; the four prior arms are byte-identical; the new
    # arm carries the `?` two-valued presence test (a NULL CHECK ADMITS
    # the row) and a >= 0 pin. Re-witnessed LIVE in db/apply_harness.py:
    # named="send_policy_value_is_typed" on a malformed seconds value AND
    # on a typo'd key, plus the ratified row itself proven present with
    # the founder's own ratified_by.
    "0076": ["DROP CONSTRAINT"],
    # 0077 replaces the delivery guard to add ONE EDGE:
    # `queued → endpoint_suppressed` — the move a notice's ENDING needs
    # (D6/Q-30, the founder's ruled build order). Without it a resolved
    # notice's still-held rows sat `queued` forever behind a state the
    # epoch check refuses to drive: the "indefinite visible hold" canon
    # forbids, created by the ending act itself. The state is not new
    # vocabulary — `endpoint_suppressed` is already the record's
    # withheld-never-sent-with-a-reason terminal (D1's
    # `declaration_revoked` precedent); the ROW's detail carries "notice
    # resolved: never sent — <reason>" and the human's act is sealed
    # beside it.
    # **TWO CORRECTIONS TO 0077's SEALED HEADER, recorded here because
    # migrations are append-only (the 0074 precedent):**
    # (1) its "byte-for-byte" claim is FALSE — besides the one edge, the
    # replacement DROPPED two comment blocks from the stored body,
    # including the deferral rule's canon quotation; the function's own
    # source is the record and its reasoning thinned without the header
    # saying so. (2) its claim that `endpoint_suppressed` is "ALREADY the
    # record's withheld-never-sent terminal" is INCOMPLETE: canon's
    # endpoint-invalidation law (ARCHITECTURE.md ~462-475) gives that
    # state the OPPOSITE duty — "the audience obligation survives
    # suppression untouched and opens a restore-reach waiting task". D6
    # therefore OVERLOADS the state with a second, ending meaning; the
    # discriminator is the per-row seal's `why` (`notice_resolved` →
    # the ending) vs the invalidation law's own reasons, and the
    # restore-reach worker, WHEN BUILT, must tell them apart or it will
    # chase reach for people a named human lawfully closed. The choice
    # stands (the ratified alternative set is worse — `failed` lies,
    # `outcome_ambiguous` forces a resend); the claim of precedent
    # endorsement does not.
    # Re-witnessed LIVE in db/apply_harness.py:
    # the NEW edge proven lawful WITH its reason, and an unlisted edge
    # (queued→confirmed_read) still refused named="no such edge" —
    # proving the widening is one edge, not a hole.
    "0077": ["CREATE OR REPLACE FUNCTION"],
    # 0078's DROP CONSTRAINT is the source-channel CHECK, dropped only to
    # be re-added ONE WORD WIDER: `member_sms`. The authority is the
    # founder's Card 2 ruling (the channel pivot — "Messages for
    # reporting incidents"), implemented exactly as ruled: no other
    # channel rides along, and the six prior words are byte-identical.
    # (The TIER deliberately did NOT widen — no ruling covers it; Q-36.)
    # Re-witnessed LIVE in db/apply_harness.py: a member_sms report row
    # lands, and an UNRULED channel word still dies by the constraint's
    # own name, named="reports_source_channel_check".
    "0078": ["DROP CONSTRAINT"],
    # 0088 replaces the delivery guard to add ONE EDGE: `sending →
    # dispatched` — the fourteenth, and the only INBOUND edge the
    # `dispatched` state has ever had. The state is 0006's (and its
    # column DEFAULT — INSERTs could be born there); 0070's EDGE LIST
    # gave it four ways out and no way in, so §5.6a's email row
    # (ARCHITECTURE.md:799 — "ESP accept = dispatched · recipient MX
    # SMTP 250 = gateway_accepted") was unreachable by construction and
    # the send worker recorded an ESP's "accepted" at the MX rung: the
    # record claimed the recipient's own mail server had spoken when
    # only the ESP had. The repo's own docket admitted it (D3 residual
    # (c)) and `notify/email.py`'s docstring stated it in prose — which
    # is exactly the shape this list exists to convert into a guard.
    # NO NEW VOCABULARY: `dispatched` is in 0070's ratified state CHECK
    # and every edge OUT of it was ratified in the same statement. NOT A
    # WEAKENING IN ANY OTHER RESPECT: the mutable list stays at EIGHT,
    # the jsonb inversion is 0077's byte-for-byte, and the receipt,
    # fetch, and deferral laws are untouched. **THE "BYTE-FOR-BYTE" CLAIM
    # IS MECHANICALLY DERIVED, NOT ASSERTED** — 0077 made the same claim
    # about 0075 and was wrong (see the correction above); 0088's body
    # was produced by substituting one anchor into 0077's function text,
    # and a unified diff of the two bodies is five added lines (four of
    # comment, one of edge) and zero removed.
    # THE CHANNEL LAW IS NOT HERE, DELIBERATELY: the guard is an edge
    # list, so it says which moves EXIST, never which channel may walk
    # them. Nothing writes `dispatched` on an sms row — a Twilio accept
    # IS that channel's gateway rung, per the same canon table — and the
    # per-channel landing lives where the channel is known
    # (`notify/send.py`), witnessed there.
    # Re-witnessed LIVE in db/apply_harness.py: the NEW edge proven
    # lawful, then `dispatched → gateway_accepted` proven still reachable
    # from it (the rung is a way-point, not a dead end), and the control
    # — `sending → carrier_delivered`, the rung a DLR must earn and email
    # may never claim — still refused named="no such edge", proving the
    # widening is one edge and not a hole.
    "0088": ["CREATE OR REPLACE FUNCTION"],
    # 0089 replaces the delivery guard for the SECOND declared reason in
    # its history, and both halves of the change are weakening-shaped on
    # purpose: the mutable array gains `accepted_at` (0073's jsonb
    # INVERSION freezes every column added after it, so a new column is
    # unwritable until a migration a reviewer reads says otherwise — that
    # is the widening, and it is the only thing the widening buys), and a
    # fills-once guard is added beside `receipt_ref`'s.
    # WHY THE COLUMN EXISTS: Q-28's ruled 10-second prefetch window was
    # anchored on `state = 'gateway_accepted' AND updated_at`, a predicate
    # on a state the record LEAVES. Measured, both directions: a carrier
    # DLR two seconds after the accept ended the founder's ten seconds on
    # the PROVIDER's clock (overcount), §5.6a's email accept rung
    # `dispatched` was never named by the predicate at all (overcount, on
    # the channel of mail scanners), and the MX answer re-stamped
    # `updated_at` so the window RE-OPENED hours late (undercount). One
    # moving anchor, three faces. THE RULING IS UNTOUCHED — N is still ten
    # seconds and still the ratified policy row; only the moment it is
    # measured from stops moving.
    # NOT A WEAKENING IN ANY OTHER RESPECT: the edge list stays at
    # FOURTEEN, byte for byte; the receipt, fetch and deferral laws are
    # untouched; the widening is one array element and the guard beside it
    # makes that element STRICTER than mutable — writable exactly once.
    # THE CLAIM IS MEASURED, NOT ASSERTED (0077's header claimed
    # byte-for-byte and was wrong): a unified diff of 0088's and 0089's
    # function bodies is thirteen added lines and one removed — the mutable
    # array's own line, re-spelled one element longer.
    # Re-witnessed LIVE in db/apply_harness.py: the lawful FIRST write
    # proven first (so the refusal is not a column that never accepts a
    # write), then the re-stamp AND the erase both refused
    # named="not a second accept" — the two ways an anchor could move.
    "0089": ["CREATE OR REPLACE FUNCTION"],
    # 0080's DROP CONSTRAINT is the same declared act as 0075's and 0076's,
    # one key further: the $200/mo model-spend ceiling (slate I) needs an
    # `ai_spend_ceiling` policy row, and `send_policy_value_is_typed` is an
    # ALLOWLIST that refuses any key nobody has typed — which is its job.
    # Dropped and re-added WIDER in the same BEGIN; the five prior arms are
    # byte-identical (verified) and the new arm carries the `?` two-valued
    # presence test (a NULL CHECK ADMITS the row) on all three keys plus a
    # >= 0 pin on each amount — a ceiling the send worker prices real
    # tokens against must be a non-negative number nobody skipped.
    # Re-witnessed LIVE in db/apply_harness.py:
    # named="send_policy_value_is_typed" on a mistyped amount, a mis-keyed
    # amount (the NULL-admits trap), AND a negative amount in EACH of the
    # three fields, plus the seed values pinned (200/3.0/15.0) so no edit
    # slips past green while a number the send worker obeys silently moves,
    # plus an AUTHORSHIP-honesty assertion (the row must read as a SEED
    # awaiting the founder, never as a ruling he has not made — a door
    # REFUSED the first cut for that overclaim).
    "0080": ["DROP CONSTRAINT"],
    # 0091's DROP CONSTRAINT is the same declared act as 0075's, 0076's
    # and 0080's, four keys further: the founder's restore-reach slate
    # (ruled 2026-08-11 — SMS 30 min from dispatch, email 60, the task
    # opens IMMEDIATELY at timeout, an unreached high-need person pages
    # the named human immediately) needs four policy rows, and
    # `send_policy_value_is_typed` is an ALLOWLIST that refuses any key
    # nobody has typed — which is its job. Dropped and re-added WIDER in
    # the same BEGIN; the SIX prior arms are byte-identical.
    # **THE ALLOWLIST CAUGHT A REAL NARROWING IN THIS VERY EDIT, which is
    # the argument for the shape:** the first draft of 0091 copied 0076's
    # FIVE arms — the wrong incumbent — and PostgreSQL refused to re-add
    # the constraint because the live `ai_spend_ceiling` row (0080's)
    # violated it. A prose review had not caught it; the schema did, at
    # apply time, before any test ran.
    # The two new arms carry 0068's `?` two-valued presence test (a NULL
    # CHECK ADMITS the row — how `{"forzen": true}` once slipped) and use
    # IN-lists rather than one arm per key, because the four keys are
    # exactly TWO shapes: a `{"minutes": N}` timeout pinned `> 0` (a
    # zero-minute timeout would declare every accepted send unreached the
    # instant it left, which is not a slower clock but a different law),
    # and a `{"immediate": bool}` behaviour row. Spelling four
    # near-identical arms would be four places for the next widening to
    # disagree with itself.
    # Re-witnessed LIVE in db/apply_harness.py:
    # named="send_policy_value_is_typed" on a mistyped timeout, a
    # mis-keyed timeout (the NULL-admits trap), a zero timeout, and a
    # non-boolean behaviour row, plus the four ratified values pinned
    # (30/60/immediate/immediate) with the founder's own ratified_by, so
    # no edit slips past green while a number that decides when a person
    # counts as unreached silently moves.
    # ALSO IN 0091 AND DELIBERATELY NOT A WEAKENING SHAPE: three ADD
    # COLUMNs and a partial UNIQUE INDEX on `spine.restore_reach_tasks`.
    # That table is MIGRATION ZERO's (0007) and has never been written by
    # anything; as ratified it carries no notice link, no reason, no
    # high-need mark and no uniqueness, none of which can express the law
    # the founder just gave numbers to — a person unreached on Tuesday's
    # notice would block the task for Thursday's. 0007's FILE is not
    # edited; the extension is recorded in the new migration, the
    # append-only way 0089 extended 0006's `delivery_projections` and
    # 0076 extended 0001's `activated_at` specification. **It is flagged
    # in 0091's header as founder-shaped: if he wants a different shape,
    # that migration is the one place to change.**
    "0091": ["DROP CONSTRAINT"],
    # 0115's DROP CONSTRAINT is 0091's own allowlist act a third time —
    # the send_policy typed CHECK widened by two arms (approval_escalation,
    # waiting_card_escalation: E5.3 floor 4's clocks, THE THIRTEENTH
    # COUNCIL Movement 2, 2026-08-27). Every prior arm restated untouched;
    # the wider constraint is re-witnessed LIVE in db/apply_harness.py on
    # both new arms and both failure shapes (a mistyped value AND a
    # typo'd key — the NULL-admits lesson 0068 learned), plus the
    # migration's two NEW laws probed by their own names
    # (stale_blocks_terminals, escalation_resolution_is_named).
    "0115": ["DROP CONSTRAINT"],
    # 0116 mints THE ROLE THE WHOLE ISOLATION LAW WAITED FOR — spine_app,
    # NOLOGIN NOSUPERUSER NOBYPASSRLS (Q8's ruling: "the first thing that
    # ever ships is the clean thing"). CREATE ROLE is on this list because
    # it can carry BYPASSRLS/SUPERUSER; this one carries their negations
    # in the same statement, which is the entire point of the migration.
    # The 17 GRANTs are its capability surface (FOUR schemas'
    # usage, spine read/write minus DELETE, console/graph read,
    # intake_meta read/write INCLUDING DELETE — the damper's own cache of
    # person-blind dedup hashes and expiring device meta, where a window
    # reset deletes by design; spine stays the schema the runtime cannot
    # DELETE in — sequences, functions, and six ALTER DEFAULT PRIVILEGES
    # arms so later tables are not silently unreachable) — capability
    # broad, isolation by RLS.
    # Re-witnessed LIVE in db/apply_harness.py by four probes: the row
    # exists (control) · the right campus reads it as spine_app · the
    # WRONG campus reads ZERO rows · a cross-campus write is refused by
    # the policy itself — the first RLS-binds proof on a role the app can
    # become, ever.
    "0116": ["CREATE ROLE"] + ["GRANT"] * 17,
    # 0119 widens the send_policy typed CHECK by the campus_window arm —
    # 0115's own DROP+re-ADD discipline: all ten prior ARMS byte-identical
    # (the door diffed both blocks: the one non-arm delta is the last
    # prior arm's closing line carrying the new arm's inline comment) +
    # one new arm; re-witnessed live in db/apply_harness.py (both
    # malformed shapes refuse; the seeded row carries his ruled numbers).
    "0119": ["DROP CONSTRAINT"],
    # 0120's TWO drops are both 0115's own DROP+re-ADD discipline, on the
    # page lane's two widened laws: (a) the send_policy typed CHECK gains
    # the oncall_page_ack arm — every prior arm byte-identical (the
    # lane's door 1 diffed both blocks mechanically) + one new arm;
    # (b) 0003's card_scope gains the three founder-ratified page
    # literals in its card-free ENUMERATED list — every prior arm
    # byte-identical (door 3's mechanical diff), the payload-scope leg
    # untouched, so a fold-quarantine page (cardless by nature) seals
    # system-scoped while a card-free NON-page literal still refuses.
    # Re-witnessed live in db/apply_harness.py: a malformed page-ack
    # value refuses at the typed CHECK; a card-free page seal WITHOUT
    # its scope key refuses at card_scope; a card-free literal outside
    # the enumerated list still refuses; the seeded clock row carries
    # the named BORROW (seed #12) awaiting his version-2.
    "0120": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # 0121's drop is the same DROP+re-ADD discipline on 0120's
    # subject_kind CHECK: both prior values byte-identical, ONE value
    # appended — 'restore_reach_high_need', the gravest class's page
    # (founder RULED 2026-08-28: "Both, staged" — the on-call wired now,
    # the named-human leg staged for the operator-contacts lane).
    # Re-witnessed live in db/apply_harness.py: a bogus subject_kind
    # still refuses by the constraint's own name.
    "0121": ["DROP CONSTRAINT"],
    # 0122's TWO drops are the assign forks' schema act (the 4AM
    # council, 2026-08-29 — "ALL THREE" on the dispatcher sheet's ⚑s):
    # (a) the assignment state CHECK restated by 0115's own DROP+re-ADD
    # discipline, all three prior values byte-identical, ONE value
    # appended — 'reassigned', the ruled reassignment edge's terminal
    # (the widening is declared in KNOWN_WIDENINGS beside this entry);
    # (b) 0049's assignment_states_one_per_card UNIQUE dropped and
    # replaced by the PARTIAL unique index assignment_one_open_per_card
    # (WHERE state = 'assigned', 0115's open-unique pattern) — one
    # OPEN assignment per card, because closed assignments are history
    # rows now; the store's CAS still refuses a new assignment while an
    # acknowledged one stands, and test_assignment witnesses BOTH
    # halves (two open rows refuse; history + open coexist).
    # Re-witnessed live in db/apply_harness.py: a bogus state refuses
    # by the constraint's own name; the new ack both-or-neither CHECK
    # (assignment_states_ack_is_named) refuses a closer-less ack; the
    # two ratified words are present; a reassigned+open pair stands
    # while a second open row refuses at the index.
    "0122": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # 0124 is G-14's first door, the P0 the founder put ahead of docket
    # item 1 — ruling 25 of 2026-09-13, recorded in
    # `exchange/STANDING_AUTHORITY.md` among the session rulings the hand
    # wrote down, not among the six he was asked closed questions on:
    # `spine.ai_runs` is immutable at rest
    # (0007 R4) while `shred_envelope` scrubbed exactly
    # `spine.reports.content_text`, so a model's paraphrase — §5.0's W5-1,
    # "a model's paraphrase is new bytes" — landed where no erasure could
    # ever reach it. TWO weakening shapes, in file order:
    #   `GRANT` — column-level SELECT on the new `spine.ai_prose` to the
    #   console OWNER, which is 0028's grant one table over and the same
    #   class of reach: a DEFINER widened onto member-derived content.
    #   `person_ref` (reporter identity) and `card_id` (a card the viewer
    #   may not see) are DELIBERATELY ABSENT on 0028's `input_refs` rule,
    #   so they are unreachable through the view rather than merely
    #   unselected by it.
    #   `CREATE OR REPLACE VIEW` — `console.card_evidence` folds the prose
    #   the seal withheld back under `_prose`, which is the interim cure's
    #   own stated cost repaid ("an operator in `triage_review` cannot yet
    #   be shown a step's rationale"). ALL FOUR withholding arms are byte
    #   for byte 0030's; the concatenation is guarded on a prose row
    #   existing, because `output` is jsonb with no object constraint and
    #   `x || '{}'` on an array APPENDS rather than merges. `OWNER TO`,
    #   `security_invoker = false` and `security_barrier = true` are all
    #   re-issued, because `CREATE OR REPLACE VIEW` erases reloptions.
    # RE-WITNESSED LIVE in db/apply_harness.py §4c beside 0028's own
    # probes, both halves: the reader is refused `spine.ai_prose` on three
    # reach shapes — named="permission denied" — while the OWNER is
    # refused `person_ref` and `card_id` and HOLDS `prose`, so the
    # discriminator is there and "denied everything" cannot pass for a
    # surface that works. RE-WITNESSED in packages/spine/tests/
    # test_understand.py, each by its own named test: the paraphrase is
    # erased by the act that erases the report, the row keeps only a
    # SALTED commitment, an ancestry that resolves to no slice or to two
    # withholds instead of storing prose it could not promise to erase,
    # and the operator reads the rationale back through the view until the
    # shred, after which the view withholds and the store holds '{}'.
    "0124": ["GRANT", "CREATE OR REPLACE VIEW"],
    # 0094's DROP CONSTRAINT is 0091's own allowlist act, one table over
    # and one word wider: the founder's R6 (frontier council 2026-08-12)
    # opens the restore-reach task from a THIRD fact — a channel the
    # machine KNOWS is dead, either wire-refused before it ever left
    # (flag 2) or hard-failed after accept (flag 5) — and 0091's
    # `restore_reach_tasks_reason_check` is an ALLOWLIST over the two
    # facts canon opened it from. Dropped and re-added WIDER in the same
    # BEGIN; the TWO prior arms are byte-identical and the constraint
    # keeps its NAME, so the probe that re-witnesses it still names the
    # thing that refuses. Recording a dead channel as `unreached_timeout`
    # instead would have told the human working the last inch that a
    # clock ran out when none did — the exact claim the reason column
    # exists to prevent, which is why the allowlist widened rather than
    # an existing word quietly stretching.
    # Re-witnessed LIVE in db/apply_harness.py, both directions:
    # named="restore_reach_tasks_reason_check" still refuses the unruled
    # `seemed_quiet` AFTER the widening (the harness applies every
    # migration before it probes), and the ratified `channel_failed`
    # LANDS on a real task row — a one-sided probe would pass a
    # constraint that had been dropped and never re-added.
    # ALSO IN 0094 AND DELIBERATELY NOT A WEAKENING SHAPE: the minted
    # literal `restore_reach.opened` (R6's flag 3 — the 0076/0079/0084
    # precedent, an INSERT into the closed vocabulary) and two COMMENT
    # refreshes. The literal's own guard is re-witnessed live too:
    # `restore_reach.*` is not one of 0002's four system-scoped
    # namespaces, so a card-free seal is refused named="card_scope",
    # which is why the worker seals beside the notice's card.
    "0094": ["DROP CONSTRAINT"],
    # 0015 creates `spine_console_reader` and grants it COLUMN-level
    # SELECT — the first READ PATH's shield. `CREATE ROLE` is flagged
    # here for one reason only ("can carry BYPASSRLS or SUPERUSER, which
    # no other law here sees"), and that exact risk is re-witnessed on
    # the live server in db/apply_harness.py §4b, which reads
    # `pg_roles.rolsuper/rolbypassrls` back and asserts both false.
    # The GRANTs are the shield itself and are also re-witnessed there
    # BY NAME: `reporter_ref` and `SELECT *` are both refused with
    # `named="permission denied"` (the probe's own argument — this
    # comment used to quote the fuller rendering "permission denied for
    # table reports", which is TRUE of the error text but is not what
    # the code passes; the sibling law below now checks every citation
    # against the live probes), while
    # `SELECT count(*)` succeeds — because "denied" alone is equally
    # true of a role with NO grant, which would pass a one-sided probe
    # while making the console impossible to build.
    # The FIVE grants are enumerated one per occurrence because this lint
    # compares the list, not the set — so a sixth trips it again, which is
    # the point. In file order: (1) the role to CURRENT_USER, so the API
    # can `SET LOCAL ROLE` into it; (2) USAGE on the two schemas;
    # (3) column-level SELECT on `spine.reports` — THE SHIELD, and
    # `reporter_ref` is absent from it by name; (4) column-level SELECT on
    # `spine.cards`; (5) SELECT on the `console.queue` view itself.
    "0015": ["CREATE ROLE", "GRANT", "GRANT", "GRANT", "GRANT", "GRANT"],
    # 0016 REPLACES `console.queue` so one card is one row (it emitted a
    # row per report, and a card with a later, more urgent report
    # appeared at two priorities at once). The replacement is re-witnessed
    # live in db/apply_harness.py §4b — which probes the VIEW, not the
    # tables: `reporter_ref` and `SELECT *` refused BY NAME through it,
    # `count(*)` succeeding, no-context queue empty. A future REPLACE that
    # widened the projection would fail those probes.
    "0016": ["CREATE OR REPLACE VIEW"],
    # 0017 makes `console.queue` a DEFINER view owned by an unprivileged
    # `spine_console_owner`, and REVOKES the reader's base-table grants —
    # closing a door's P1-2: under `security_invoker = true` the reader
    # HAD to hold `content_text` and `shield_level` on `spine.reports`,
    # so one query walked around the view's elevated-content CASE. Both
    # `CREATE ROLE`s are re-witnessed live in db/apply_harness.py §4b
    # (`rolsuper`/`rolbypassrls` read back and asserted false for BOTH
    # roles), and the REPLACE is re-witnessed there BY NAME through the
    # view. REVOKE and ALTER VIEW are not flagged shapes; they are named
    # here anyway so this entry reads as the whole change.
    "0017": ["CREATE ROLE", "GRANT", "GRANT", "GRANT", "GRANT",
             "CREATE OR REPLACE VIEW", "GRANT"],
    # 0018 extracts the §5.1a floor into `spine.card_triage_signals` +
    # `spine.triage_rank` so `order.py` and `console.queue` STOP being
    # two answers to "which card matters most" — the console's version
    # hoisted every LEP card (which order.py refuses by name) and had no
    # refusal lane, so a refused card sorted into the quiet inbox
    # §5.1a(iii) exists to prevent. The trigger set is re-witnessed
    # against the INSTALLED view (`pg_get_viewdef`) in test_triage, which
    # is a stronger target than the Python string it read before.
    "0018": ["GRANT", "GRANT", "CREATE OR REPLACE VIEW"],
    # 0019 adds `content_shredded` so an erased report stops rendering as
    # an empty one, and corrects a false sentence in 0015's header (the
    # PG error text). No grants, no roles — the REPLACE is re-witnessed
    # live in db/apply_harness.py §4b, which probes through the view.
    "0019": ["CREATE OR REPLACE VIEW"],
    # 0020 makes the damper's own word "overflow VISIBLY queued" cash out
    # on the only surface there is. TWO grants: column-level SELECT on
    # `spine.intake_overflow` to the definer — `payload`, the member's
    # verbatim text, DELIBERATELY OMITTED — and SELECT on the new
    # `console.intake_backlog` view to the reader. Both are pinned by
    # name in test_console: the owner's columns against an explicit set,
    # and the reader's relations against exactly its two projections.
    "0020": ["GRANT", "GRANT"],
    # 0021 reads the SHRED from the record (`dek_registry.shredded_at`)
    # instead of inferring it from an emptied column — 0019's inference
    # was wrong in both directions, and re-created a cured finding. ONE
    # grant: three columns of `spine.dek_registry` to the definer,
    # `person_ref` DELIBERATELY OMITTED because it is `reporter_ref or
    # 'anonymous'` — reporter identity by another name. The per-column
    # privilege guard in test_console verifies the reader cannot reach
    # any of the three.
    "0021": ["GRANT", "CREATE OR REPLACE VIEW"],
    # 0022 makes the floor require a report, so it stops ranking cards
    # the console cannot show. No grants; the REPLACE is re-witnessed by
    # `test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER` and by the
    # trigger-set tripwire, which reads `pg_get_viewdef` on this very
    # view.
    "0022": ["CREATE OR REPLACE VIEW"],
    # 0023 splits the backlog so an operator can tell "the drain is
    # behind" from "the damper is holding by design" (0012 `not_before`).
    # No grants. Witnessed by
    # `test_the_backlog_SAYS_which_part_the_damper_is_holding`.
    "0023": ["GRANT", "CREATE OR REPLACE VIEW"],
    # 0024 moves the terminal filter INTO the view — 11x on an aged
    # tenant, because the view is non-flattenable and a caller's WHERE
    # could not reach the scan. No grants. All four states are exercised
    # by name in test_console.
    "0024": ["CREATE OR REPLACE VIEW"],
    # 0025 adds `assist_state` so the console can tell a card the model
    # UNDERSTOOD from one it never touched — §5.8's "presumed is never
    # shown as confirmed" on a live surface. No grants.
    "0025": ["CREATE OR REPLACE VIEW"],
    # 0026 adds `declined` — the model answered and handed the card back
    # — because a door found three runs that sealed `pipeline_completed`
    # with nothing degraded and rendered as `understood`, one of them
    # gated at U1 with seven steps never executed. No grants.
    "0026": ["CREATE OR REPLACE VIEW"],
    # 0028 (G-15 piece 3) opens the evidence surface and widens the
    # DEFINER's reach onto `spine.ai_runs` — the run envelope, which
    # holds a model's paraphrase of member content. TWO grants, one per
    # occurrence, in file order:
    #   (1) column-level SELECT on `spine.ai_runs` to the OWNER.
    #       `input_refs` is DELIBERATELY ABSENT — it can name a report
    #       the viewer may not see — so the column is unreachable from
    #       this view by anyone rather than merely unselected by it. The
    #       per-column privilege guard in test_console.py fired on this
    #       grant when it landed (three guards did), which is the review
    #       this list means by "reviewed".
    #   (2) SELECT on the `console.card_evidence` view to the READER.
    # RE-WITNESSED LIVE in db/apply_harness.py §4c BY NAME: the reader is
    # refused `spine.ai_runs` directly and refused `input_refs` through
    # the view, while a legitimate read of the view SUCCEEDS — because
    # "denied" alone is equally true of a role holding no grant at all,
    # which would pass a one-sided probe while making the surface
    # impossible to build. The shield's own behaviour (read-time
    # resolution, fail-closed ancestry) is witnessed by six sabotages in
    # test_console.py, all CAUGHT 2/2.
    "0028": ["GRANT", "GRANT"],
    # 0029 cures a fifth door's P1s on 0028. NO new grants — the owner
    # already held `spine.dek_registry (tenant_id, card_id, shredded_at)`
    # from 0021, which is the whole reason the shred signal could be
    # carried across without widening anything.
    #   `CREATE OR REPLACE FUNCTION` — `spine.try_uuid` narrows its
    #   handler from `WHEN others` to `WHEN invalid_text_representation`.
    #   That is a TIGHTENING (fewer classes swallowed); it is listed
    #   because the lint matches the spelling, not the direction.
    #   `CREATE OR REPLACE VIEW` — `console.card_evidence` gains the
    #   SHRED condition (a door proved a shredded card still rendered its
    #   claim AND an unsalted digest of the erased prompt), a non-array
    #   `source_refs` guard (which previously RAISED and denied the
    #   projection to the whole tenant, permanently, since the row cannot
    #   be deleted), an `OFFSET 0` fence, and `security_barrier = true`.
    # RE-WITNESSED in test_console.py, each by its own named test, and
    # the two mutants a door left SURVIVING are now CAUGHT 2/2:
    # `security_barrier` removed, and the tenant belt removed — the
    # latter tested UNDER `BYPASSRLS` on a FRESH connection, because a
    # belt tested only while RLS works is not tested at all, and psycopg
    # auto-prepares so a warm connection never sees the `ALTER ROLE`.
    "0029": ["CREATE OR REPLACE FUNCTION", "CREATE OR REPLACE VIEW"],
    # 0030 cures the EIGHTH re-creation, and it is inside 0029's own cure.
    # 0029 taught the shield about shredding and asked the WRONG CARD: its
    # arm (0) tests `d.card_id = a.card_id` — the RUN's card — while every
    # other arm walks `source_refs` to the ancestor REPORTS. A door
    # measured the gap live: a run on card A whose ancestor report lives
    # on shredded card B rendered `claim` (the model's paraphrase of
    # erased words) AND `prompt_hash` (an unsalted digest of them), served
    # HTTP 200 — 0029's own P1-A harm, uncured for a cross-card ancestry,
    # in a table that forbids repair. NO new grants: the owner's
    # `spine.dek_registry` reach is unchanged from 0021; only the JOIN's
    # subject moves from the run's card to the ancestor's.
    #   `CREATE OR REPLACE VIEW` — the shred test joins through
    #   `spine.reports` to the ancestor's card, riding the arm that
    #   already walks the array (after the non-array and empty guards,
    #   because `jsonb_array_elements_text` raises on a non-array and the
    #   CASE chain's ORDER is what keeps that unreachable). The own-card
    #   arm STAYS — a card can be shredded while its ancestry is not, and
    #   an ancestor shredded while this card is not; either means erased
    #   bytes sit behind the row.
    # RE-WITNESSED by `test_a_shredded_ancestor_on_ANOTHER_CARD_still_`
    # `withholds` in test_console.py, which uses TWO cards and the real
    # `shred_envelope` — the old witness only ever called
    # `self._report_of(card)`, so the run's card and its ancestor's were
    # always the same one and the fixture could not tell the two questions
    # apart. `security_invoker = false` and `security_barrier = true` are
    # both RE-ISSUED after the replace, because `CREATE OR REPLACE VIEW`
    # erases reloptions (re-verified live on PG 18.4 this pass — a
    # date-stamp, not a claim about today's engine: `db_util.IMAGE`
    # pins the FLOATING `pg18` tag, which pulls 18.6 now. The
    # re-door's .sql-sweep F9, 2026-08-21).
    "0030": ["CREATE OR REPLACE VIEW"],
    # 0031 (G-16 piece 1) opens the GRAPH RELEASE. Three weakening
    # shapes, in file order:
    #   `DROP CONSTRAINT` — `spine.releases.kind` was a closed vocabulary
    #   of three; a graph release is the fourth, and `0006` has carried
    #   `graph_release_ref … REFERENCES spine.releases (release_id)`
    #   since before one could exist. Widening a closed domain IS a law
    #   change and the lint is right to make it say so out loud. The
    #   domain stays closed — four names, not `text`.
    #   `CREATE ROLE` ×2 — `spine_graph_owner` (owns the DEFINER views)
    #   and `spine_routing_reader` (reads them and nothing else). Flagged
    #   here for the one reason the list names: a role can carry BYPASSRLS
    #   or SUPERUSER, which no other law here sees. Both are declared
    #   NOSUPERUSER NOBYPASSRLS and both are RE-WITNESSED LIVE in
    #   db/apply_harness.py, which reads `rolsuper`/`rolbypassrls` back.
    #   `GRANT` ×8 — the class gate itself, one per occurrence in file
    #   order: (1) `spine_graph_owner` to CURRENT_USER and (2)
    #   `spine_routing_reader` to CURRENT_USER, so the API can `SET LOCAL
    #   ROLE` into them; (3) USAGE on schema `graph` to the reader and
    #   (4) USAGE on schema `spine` to the owner; (5)(6)(7) SELECT on the
    #   three base tables to the OWNER ONLY; (8)(9) SELECT on each view to
    #   the reader. NINE, not ten: the lint counted a tenth and it was
    #   PROSE — the view's own COMMENT said "a GRANT rather than a WHERE",
    #   which the regex cannot tell from a statement. Enumerating a
    #   sentence as a weakening would have made this list a lie, so the
    #   comment was reworded instead. The list counts statements.
    # THE GATE'S OWN RE-WITNESS, and it is the point of the whole
    # migration: `has_table_privilege('spine_routing_reader',
    # 'spine.graph_nodes', 'SELECT')` must be FALSE. §6.1 says routing is
    # "structurally unable to read" the `hypothesis` namespace; a `WHERE`
    # clause cannot make that true, and G-15's fifth door already proved
    # what happens when a reader merely should not look at what it holds.
    "0031": ["DROP CONSTRAINT", "CREATE ROLE", "CREATE ROLE",
             "GRANT", "GRANT", "GRANT", "GRANT", "GRANT",
             "GRANT", "GRANT", "GRANT", "GRANT"],
    # 0033 cures the ELEVENTH re-creation: `0031` gated the graph's NODES
    # and left its EDGES open, so an asserted edge pointing INTO the
    # `hypothesis` quarantine let a model's conjectured duty seat become
    # the resolved and SEALED owner of a real card. Measured, not
    # theorised: `graph.nodes` returned 0 rows for the seat while
    # `resolve()` returned it as `owner_ref`.
    #   `CREATE OR REPLACE VIEW` — `graph.edges` now requires BOTH
    #   endpoints visible. The cure is in the VIEW rather than in
    #   `_first_owner` because three sibling walkers had the identical
    #   hole and every future caller would inherit it.
    #   `GRANT` ×3 — `spine.ontology_types` to the OWNER, and the two new
    #   `graph`-schema views to the READER. These exist because a door
    #   found `resolve.py` reading `spine.*` base tables directly, in a
    #   schema the routing role holds no USAGE on: as that role routing
    #   raised `permission denied` before doing anything, so the code
    #   could only ever have run as something more privileged and the
    #   "gate as a PRIVILEGE" claim was true of a role NOTHING ROUTES AS.
    # RE-WITNESSED in test_route.py by a hypothesis seat behind an
    # asserted edge, which must now yield `routing_exception`.
    "0033": ["CREATE OR REPLACE VIEW", "GRANT", "GRANT", "GRANT"],
    # 0034 closes the sibling `0031` left open. It claimed an unratified
    # node type "cannot be inserted at all"; a door proved that true of
    # every ordinary path and FALSE under `session_replication_role =
    # replica`, which disables RI triggers — while the INSERT-only
    # triggers beside it already carried `ENABLE ALWAYS` for exactly that
    # attacker. No weakening shapes: `ENABLE ALWAYS TRIGGER ALL` only
    # STRENGTHENS, and the lint does not match it. Listed with an empty
    # allowance so the reason is in the record where the next reader
    # looks.
    "0034": [],
    # 0035 makes 0034's hardening a LAW instead of a snapshot. A door
    # measured both halves of the gap: a foreign key added AFTER 0034
    # comes back `tgenabled = 'O'` (I re-measured — 26 read `A`, then one
    # ADD CONSTRAINT produced two reading `O`), and a `pg_dump`/restore
    # reverts all 26, after which the replica-mode insert lands an
    # unratified node type. `pg_dump` preserves `ENABLE ALWAYS` for NAMED
    # triggers, which is why the immutability covenant survives a restore
    # and this did not — and why the apply harness's existing replica
    # probes gave false comfort by exercising the durable ones.
    # No weakening shapes: `CREATE FUNCTION` (not OR REPLACE) and
    # `CREATE EVENT TRIGGER` only add. Listed so the reason sits where
    # the next reader looks.
    "0035": [],
    # 0036 implements §6.1's epistemic-class sentence where the law puts
    # it. My first cure narrowed the READ views; re-reading the clause
    # caught that "releases ADMIT" governs what a release may CONTAIN and
    # "the release VALIDATOR enforces the class gate" — write time. A
    # narrowed view hides an unratified derived fact from routing while
    # leaving it inside a ratified release: symptom cured, law unmet.
    # No weakening shapes — `CREATE TABLE`, `ADD COLUMN` and `ADD
    # CONSTRAINT` only tighten. Listed so the reasoning sits where the
    # next reader looks, and because the NULLABILITY is forced rather
    # than chosen: `NOT NULL` on the three new companion columns would
    # need `0032`'s rows backfilled, and `spine.graph_nodes` is
    # INSERT-only at rest, so the covenant refuses the UPDATE.
    "0036": [],
    # 0037 closes what 0036 enumerated and did not enforce. 0036's own
    # header named three companions a conjecture cannot be a first-class
    # claim without — method, confidence, and "the date it goes stale" —
    # and its CHECK covered two. A door landed a `hypothesis` node with
    # `expiry = NULL`. **The constraint drifted from the comment directly
    # above it, in one commit**: the comment was the specification and
    # nobody diffed it against the code because they were the same file.
    # Also: `confidence` was present-checked and never range-checked
    # (47.0 and -3 both landed), and an unvalidated confidence cannot be
    # compared, thresholded or calibrated — the three things it is for.
    # No weakening shapes; ADD CONSTRAINT only tightens.
    "0037": [],
    # 0038 pays the existence-scoping debt 0015 declared and dated: an
    # ELEVATED card's row is withheld from a reader claiming a seat in
    # its recorded implicated chain (W6-3), the chain being the seats
    # routing would have DELIVERED the card to — recorded by the elevated
    # refusal in route/apply.py as a PRESUMPTION with its basis sealed.
    # Two weakening shapes, in file order:
    #   `GRANT` — ONE column, `spine.cards.implicated_refs`, to the
    #   DEFINER OWNER, because the queue's new predicate reads it. It is
    #   enforcement, not display: the view never projects it. The owner's
    #   column reach is pinned BY NAME in test_console.py and that pin
    #   widened in the same commit, with this reason — which is the
    #   review this list means by "reviewed".
    #   `CREATE OR REPLACE VIEW` — `console.queue` gains the scoping
    #   predicate. Every term is card-level (report rows leave together,
    #   so `report_count` cannot lie), elevation is re-checked inside the
    #   predicate rather than trusted from the writer, and the fail
    #   direction is chosen out loud: `COALESCE(…, false)`, so a reader
    #   with NO seat context sees the row — 0015's aging-harm judgment
    #   stands, and Q-13 owns making seat identity real.
    # RE-WITNESSED LIVE in db/apply_harness.py §4b-queue (three-sided:
    # implicated seat silent · bystander sees the SHIELDED shape ·
    # fresh-session no-claim sees the row, which is the COALESCE's NULL
    # path exercised for real — each psql probe is its own session) and
    # in test_console.py + test_route.py by five sabotages, all CAUGHT,
    # one only after the no-claim leg moved to a fresh connection
    # because a shared session turns "never set" into "empty string".
    "0038": ["GRANT", "CREATE OR REPLACE VIEW"],
    # 0039 makes "in force" mean most recently RATIFIED. A closing door
    # measured `ORDER BY release_id DESC` picking `…/v9` over `…/v10` —
    # a string sort wearing a recency order's clothes — so the tenth
    # ratification would silently keep routing on the ninth's graph.
    # Two weakening shapes, in file order:
    #   `GRANT` — `spine.releases` (the GLOBAL registry: ids, kinds,
    #   ratification dates; nothing tenant- or person-shaped) to the
    #   DEFINER OWNER, because the view now projects `ratified_at`.
    #   Pinned with its reason in test_access_matrix.py's GRANTED map in
    #   the same commit — the review this list means by "reviewed".
    #   `CREATE OR REPLACE VIEW` — `graph.releases` gains `ratified_at`
    #   (appended column; the projection otherwise unchanged), and the
    #   resolver orders by it, id as same-day tiebreak (residue Q-17).
    # RE-WITNESSED by property p21 on DISAGREE-WORLDS: half the
    # generated worlds now name their releases v9 (older) / v10 (newer)
    # so string order and recency point at DIFFERENT releases — the
    # exact case the door proved the old order got wrong, now generated
    # rather than hand-picked.
    "0039": ["GRANT", "CREATE OR REPLACE VIEW"],
    # 0040 opens the work-order store (G-17 piece 1). NO weakening
    # shapes: CREATE TABLE / CREATE UNIQUE INDEX / policies only
    # tighten, and the migration grants NOTHING — no read surface
    # opens (the operator screen is AC-7 debt, named), and the access
    # matrix's pinned totals moved 60→61 in the same commit with the
    # reason beside the number. The partial unique index IS §5.3's
    # per-card create LEASE (cures B-15), proven at AC-10's founder
    # leg: 100 concurrent creates on one key, exactly one row.
    "0040": [],
    # 0041 cures G-17's first door Finding A: `0040` shipped
    # `spine.work_orders` with a SINGLE-COLUMN card FK — the exact shape
    # `0004` (G5S3-1) was written to destroy and slice-4's door F-1
    # raised to a class law, because RI checks bypass RLS by design and
    # a session in one tenant could attach rows to another tenant's
    # card. The door proved the attach LIVE. `DROP CONSTRAINT` is the
    # flagged shape and it is a TIGHTENING: the single-column FK is
    # dropped and the composite one added in the same transaction.
    # The COMMENT re-issue corrects the lease index's overclaim
    # (Finding C): the 100-race proves the OUTCOME, not either belt.
    # RE-WITNESSED STRUCTURALLY, and this is the half that matters:
    # `test_tenant_coherence.py` DERIVES from the catalog every spine
    # table carrying tenant_id + card_id and requires each reference to
    # spine.cards to be composite — so a table added next year is
    # covered the day it exists. The law had been witnessed per edge BY
    # NAME in the apply harness, and a guard that enumerates cannot see
    # a table it has never heard of.
    "0041": ["DROP CONSTRAINT"],
    # 0042 resolves a collision between two laws this slice wrote:
    # 0040's "a row that claims to have crossed carries the crossing's
    # id" and 0041's cure for the orphaned-draft trap (Finding D), which
    # closes a row that never crossed. Postgres refused the abandonment
    # live, on the first run of its own witness. `DROP CONSTRAINT` is
    # the flagged shape and the replacement is STRICTLY TIGHTER: the
    # same rule over three cases instead of two, PLUS a second CHECK
    # that an abandoned row never carries a their_ref. `abandoned`
    # becomes a fact of the ROW so an auditor can tell a completed close
    # from a released one without joining the event record.
    "0042": ["DROP CONSTRAINT"],
    # 0043 lands one law and two corrections a rider found in the cures
    # for the first door. `DROP COLUMN` is the flagged shape and it is
    # a REMOVAL of dead weight, not a widening: `retry_count` was
    # written by no code and read by no code while 0040's header staked
    # behaviour on it — the accepted-and-ignored shape the first door
    # refused in `contract_version`, one table over. A retry budget
    # belongs with the retry loop, and the loop belongs with the live
    # wire (Phase 2, declared not-landing).
    #   `ADD CONSTRAINT` on `spine.graph_nodes.node_id` only tightens:
    #   a ratified release may not carry prose in an id position. A
    #   rider seeded `node_id = 'Aspen West Door'` and watched
    #   `compose_packet` and the never-decommissioned manual path both
    #   die with an uncaught ValueError. Measured before landing:
    #   every id in 0032, the ontology, and the property harness is
    #   space-free, so this refuses no existing fixture.
    #   `COMMENT ON COLUMN` corrects 0042's own §IX.11 slip — it
    #   credited the abandonment cure to 0041, which contains no such
    #   cure, in the comment a DBA reads from `\d+`.
    # RE-WITNESSED in test_workorder.py by the node-id composition
    # path and the two CHECK witnesses 0042 shipped without.
    "0043": ["DROP COLUMN"],
    # 0044 cures what a SECOND rider found in 0043's own cure set — and
    # the shape is the lesson: **the commit that cured a defect
    # re-created it one field over.** 0043 gave `node_id` a shape law
    # because a prose id crashed the composer, and the same commit gave
    # the packet's `graph_release` a hard shape REQUIREMENT with no law
    # behind it. `spine.releases.release_id` was `text PRIMARY KEY`
    # with no CHECK: the rider ratified 'meridian ridge graph v1',
    # watched it become the release IN FORCE, and killed composition
    # AND the never-decommissioned manual path with an uncaught error.
    # No weakening shapes — `ADD CONSTRAINT` ×3 and `ADD COLUMN` only
    # tighten, and the three `COMMENT`s correct claims rather than
    # objects. Listed with an empty allowance so the reasoning sits
    # where the next reader looks:
    #   `releases_release_id_is_a_name` — the law the packet already
    #   assumed, in the registry where a release is made.
    #   `manually_entered` + `work_orders_manual_entry_means_a_crossing`
    #   — 0042 moved `abandoned` onto the row so an auditor could tell
    #   a completed close from a released one WITHOUT joining the event
    #   record, and `record_manual_entry` then made `linked` mean two
    #   things one state over: a human ASSERTING they keyed a work
    #   order in and a wire CONFIRMING it were identical rows. Presumed
    #   is not confirmed, and the row says which.
    #   Two `COMMENT`s correct overclaims — 0043's header called its
    #   node-id CHECK a prose detector, which nothing shaped like it
    #   can be (the rider crossed four hyphenated sentences through it).
    # RE-WITNESSED in test_workorder.py by the release-id law, the
    # DateStyle probe, the human-vs-wire row witness, and the CHECK.
    "0044": [],
    # 0045 answers a THIRD rider, and the headline is that 0044's own
    # sentence — "one law stated twice must be stated identically, or
    # it is two laws that agree by luck" — was false of 0044. It fixed
    # the ANCHOR (`$`→`\Z`) and left the ALPHABET: Postgres reads `\S`
    # as `[^[:space:]]`, Python reads a Unicode property, and they
    # disagree on seven characters (FS/GS/RS/US, NEL, NBSP, NNBSP). The
    # registry ADMITTED `'meridian-ridge-graph<FS>v2'`, it became the
    # release IN FORCE, and composition died uncaught — the exact
    # defect, on the exact field, by the law written to end it. Worse
    # than the original: `spine.releases` is INSERT-only at rest so the
    # bad id cannot be withdrawn, and NBSP is invisible on screen.
    # `DROP CONSTRAINT` ×2 is the flagged shape and both are REPLACED
    # in the same transaction by strictly narrower ones — an explicit
    # codepoint range `[!-~]`, stated character-for-character here and
    # in `contract.py`, which no locale or regex dialect can read
    # differently. Everything else only tightens: a real-world-clock
    # bound on `spine.reports.received_at` (a five-digit year killed
    # the composer AND the manual path uncaught — a requirement with no
    # law behind it), `entered_by` + two CHECKs + a one-way trigger for
    # the manual-entry fact (0044 recorded WHETHER a human asserted a
    # crossing and left WHO in the seal, and the flag was freely
    # flippable in both directions — on the soul law).
    # RE-WITNESSED in test_workorder.py by a both-engines character
    # walk, the live registry/graph refusals, and the one-way trigger.
    "0045": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # 0046 answers a FOURTH rider. **I NAMED THE TWO `CREATE OR REPLACE
    # FUNCTION` SHAPES IN THIS COMMENT AND THEN DECLARED AN EMPTY
    # ALLOWANCE** — a summary quietly smaller than the thing it
    # summarizes, and the lint refused it. It was right to: replacing a
    # function body can weaken a law invisibly, which is precisely what
    # both of these do to laws that were too weak. Enumerated now, in
    # file order, with the reason each:
    #   `spine.harden_graph_ri()` STOPS NAMING ITS TABLES. 0035 made
    #   replica-mode RI hardening "a law instead of a snapshot" and
    #   wrote `relname IN ('graph_nodes','graph_edges','graph_releases')`
    #   — a law that lists its subjects. `spine.work_orders` arrived in
    #   0040 and its internal RI triggers still read `tgenabled='O'`:
    #   the rider set `session_replication_role = replica` and landed a
    #   T1 row on a T2 card, straight through the composite key 0041
    #   added to stop it. The set is derived from the catalog now
    #   (every tenant-scoped table), and 0035's DDL event trigger
    #   already re-runs it — the trigger was right, the function was not.
    #   `manual_entry_is_a_one_way_fact` ENFORCES WHAT 0045 STATED. It
    #   checked only that `their_ref` ended up non-NULL, so a row a WIRE
    #   had confirmed could be relabelled as a named human's assertion,
    #   with no seal and no change to the id — and the same trigger then
    #   made that permanent. On the soul law.
    #   Two `ADD CONSTRAINT`s give `entered_by` and `their_ref` the same
    #   `[!-~]` law at rest that their setters apply in code: 0044 §①'s
    #   own ratio (the law goes where the fact is made), unapplied to
    #   0045's own new column.
    # RE-WITNESSED in test_workorder.py by the wire-relabelling refusal,
    # the at-rest prose refusals, and (for the hardening) the coherence
    # law's live replica-mode leg.
    "0046": ["CREATE OR REPLACE FUNCTION", "CREATE OR REPLACE FUNCTION"],
    # 0047 answers a FIFTH rider, and the finding is 0046's own defect
    # one level up: **0046 stopped naming its TABLES and kept naming
    # its SCHEMA** (`nspname = 'spine'`), while its header claimed
    # "every table carrying tenant_id in a non-system schema" and its
    # COMMENT claimed "every tenant-scoped table". A lawfully-keyed
    # `intake_meta` table landed its RI triggers at `tgenabled='O'`,
    # the witness reported zero soft triggers while two existed, and
    # replica mode put a T1 row on a T2 card — verbatim the harm 0046
    # cured, through the key 0041 added to stop it. Adding
    # `'intake_meta'` would have been the fourth instance of this class
    # in six rounds; the predicate is the one the tenancy law and the
    # RLS census already use, with no name anywhere.
    # `CREATE OR REPLACE FUNCTION` ×2, both tightenings, in file order:
    #   `harden_graph_ri` — the schema name removed.
    #   `manual_entry_is_a_one_way_fact` — `their_ref`, the record of
    #   record, was the one recorded fact still freely rewritable: a
    #   bare UPDATE left a row saying a named human keyed in an id they
    #   never typed. 0045's own reasoning, applied to everything except
    #   the thing they actually asserted.
    #   `ADD CONSTRAINT` is the missing twin — 0042 shipped two CHECKs
    #   and 0044 shipped one, and this is that shape one column over: a
    #   WIRE-confirmed row could name a human, and reassign them.
    # RE-WITNESSED in test_tenant_coherence.py (schema-agnostic trigger
    # census, exact measured counts) and test_workorder.py (the
    # rewrite refusals).
    "0047": ["CREATE OR REPLACE FUNCTION", "CREATE OR REPLACE FUNCTION"],
    # 0048 created `spine.assignments` and granted TWO things: (1)
    # column-level SELECT on it to `spine_console_owner` — the OWNER,
    # never the reader, since 0017 revoked the reader's base-table
    # grants and test_console's class guard enforces it; (2) SELECT on
    # the definer view `console.card_assignment` to the reader.
    # **A DOOR THEN REFUSED THAT VIEW (P0)**: it carried `assigned_by` —
    # a NAMED HUMAN — tenant-wide and card-agnostic, so
    # `SELECT assigned_by, count(*) … GROUP BY 1` was a dispatcher
    # discipline report, which is the cross-card worker roll-up Goal §11
    # forbids and the object's own comment said did not exist.
    # 0049 DROPS both the view and the table, moving §5.4's assignment
    # onto 0007's incumbent `spine.assignment_states`, which no role
    # holds any column of. Both grants died with their objects; the
    # entry stays because the SHAPES landed in 0048's file and this lint
    # reads files, not the live catalog.
    "0048": ["GRANT", "GRANT"],
    # 0049 DROPS `spine.assignments` and `console.card_assignment` —
    # the rival table 0048 built without looking for the incumbent
    # `spine.assignment_states` (0007, same columns, same state
    # vocabulary, same composite FK, plus `mirrored_from_cmms`), and
    # the view a door refused as a P0 for carrying a NAMED HUMAN
    # tenant-wide. A DROP is the flagged shape here and it is the
    # right one to flag: this is a withdrawal, and withdrawing a
    # shipped object must cost a written reason.
    # RE-WITNESSED: db/apply_harness.py §4d now probes the incumbent
    # over EVERY non-superuser role (pg_read_all_data NAMED, not
    # filtered) with an anchor proving the sweep can find grants at
    # all; the access matrix returns to 61 surfaces with the
    # assignment in no GRANTED cell; test_console returns to three
    # reader-readable projections. `DROP VIEW` is not a flagged
    # spelling and is named here anyway so this entry reads as the
    # whole change.
    "0049": ["DROP TABLE"],
    # 0052 REPLACES `graph.edge_expansion` to project the ratified
    # rule WHOLE (`meta AS rule`) alongside the `expands` mark. The
    # shape is flagged for exactly the right reason — 0016's entry
    # records that replacing a view can WIDEN a projection — so the
    # widening is stated here: the view gains one column, `rule`,
    # carrying the ontology's own `meta`.
    # WHY IT IS NOT A PERSON-SURFACE WIDENING: the ontology is
    # GLOBAL PLATFORM VOCABULARY (0005's tenancy note, restated in
    # this view's original comment) — edge-type names and rule
    # metadata, nothing tenant-shaped and nothing person-shaped.
    # The grantee set is UNCHANGED (`spine_routing_reader` already
    # held SELECT); 0052 adds no grantee and no GRANT.
    # WHY IT WAS NECESSARY: §5.5 step 1 needs the rest of the
    # ratified rule — `adjacent_to`'s `relations` (the floor-below
    # doubt-expansion), `declared_depends_on`'s
    # `high_need_on_blocks`, `alternate_for`'s `never_subtracts` —
    # and the ONLY alternative was reading `spine.ontology_types`
    # directly, which a door refused on `route/resolve.py`: base
    # reads in `spine` mean the code can only run as something more
    # privileged than the role its gate is claimed for.
    # RE-WITNESSED: `test_criteria_expand` asserts the whole rule
    # reaches the engine (`relations` and `high_need_on_blocks` by
    # name) and — against the module's own AST, docstrings
    # subtracted — that it reads `graph.*` and never `spine.*`.
    # **CORRECTION (a door): when this entry was written, NOTHING READ
    # those keys** — the engine followed every `adjacent_to` edge
    # regardless of its relation, so the "necessary" above was true of
    # the plumbing and not of the law. It is true now: `expand()` takes
    # `doubt_relations`, VALIDATES them against the ontology's ratified
    # `relations` set, and filters the doubt margin by the edge's own
    # `attrs->>'relation'`. `high_need_on_blocks` is still unread —
    # it is §5.5 step 4's flag and step 4 is unbuilt, which is stated
    # here rather than left implied by the word "necessary".
    # `meta` is projected WHOLE rather than key by key so the next
    # ratified key cannot be silently dropped.
    "0052": ["CREATE OR REPLACE VIEW"],
    # 0055 REPLACES `spine.a_declaration_is_the_members_own()` after
    # a door refused 0054 on two counts, both about a member's own
    # record. It is a STRENGTHENING wearing the flagged shape:
    #  · `target_kind` joins the immutability tuple — 0006 calls it
    #    "D-047's descended type domain", i.e. HALF the member's
    #    target, and the door landed an UPDATE of it;
    #  · a revocation is CLOSED once made. The door moved one
    #    BACKWARD (manufacturing the alibi that the member had
    #    withdrawn before an incident nobody warned them about) and
    #    FORWARD to 2099 (which drops them from TODAY's audience,
    #    since the reader filters `revoked_at IS NULL`);
    #  · a future-dated revocation is refused outright.
    # The replacement REMOVES no branch: the DELETE refusal, the
    # un-revocation refusal and the rewritability refusal all
    # survive verbatim. RE-WITNESSED in test_criteria_declared by
    # name, each sabotage caught: `test_A_REVOCATION_IS_MADE_ONCE_
    # AND_NEVER_MOVED`, `test_TARGET_KIND_IS_HALF_THE_TARGET_AND_IS_
    # NOT_REWRITABLE`, `test_A_DECLARATION_CANNOT_BE_TRUNCATED_AWAY`.
    "0055": ["CREATE OR REPLACE FUNCTION"],
    # 0010 REPLACES 0008's tenant-wide claim index with a channel-scoped
    # one. No statement orders by (tenant, priority, enqueued_at) any
    # more, so the old index is a write-path cost with no reader. The
    # claim's new plan is witnessed by name in
    # test_drain_claim_is_indexed_at_flood_scale, which is the re-witness
    # this list asks for.
    "0010": ["DROP INDEX"],
    # 0100 WIDENS `spine.intake_overflow.source_channel`'s GENERATED
    # expression by the one word 0078 ratified (`member_sms`), finishing
    # that migration's own ruling in the home it missed. It is a
    # WIDENING wearing a flagged shape — the verb is flagged because it
    # can equally NARROW, and nothing else in this corpus uses it yet.
    #
    # WHY IT IS AUTHORIZED: at tip the divergence DESTROYED lawful
    # reports. Measured 2026-08-14 — an `unverified` `member_sms`
    # submission past the cap queued with `source_channel = NULL`, was
    # invisible to every channel-scoped claim, and `sweep_unchanneled`
    # (which `intake/worker.py::drain_tick` runs BEFORE it drains)
    # dead-lettered it under "queue row names no usable source_channel",
    # a reason false about it. The report was at `tripwire_lexicon`
    # priority — the emergency lane.
    #
    # RE-WITNESSED BY NAME, and the referee is the live one this list
    # asks for: `test_damper.test_EVERY_HOME_OF_THE_CHANNEL_VOCABULARY_
    # SAYS_THE_SAME_WORDS` reads all four homes of the vocabulary from
    # the catalog and the modules and requires them identical — so a
    # future `SET EXPRESSION` that NARROWS this column back fails there
    # as well as here. `test_damper.test_a_QUEUED_member_sms_report_
    # LANDS_and_is_never_SWEPT` drives the instance end to end.
    #
    # RESIDUAL, NAMED: that witness referees THIS column only. Other
    # generated columns (0031's) have no such referee, and for them this
    # lint entry is the whole of the review.
    "0100": ["SET EXPRESSION"],
    # 0103 WIDENS `spine.releases.kind` by exactly one word —
    # **`notice_templates`** — the fifth member of a domain 0031 already
    # opened once (from three to four, for `graph`). Same shape, same
    # reason, same direction: a DROP CONSTRAINT + ADD CONSTRAINT pair that
    # only ever ADDS, and every existing value keeps its meaning.
    #
    # WHY IT IS AUTHORIZED (founder ruling D-086, 2026-08-17): *"the
    # machine SELECTS a ratified template and FILLS it from the card; it
    # never authors member-facing prose."* A body of member-facing
    # sentences he ratifies is a RELEASE for exactly the reasons the
    # taxonomy is one — an immutable version, read at runtime, with a
    # value outside it refused BY NAME — and `spine.releases` is the
    # registry of ratified artifact versions. Minting a parallel registry
    # for sentences would have given the system two answers to "what did
    # this campus run".
    #
    # RE-WITNESSED where the property lives rather than where the word is
    # typed: `test_notice_templates.py` drives the store's own refusals
    # (an undeclared slot, a stray brace, a ratified row with no cite, two
    # rows for one shape, an UPDATE that would flip a candidate to
    # ratified) against a live database, and drives the reader
    # (`notify/templates.py`) to a refusal on every reachable shape it
    # cannot lawfully word.
    #
    # RESIDUAL, NAMED: `kind` is checked only by this CHECK. A future
    # migration seeding a `notice_templates` release with no rows would
    # pass every lint here and be caught only at runtime, by
    # `select_and_fill` raising `NoLawfulTemplate` — the same shape
    # `taxonomy.load_release` already carries for an empty taxonomy
    # release, and refused for the same reason it is: an empty release
    # must not read as "no shape is lawful".
    "0103": ["DROP CONSTRAINT"],
    # 0109 REPLACES `spine.is_visible_text`'s body — the exact shape this
    # list exists for, and the exact shape 0107 chose the function form to
    # make possible: ten CHECK constraints reference it BY NAME, so one
    # replacement is how a CLASS-EDIT reaches all ten in a single act.
    #
    # **IT STRENGTHENS, AND THE DIRECTION IS THE WHOLE AUTHORIZATION.**
    # Clause (1) is 0107's, byte for byte. Clause (2) gains the BIDI
    # CONTROLS (U+202A-U+202E, U+2066-U+2069). Nothing that was refused is
    # now admitted; what is newly refused is a value carrying a
    # RIGHT-TO-LEFT OVERRIDE inside an otherwise visible line, which
    # rendered a freeze reason BACKWARDS on the standing row beside the
    # name of the human the record says typed it — driven on the shipped
    # chain 0001-0108, where the INSERT into `spine.send_freeze_episodes`
    # SUCCEEDED (2026-08-21 re-door, F4b).
    #
    # RE-WITNESSED LIVE in db/apply_harness.py by the constraint's own
    # name — the class's laws are the ten 0107 constraints and they follow
    # the function, so the probe that proves the replacement took effect is
    # a refusal that names one of them:
    # named="send_freeze_episodes_reason_is_visible" (a
    # U+202E-inside-a-visible-line reason, refused), beside a LAWFUL insert
    # carrying a bidi MARK (U+200F) that is still admitted — refuse or
    # accept, and say which. The ten 0107 probes still run and still refuse
    # by their own names, which is what proves clause (1) did not move.
    #
    # RESIDUAL, NAMED: `CREATE OR REPLACE` does not re-validate stored
    # rows, so the migration carries its own scan — every column bearing an
    # `is_visible_text` CHECK, DERIVED from `pg_constraint` rather than
    # listed, asked of the NEW predicate, raising if one row fails and
    # raising again if it finds fewer than the ten columns 0107 declared.
    # That is 0107's NOT VALID -> VALIDATE proof kept by the only means a
    # replace has, and it is checked at apply time only.
    "0109": ["CREATE OR REPLACE FUNCTION"],
    # 0129 (a PROVISIONAL number; HARDENER-1, investigator 5076's
    # `exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md`) replaces
    # `spine.harden_graph_ri()` in 0009's shape exactly: the same body made
    # resolution-proof. 0047's loop row for row, with every catalog and
    # `format` `pg_catalog.`-qualified and `SET search_path = pg_catalog,
    # pg_temp` on the function, because 0035's event trigger runs it as the
    # DDL's own role under that session's search_path, and a temp
    # `pg_trigger` in an owner's session left a new foreign key's RI
    # triggers origin-only. IT STRENGTHENS: same predicate, same scope, same
    # ALTER, still SECURITY INVOKER; nothing it hardened before is skipped.
    # RE-WITNESSED BY BEHAVIOUR IN THE SUITE, not by a db/apply_harness.py
    # probe: `test_hardener_names_its_catalogs` (a stale `pg_trigger` shadow
    # beside its clean control, a one-column `pg_class`, a `public.<>` ahead
    # of pg_catalog), red on 0047's body and green on this one. No harness
    # probe is added by this unit; that is a door's to ask for.
    # COLLISION: the AC-10 unit (`claude/ac10-crash-5021`) adds its own key
    # of this number for a different 0129; whichever lands second re-keys.
    "0129": ["CREATE OR REPLACE FUNCTION"],
    # 0130 replaces the delivery guard for the THIRD declared reason in its
    # history (0088: the ESP accept's inbound edge; 0089: the accept moment)
    # and the widening is three edges OUT of `outcome_ambiguous`, which
    # 0070's list made terminal. WHY: canon's §5.6/B-14 — an ambiguous
    # projection "waits one reconciliation window (Registry seed: 15 min)
    # for the provider message-list API before the duplicates-over-drops
    # law forces a resend", sealed `delivery.resent_on_ambiguity`; a
    # terminal ambiguity is the indefinite hold canon calls a drop. The
    # edges: `→ gateway_accepted` and `→ dispatched` (the RECONCILE onto
    # the channel's own accept rung, carrying the provider's receipt) and
    # `→ queued` (the RESEND, which re-enters the drive and meets the
    # freeze legs, the hold epoch, consent and the signed words again).
    # ROUND 2 (2026-10-12; doors 5074 A5 and 5075 A1, the hand's decision
    # that the wall stays in the schema): the two reconcile edges are
    # CHANNEL-CHECKED (sms → `gateway_accepted`, email → `dispatched`
    # only), and the resend has its own ENABLE ALWAYS trigger,
    # `delivery_resend_is_once_and_live` — a new function, not a
    # replacement, so it adds no shape here — which refuses a second resend
    # of a row (the chain already names it, staged or folded), refuses a
    # resend under a notice that may no longer be served, and stages the
    # resend's seal itself. WHAT THIS WIDENING LEAVES TO CODE, said at the
    # level of the guarantees: the 15-minute window and the provider
    # evidence behind a reconcile live only in `reconcile_ambiguous`; the
    # once-bound, the live notice, the seal and the rung are the schema's
    # for every writer. `attempt_count` stays resettable (a ceiling 0130's
    # header names). The fourteen prior edges, the mutable array and the
    # seven refusal sentences are 0089's; nothing above an accept rung is
    # reachable from ambiguity. MEASURED, NOT ASSERTED: a unified diff of
    # 0089's and 0130's `delivery_moves_are_lawful` texts is eight added
    # lines and one removed. RE-WITNESSED by the delivery-receipt matrix's
    # every-ordered-pair walk (its model carries the three edges and the
    # two channel checks), by `test_ac10_crash_replay`'s schema witness
    # (owner and spine_app), and LIVE in db/apply_harness.py (round 2,
    # item 8): each reconcile edge lawful on its own channel and refused on
    # the other's named="no such edge", the `→ carrier_delivered` control
    # refused named="no such edge", the resend refused under an `approved`
    # notice named="may still be served", lawful once under a live notice
    # with its seal staged, and the second refused
    # named="already resent on ambiguity once".
    # CORRECTION 2026-10-12 (round 3; door 5075's round-2 B1): "the
    # once-bound, the live notice, the seal and the rung are the schema's
    # for every writer" was not true as first built — `spine_app`'s UPDATE
    # and the owner's DELETE of the staged seal reopened the bound. Since
    # round 3, 0130's `resend_seal_immutable` (row) and
    # `resend_seal_no_truncate` (statement) keep a staged
    # `delivery.resent_on_ambiguity`: only `folded` false → true is
    # admitted; every other UPDATE, a DELETE and a TRUNCATE are refused
    # named="resend_seal_immutable", LIVE in db/apply_harness.py as
    # spine_app and as the owner. New functions and triggers add no L6
    # shape, so this entry's list is unchanged.
    # CORRECTION 2026-10-12 (round 4; door 5075's round-3 A4, door 5074's
    # round-3 A-new-1), to the sentence just above: it says more than is
    # witnessed where. LIVE in db/apply_harness.py: the seal's `literal`
    # and `delivery_id` rewritten, each refused named="resend_seal_immutable"
    # as spine_app and as the owner; the owner's DELETE refused by the same
    # name. NOT in the harness: the TRUNCATE (0127's `eh_staging_no_truncate`
    # fires first and refuses under its own name whenever its rows are
    # staged), which `test_ac10_crash_replay`'s schema witness carries for
    # the owner; and spine_app's DELETE, which is refused by privilege
    # (42501 — 0116 grants spine_app no DELETE), not by this guard.
    # CORRECTION 2026-10-12 (round 5; door 5074's round-4 A-r4-2), to the
    # clause just above: spine_app's DELETE is now LIVE in
    # db/apply_harness.py as well, beside the owner's, refused in the
    # privilege's own words, named="permission denied".
    # AND ONE DROP CONSTRAINT (round 2, item 4; ruling 131 of 2026-09-30,
    # "A human reaches them, under a true word"): `restore_reach_tasks.
    # reason` is dropped and re-added WIDER in the same BEGIN, 0094's three
    # arms byte for byte plus `outcome_unknown` — the reason a last-inch task
    # carries for a person whose row is still `outcome_ambiguous` after its
    # one resend. Declared in KNOWN_WIDENINGS beside this entry.
    # Re-witnessed LIVE in db/apply_harness.py: the fourth word admitted,
    # and the unruled word still refused
    # named="restore_reach_tasks_reason_check" (the re-added constraint).
    # RE-KEYED 2026-10-13 (AC-10 round 6): this entry was "0129" until main
    # took that number for HARDENER-1 (`0129_the_hardener_names_its_
    # catalogs.sql`, `659efeedd`, #327, whose own entry names the
    # collision). AC-10's migration is 0130, and every 0129 in this block,
    # and in the KNOWN_WIDENINGS row beside it, now reads 0130.
    "0130": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"],
    # (DATED 2026-10-13, round 6: the number below was provisional in
    # rounds 1-4; it is keyed 0131 since round 5, for the landing order.)
    # 0131 (STAGING-1; the number is provisional and moves at landing;
    # maker 5100, 2026-10-12) keeps every staged event: one new function,
    # `spine.a_staged_event_is_kept()`, and two ENABLE ALWAYS triggers on
    # `spine.event_staging` — `staging_rows_are_kept` (row: no UPDATE but
    # `folded` false → true with every other column equal, no DELETE) and
    # `staging_never_truncated` (statement: no TRUNCATE, unconditionally).
    # No weakening shapes: a plain `CREATE FUNCTION` (not OR REPLACE),
    # `CREATE TRIGGER` and `ENABLE ALWAYS TRIGGER` only add; no GRANT; no
    # 0127 trigger is dropped or replaced. MEASURED, NOT ASSERTED:
    # `_WEAKENING.findall` over 0131's comment-stripped text is `[]`.
    # Re-witnessed by `test_staging_kept` (spine_app and the owner) and by
    # `test_schema_immutability`'s kept-staging leg, and LIVE in
    # db/apply_harness.py's `probe_0131_staged_event_is_kept`: every
    # rewrite of every column but `folded`, a folded row's rewrite, the
    # un-flip and (round 3, 2026-10-13) the flip carrying a rewritten
    # literal refused named="staging_rows_are_kept" as spine_app and as the
    # owner, the owner's DELETE likewise, the owner's TRUNCATE refused
    # named="staging_never_truncated", and the fold's own flip admitted.
    # Listed with an empty allowance so the reason sits where the next
    # reader looks (0034's shape).
    # RENUMBERED 2026-10-13 (maker 5100, round 2): the first cut keyed this
    # entry "0131" on the hand's brief, and the gap reddened L3 above,
    # journey 4 and `test_migration_release` (both through
    # `infra/migrate.py`'s contiguity check). HARDENER-1's and AC-10's
    # branches each key their own "0129" here; a merge that kept two
    # "0129" keys in this dict would silently keep only the last, so the
    # landing re-keys the second and third (0130, 0131) with their files.
    # RE-KEYED 2026-10-13 (maker 5100, round 5): `main` took 0129 for
    # HARDENER-1 (#327, `659efeedd`) and AC-10 takes 0130, landing first,
    # so this entry is keyed "0131" with its file; the block above moves
    # with it and still sits directly above its key.
    "0131": [],
    # 0133 re-states the §5.1a floor view (0113's text whole) with ONE
    # addition: an OR arm on `refused` that reads a trusted step-level
    # native refusal — a staged `understand.abstained` whose cause is
    # `refusal`, whose `_actor` is the ai_run it names (`ai_run_id`), on a
    # step u1-u8 — so a committed native refusal sorts at refusal rank
    # before its pass ends (K1). Unchanged: the column list, the owner
    # (spine_console_owner), the grants (CREATE OR REPLACE keeps them),
    # 0022's report-presence condition and 0113's outage floor.
    # Re-witnessed LIVE in db/apply_harness.py by
    # `probe_0133_native_refusal_reaches_triage` (the positive, five
    # negatives, report presence, the column list and the grant set) and
    # in the suite by test_native_refusal_reaches_triage.
    "0133": ["CREATE OR REPLACE VIEW"],
    # PG-1's ONE drop is 0120's own DROP+re-ADD discipline on card_scope,
    # restated whole from its newest statement (0127): every arm
    # byte-identical (the maker's mechanical diff of the two blocks, with
    # the one added token removed, prints nothing), and exactly one token
    # added to the card-free ENUMERATED list, 'page.delivery_attempted' — so a
    # fold-quarantine page's delivery seal (cardless by nature) seals
    # system-scoped while a card-free NON-page literal still refuses.
    # Provenance: the substitute founder settled this under A41, provisionally;
    # the founder may overrule it at any time. Re-witnessed live in
    # db/apply_harness.py (`probe_page_delivery_word`): a card-free delivery
    # seal WITHOUT its scope key refuses at card_scope, a card-free literal
    # outside the list still refuses WITH one, and a card-free seal WITH its
    # scope is admitted. The number is provisional: the hand re-keys this
    # entry, with this block, at landing.
    "0134": ["DROP CONSTRAINT"],
    # F-B1 replaces ONLY0129's invoker hardener with exact OID/name/state
    # rechecks before each pending ALTER. Same non-system tenant predicate,
    # catalog qualification, pinned path, owner/ACL and event callback; no
    # bypass or new grant. Nested work already A is skipped, missing/replaced
    # identity refuses. Capacity is not inferred from this source change.
    # Re-witness: db/apply_harness.py probe_0135_ri_rechecks (real new FKs in
    # spine/intake_meta, ALWAYS and named replica refusal `bootstrap_ri_probe_binding`),
    # full test_hardener_names_its_catalogs + test_bootstrap_ri + restore proof.
    # Provisional ordinal; re-key the entry and migration together.
    "0135": ["CREATE OR REPLACE FUNCTION"],
    # PG-2 restates card_scope with the human word and the typed send-policy
    # allowlist with the provisional backup clock. Re-witnessed by
    # probe_page_escalation_word in db/apply_harness.py. Planned provisional rekey to 0136.
    "0136": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # Forward correction of REG-1's nullable zone CHECK: this ONE drop is
    # immediately re-added under the SAME operator_roles_zone_is_a_name,
    # replacing \S with the shared [!-~] bounded name law. NULL and length64
    # remain admitted; DEL/control/whitespace/Unicode/empty/65 do not.
    # No row, role, privilege, FK, RLS or enclosure change. Re-witnessed by
    # db/apply_harness.py probe_0138_role_zone_name: actual valid INSERTs and
    # refusals named `operator_roles_zone_is_a_name`, with no FK/unique
    # confound; test_operator_roles repeats the at-rest boundary cases and
    # the unchanged complete test_workorder catalog sweep checks parity in
    # the admitted PostgreSQL environment. No universal collation claim.
    # Provisional number: re-key together with the migration at integration.
    "0138": ["DROP CONSTRAINT"],
    # Issue #634: 0142's TWO drops are 0115's own DROP+re-ADD discipline.
    # (a) send_policy_value_is_typed restated whole from its newest statement
    # (0136), every prior arm byte-identical, one arm added:
    # appeal_answer_escalation, {"minutes": a whole number from 1 to 1440}
    # and no other field (round one of the attack), its first row
    # PROVISIONAL (PS-119). (b) the page lane's subject vocabulary restated
    # whole from its newest statement (0127) with one word appended,
    # appeal_unanswered: a page for an unanswered appeal names the appeal,
    # paged after hours by the lane as it stands. Re-witnessed live in
    # db/apply_harness.py by the incumbent probes named="send_policy_value_is_typed"
    # and named="pages_subject_kind_check", which still refuse an unlisted
    # key and a bogus subject on the final schema; the new arm's and the new
    # word's own positive and negative probes are in test_appeal_clock.py.
    # The number is the next free on main; re-key with the migration.
    "0142": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # Issue #512 (SMS-1, founder ruling 161: "A provider's accept becomes
    # "dispatched"; only the carrier's delivery report earns
    # "gateway-accepted""): 0144 replaces the delivery guard for the FOURTH
    # declared reason in its history (0088, 0089, 0130). It NARROWS twice
    # and widens once: `sending → gateway_accepted` is removed (no accept
    # earns the ceiling on either channel), and the reconcile's SMS edge
    # moves from `outcome_ambiguous → gateway_accepted` to `→ dispatched`
    # (the provider's message list is the provider's word). MEASURED: a
    # unified diff of 0130's and 0144's function texts is ten added lines
    # and three removed, the edges and their comments; every refusal
    # sentence and the mutable array are 0130's. RE-WITNESSED by the
    # delivery-receipt matrix's every-ordered-pair walk (its independent
    # model carries the new list), by test_sms_accept_is_dispatched (the old
    # writer refused, the reconcile landing at `dispatched`), and live in
    # db/apply_harness.py's 0130 block, re-spelled for 0144 (a founder
    # path). Number given by the orchestrator.
    "0144": ["CREATE OR REPLACE FUNCTION"],
    # Issue #482 (slice W, #893), the migration
    # `a_callback_ahead_of_the_clock_is_handed_to_a_human`: ONE replaced
    # function, `spine.eh_episode_guard()`, restated from 0127 byte for byte
    # except one condition of its `clock_uncertain` arm
    # (test_fold_seals_what_is_due.py's T1 compares the two texts, finding
    # this file by its stem, and fails on a drift in either). 0127 admits manual_required /
    # clock_uncertain only when the clock is behind the episode's last
    # observation; it now also admits it while the episode's callback-stage
    # origin is ahead of the clock, so a callback dated ahead of a clock that
    # stepped back is handed to the on-call through the existing page lane
    # instead of waiting silently for its fold. A widening of one admission;
    # every other refusal stands. Re-witnessed in
    # test_fold_seals_what_is_due.py: D5 and D8 (the admission, through
    # the beat and the console), G1 (0127's refusals of clock_uncertain on a
    # live episode with a past origin and on an episode manual for another
    # reason) and D1 (a callback that only waited one fold is never moved or
    # refused); D6 and D7 return in part two of #893's split. The
    # number is provisional; re-key with the migration.
    "0146": ["CREATE OR REPLACE FUNCTION"],
    # Issue #528 (anyone_can_ask_a_named_human): its TWO drops are 0115's own
    # DROP+re-ADD discipline, as 0142's. (a) send_policy_value_is_typed
    # restated whole from its newest statement (0142), every prior arm
    # byte-identical, one arm added: record_request_answer_escalation, in
    # appeal_answer_escalation's shape and bounds ({"minutes": a whole number
    # from 1 to 1440} and no other field), its first row PROVISIONAL (240,
    # ruling 209). (b) the page lane's subject vocabulary restated whole from
    # its newest statement (0142) with two words appended,
    # record_request_unanswered and record_request_flood. Re-witnessed live
    # by the incumbent harness probes named="send_policy_value_is_typed" and
    # named="pages_subject_kind_check"; the new arm's and words' positive and
    # negative probes are in test_ask_a_named_human.py (Store). The number is
    # taken at the landing (0144 went to #885, 0145 to #962, 0146 to #957,
    # so this one is 0147; in flight: #892
    # restates both lists too, and whichever lands second carries the other's
    # entries).
    "0147": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
    # EX1 (#483): a dispatch whose own expiry reaches the database's clock
    # before activation ends `dispatch_expired`, ~~unserved~~ its audience
    # served (the founder's design A, 2026-11-24). Two drops, each
    # immediately re-added under the SAME name in the same transaction:
    # `notices_state_check` (0003's inline CHECK, nine states) restated
    # whole with `dispatch_expired` as a tenth, and
    # `restore_reach_tasks_reason_check` (last restated by 0130, four words)
    # restated whole with `dispatch_expired` as a fifth last-inch reason.
    # Both are widenings by one word and nothing else; both are declared in
    # KNOWN_WIDENINGS below. Re-witnessed by db/apply_harness.py's
    # "expired dispatch's re-witness (issue #483)", four probes after every
    # migration has applied: a state outside the list (`dispatch_lapsed`) is
    # refused named="notices_state_check"; an unruled reason
    # (`dispatch_lapsed`) is refused named="restore_reach_tasks_reason_check";
    # and `dispatch_expired` is admitted on each (the notice in a rolled-back
    # transaction with every deferred constraint run, the task as 0130's
    # probe admits its own word). The operator sentence
    # for the fifth reason is the one issue #483 approves verbatim.
    # Provisional number: re-key together with the migration at landing.
    "0148": ["DROP CONSTRAINT", "DROP CONSTRAINT"],
}

#: Non-capturing groups ONLY — `findall` returns group tuples otherwise,
#: and the reported shape would silently become a fragment.
_WEAKENING = re.compile(
    r"DROP\s+CONSTRAINT|DROP\s+POLICY|DROP\s+TRIGGER|DISABLE\s+TRIGGER"
    r"|DISABLE\s+ROW\s+LEVEL\s+SECURITY|NO\s+FORCE\s+ROW\s+LEVEL\s+SECURITY"
    r"|DROP\s+NOT\s+NULL|DROP\s+INDEX|DROP\s+TABLE|DROP\s+COLUMN"
    r"|ALTER\s+POLICY|CREATE\s+OR\s+REPLACE\s+FUNCTION|GRANT\s|SET\s+UNLOGGED"
    # `ALTER FUNCTION … SET search_path` re-aimed the tenancy anchor
    # without changing a byte of its body (fourth door); `CREATE ROLE`
    # can carry BYPASSRLS or SUPERUSER, which no other law here sees.
    r"|ALTER\s+FUNCTION|CREATE\s+ROLE"
    # `ENABLE REPLICA TRIGGER` — HIS C5-10 RULING, and C4-4 is why it
    # was put to him. It re-aims a trigger at `session_replication_role
    # = replica`, which is the one setting that turns every `ENABLE
    # ALWAYS` guard in this schema back off: the sealed event chain,
    # `card_merkle`, `checkpoints`, the literal registry. C4-4 measured
    # that the shape was invisible to L6 AND to every behavioural
    # witness; it closed the behaviour and left the SPELLING to him,
    # because a spelling is paid for in false positives. There are none
    # to pay here — the corpus carries this shape ZERO times, against
    # ~~62~~ **67** `ENABLE ALWAYS TRIGGER` and ~~53~~ **56** `ENABLE ROW LEVEL
    # SECURITY` that a looser pattern would have reddened. (53 was
    # ALREADY STALE before 0124 — the anchor below read 55 — and 0124's
    # `spine.ai_prose` makes it 56. This comment names that anchor, so
    # it moves with it rather than being left to rot beside it.)
    # Re-measured 2026-09-28: 0126 adds five ALWAYS statements; the
    # dated earlier measurements remain in the docstring below.
    # Re-measured 2026-09-29 (PR83 / 0127): current stripped anchors
    # are 103 ALWAYS and 63 ENABLE RLS; the prior dated prose above
    # is historical. Exact source/live distinctions are appended below.
    # Both are anchored in
    # `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`, where
    # the measurement that produces both numbers is written down.
    # Re-measured 2026-09-29 (PR-114, door 4655's A2): the current
    # stripped ALWAYS anchor is 104 after 0127's `zz_eh_episode_mirrors`;
    # the 103 above is the PR83 figure, now history. ENABLE RLS stays 63.
    # Re-measured 2026-09-30 (maker 4718, the ride-back ask, 0128): the
    # stripped ALWAYS anchor is 106 (0128's two ride_back_asks triggers)
    # and ENABLE RLS is 64 (spine.ride_back_asks); 104 and 63 are history.
    # Re-measured 2026-10-12 (maker 5081, HARDENER-1, 0129): the stripped
    # ALWAYS anchor is 107 — 0129's replaced hardener carries the fifth
    # dynamic `format('ALTER TABLE … ENABLE ALWAYS TRIGGER %I', …)` loop
    # spelling — and ENABLE RLS stays 64; 106 is history.
    # Re-measured 2026-10-12 (maker 5021, AC-10 round 2, 0130): the
    # stripped ALWAYS anchor is 107 (0130's `delivery_resend_is_once_and_
    # live` on spine.delivery_projections); ENABLE RLS stays 64; 106 is
    # history.
    # Re-measured 2026-10-12 (maker 5021, AC-10 round 3, 0130): the
    # stripped ALWAYS anchor is 109 (0130's `resend_seal_immutable` and
    # `resend_seal_no_truncate` on spine.event_staging); ENABLE RLS stays
    # 64; 107 is history.
    # Re-measured 2026-10-13 (maker 5021, AC-10 round 6, re-keyed 0130,
    # over main at `659efeedd` with this unit merged): the stripped ALWAYS
    # anchor is 110 — main's 107 (HARDENER-1's 0129 among them) plus
    # 0130's three — and ENABLE RLS stays 64; 109 is history.
    # Re-measured 2026-10-12 (maker 5100, STAGING-1, 0131 provisional): the
    # stripped ALWAYS anchor is 108 (0131's `staging_rows_are_kept` and
    # `staging_never_truncated` on spine.event_staging); ENABLE RLS stays
    # 64; 106 is history.
    # Re-measured 2026-10-13 (maker 5100, STAGING-1 round 5, the re-key to
    # 0131), over the merged corpus this lands into — `main` at `659efeedd`
    # (HARDENER-1's 0129, ALWAYS 107) plus AC-10's 0130 (3) plus 0131 (2):
    # the stripped ALWAYS anchor is 112 and ENABLE RLS stays 64. On this
    # branch alone (0001-0128 and 0131) it counts 108 and the assertion is
    # red by construction, as L3 is.
    # F-B1 provisional0135 adds one dynamic hardener ALTER spelling;
    # PG-2, planned provisional0136, adds one ALWAYS trigger and two RLS
    # statements: 115 ALWAYS and 68 RLS before REG-1. Planned 0137 adds
    # its enclosure ALWAYS trigger and scoped RLS table: 116 and 69.
    # The CHECK-only planned 0138 adds no trigger/table/RLS contribution.
    # F-B1 itself creates no new catalog trigger or RLS table.
    # Re-measured 2026-11-22 (issue #634, 0142): the appeal clock's row and
    # truncate guards make 118 ALWAYS, and spine.appeal_clocks 70 RLS; 116
    # and 69 are history. Issue #651's 0143 keeper makes 119 ALWAYS.
    # Re-measured 2026-11-25 (issue #528, anyone_can_ask_a_named_human): the
    # record request's row and truncate guards make 121 ALWAYS, and
    # spine.record_requests 71 RLS; 119 and 70 are history.
    # **NOT WIDENED BEYOND HIS WORDS:** bare `ALTER TABLE … ENABLE
    # TRIGGER` also downgrades an ALWAYS trigger to origin-only and is
    # the same harm; he ruled REPLICA, the corpus carries the bare form
    # zero times, and it is flagged in the report rather than minted
    # here.
    r"|ENABLE\s+REPLICA\s+TRIGGER"
    # `CREATE OR REPLACE VIEW` was missing, and 0015 made that matter:
    # part of the reporter shield now lives in a VIEW, so replacing one
    # can widen a projection — put `reporter_ref` back into
    # `console.queue` — with no allowlist entry and no review. The exact
    # class L6 exists for, one keyword over. Found by USING the lint, not
    # by reading it.
    r"|CREATE\s+OR\s+REPLACE\s+VIEW"
    # `ALTER COLUMN … SET EXPRESSION` (PostgreSQL 17+) rewrites a
    # GENERATED column's expression in place, and it NARROWS exactly as
    # easily as it widens: narrowing `intake_overflow.source_channel`
    # back to its original six words passed this lint unenumerated, with
    # a door watching. A generated column IS a law — 0010 built this one
    # precisely so "the column cannot disagree with the payload" — and
    # the verb that edits it was invisible here. `CREATE OR REPLACE VIEW`
    # joined this list for the identical reason when 0015 moved part of
    # the reporter shield into a view. 0100 is the corpus's first use.
    r"|SET\s+EXPRESSION"
    r"|ALTER\s+(?:COLUMN\s+)?\"?\w+\"?\s+(?:SET\s+DATA\s+)?TYPE",
    re.IGNORECASE)

#: L7 — THE VOCABULARY WIDENING MUST DECLARE ITSELF (the founder's
#: C5-10 ruling: *"a vocabulary WIDENING owes an explicit justification
#: (L6 cannot tell widening from narrowing)"*).
#:
#: A COLUMN VOCABULARY is a CHECK whose WHOLE expression is `<col> IN
#: (<literals>)`. **The "whole" is what makes this precise and it was
#: measured, not assumed:** keying on any `IN (…)` list that mentions a
#: column conflated six PARTIAL checks with the vocabulary on the same
#: column — `delivery_honesty_ceiling`, `work_orders`' crossing rules,
#: `send_policy`'s two typed-value arms, `spine.cards`' `NOT (base IN
#: …)` guards — and reported five re-statements that never happened.
#: A partial check carries an `OR`, a `NOT` or a second predicate, so
#: requiring the IN-test to close the CHECK excludes every one of them.
_COLUMN_VOCABULARY = re.compile(
    r"CHECK\s*\(\s*(?P<lhs>[a-z_][a-z0-9_]*)\s+IN\s*\(\s*"
    r"(?P<lits>(?:'[^']*'\s*,\s*)*'[^']*'\s*)\)\s*\)", re.IGNORECASE)
#: …and a vocabulary does not have to live in a CHECK. `0010` compiles
#: the intake-overflow channel law into a GENERATED column and `0100`
#: widened it with `SET EXPRESSION`, which is the same act on the same
#: words in a different organ. Keyed on the tested EXPRESSION
#: (`payload->>'source_channel'`) so both shapes land on one history.
_DERIVED_VOCABULARY = re.compile(
    r"(?:GENERATED\s+ALWAYS|SET\s+EXPRESSION)\s+AS\s*\(.*?"
    r"(?P<lhs>[a-z_][a-z0-9_]*\s*->>\s*'[^']*')\s+IN\s*\(\s*"
    r"(?P<lits>(?:'[^']*'\s*,\s*)*'[^']*'\s*)\)",
    re.IGNORECASE | re.DOTALL)
_TABLE_OF = re.compile(
    r"\b(?:CREATE|ALTER)\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
    r"([a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)", re.IGNORECASE)

#: **THE WIDENING SET, PINNED BY NAME AND SHAPE — NOT COUNTED (the
#: doubt-margin pass, F2, 2026-08-21).** Each entry is
#: `(migration, tested expression, the migration that last stated it,
#: the words it added)` — the walk's own output, so a widening cannot be
#: recorded here in words that differ from what the corpus does.
#:
#: **WHY A SET AND NOT A NUMBER.** The old shape was
#: `assertGreaterEqual(len(widenings), 5)`, and a FLOOR is blind in the one
#: direction that matters: a re-statement that RENAMES the tested
#: expression drops out of the walk entirely, and one more lawful widening
#: puts the count straight back. DRIVEN, both halves, 2026-08-21 — quoting
#: `0094`'s `reason` hides its widening and leaves the floor GREEN, because
#: `0103` (`releases.kind` += `notice_templates`) had already landed and
#: raised the true count to six. The floor could not see a widening
#: disappear; this set says which one.
#:
#: **UPDATING IT IS THE POINT, NOT THE COST.** A lawful new widening adds a
#: line here in the same commit that lands it, next to its
#: `ALLOWED_WEAKENINGS` entry naming the added word — which is the whole
#: ceremony the founder's C5-10 ruling asked for.
KNOWN_WIDENINGS = {
    ("0127", "spine.pages.subject_kind", "0121", ("emergency_handoff",)),
    # issue #634: the unanswered appeal's page joins 0127's four subjects.
    ("0142", "spine.pages.subject_kind", "0127", ("appeal_unanswered",)),
    # issue #528: a record request nobody answered, and a flood episode of
    # them, join 0142's five subjects (re-key with the migration).
    ("0147", "spine.pages.subject_kind", "0142",
     ("record_request_flood", "record_request_unanswered")),

    ("0031", "spine.releases.kind", "0005", ("graph",)),
    ("0070", "spine.delivery_projections.state", "0006",
     ("carrier_delivered", "queued", "sending")),
    ("0078", "spine.reports.source_channel", "0004", ("member_sms",)),
    ("0094", "spine.restore_reach_tasks.reason", "0091", ("channel_failed",)),
    ("0100", "spine.intake_overflow.payload->>'source_channel'", "0010",
     ("member_sms",)),
    ("0103", "spine.releases.kind", "0031", ("notice_templates",)),
    # the high-need arm (founder RULED 2026-08-28: "Both, staged") —
    # the gravest class's page subject joins 0120's pair.
    ("0121", "spine.pages.subject_kind", "0120",
     ("restore_reach_high_need",)),
    # the assign forks (founder RULED 2026-08-29, the 4AM council) —
    # the ruled reassignment edge's terminal joins 0007's three states.
    ("0122", "spine.assignment_states.state", "0007",
     ("reassigned",)),
    # AC-10 round 2 (ruling 131, 2026-09-30): the exhausted ambiguous row's
    # last-inch reason joins 0094's three.
    ("0130", "spine.restore_reach_tasks.reason", "0094",
     ("outcome_unknown",)),
    # EX1 (#483): the ~~non-serving~~ end of a dispatch the clock overtook, and
    # the fifth person-grain last-inch reason it opens.
    ("0148", "spine.notices.state", "0003", ("dispatch_expired",)),
    ("0148", "spine.restore_reach_tasks.reason", "0130",
     ("dispatch_expired",)),
}


def _authorization_comments() -> dict[str, str]:
    """version → the comment block that AUTHORIZES its entry.

    The run of `#` lines immediately above a `"NNNN":` key, which is
    where every `ALLOWED_WEAKENINGS` reason has always been written.
    Read from this file rather than kept as a second structure, for the
    same reason `test_every_CITED_probe_name_is_a_LIVE_probe_name`
    reads it: the authorization and the check must not be able to
    disagree.
    """
    blocks: dict[str, str] = {}
    buffer: list[str] = []
    for line in pathlib.Path(__file__).read_text().splitlines():
        stripped = line.lstrip()
        if stripped.startswith("#"):
            buffer.append(stripped)
            continue
        key = re.match(r'"(\d{4})":', stripped)
        if key:
            blocks[key.group(1)] = "\n".join(buffer)
        buffer = []
    return blocks


#: THE MIGRATION LEDGER (issue 990, slice 1). A migration above
#: FROZEN_THROUGH declares its weakening spellings, its vocabulary widenings
#: and its ENABLE ALWAYS TRIGGER / ENABLE ROW LEVEL SECURITY counts in its own
#: db/migrations/NNNN_slug.ledger.toml, so two changes that each carry a
#: migration no longer edit the same lines here. Its `#` lines are its
#: authorization, read as the comment block above a registry key is read.
#: ALLOWED_WEAKENINGS and KNOWN_WIDENINGS take no version after
#: FROZEN_THROUGH. A version up to it may still gain a registry key, as on
#: main, or declare its weakenings and widenings (not its counts) in a
#: ledger, but not in both places; the two base sums count the versions up
#: to FROZEN_THROUGH. Only a reviewer stops a change from raising
#: FROZEN_THROUGH, which returns those versions to the registries, an edit
#: of this file as today. Read only inside test methods:
#: test_rls_probe imports GLOBAL_TABLES, and a bad ledger must not stop it.
FROZEN_THROUGH = "0147"
BASE_ALWAYS_TRIGGERS = 121
BASE_ENABLE_RLS = 71
_LEDGER_KEYS = ("weakenings", "always_triggers", "enable_rls", "widening")
_LEDGER_NAME = re.compile(r"([0-9]{4})_[a-z0-9_]+\.ledger\.toml")
_ALWAYS = re.compile(r"ENABLE\s+ALWAYS\s+TRIGGER", re.IGNORECASE)
_ENABLE_RLS = re.compile(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", re.IGNORECASE)
_NAMED = re.compile(r'named=["\']([^"\']+)["\']')
_THIS = "packages/spine/tests/test_migrations.py"


def _frozen(version: str) -> bool:
    return int(version) <= int(FROZEN_THROUGH)


def _ledger_path(version: str) -> str:
    stem = next((p.stem for p in MIGRATIONS
                 if p.name.split("_")[0] == version), f"{version}_slug")
    return f"db/migrations/{stem}.ledger.toml"


def _ledger_shape(path: str, data: dict) -> list[str]:
    """The refusals of a parsed ledger's keys, types and ranges."""
    out = []
    unknown = sorted(set(data) - set(_LEDGER_KEYS))
    if unknown:
        out.append(f"{path} names keys the ledger does not know: {unknown}; "
                   "the keys are weakenings, always_triggers, enable_rls, widening")
    w = data.get("weakenings", [])
    if type(w) is not list or any(type(s) is not str for s in w):
        out.append(f"{path}: weakenings must be a list of strings, each a "
                   'spelling as L6 prints it, e.g. ["DROP CONSTRAINT"]')
    for key in ("always_triggers", "enable_rls"):
        if key in data and not (type(data[key]) is int and data[key] >= 0):
            out.append(f"{path}: {key} must be a whole number of 0 or more; "
                       f"found {data[key]!r}")
    tables = data.get("widening", [])
    if type(tables) is not list:
        return out + [f"{path}: widening must be an array of tables, each "
                      "headed [[widening]]"]
    for i, t in enumerate(tables, 1):
        at = f"{path} [[widening]] number {i}"
        if type(t) is not dict or set(t) != {"vocabulary", "stated_at", "added"}:
            out.append(f"{at} must hold exactly vocabulary, stated_at and added")
            continue
        added = t["added"]
        if type(t["vocabulary"]) is not str:
            out.append(f"{at}: vocabulary must be a string, as the walk prints it")
        if type(t["stated_at"]) is not str or not re.fullmatch(r"[0-9]{4}", t["stated_at"]):
            out.append(f"{at}: stated_at must be four digits in a string, the "
                       "migration that last stated the vocabulary")
        if type(added) is not list or any(type(a) is not str for a in added):
            out.append(f"{at}: added must be a list of strings")
        elif not added:
            out.append(f"{at}: added must not be empty; a table with no added "
                       "word is no widening")
        elif len(set(added)) != len(added):
            out.append(f"{at}: added names a word twice; name each once")
        elif added != sorted(added):
            out.append(f"{at}: added must be sorted; write {json.dumps(sorted(added))}")
    return out


def _ledgers() -> dict[str, dict]:
    """version → its ledger: {"path", "data", "authorization"}.

    Reads each entry whose name ends .toml or holds "ledger" in any letter
    case, but not a name ending .sql, which is a migration. Each such entry
    it cannot read whole as a ledger, a parse the TOML reader cannot finish
    included, is refused with its file and its cure as one AssertionError,
    so the tests that read the ledgers fail rather than error. Another
    name that is not a lawful migration is refused by the folder test, and
    a ledger left unread declares nothing, so the floor only grows
    stricter."""
    folder = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
    sql_stems = {p.stem for p in MIGRATIONS}
    problems, found = [], {}
    for entry in sorted(folder.iterdir()):
        name, path = entry.name, f"db/migrations/{entry.name}"
        if name.endswith(".sql") or not (
                name.lower().endswith(".toml") or "ledger" in name.lower()):
            continue  # a migration (L3 reads it), or not a ledger's name
        named = _LEDGER_NAME.fullmatch(name)
        if not named:
            problems.append(f"{path} is not a ledger name: a ledger is "
                            "NNNN_slug.ledger.toml in lowercase, the stem of "
                            "its migration; rename it")
            continue
        if entry.is_symlink() or not entry.is_file():
            problems.append(f"{path} is not a regular file: write the ledger "
                            "as a plain file")
            continue
        version, stem = named.group(1), name[:-len(".ledger.toml")]
        try:
            text = entry.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            problems.append(f"{path} cannot be read as UTF-8 text: rewrite "
                            f"it ({type(exc).__name__})")
            continue
        if "'''" in text or '"""' in text:
            problems.append(f"{path} holds a multi-line string delimiter "
                            "(''' or \"\"\"), which can hide # lines inside a "
                            "string: write each value on one line")
        for number, line in enumerate(text.splitlines(), 1):
            if line.strip() and not line.lstrip().startswith("#") and "#" in line:
                problems.append(f"{path} line {number} carries a # after a "
                                "value: put the reason on its own # line, "
                                "where the floor reads it")
        try:
            data = tomllib.loads(text)
        except (ValueError, RecursionError) as exc:  # TOMLDecodeError is a ValueError
            problems.append(f"{path} does not parse as TOML: fix its syntax ({exc})")
            continue
        problems += _ledger_shape(path, data)
        if stem not in sql_stems:
            problems.append(f"{path} has no db/migrations/{stem}.sql: a ledger "
                            "sits beside the migration of its own stem; rename "
                            "it to that stem or delete it")
        if version in MIGRATION_ZERO:
            problems.append(f"{path} is a ledger for migration zero "
                            f"({version}), which is exempt by name: delete it")
        counted = [k for k in ("always_triggers", "enable_rls") if k in data]
        if counted and _frozen(version):
            problems.append(
                f"{path} declares {' and '.join(counted)}, and {version} is "
                "counted only in BASE_ALWAYS_TRIGGERS and BASE_ENABLE_RLS (the "
                f"versions up to FROZEN_THROUGH): delete {' and '.join(counted)} "
                "from it")
        if version in found:
            problems.append(f"{found[version]['path']} and {path} are two "
                            f"ledgers for {version}: a migration has one "
                            "ledger, named for its own stem; when two changes "
                            "took one number, renumber the later one, its "
                            "ledger with it")
            continue
        found[version] = {"path": path, "data": data, "authorization": "\n".join(
            line.lstrip() for line in text.splitlines()
            if line.lstrip().startswith("#"))}
    if problems:
        raise AssertionError("refused ledger file(s):\n" + "\n".join(problems))
    return found


def allowed(version: str, ledgers: dict | None = None) -> list[str]:
    """L6's expected spellings: the ledger's weakenings when it has that
    key, else ALLOWED_WEAKENINGS' entry, else none."""
    ledger = (_ledgers() if ledgers is None else ledgers).get(version)
    if ledger and "weakenings" in ledger["data"]:
        return list(ledger["data"]["weakenings"])
    return ALLOWED_WEAKENINGS.get(version, [])


def expected_widenings(ledgers: dict | None = None) -> set:
    """KNOWN_WIDENINGS and every ledger's [[widening]] tables, in the walk's
    own shape."""
    out = set(KNOWN_WIDENINGS)
    for version, ledger in (_ledgers() if ledgers is None else ledgers).items():
        for t in ledger["data"].get("widening", []):
            out.add((version, t["vocabulary"], t["stated_at"], tuple(t["added"])))
    return out


def authorization(version: str, ledgers: dict | None = None) -> str | None:
    """The text a widening's added words must be named in: the `#` lines of
    a ledger that declares widening, else the comment block above the
    version's ALLOWED_WEAKENINGS key (None when it has none)."""
    ledger = (_ledgers() if ledgers is None else ledgers).get(version)
    if ledger and "widening" in ledger["data"]:
        return ledger["authorization"]
    return _authorization_comments().get(version)


def _cited_by_source(ledgers: dict | None = None) -> dict[str, set]:
    """source → the names its `#` lines cite: this file, then each ledger."""
    out = {_THIS: set()}
    for line in pathlib.Path(__file__).read_text().splitlines():
        if line.lstrip().startswith("#"):
            out[_THIS].update(_NAMED.findall(line))
    for ledger in (_ledgers() if ledgers is None else ledgers).values():
        out[ledger["path"]] = set()
        for line in ledger["authorization"].splitlines():
            out[ledger["path"]].update(_NAMED.findall(line))
    return out


def cited(ledgers: dict | None = None) -> set:
    return set().union(*_cited_by_source(ledgers).values())


def base_anchor_sums() -> tuple[int, int]:
    """(ENABLE ALWAYS TRIGGER, ENABLE ROW LEVEL SECURITY), comments stripped,
    over the versions up to FROZEN_THROUGH."""
    stripped = [strip_comments(p.read_text()) for p in MIGRATIONS
                if _frozen(p.name.split("_")[0])]
    return (sum(len(_ALWAYS.findall(s)) for s in stripped),
            sum(len(_ENABLE_RLS.findall(s)) for s in stripped))


def version_counts(version: str, ledgers: dict | None = None) -> dict | None:
    """The two counts a version above FROZEN_THROUGH must carry, as its
    ledger declares them (0 when the ledger or the key is absent); None at
    or below it, where the base sums count it."""
    if _frozen(version):
        return None
    ledger = (_ledgers() if ledgers is None else ledgers).get(version)
    data = ledger["data"] if ledger else {}
    return {k: data.get(k, 0) for k in ("always_triggers", "enable_rls")}


class TestMigrationCorpus(unittest.TestCase):
    def test_migrations_exist_and_gapless(self):
        self.assertTrue(MIGRATIONS, "db/migrations is empty")
        numbers = [int(p.name.split("_")[0]) for p in MIGRATIONS]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)),
                         f"migration numbering has gaps: {numbers}")

    def test_each_migration_records_itself(self):
        for p in MIGRATIONS:
            text = p.read_text()
            version = p.name.split("_")[0]
            self.assertIn("INSERT INTO spine.schema_migrations", text,
                          f"{p.name}: L3 — no self-record")
            self.assertIn(f"'{version}'", text,
                          f"{p.name}: L3 — records a different version")

    def test_every_CITED_probe_name_is_a_LIVE_probe_name(self):
        """**THE CLASS, CLOSED — after it cost one door three rounds.**

        `ALLOWED_WEAKENINGS`' comments are where a schema weakening is
        AUTHORIZED, and each entry cites the `named=` probes that
        re-witness the law it touches. Three times running, those
        citations named strings that existed nowhere: the 0070 entry,
        then the 0071 entry, then a commit body claiming the 0071 entry
        had been fixed while it sat untouched.

        **The machine-checked surface never carried a phantom.** A green
        `db-apply` already proves every `named=` ARGUMENT appears in real
        error text, because the harness's empty-witness guard exits
        otherwise. Every failure lived in the PROSE ABOUT the probes —
        the one surface with no guard. So this is that guard: a name
        cited in an authorization comment must be a name the harness
        actually passes. Derived from both files, never a list anyone
        maintains — a citation added next year is checked the day it
        lands.

        (The door that found the defect three times suggested exactly
        this, and it is worth more than the three fixes.)
        """
        root = pathlib.Path(__file__).resolve().parents[3]
        harness = (root / "db" / "apply_harness.py").read_text()
        live = set(re.findall(r'named=["\']([^"\']+)["\']', harness))
        self.assertGreater(len(live), 20,
                           "the harness's named= probes were not found, so "
                           "this law is passing over an empty room")
        by_source = _cited_by_source()
        cited = by_source.pop(_THIS)
        self.assertGreater(len(cited), 3,
                           "no citations found — the scan is measuring "
                           "nothing")
        phantom = sorted(cited - live)
        self.assertEqual(
            [], phantom,
            f"{phantom} are cited in an ALLOWED_WEAKENINGS comment as the "
            "re-witness for a schema weakening, and NO probe in "
            "db/apply_harness.py passes that name. A citation is a claim "
            "about the current code: cite the string the probe actually "
            "passes, or the authorization rests on a witness that does "
            "not exist.")
        for path, names in sorted(by_source.items()):
            with self.subTest(ledger=path):
                self.assertEqual(
                    [], sorted(names - live),
                    f"{sorted(names - live)} are cited in {path} as the "
                    "re-witness for a schema change, and NO probe in "
                    "db/apply_harness.py passes that name: cite the string "
                    "the probe actually passes, or the declaration rests on a "
                    "witness that does not exist.")

    def test_counting_tripwire_no_invisible_shapes(self):
        """F-3: a table-creating shape the strict parser cannot classify is a
        refusal, never a silent pass.

        Comments stripped for the same reason L6 strips them, and it is
        the same class-incompleteness the fourth door named: this one
        was left on raw text and a prose comment reading "no CREATE
        TABLE" tripped it — the identical no-lawful-cure trap. A law
        about SQL shapes reads SQL. (The PII laws below deliberately do
        NOT strip: no real person-data may hide in a comment either.)
        """
        for p in MIGRATIONS:
            text = strip_comments(p.read_text())
            raw = len(_ANY_CREATE.findall(text))
            strict = len(_CREATE.findall(text))
            self.assertEqual(
                raw, strict,
                f"{p.name}: {raw - strict} CREATE-TABLE shape(s) the lint "
                "cannot classify (IF NOT EXISTS / quoted / unqualified / "
                "CTAS / UNLOGGED / partition child) — rewrite in the strict "
                "shape or extend the parser deliberately")
            self.assertNotRegex(
                text, _SELECT_INTO,
                f"{p.name}: SELECT ... INTO creates a table invisibly — "
                "forbidden shape")

    def test_no_silent_weakening_after_migration_zero(self):
        """L6: the ENUMERATED weakening spellings cannot land unreviewed.

        NOT a proof that nothing was weakened — see the note above
        `_WEAKENING`. The isolation law's real proof is behavioural and
        lives in db/apply_harness.py.
        """
        ledgers = _ledgers()
        for p in MIGRATIONS:
            version = p.name.split("_")[0]
            if version in MIGRATION_ZERO:
                continue
            # COMMENTS STRIPPED FIRST — by a SCANNER, never a pattern.
            # These files carry 70-line prose headers, and a sentence
            # like "this migration does not DROP TABLE anything" would
            # trip the tripwire with no lawful cure available (the
            # escape hatch asks for a `named=` re-witness in the
            # harness, unwritable for an English sentence). A comment
            # weakens nothing — but the regex that first did this could
            # not tell a comment from a `--` inside a STRING LITERAL,
            # and hid a real `DROP NOT NULL` on the same line. See
            # sqltext.strip_comments.
            sql = strip_comments(p.read_text())
            found = [" ".join(m.split()).upper()
                     for m in _WEAKENING.findall(sql)]
            expected = [" ".join(a.split()).upper()
                        for a in allowed(version, ledgers)]
            if not _frozen(version):
                self.assertEqual(
                    found, expected,
                    f"{p.name}: L6 — weakening shape(s) not declared in "
                    f"{_ledger_path(version)}: {found} vs {expected}. Declare "
                    "them there as weakenings, with # lines giving the reason "
                    "each is a reviewed law change, and re-witness the law it "
                    "weakens in db/apply_harness.py with a named= probe, or "
                    "do not land it.")
                continue
            self.assertEqual(
                found, expected,
                f"{p.name}: L6 — weakening shape(s) not enumerated in "
                f"ALLOWED_WEAKENINGS: {found} vs {expected}. Under v1.20 a "
                "weakening is a campaign P0 unless it is a REVIEWED law "
                "change: add it here with its reason, and re-witness the "
                "law it weakens in db/apply_harness.py with a named= "
                "probe, or do not land it.")

    def test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING(self):
        """**THE FOUNDER'S C5-10 RULING, HALF ONE:** *"`ENABLE REPLICA
        TRIGGER` joins the enumerated weakening list."*

        C4-4 measured the harm and then measured that NOTHING SAW IT.
        `ALTER TABLE … ENABLE REPLICA TRIGGER` re-aims a trigger at
        `session_replication_role = replica` — the setting a superuser
        needing NO DDL flips to walk straight through the insert-only
        guards on the sealed chain, the Merkle leaves and the TSA
        anchors. It was invisible to L6 (no enumerated spelling) AND,
        before C4-4, to every behavioural witness. The behaviour is
        closed; this is the spelling, and it is his call because the
        cost of a spelling is false positives.

        **THE TWO ANCHORS ARE THE WHOLE DIFFICULTY.** `ENABLE ALWAYS
        TRIGGER` is the STRENGTHENING this corpus uses 67 times — it is
        what makes a guard survive `replica` — and `ENABLE ROW LEVEL
        SECURITY` is what L2 REQUIRES on every non-global table, 56
        times. A pattern loose enough to catch the weakening and sloppy
        enough to catch either of those would redden the entire corpus
        and be "cured" by deleting the law.

        **THE ANCHOR NUMBER WAS 59 AND WAS WRONG UNDER EVERY READING —
        RE-MEASURED (the doubt-margin pass, F4, 2026-08-21).** A bare
        number in prose rots the day a migration lands, and nothing here
        recomputed it, so the METHOD is now stated with it and the two
        legs below TAKE the measurement instead of trusting the
        sentence. **RE-MEASURED 2026-08-25 (D-124): 0112 added the
        appeal guard's two ALWAYS triggers — a deliberate, thrice-doored
        act — and this anchor REDDED at the landing gate exactly as
        designed; every number below is that day's re-measure.** (0109
        had also added one COMMENT mention after the 2026-08-21 measure,
        so the raw reading was stale-by-one before this arc.)
        **The reading that governs is L6's own:** comments
        stripped by `sqltext.strip_comments` — the scanner
        `test_no_silent_weakening_after_migration_zero` runs before
        `_WEAKENING` ever sees a file — then matched over all 112
        migrations: **62**. The other two readings, so the next reader
        knows which one they are holding: RAW TEXT, comments included,
        is **69** (the seven extra are prose inside the migrations' own
        comment headers, describing the shape rather than performing
        it); and the LIVE CATALOG after a scratch apply of the whole
        corpus —
        `SELECT count(*) FROM pg_trigger t JOIN pg_class c ON
        c.oid = t.tgrelid JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE NOT t.tgisinternal AND n.nspname = 'spine' AND
        t.tgenabled = 'A'` — is **57** (0112's two join; the arc's
        second door verified both `tgenabled='A'` on the live catalog).

        **THE THREE RECONCILE EXACTLY, which is how you know none of
        them is a guess.** Of the 62, **58** are literal
        `ALTER TABLE … ENABLE ALWAYS TRIGGER <name>` statements naming
        **57 distinct (table, trigger) pairs** —
        `spine.delivery_projections.delivery_moves_are_lawful` is stated
        twice — and the remaining **4** sit inside
        `EXECUTE format('ALTER TABLE … ENABLE ALWAYS TRIGGER %I', …)`
        loops (0034, 0035, 0046, 0047) that re-enable whatever the
        catalog query in front of them returns. 57 distinct pairs, 57
        ALWAYS triggers live, and no spine trigger in any other state.
        ~~55~~ **56** for `ENABLE ROW LEVEL SECURITY` is the same under
        both text readings (~~51 spine tables carry RLS live, of 65~~ —
        **52 of 66 on 2026-09-15**, and 52 FORCE, so the two still
        reconcile). The one that moved is 0124's `spine.ai_prose`, the
        shreddable home for a model's paraphrase; it ENABLEs and FORCEs
        like every person-bearing sibling. **The ALWAYS-trigger anchors
        did NOT move.** 0124
        adds a table that is deliberately OUTSIDE 0007 R4's
        immutable-at-rest class, because prose in a row that forbids
        UPDATE is prose a member can never erase.

        **RE-MEASURED 2026-09-28 (PR48):** the 126-migration corpus has
        67 comment-stripped ALWAYS occurrences, 74 raw, 63 literal
        statements naming 62 distinct pairs, and the same four dynamic
        loop spellings. 0126 adds five literal statements and five pairs.
        A real scratch apply measured 62 noninternal spine ALWAYS triggers;
        the RLS catalogue remains 52 ENABLE and 52 FORCE among 66 spine
        tables. The RLS source anchor remains 56 under both readings.
        The dated 2026-08-25 and 2026-09-15 measurements above are history;
        this paragraph and the assertions below describe the current corpus.

        **RE-MEASURED 2026-09-29 (PR83 / Cut-B):** at ccd25e881783,
        127 migrations contain 103 comment-stripped ALWAYS occurrences,
        110 raw, 99 literal statements naming 98 distinct pairs, and the
        same four dynamic RI-hardening spellings. 0127 adds 36 literal
        statements/pairs and seven ENABLE/FORCE RLS statements. ENABLE RLS
        is 63 stripped/raw; FORCE RLS is 63 stripped and 65 raw.
        The four dynamic spellings are not four catalogue triggers: they
        iterate internal RI triggers, excluded by the live query above.
        The repeated literal pair remains delivery_projections /
        delivery_moves_are_lawful. Of 63 source RLS tables, two are in
        intake_meta and two spine tables were retired (assignments in0049,
        deliveries in0070), leaving 59 live spine RLS tables.
        The recorded three-selector Cut-B run on PostgreSQL18.6 printed
        98 noninternal spine ALWAYS triggers and 59 ENABLE/59 FORCE among
        74 ordinary spine tables. It ended two PASS / one ERROR: later
        receipt recovery hit an ambiguous a.tenant_id in eh_episode_guard.
        That error remains; this census is not a successful suite verdict.
        Count agreement is not a live pair-set or internal-trigger audit.
        The intact PR48 paragraph and older numbers above are dated
        history; these measurements govern the current numeric anchors.

        **Re-measured 2026-09-29 (PR-114, door 4655's A2):** the current
        stripped ALWAYS anchor is 104 after 0127's `zz_eh_episode_mirrors`;
        the 103 above is the PR83 figure, now history. ENABLE RLS stays 63.
        The PR83 paragraph's other counts were not re-measured here.

        **Re-measured 2026-09-30 (maker 4718, the ride-back ask, 0128):**
        128 migrations carry 106 comment-stripped ALWAYS occurrences and 64
        ENABLE RLS. 0128 adds two literal ALWAYS statements naming two
        pairs (`spine.ride_back_asks`: `ride_back_ask_moves`, the row
        trigger, and `ride_back_asks_no_truncate`, the statement trigger,
        both on the table's OWN function) and one ENABLE/FORCE RLS table.
        104 and 63 above are history; the other counts were not
        re-measured here.

        **Re-measured 2026-10-12 (maker 5081, HARDENER-1, 0129):** 129
        migrations carry 107 comment-stripped ALWAYS occurrences and 64
        ENABLE RLS. 0129 alone gives 1 and 0: it adds no trigger and no
        table, only a FIFTH dynamic RI-hardening spelling (0034, 0035,
        0046, 0047, 0129), the replaced body of `spine.harden_graph_ri()`.
        106 above is history; the other counts were not re-measured here.

        **Re-measured 2026-10-12 (maker 5021, AC-10 round 2, 0130):** 129
        migrations carry 107 comment-stripped ALWAYS occurrences and 64
        ENABLE RLS. 0130 adds one literal ALWAYS statement naming one pair
        (`spine.delivery_projections`: `delivery_resend_is_once_and_live`,
        the resend's own row trigger) and no RLS table. 106 above is
        history; the other counts were not re-measured here.

        **Re-measured 2026-10-12 (maker 5021, AC-10 round 3, 0130):** 129
        migrations carry 109 comment-stripped ALWAYS occurrences and 64
        ENABLE RLS. Round 3 adds two literal ALWAYS statements naming two
        pairs on `spine.event_staging` (`resend_seal_immutable`, the row
        trigger, and `resend_seal_no_truncate`, the statement trigger, both
        on the one function `a_resend_seal_is_kept`). 107 above is history;
        the other counts were not re-measured here.

        **Re-measured 2026-10-13 (maker 5021, AC-10 round 6, re-keyed
        0130):** main at `659efeedd` carries 129 migrations, 107 ALWAYS and
        64 ENABLE RLS (HARDENER-1's 0129 among them); with this unit
        merged, 130 migrations carry 110 comment-stripped ALWAYS
        occurrences and 64 ENABLE RLS — 0130 alone gives 3 and 0. The
        two paragraphs above measured this branch's corpus before the
        re-key; 109 above is history.

        **Re-measured 2026-10-12 (maker 5100, STAGING-1, 0131
        provisional):** 129 migrations carry 108 comment-stripped ALWAYS
        occurrences and 64 ENABLE RLS. 0131 adds two literal ALWAYS
        statements naming two pairs on `spine.event_staging`
        (`staging_rows_are_kept`, the row trigger, and
        `staging_never_truncated`, the statement trigger, both on the one
        function `a_staged_event_is_kept`) and no RLS table. 106 above is
        history; the other counts were not re-measured here.

        **Re-measured 2026-10-13 (maker 5100, STAGING-1 round 5, re-keyed
        0131):** over the merged corpus this unit lands into — 131
        migrations: `main` at `659efeedd` (HARDENER-1's 0129) plus AC-10's
        0130 plus 0131 — 112 comment-stripped ALWAYS occurrences (110 in
        the first 130, 2 in 0131) and 64 ENABLE RLS. On this branch alone
        (based on `a2eed0dfb`) 0129 and 0130 are absent, so the count is
        108 and this assertion, like L3, is red by construction; it is green
        merged after both.

        **Re-measured 2026-10-25 (maker 6622, PG-1, provisional number):**
        main at `7d9185ac` carries 132 migrations, 112 comment-stripped
        ALWAYS occurrences and 64 ENABLE RLS; with this unit, 133
        migrations carry 113 and 66. PG-1's migration alone gives
        1 and 2: one ALWAYS statement naming
        the roster's insert-only trigger (`oncall_roster_insert_only`), and
        two RLS tables (`spine.oncall_roster`, `spine.page_delivery_attempts`).
        F-B1 provisional0135 adds one hardener ALTER spelling:114, still66
        RLS statements; no actual table/trigger is added by this replacement.
        PG-2's planned provisional0136 adds one ALWAYS trigger and two RLS
        tables: the manual record is insert-only; escalation and manual
        records are tenant scoped; those inputs carry 115 and 68.
        REG-1, planned provisional0137, adds its enclosure ALWAYS trigger
        and operator_roles RLS table; planned 0138 only replaces the zone
        CHECK. The full 138-file union therefore carries 116 and 69.
        #634's 0142 makes it 118 and 70; #651's 0143, the keeper of an
        appeal act's moment, 119 and 70; #528's anyone_can_ask_a_named_human,
        the record request's two guards and its table, 121 and 71.

        **SPLIT 2026-11-26 (issue 990, the migration ledger):** the two
        anchors now count only the versions up to FROZEN_THROUGH, against
        BASE_ALWAYS_TRIGGERS and BASE_ENABLE_RLS, which hold the 121 and 71
        above. A migration after it declares its own counts as
        always_triggers and enable_rls in its db/migrations/<stem>.ledger.toml
        (0 when absent), and each is compared with that file alone, so two
        changes that each add one no longer edit the same number here.
        """
        # THE ANCHOR NUMBERS, MEASURED — not trusted. This is what makes
        # the docstring above recomputable: it REDs the day either anchor
        # moves, which is the day the sentence would otherwise start
        # lying, and the cure is to re-read the number here.
        # Re-measured 2026-09-29 (maker 4653 / 0127 cancel mirror): 104 =
        # the docstring's PR83 103 (now history) plus one ALWAYS for
        # zz_eh_episode_mirrors. ENABLE RLS stays 63.
        # Re-measured 2026-09-30 (maker 4718, 0128): 106 = 104 plus the
        # ride-back ask's two triggers; ENABLE RLS 64 = 63 plus
        # spine.ride_back_asks.
        # Re-measured 2026-10-12 (maker 5081, 0129): 107 = 106 plus the
        # replaced hardener's one dynamic loop spelling; ENABLE RLS stays 64.
        # Re-measured 2026-10-12 (maker 5021, 0130): 107 = 106 plus the
        # resend's trigger; ENABLE RLS stays 64.
        # Re-measured 2026-10-12 (maker 5021, 0130 round 3): 109 = 107 plus
        # the staged seal's two guards; ENABLE RLS stays 64.
        # Re-measured 2026-10-13 (maker 5021, round 6, re-keyed 0130): 110
        # = main's 107 at `659efeedd` plus 0130's three, over the merged
        # corpus; ENABLE RLS stays 64. On this branch alone (no 0129) the
        # count is 109, and the gapless test refuses the missing number:
        # the branch is shaped for the merge, not to stand alone.
        # Re-measured 2026-10-12 (maker 5100, 0131 provisional): 108 = 106
        # plus the kept staging's two triggers; ENABLE RLS stays 64.
        # Re-measured 2026-10-13 (maker 5100, round 5, re-keyed 0131): 112 =
        # main's 107 (with HARDENER-1) + AC-10's 3 + this unit's 2, over the
        # merged corpus; ENABLE RLS stays 64.
        # Re-measured 2026-10-25 (maker 6622, PG-1): 113 = 112 plus the
        # roster's insert-only trigger; ENABLE RLS 66 = 64 plus PG-1's two.
        # F-B1 provisional0135 adds one dynamic hardener ALTER spelling.
        # PG-2, planned provisional0136, adds one ALWAYS trigger and two
        # RLS tables: 115 ALWAYS and 68 RLS before REG-1. Planned 0137
        # adds one enclosure ALWAYS trigger and one RLS table; planned 0138
        # adds neither. Union: 113 + 1 + 1 + 1 = 116; 66 + 0 + 2 + 1 = 69.
        # Re-measured 2026-11-22 (issue #634, 0142): 118 = 116 plus the
        # appeal clock's two ENABLE ALWAYS guards (its row trigger and its
        # truncate trigger); ENABLE RLS 70 = 69 plus spine.appeal_clocks.
        # Re-measured 2026-11-25 (issue #651, 0143): 119 = 118 plus the
        # keeper of an appeal act's moment, one ALWAYS row trigger; ENABLE
        # RLS stays 70.
        # Re-measured 2026-11-25 (issue #528, anyone_can_ask_a_named_human):
        # 121 = 119 plus the record request's two ENABLE ALWAYS guards (its
        # row trigger and its truncate trigger); ENABLE RLS 71 = 70 plus
        # spine.record_requests.
        always, rls = base_anchor_sums()
        self.assertEqual(
            always, BASE_ALWAYS_TRIGGERS,
            "the ENABLE ALWAYS TRIGGER anchor moved. Re-measure it here AND "
            "in the docstring above (and in `_WEAKENING`'s note) — a count "
            "that lives only in prose is one nobody recomputes")
        self.assertEqual(
            rls, BASE_ENABLE_RLS,
            "the ENABLE ROW LEVEL SECURITY anchor moved — same rule, same "
            "two places")
        ledgers = _ledgers()
        for p in MIGRATIONS:
            declared = version_counts(p.name.split("_")[0], ledgers)
            if declared is None:
                continue
            sql = strip_comments(p.read_text())
            for key, rx, spelling in (
                    ("always_triggers", _ALWAYS, "ENABLE ALWAYS TRIGGER"),
                    ("enable_rls", _ENABLE_RLS, "ENABLE ROW LEVEL SECURITY")):
                found = len(rx.findall(sql))
                with self.subTest(migration=p.name, key=key):
                    self.assertEqual(
                        found, declared[key],
                        f"{p.name} carries {found} {spelling}; declare {key} "
                        f"= {found} in {_ledger_path(p.name.split('_')[0])}")

        weakening = ("ALTER TABLE spine.events "
                     "ENABLE REPLICA TRIGGER events_insert_only;")
        self.assertTrue(
            _WEAKENING.findall(weakening),
            "ENABLE REPLICA TRIGGER is not an enumerated spelling, so a "
            "migration re-aiming an ENABLE ALWAYS guard at replica mode "
            "lands with no ALLOWED_WEAKENINGS entry and no review — and "
            "the sealed chain becomes rewritable by a superuser who "
            "needs no DDL at all")
        for strengthening in (
                "ALTER TABLE spine.events "
                "ENABLE ALWAYS TRIGGER events_insert_only;",
                "ALTER TABLE spine.reports ENABLE ROW LEVEL SECURITY;"):
            with self.subTest(sql=strengthening):
                self.assertEqual(
                    [], _WEAKENING.findall(strengthening),
                    "the new spelling flags a STRENGTHENING this corpus "
                    "relies on — L6 would redden every migration and the "
                    "cheapest cure would be deleting the law")

    def test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED(self):
        """**THE FOUNDER'S C5-10 RULING, HALF TWO:** *"a vocabulary
        WIDENING owes an explicit justification (L6 cannot tell
        widening from narrowing)."*

        **WHY IT CANNOT BE A SPELLING.** A widening and a narrowing are
        the SAME statements — `DROP CONSTRAINT` then `ADD CONSTRAINT`,
        or `SET EXPRESSION` — and both are already enumerated, so both
        already owe an `ALLOWED_WEAKENINGS` entry. What the entry did
        not have to do was SAY WHICH WAY the vocabulary moved. That is
        the gap his ruling closes, and it is a rule about what a
        CHECK-touching migration DECLARES, not a new regex over SQL.

        **THE DIFF IS COMPUTED FROM THE CORPUS, so the declaration is
        CHECKED and not merely present** — the defect class this file
        already cured once, when three authorization comments in a row
        cited `named=` probes that existed nowhere. A comment is prose
        about the code; prose with no referee is where every one of
        those lived.

        **THE RECORD IS `KNOWN_WIDENINGS` ABOVE, AND IT IS RE-MEASURED
        HERE RATHER THAN COUNTED (the doubt-margin pass, F2/F5,
        2026-08-21).** The corpus carries SEVEN re-statements, every one a
        pure widening, none a narrowing — `0031` (`releases.kind` +=
        graph), `0070` (`delivery_projections.state` += queued/sending/
        carrier_delivered), `0078` (`reports.source_channel` +=
        member_sms), `0094` (`restore_reach_tasks.reason` +=
        channel_failed), `0100` (`intake_overflow`'s GENERATED
        expression += member_sms), `0103` (`releases.kind` +=
        notice_templates), `0121` (`pages.subject_kind` +=
        restore_reach_high_need, his "Both, staged" ruling).
        **Every one of the seven already names its
        added words in its own entry**, so this rule ratifies the
        practice the authors were already keeping and needs no
        retroactive entry and papers over nothing. `0100` is worth
        naming precisely: it is NOT a CHECK — it is a generated
        column's expression — and it is a vocabulary widening all the
        same, so the walk keys on the tested EXPRESSION rather than on
        the shape that carries it.

        **THE OLD EXPECTATION SAID "FIVE" AND NAMED THE FIRST HOP ONLY
        (F5).** `spine.releases.kind` has been widened TWICE, and the
        record stopped at the first: `0005` states it
        (taxonomy/ontology/verification — `a16f441`, "G-5 slice 5: the
        release tables"), `0031` adds `graph` (`9834141`, "G-16 piece 1 ·
        the graph release"), `0103` adds `notice_templates` (`4bb3593`,
        "THE MACHINE PICKS HIS SENTENCE AND FILLS IT FROM THE RECORD",
        D-086 piece 1). Both hops are now in `KNOWN_WIDENINGS`, keyed by
        the migration that made them, which is why a set cannot go stale
        the way a sentence with a number in it did.

        **THE RESIDUAL, NAMED.** The declaration is checked by
        whole-word presence, so a comment that happens to contain the
        added word for an unrelated reason satisfies it. That is a real
        weakness and it is bounded: it can only be reached by short,
        common words, and it still forces the author to write the word
        into the authorization. What it CANNOT do is let a widening
        land with an entry that says nothing about it. Both halves of
        that were DRIVEN, not predicted.

        A re-statement that RENAMES the tested expression — quoting the
        column, say — leaves the walk's key entirely. **Measured rather
        than assumed:** quoting `0094`'s `reason` really does make its
        widening vanish from the walk.

        **AND THE OLD CONTROL DID NOT CATCH IT — RE-GRADED (F2,
        2026-08-21).** That control was `assertGreaterEqual(
        len(widenings), 5)`, and the paragraph here claimed it caught the
        rename "because the corpus's five known widenings drop to four".
        That was true the day it was written and false the day `0103`
        landed: with six standing, a rename drops the count to five and
        the floor stays GREEN. DRIVEN both ways on a scratch copy of the
        corpus — the rename alone passes the old floor and REDs the set;
        a fake sixth widening REDs the set and the floor never moved. A
        count cannot say WHICH widening it is looking at, so the walk's
        output is now compared against `KNOWN_WIDENINGS` whole. The hole
        in the WALK is unchanged and still bounded — an already-renamed
        future widening is invisible to both — but a standing one can no
        longer be made to disappear quietly.
        """
        history, widenings = {}, []
        for p in MIGRATIONS:
            version = p.name.split("_")[0]
            for stmt in strip_comments(p.read_text()).split(";"):
                table = _TABLE_OF.search(stmt)
                if not table:
                    continue
                for rx in (_COLUMN_VOCABULARY, _DERIVED_VOCABULARY):
                    for m in rx.finditer(stmt):
                        key = (table.group(1).lower(),
                               re.sub(r"\s+", "", m.group("lhs").lower()))
                        words = frozenset(
                            re.findall(r"'([^']*)'", m.group("lits")))
                        was = history.get(key)
                        if was and words - was[1]:
                            widenings.append(
                                (version, key, was[0], sorted(words - was[1])))
                        history[key] = (version, words)
        # THE EMPTY-EXTRACTION CONTROL, both halves: a walk that parsed
        # nothing would report no widening and print the same word as a
        # clean corpus.
        self.assertGreater(len(history), 20,
                           "no column vocabulary was extracted from the "
                           "migrations, so this law is passing over an "
                           "empty room")
        ledgers = _ledgers()
        walked = {(v, ".".join(k), was, tuple(added))
                  for v, k, was, added in widenings}
        expected = expected_widenings(ledgers)
        moved = sorted({_ledger_path(t[0]) for t in walked ^ expected
                        if not _frozen(t[0])})
        if moved:
            self.assertEqual(
                walked, expected,
                f"the widening SET moved at {', '.join(moved)}: declare each "
                "widening of a migration after FROZEN_THROUGH there as a "
                "[[widening]] table (vocabulary, stated_at, added) exactly as "
                "this walk prints it, or find the one that VANISHED: a "
                "re-statement that renames the tested expression leaves this "
                "walk's key entirely and takes its widening with it.")
        self.assertEqual(
            walked,
            expected,
            "the widening SET moved. Add the new widening to "
            "KNOWN_WIDENINGS with the words it adds — in the same commit "
            "that lands it, beside its ALLOWED_WEAKENINGS entry — or find "
            "the one that VANISHED: a re-statement that renames the tested "
            "expression (quoting the column, say) leaves this walk's key "
            "entirely and takes its widening with it.")
        for version, key, before, added in widenings:
            entry = authorization(version, ledgers) or ""
            missing = [w for w in added
                       if not re.search(rf"\b{re.escape(w)}\b", entry)]
            ledger = ledgers.get(version)
            with self.subTest(migration=version, vocabulary=".".join(key)):
                if ledger and "widening" in ledger["data"]:
                    self.assertEqual(
                        [], missing,
                        f"{version} widens {'.'.join(key)} (stated at "
                        f"{before}) with {missing}, and {ledger['path']} does "
                        f"not name {'them' if len(missing) > 1 else 'it'} on a "
                        "# line. L6 cannot tell a widening from a narrowing, so "
                        "the ledger's # lines are the only place that can say "
                        "which way the vocabulary moved: name the added "
                        "word(s) there with the reason they are lawful, or do "
                        "not land the widening.")
                    continue
                self.assertEqual(
                    [], missing,
                    f"{version} widens {'.'.join(key)} (stated at "
                    f"{before}) with {missing}, and its "
                    "ALLOWED_WEAKENINGS entry does not name "
                    f"{'them' if len(missing) > 1 else 'it'}. L6 cannot "
                    "tell a widening from a narrowing — both wear the "
                    "same statements — so the entry is the only place "
                    "that can say which way the vocabulary moved. Name "
                    "the added word(s) there with the reason they are "
                    "lawful, or do not land the widening.")

    def test_each_LEDGER_FILE_is_read_whole_or_refused(self):
        """Issue 990: a ledger that does not parse, names an unknown key,
        holds a wrong type, hides text in a multi-line string or after a
        value, has no migration of its stem, shares a version, or counts a
        version the base sums already count is refused here by name."""
        self.assertIsInstance(_ledgers(), dict)

    def test_the_REGISTRIES_take_nothing_after_FROZEN_THROUGH(self):
        """Issue 990: a version after FROZEN_THROUGH declares in its ledger
        file, and a version declares each thing in one place."""
        ledgers, refused = _ledgers(), []
        for v in sorted(ALLOWED_WEAKENINGS):
            if not _frozen(v):
                refused.append(
                    f"ALLOWED_WEAKENINGS holds {v}, above FROZEN_THROUGH: the "
                    "registry is frozen; declare its weakenings in "
                    f"{_ledger_path(v)} instead")
            if v in ledgers and "weakenings" in ledgers[v]["data"]:
                refused.append(
                    f"{v} is declared twice: ALLOWED_WEAKENINGS holds it and "
                    f"{ledgers[v]['path']} has weakenings; keep the ledger "
                    "file and delete the ALLOWED_WEAKENINGS key")
        for v in sorted({t[0] for t in KNOWN_WIDENINGS}):
            if not _frozen(v):
                refused.append(
                    f"KNOWN_WIDENINGS holds a widening at {v}, above "
                    "FROZEN_THROUGH: the registry is frozen; declare it as a "
                    f"[[widening]] table in {_ledger_path(v)} instead")
            if v in ledgers and "widening" in ledgers[v]["data"]:
                refused.append(
                    f"{v} is declared twice: KNOWN_WIDENINGS holds a widening "
                    f"at it and {ledgers[v]['path']} has widening; keep the "
                    "ledger file and delete the KNOWN_WIDENINGS tuple")
        if refused:
            self.fail("\n".join(refused))

    def test_db_migrations_holds_only_MIGRATIONS_and_LEDGERS(self):
        """Issue 990 (B8b): an entry the floor would not read is refused, not
        passed over: a directory, a symbolic link, another extension, other
        letter case."""
        folder = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
        stray = []
        for entry in sorted(folder.iterdir()):
            if entry.is_symlink():
                kind = "a symbolic link"
            elif entry.is_dir():
                kind = "a directory"
            elif not entry.is_file():
                kind = "not a regular file"
            elif not re.fullmatch(r"[0-9]{4}_[a-z0-9_]+\.(?:sql|ledger\.toml)",
                                  entry.name):
                kind = "a file of another name"
            else:
                continue
            stray.append(
                f"db/migrations/{entry.name} is {kind}. db/migrations holds "
                "only regular files named NNNN_slug.sql or "
                "NNNN_slug.ledger.toml, in lowercase. This test reads the "
                "folder on disk, so a file git does not track (a .DS_Store, "
                "say) is red on this machine while CI, which checks out "
                "tracked files only, stays green: if git does not track it, "
                "delete it; if it does, rename it or remove it in its own "
                "change")
        if stray:
            self.fail("\n".join(stray))

    def test_rls_law_every_table(self):
        for p in MIGRATIONS:
            text = strip_comments(p.read_text())
            for m in _CREATE.finditer(text):
                name, body = m.group("name"), m.group("body")
                if name in GLOBAL_TABLES:
                    continue
                self.assertIn("tenant_id", body,
                              f"{p.name}: L1 — {name} lacks tenant_id and is "
                              "not an enumerated global")
                self.assertRegex(
                    text, rf"ALTER TABLE {re.escape(name)} ENABLE ROW LEVEL SECURITY",
                    f"{p.name}: L2 — {name} lacks ENABLE RLS")
                self.assertRegex(
                    text, rf"ALTER TABLE {re.escape(name)} FORCE ROW LEVEL SECURITY",
                    f"{p.name}: L2 — {name} lacks FORCE RLS (never a retrofit, "
                    "never owner-exempt)")
                self.assertRegex(
                    text, rf"CREATE POLICY \w+ ON {re.escape(name)}",
                    f"{p.name}: L2 — {name} has no policy")

    def test_tuple_checks_match_the_model(self):
        """H-5's law at the schema boundary: the effective CHECK lists must
        equal the statespec enums byte-for-byte. A later migration may
        restate a named CHECK; the latest restatement is the effective law."""
        from packages.spine.statespec.model import (
            REOPENABLE, Aud, Base, Notice, Overlay, Protect, Resolve)
        sql = next(p for p in MIGRATIONS if p.name.startswith("0003")).read_text()

        def check_list(column: str) -> set[str]:
            m = re.search(
                rf"CHECK \({column} IN \(\s*([^)]+)\)\)", sql, re.DOTALL)
            self.assertIsNotNone(m, f"no CHECK list found for {column}")
            return set(re.findall(r"'([a-z_]+)'", m.group(1)))

        self.assertEqual(check_list("base"), {b.value for b in Base})
        self.assertEqual(check_list("resolve"), {r.value for r in Resolve})
        self.assertEqual(check_list("protect"), {p.value for p in Protect})
        self.assertEqual(check_list("overlay"), {o.value for o in Overlay})
        self.assertEqual(check_list("prior_terminal"),
                         {b.value for b in REOPENABLE})
        self.assertEqual(check_list("status"), {a.value for a in Aud})
        # 0148 (EX1) widens the named notices CHECK. Resolve its latest complete
        # restatement rather than comparing the current model to 0003's
        # superseded definition or merely unioning the new word in a test.
        state_check = check_list("state")
        restatement = re.compile(
            r"ALTER\s+TABLE\s+spine\.notices\s+ADD\s+CONSTRAINT\s+"
            r"notices_state_check\s+CHECK\s*\(\s*state\s+IN\s*\("
            r"\s*([^)]+)\)\s*\)", re.IGNORECASE | re.DOTALL)
        for migration in MIGRATIONS:
            match = restatement.search(strip_comments(migration.read_text()))
            if match:
                state_check = set(re.findall(r"'([a-z_]+)'", match.group(1)))
        self.assertEqual(state_check, {n.value for n in Notice})

        # G5S3-5: the invariant expressions' embedded sets must also track
        # the model (TERMINALS in I2's base list; OVERLAY_LIVE in its overlay
        # list) — hand-verified once is free to drift silently; this is not.
        from packages.spine.statespec.model import OVERLAY_LIVE, TERMINALS
        i2 = re.search(
            r"CONSTRAINT overlay_blocks_terminals CHECK(.*?)CONSTRAINT ",
            sql, re.DOTALL)
        self.assertIsNotNone(i2)
        base_list, overlay_list = re.findall(r"IN \(([^)]+)\)", i2.group(1))
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", base_list)),
                         {b.value for b in TERMINALS})
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", overlay_list)),
                         {o.value for o in OVERLAY_LIVE})

    def test_fictional_only_seeds(self):
        email = re.compile(r"[\w.+-]+@([\w-]+\.[\w.-]+)")
        # separator-mandatory so UUID digit runs can never false-match:
        phone = re.compile(r"\b(\d{3})[- .](\d{3})[- .](\d{4})\b")
        for p in MIGRATIONS:
            text = p.read_text()
            for dom in email.findall(text):
                self.assertEqual(dom.lower(), "example.edu",
                                 f"{p.name}: L4 — non-fictional email domain {dom}")
            for _area, exch, last4 in phone.findall(text):
                self.assertTrue(
                    exch == "555" and last4.startswith("01"),
                    f"{p.name}: L5 — phone outside the 555-01xx register")


class TestScratchReadinessWait(unittest.TestCase):
    """`wait_for_spine` in db/apply_harness.py, the wait before the first
    migration, driven against a stand-in of the image's start-up. Each
    attempt meets one state: no server; the entrypoint's temporary server
    (socket only, `spine` absent, then present); the server that stays
    (socket and TCP). Starts no container; the pause is a stand-in."""

    def _drive(self, states):
        from db import apply_harness
        tick = [0]
        calls = []

        def server():
            return states[min(tick[0], len(states) - 1)]

        def runner(*args, check=True, timeout=60):
            args = list(args)
            self.assertEqual(args[:2], ["docker", "exec"])
            self.assertIn(apply_harness.CONTAINER, args)
            self.assertIn("psql", args)
            self.assertEqual(args[args.index("-d") + 1], "spine")
            host = args[args.index("-h") + 1] if "-h" in args else None
            tcp = host is not None and not host.startswith("/")
            state = server()
            if tcp:
                ok = state == "real"
            else:
                ok = state in ("temp", "real")
            calls.append((tick[0], state, tcp, ok))
            return subprocess.CompletedProcess(args, 0 if ok else 2)

        def pause(_seconds):
            tick[0] += 1

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ready = apply_harness.wait_for_spine(runner=runner, pause=pause)
        return ready, tick[0], calls, out.getvalue()

    def test_temporary_server_alone_never_ends_the_wait(self):
        states = ([None] * 3 + ["temp-nodb"] * 2 + ["temp"] * 4
                  + [None] * 2 + ["real"])
        ready, tick, calls, out = self._drive(states)
        self.assertTrue(ready)
        self.assertEqual(tick, states.index("real"))
        self.assertTrue(any(s == "temp" and not tcp and ok
                            for _, s, tcp, ok in calls),
                        "the stand-in never let the temporary server answer "
                        "the socket query, so this drove nothing")
        self.assertEqual(out, "")

    def test_no_temporary_server_ends_at_the_first_answer(self):
        ready, tick, _, _ = self._drive([None, None, "real"])
        self.assertTrue(ready)
        self.assertEqual(tick, 2)

    def test_temporary_server_forever_ends_with_the_failure_line(self):
        ready, tick, _, out = self._drive(["temp"])
        self.assertFalse(ready)
        self.assertEqual(tick, 90)
        self.assertEqual(
            out, "db-apply: ✗ the scratch `spine` database never answered\n")

    def test_no_server_ever_ends_with_the_failure_line(self):
        ready, tick, _, out = self._drive([None])
        self.assertFalse(ready)
        self.assertEqual(tick, 90)
        self.assertEqual(
            out, "db-apply: ✗ the scratch `spine` database never answered\n")


#: ISSUE 990's WITNESSES. Each case copies this module, the corpus and the
#: harness into a temporary tree, plants one fault there and runs
#: TestMigrationCorpus over that tree in a child process. The planted
#: version is the copied corpus's highest plus one; every other version is
#: read from this module's own registries, never written down.
_WITNESS_MODULE = "packages/spine/tests/test_migrations.py"
_WITNESS_COPIED = ("packages/__init__.py", "packages/spine/__init__.py",
                   "packages/spine/tests/__init__.py",
                   "packages/spine/tests/sqltext.py", "db/apply_harness.py")
_W_AW = "ALLOWED_WEAKENINGS: dict[str, list[str]] = {\n"
_W_KW = "KNOWN_WIDENINGS = {\n"
_W_ALWAYS = "ALTER TABLE spine.events ENABLE ALWAYS TRIGGER zz_witness;\n"
_W_RLS = "ALTER TABLE spine.events ENABLE ROW LEVEL SECURITY;\n"
_W_DROP = "ALTER TABLE spine.events DROP CONSTRAINT zz_witness;\n"


def _witness_sql(n: str, body: str = "") -> str:
    return ("-- a witness migration, never applied\nBEGIN;\n" + body
            + "INSERT INTO spine.schema_migrations (version, file_sha256)\n"
            f"VALUES ('{n}', 'witness');\nCOMMIT;\n")


def _witness_widen(n: str, *words: str) -> str:
    """Its own vocabulary, stated as ('a') and restated with `words` added."""
    lits = ", ".join(f"'{w}'" for w in ("a",) + words)
    return (f"ALTER TABLE spine.zz_witness_{n} ADD CONSTRAINT zz_a "
            "CHECK (kind IN ('a'));\n"
            f"ALTER TABLE spine.zz_witness_{n} ADD CONSTRAINT zz_b "
            f"CHECK (kind IN ({lits}));\n")


def _witness_toml(vocabulary: str, stated_at: str, added) -> str:
    return (f'[[widening]]\nvocabulary = "{vocabulary}"\n'
            f'stated_at = "{stated_at}"\nadded = {json.dumps(list(added))}\n')


def _witness_cases(ctx: dict) -> list:
    """(id, plant, the sentence(s) it must be refused with, or None for OK).
    A plant maps a path to its text, or to ("symlink", target); "@module"
    holds (old, new) edits to the copied module."""
    n, st = ctx["N"], ctx["stems"]
    n1 = f"{int(n) + 1:04d}"
    s = f"{n}_witness"
    sql, led = f"db/migrations/{s}.sql", f"db/migrations/{s}.ledger.toml"
    vocab = f"spine.zz_witness_{n}.kind"
    plain, widen = {sql: _witness_sql(n)}, {sql: _witness_sql(n, _witness_widen(n, "b"))}
    always, drop = {sql: _witness_sql(n, _W_ALWAYS)}, {sql: _witness_sql(n, _W_DROP)}
    v1 = _witness_toml(vocab, n, ["b"])
    frozen, weak, zero = max(ALLOWED_WEAKENINGS), min(ALLOWED_WEAKENINGS), min(MIGRATION_ZERO)
    wide = min(t[0] for t in KNOWN_WIDENINGS)
    fl, wl, zl, kl = (f"db/migrations/{st[v]}.ledger.toml" for v in (frozen, weak, zero, wide))
    kw = sorted(t for t in KNOWN_WIDENINGS if t[0] == wide)
    kw_text = ("# witness: " + " ".join(w for t in kw for w in t[3]) + "\n"
               + "".join(_witness_toml(t[1], t[2], t[3]) for t in kw))

    def bad(text):
        return {**plain, led: text}

    def table(stated_at, added, extra=""):
        return bad(f'[[widening]]\nvocabulary = "{vocab}"\nstated_at = "{stated_at}"\n'
                   f"added = {json.dumps(added)}\n{extra}")
    count = f"{s}.sql carries 1 ENABLE ALWAYS TRIGGER; declare always_triggers = 1 in {led}"
    moved = f"the widening SET moved at {led}:"
    multi = f"{led} holds a multi-line string delimiter (''' or \"\"\")"
    wn = f"{led} [[widening]] number 1"

    def stray(path, kind):
        return (f"{path} is {kind}. db/migrations holds only regular files "
                "named NNNN_slug.sql or NNNN_slug.ledger.toml, in lowercase. This "
                "test reads the folder on disk, so a file git does not track (a "
                ".DS_Store, say) is red on this machine while CI, which checks "
                "out tracked files only, stays green: if git does not track it, "
                "delete it; if it does, rename it or remove it in its own change")
    return [
        ("H1", {"db/migrations/x/witness.txt": "witness\n"},
         stray("db/migrations/x", "a directory")),
        ("H2", {**plain, led: ("symlink", f"{s}.sql")},
         stray(led, "a symbolic link")),
        ("H3", {**plain, f"db/migrations/{s}.LEDGER.toml": "weakenings = []\n"},
         (stray(f"db/migrations/{s}.LEDGER.toml", "a file of another name"),
          f"db/migrations/{s}.LEDGER.toml is not a ledger name")),
        ("H4", {**plain, f"db/migrations/{s}.ledger.tml": "weakenings = []\n"},
         (stray(f"db/migrations/{s}.ledger.tml", "a file of another name"),
          f"db/migrations/{s}.ledger.tml is not a ledger name")),
        ("H5", {"db/migrations/README": "witness\n"},
         stray("db/migrations/README", "a file of another name")),
        ("A1", {**always, led: "always_triggers = 1\n"}, None),
        ("A2", {**always, led: "always_triggers = 2\n"}, count),
        ("A3", always, count),
        ("A4", {sql: _witness_sql(n, _W_RLS), led: "enable_rls = 1\n"}, None),
        ("A5", {fl: "always_triggers = 0\n"},
         f"{fl} declares always_triggers, and {frozen} is counted only in "
         "BASE_ALWAYS_TRIGGERS and BASE_ENABLE_RLS (the versions up to "
         "FROZEN_THROUGH): delete always_triggers from it"),
        ("A6", {zl: "weakenings = []\n"},
         f"{zl} is a ledger for migration zero ({zero}), which is exempt "
         "by name: delete it"),
        ("A7", {sql: _witness_sql(n, _W_RLS)},
         f"{s}.sql carries 1 ENABLE ROW LEVEL SECURITY; declare "
         f"enable_rls = 1 in {led}"),
        ("W1", {**drop, led: "# witness: the check is re-added stricter\n"
                'weakenings = ["DROP CONSTRAINT"]\n'}, None),
        ("W2", drop, f"{s}.sql: L6 — weakening shape(s) not declared in "
         f"{led}: ['DROP CONSTRAINT'] vs []."),
        ("W3", {**drop, led: 'weakenings = ["DROP POLICY"]\n'},
         f"{s}.sql: L6 — weakening shape(s) not declared in {led}: "
         "['DROP CONSTRAINT'] vs ['DROP POLICY']."),
        ("W4", {**drop, "@module": [
            (_W_AW, _W_AW + f'    "{n}": ["DROP CONSTRAINT"],\n')]},
         f"ALLOWED_WEAKENINGS holds {n}, above FROZEN_THROUGH: the registry "
         f"is frozen; declare its weakenings in {led} instead"),
        ("W5", {wl: f"weakenings = {json.dumps(ALLOWED_WEAKENINGS[weak])}\n"},
         f"{weak} is declared twice: ALLOWED_WEAKENINGS holds it and {wl} "
         "has weakenings; keep the ledger file and delete the "
         "ALLOWED_WEAKENINGS key"),
        ("V1", {**widen, led: "# witness: b joins its vocabulary\n" + v1}, None),
        ("V2", {**widen, led: "# witness: b\n" + _witness_toml(
            vocab, f"{int(n) - 1:04d}", ["b"])}, moved),
        ("V3", {**widen, led: "# witness: c\n" + _witness_toml(vocab, n, ["c"])},
         moved),
        ("V4", {sql: _witness_sql(n, _witness_widen(n, "b", "c")),
                led: "# witness: b and c\n" + _witness_toml(vocab, n, ["c", "b"])},
         f'{wn}: added must be sorted; write ["b", "c"]'),
        ("V5", {**widen, led: "# witness: one word joins\n" + v1},
         f"{n} widens {vocab} (stated at {n}) with ['b'], and {led} does not "
         "name it on a # line"),
        ("V6", {**widen, "@module": [
            (_W_AW, _W_AW + "    # witness: b joins\n" + f'    "{n}": [],\n'),
            (_W_KW, _W_KW + f'    ("{n}", "{vocab}", "{n}", ("b",)),\n')]},
         f"KNOWN_WIDENINGS holds a widening at {n}, above FROZEN_THROUGH: the "
         f"registry is frozen; declare it as a [[widening]] table in {led} "
         "instead"),
        ("V7", {kl: kw_text},
         f"{wide} is declared twice: KNOWN_WIDENINGS holds a widening at it "
         f"and {kl} has widening; keep the ledger file and delete the "
         "KNOWN_WIDENINGS tuple"),
        ("W6", {sql: _witness_sql(n, _W_DROP + _W_DROP),
                led: 'weakenings = ["DROP CONSTRAINT"]\n'},
         f"{s}.sql: L6 — weakening shape(s) not declared in {led}: "
         "['DROP CONSTRAINT', 'DROP CONSTRAINT'] vs ['DROP CONSTRAINT']."),
        ("V8", {**widen, led: "# witness: one word joins\n" + v1,
                f"db/migrations/{n1}_witness.sql": _witness_sql(n1),
                f"db/migrations/{n1}_witness.ledger.toml": "# witness: b\n"},
         f"{n} widens {vocab} (stated at {n}) with ['b'], and {led} does not "
         "name it on a # line"),
        ("C1", {**plain, led: "# witness cites " + 'named="zz_no_such_probe"\n'},
         f"['zz_no_such_probe'] are cited in {led} as the re-witness"),
        ("C2", {**plain, led: "# witness cites " + f'named="{ctx["live"]}"\n'},
         None),
        ("L1", bad("weakenings = [\n"), f"{led} does not parse as TOML: fix its syntax"),
        ("L2", bad("weakening = []\n"),
         f"{led} names keys the ledger does not know: ['weakening']; the keys "
         "are weakenings, always_triggers, enable_rls, widening"),
        ("L3", bad('weakenings = "DROP CONSTRAINT"\n'),
         f"{led}: weakenings must be a list of strings"),
        ("L4", bad("always_triggers = true\n"),
         f"{led}: always_triggers must be a whole number of 0 or more; found True"),
        ("L5", bad("always_triggers = -1\n"),
         f"{led}: always_triggers must be a whole number of 0 or more; found -1"),
        ("L6", bad("weakenings = ['''DROP CONSTRAINT''']\n"), multi),
        ("L17", {**drop, led: 'weakenings = [\n  "DROP CONSTRAINT",  # witness\n]\n'},
         f"{led} line 2 carries a # after a value: put the reason on its own "
         "# line"),
        ("L7", bad("weakenings = []  # witness\n"),
         f"{led} line 1 carries a # after a value: put the reason on its own "
         "# line"),
        ("L8", {f"db/migrations/{s}_orphan.ledger.toml": "weakenings = []\n"},
         f"db/migrations/{s}_orphan.ledger.toml has no "
         f"db/migrations/{s}_orphan.sql"),
        ("L9", {**bad("weakenings = []\n"),
                f"db/migrations/{s}_two.ledger.toml": "weakenings = []\n"},
         f"{led} and db/migrations/{s}_two.ledger.toml are two ledgers for {n}"),
        ("L10", table("12", ["b"]), f"{wn}: stated_at must be four digits"),
        ("L11", table(n, []), f"{wn}: added must not be empty"),
        ("L12", table(n, ["b", "b"]), f"{wn}: added names a word twice"),
        ("L13", table(n, ["b"], 'reason = "x"\n'),
         f"{wn} must hold exactly vocabulary, stated_at and added"),
        ("L14", bad('weakenings = ["""DROP CONSTRAINT"""]\n'), multi),
        ("L15", {**plain, f"db/migrations/{n}_Witness.ledger.toml": "weakenings = []\n"},
         f"db/migrations/{n}_Witness.ledger.toml is not a ledger name"),
        ("L16", bad('enable_rls = "1"\n'),
         f"{led}: enable_rls must be a whole number of 0 or more; found '1'"),
    ]


def _witness_tree(dest: pathlib.Path) -> dict:
    """Copies the corpus and the harness to `dest`; returns the context the
    cases are computed from."""
    root = pathlib.Path(__file__).resolve().parents[3]
    for rel in _WITNESS_COPIED:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, dest / rel)
    shutil.copytree(root / "db/migrations", dest / "db/migrations", symlinks=True)
    stems = {p.name.split("_")[0]: p.name[:-len(".sql")]
             for p in (dest / "db/migrations").glob("*.sql")}
    live = sorted(set(re.findall(r'named=["\']([^"\']+)["\']',
                                 (dest / "db/apply_harness.py").read_text())))
    return {"N": f"{max(int(v) for v in stems) + 1:04d}", "stems": stems,
            "live": live[0]}


def _witness_targets() -> list:
    """Every TestMigrationCorpus test but the tuple check, which imports the
    state model; the copied tree holds no model and no plant touches 0003."""
    return sorted(t for t in dir(TestMigrationCorpus) if t.startswith("test_")
                  and t != "test_tuple_checks_match_the_model")


def _witness_run(base: pathlib.Path, case, module_text: str, targets) -> tuple:
    """-> (tests ran, the closing line, the whole output) for one case."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = pathlib.Path(tmp) / "tree"
        shutil.copytree(base, tree, symlinks=True)
        text = module_text
        for old, new in case[1].get("@module", ()):
            if text.count(old) != 1:
                raise AssertionError(f"{case[0]}: the module edit is not unique")
            text = text.replace(old, new)
        (tree / _WITNESS_MODULE).write_text(text)
        for rel, content in case[1].items():
            if rel == "@module":
                continue
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            if type(content) is tuple:
                os.symlink(content[1], tree / rel)
            else:
                (tree / rel).write_text(content)
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", *(
                f"packages.spine.tests.test_migrations.TestMigrationCorpus.{t}"
                for t in targets)],
            cwd=tree, capture_output=True, text=True, timeout=600,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    out = proc.stdout + proc.stderr
    ran = re.search(r"^Ran (\d+) tests? in ", out, re.M)
    end = re.search(r"^(OK|FAILED \([^)]*\))$", out, re.M)
    return int(ran.group(1)) if ran else 0, end.group(1) if end else None, out


class TestMigrationLedgerWitness(unittest.TestCase):
    """Issue 990: a fault planted in a copy of the corpus meets its refusal,
    and a correct ledger is admitted. Judged by the child's own output, never
    by its return code: an ERROR is not a refusal."""

    def test_each_planted_fault_meets_its_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp) / "base"
            cases = _witness_cases(_witness_tree(base))
            text, targets = pathlib.Path(__file__).read_text(), _witness_targets()
            self.assertEqual(len(cases), len({c[0] for c in cases}))
            with concurrent.futures.ThreadPoolExecutor(8) as pool:
                results = list(pool.map(
                    lambda c: _witness_run(base, c, text, targets), cases))
        for (cid, _plant, sentence), (ran, end, out) in zip(cases, results):
            with self.subTest(case=cid):
                self.assertGreaterEqual(ran, 1, out[-3000:])
                if sentence is None:
                    self.assertEqual("OK", end, out[-3000:])
                    continue
                self.assertRegex(end or "", r"^FAILED \(failures=\d+\)$",
                                 out[-3000:])
                for one in sentence if type(sentence) is tuple else (sentence,):
                    self.assertIn(one, out, out[-3000:])


def _ladder_refusal(map_path: pathlib.Path) -> str | None:
    """The refusal when the map at `map_path` lets trust widen and classes a
    ledger path on its ladder; None otherwise. road.tier is imported here,
    never when this module is imported."""
    from road import tier
    m = tier.load_map(str(map_path))
    path = "db/migrations/0999_x.ledger.toml"
    klass = tier.classify(path, m)[0]
    if m["trust"]["widening"] and klass in tier.LADDER_CLASSES:
        return (f"{path} is classed {klass}, on trust's ladder, and [trust] "
                "widening is on: a ledger holds a weakening's authorization, "
                "which this file kept off the ladder as class FLOOR, so the "
                "ledger path must be classed off the ladder (FLOOR, as this "
                "file is) in road/path_map.toml before trust widens")
    return None


class TestLedgerOffTheTrustLadder(unittest.TestCase):
    """Issue 990 (B9): a weakening's authorization moved from this file
    (class FLOOR, never on trust's ladder) to db/** (class PRODUCT, on it).
    Until the path map classes the ledger off the ladder, trust may not
    widen."""

    def test_a_LEDGER_is_off_the_ladder_while_trust_may_widen(self):
        root = pathlib.Path(__file__).resolve().parents[3]
        sentence = _ladder_refusal(root / "road" / "path_map.toml")
        if sentence:
            self.fail(sentence)

    def test_the_restraint_refuses_a_map_whose_trust_widens(self):
        root = pathlib.Path(__file__).resolve().parents[3]
        text = (root / "road" / "path_map.toml").read_text()
        self.assertEqual(1, text.count("\nwidening = false\n"))
        with tempfile.TemporaryDirectory() as tmp:
            widened = pathlib.Path(tmp) / "path_map.toml"
            widened.write_text(text.replace("\nwidening = false\n",
                                            "\nwidening = true\n"))
            sentence = _ladder_refusal(widened)
        self.assertIsNotNone(sentence)
        self.assertTrue(sentence.startswith(
            "db/migrations/0999_x.ledger.toml is classed "), sentence)
        self.assertIn("must be classed off the ladder (FLOOR, as this file "
                      "is) in road/path_map.toml before "
                      "trust widens", sentence)


if __name__ == "__main__":
    unittest.main()
