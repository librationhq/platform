"""RESTORE-REACH — the person the machine did not reach gets a human.

**FOUNDER RULING 4 (2026-08-11), verbatim:** *"RESTORE-REACH SLAs
RATIFIED (my slate as law): SMS channel-timeout 30 min from dispatch ·
email 60 min · restore-reach task opens IMMEDIATELY at timeout ·
unreached HIGH-NEED pages the named human immediately at timeout."*

Canon gives this task TWO openers and they are different facts:

  * **THE UNREACHED LAW** (ARCHITECTURE.md:803-807) — *"a recipient with
    no projection at gateway-accepted-or-better within the channel-timeout
    … is unreached — a failure to drive, logged as such; an unreached
    high-need recipient opens an escalation task routed to a named human
    who works the last inch"*. A clock ran out.
  * **THE ENDPOINT-INVALIDATION LAW** (ARCHITECTURE.md:462-475) — *"the
    audience obligation SURVIVES suppression untouched and opens a
    restore-reach waiting task (valid handle, alternate channel, or
    coordinator relay — the person is still owed the notice)"*. No clock:
    the bytes never left and never will on that endpoint.

Both are here, because the SAME human works both and the difference is
recorded on the task rather than in which worker found it.

**THE TIMER'S ANCHOR IS `accepted_at` AND NOTHING ELSE (0089; canon:634
— "the unreached timer runs from actual dispatch").** That column is
stamped by `send.py::_move` at the FIRST accept-class rung — `_ACCEPT_
STATE`, `gateway_accepted` for sms and `dispatched` for email — and 0089's
schema guard refuses both a re-stamp and an erase, so it is the one
timestamp on the row that means *the bytes left, at this moment*.
`created_at` and `updated_at` both mean something else, and either would
count a routine notice HELD for quiet hours as a failure to reach a
person — the exact false positive canon:634 names.

**SO A ROW WITH NO ACCEPT MOMENT HAS NO TIMER, AND THAT IS A NAMED GAP,
NOT A DESIGN.** A send the provider REFUSED at the wire (`sending →
failed`) never reaches an accept rung, so it never gets an `accepted_at`,
so no timeout can elapse from it and this module opens nothing. The
machine knows immediately that it did not reach that person and says
nothing to a human. The honest alternatives both require a ruling — anchor
such rows on `updated_at` (which re-dates on every touch), or open
immediately on a clean wire refusal (which the founder's "opens at
timeout" slate does not say) — so this module refuses to pick one.
**FOUNDER FLAG, carried in the report: a wire-refused send is currently
invisible to restore-reach.** The email fallback cascade (D3) covers the
common case; it does not cover a person whose every channel refused.

**THE PERSON'S CLOCK IS THE EARLIEST CHANNEL'S, AND THAT IS A READING —
FOUNDER FLAG 7.** Reach is asked of the PERSON because canon asks it
that way, but the timeout he ratified is PER CHANNEL, and a person on
two channels has two of them. Two honest readings exist:

  * **ANY CHANNEL EXPIRED (built).** The person is unreached the moment
    their FIRST window closes — so a dual-channel person's task opens at
    `min(sms + 30, email + 60)`, and the ratified email-60 governs alone
    only for an email-ONLY recipient.
  * **EVERY CHANNEL EXPIRED.** The person is unreached only when the
    LAST window closes: while any channel's window is still open the
    machine may yet land the notice, and the last inch is not owed a
    human yet.

The first is built, on canon's duplicate-over-drop trade — opening early
spends an operator's time on someone the machine may still reach;
opening late leaves a person unreached with nobody told. **NEITHER
READING DROPS ANYONE**; the difference is whose time is spent, which is
precisely why it is a founder question and not this module's to settle
quietly. **AND THE COST IS MEASURED, NOT HYPOTHETICAL:** the cascade
staggers the fallback channel fifteen minutes behind the primary
(`cascade.py:194`, the ratified slate-G window), so a routine notice's
email leg accepts ~15 minutes after its SMS and the person's task opens
at SMS+30 with ~45 minutes of live email window still to run; a parallel
notice (urgent/safety) fires both at once and the same gap is 30
minutes. The cascade's ordinary shape — an email following a demoted
SMS — is therefore the shape that fills the last-inch queue with people
the machine is still reaching. He may re-rule it either way and the
change is ONE CLAUSE of the derivation (`bool_or` → `bool_and` on the
clock leg); `test_a_DUAL_CHANNEL_persons_clock_is_the_EARLIEST_one` pins
the reading as built, so a re-rule lands against a measurement rather
than a memory.

**WHAT THE STATES MEAN HERE, measured against the ladder as built.** The
bar is `gateway-accepted-or-better` and the built rungs above it are
`carrier_delivered` and `confirmed_read`. The asymmetry between channels
is canon's evidence table, not an accident: an SMS provider's accept IS
that channel's gateway fact, so an SMS row is at the bar the moment it is
accepted and only a carrier DLR demotion (`gateway_accepted → failed`)
can put it below; an ESP's accept is only `dispatched` — *"our vendor took
it"* — and `gateway_accepted` belongs to the RECIPIENT's own MX, which
answers later on a webhook or never. **The 60-minute email timeout exists
precisely for that silence.**

**IT SEALS NOTHING, AND THAT IS DELIBERATE.** `spine.event_literals` is a
closed, insert-only allowlist and carries no ratified word for opening
this task. Minting vocabulary is a founder act (the 0076 / 0079 / 0084
precedent, each one a ruling), so the task ROW is the record and the seal
awaits his word — named here rather than smuggled in as a plausible new
literal. `send.py` carries the same sentence about its own Q-34 refusal.

**AND NO HUMAN IS TOLD BY THIS MODULE.** No paging channel exists anywhere
in `packages/`: every outbound seam is a bare `typing.Protocol` with no
provider behind it, `spine.staging_quarantine.paged_at` has been
permanently NULL since 0002, and `dispatch.py` already records that *"the
§8.1 page surface does not exist"*. So the founder's *"pages the named
human immediately"* lands as `restore_reach_tasks.high_need = true` — a
recorded, urgent MARK on a row a human must come look at. That is exactly
what canon §8.4 promises for the pilot (*"honest visibility, never a
pretended NOC"*) and it is not more. A reader must not take an open task
for someone having been told.

R1 NOTE (2026-08-13): a person whose one endpoint carried a STOP but whose other channel was dispatched still opens a task (dispatched is below _REACHED; the surviving obligation reads the stopped row). Before R1 this partial-reach shape was rare; now EVERY confession to a stopped endpoint produces it — duplicate-over-drop, canon's side, named here so the queue's shape is not a surprise.
"""
from __future__ import annotations

from packages.spine.tenancy import assert_session_tenant

#: The bar canon sets: `gateway-accepted-or-better` (ARCHITECTURE.md:803),
#: spelled in the rungs 0070/0089 actually built.
_REACHED = ("gateway_accepted", "carrier_delivered", "confirmed_read")

#: channel → the policy row that holds its ratified timeout. A channel
#: absent from this table has no ruled timeout, and this module REFUSES
#: rather than defaulting one — `_ACCEPT_STATE`'s discipline, one law
#: over: how long a person may go unreached on a NEW channel is a founder
#: question, and answering it by accident is how it never gets asked.
_TIMEOUT_ROW = {"sms": "channel_timeout_sms", "email": "channel_timeout_email"}

#: The two behaviour rows. They are read, not decoration: there is no
#: delayed-open mechanism and no pager in this repo, so a row saying
#: anything but "immediate" could only be silently ignored — and a policy
#: an operator sets that the machine ignores is worse than no policy.
_IMMEDIATE_ROW = ("restore_reach_opens_at_timeout",
                  "high_need_pages_at_timeout")

#: `endpoint_suppressed` IS OVERLOADED and this module is the reader the
#: repo's own docket warned would have to tell the meanings apart
#: (`test_migrations.py`'s 0077 note: D6 *"OVERLOADS the state with a
#: second, ending meaning … the restore-reach worker, WHEN BUILT, must
#: tell them apart or it will chase reach for people a named human
#: lawfully closed"*).
#:
#: **THE DOCKET NAMED THE SEAL; THIS BUILD READS THE ROW — a choice, not
#: the fidelity the word "docketed" would claim.** That 0077 note names
#: *"the per-row seal's `why`"* (`notice_resolved` → the ending) as the
#: discriminator. This reads the ROW'S OWN `detail` instead — the same
#: row the derivation already groups, with no join at all — because
#: (1) every writer sets `detail` in the SAME statement that sets the
#: state (`send.py:508-513`, `lifecycle.py:141-145`, `send.py:1166-
#: 1175`), so the discriminator cannot be missing from a row that
#: exists; (2) the seal is STAGED (`spine.event_staging`) and becomes
#: chain-readable only when `store/fold.py::fold_staging` runs, so a
#: seal-reading discriminator is blind for every row between the
#: suppression and the next fold — and would be joining a jsonb
#: payload's `member_ref`/`channel` keys with no index to do it on;
#: (3) the row's fragment covers BOTH ending acts (resolved AND expired
#: — `lifecycle.py:144` writes one string for the two) where the docket
#: named only `notice_resolved`. The seal remains the RECORD of why;
#: this is the READ. The two are written in the same transaction, so
#: they cannot disagree — and if a writer ever makes them disagree, the
#: seal is the one that is true.
#:
#: The discriminator is therefore the row's own `detail`, which the
#: invalidation path writes as EXACTLY one of these words at INSERT
#: (`send.py:483-513`) while both other paths APPEND a sentence.
_OBLIGATION_SURVIVES = ("no_endpoint", "opted_out")
#: The member removed THEMSELVES from the obligation set (`0054` makes
#: that irreversible on purpose — chasing them back is the act it exists
#: to prevent).
_OBLIGATION_ENDED = ("declaration_revoked",)
#: The two APPENDED shapes, by the fragment each path always writes:
#: D6's notice ending (`lifecycle.py:144` — a named human closed it) and
#: the cascade's sibling cancel (`send.py:1174` — they already have it).
#:
#: **THE SECOND MARK IS DEFENSIVE AND UNREACHABLE TODAY — said plainly,
#: because a reader would otherwise take it for a live discriminator.**
#: The cancel fires only from `record_dlr`'s `to == "carrier_delivered"`
#: branch (`send.py:1138`), so the person always carries a
#: `carrier_delivered` row of their own, and that rung's only outbound
#: edge in the whole schema is `→ confirmed_read` (0089's guard) — it
#: can never fall back below the bar. `derive_unreached`'s `if reached:
#: continue` therefore drops that person one gate EARLIER, and the
#: reached check — not this arm — is the live guard. MEASURED, not
#: assumed: deleting `" delivered first"` from this tuple leaves all
#: twelve witnesses in `test_restore_reach.py` green — including the one
#: that seats the cancelled sibling. It stays because the day a cancel
#: writes that fragment onto a row whose person is NOT reached — a
#: cancel from a different rung, a backfill, a second writer — the
#: reached check no longer covers it, and this arm is the difference
#: between an obligation lawfully closed and a person chased for a
#: notice they already hold. A defensive arm named as defensive costs
#: nothing; an unreachable arm mistaken for a working one is how the
#: next reader believes the wrong thing about what protects them.
_ENDING_MARKS = (": never sent", " delivered first")


def _policy(cur) -> dict[str, int]:
    """The ratified slate, read fresh, refusing on absence.

    D6's lesson, kept verbatim from the send worker: *"a missing policy
    row is a broken schema and fails loud … never quiet on a fallback
    number."* A guessed 30 minutes is a number no human ratified deciding
    when a person counts as unreached."""
    cur.execute("SELECT policy_key, value FROM spine.send_policy "
                "WHERE policy_key = ANY(%s)",
                (list(_TIMEOUT_ROW.values()) + list(_IMMEDIATE_ROW),))
    rows = dict(cur.fetchall())
    missing = [k for k in list(_TIMEOUT_ROW.values()) + list(_IMMEDIATE_ROW)
               if k not in rows]
    if missing:
        raise ValueError(
            f"the restore-reach slate is not seeded: {missing} — refusing "
            "to decide when a person counts as unreached on a number "
            "nobody ratified (founder ruling 4, 2026-08-11)")
    for key in _IMMEDIATE_ROW:
        if not rows[key]["immediate"]:
            raise ValueError(
                f"{key} says the act is NOT immediate, and nothing in this "
                "repo can delay it — there is no scheduled-open mechanism "
                "and no pager. Refusing rather than silently ignoring a "
                "policy a human set")
    return {ch: int(rows[key]["minutes"]) for ch, key in _TIMEOUT_ROW.items()}


def _obligation_survives(details, member_ref) -> bool:
    """Does an `endpoint_suppressed` row leave the person still OWED?

    Refuses on a word it does not know, because a fourth suppression
    reason is a canon question and answering it by accident is how a
    person quietly stops being owed a safety notice.

    **BOTH MEANINGS AT ONCE: SURVIVES WINS — AND NOTHING CAN REACH THAT
    RESOLUTION TODAY.** A person carrying `declaration_revoked` on one
    channel and `no_endpoint` on another would read as STILL OWED: the
    loop sets `survives` and no later word clears it. That is the safe
    side of the trade (a live obligation costs an operator a call; a
    dropped one costs the person the notice), and it is also unreachable
    as built — `send.py:479-483` tests `m in withdrawn` FIRST, so a
    withdrawn person's EVERY channel is written `declaration_revoked`
    and the mixed set never exists. That is measured against the WRITER
    (a read of the only path that mints these words), not a runtime
    probe, and it is named here rather than changed: the day a second
    writer touches these rows, this line is the resolution it silently
    inherits."""
    survives = False
    for detail in details:
        if detail in _OBLIGATION_SURVIVES:
            survives = True
        elif (detail in _OBLIGATION_ENDED
              or any(mark in detail for mark in _ENDING_MARKS)):
            continue
        else:
            raise ValueError(
                f"{member_ref} carries an endpoint_suppressed row whose "
                f"reason is {detail!r}, which this worker does not know. "
                "The state means two different things (the invalidation "
                "law's suppression, and D6's notice ending) and a third "
                "meaning must be RULED, not guessed — treating it as owed "
                "chases a person a human may have lawfully closed, and "
                "treating it as closed drops a safety obligation")
    return survives


def derive_unreached(conn, *, tenant_id: str, notice_id: str | None = None
                     ) -> list[dict]:
    """WHO IS STILL OWED THIS NOTICE — a read, and only a read.

    Named for what it does, the `stale_assignments` precedent: a function
    named for an act it does not perform is how a caller comes to believe
    someone was told.

    **THE GRAIN IS THE PERSON, NEVER THE ROW.** Canon asks whether a
    RECIPIENT has *"no projection at gateway-accepted-or-better"* — so
    someone whose SMS failed but whose mail server accepted the message
    HAS the notice, and a row-grained answer would send a human chasing
    them. This is `run_send`'s own belt one aggregate over (send.py:550-
    556), where the same mistake once drove a count negative.

    `notice_id` omitted = every notice this campus has rows for: the
    sweep. Returns one dict per unreached person: `notice_id`,
    `member_ref`, `reason`.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        timeouts = _policy(cur)
        cur.execute(
            "SELECT d.notice_id, d.recipient_ref, "
            # the bar, asked of the PERSON
            "  bool_or(d.state = ANY(%(reached)s)), "
            # the clock: per-channel windows, from the accept moment
            # ONLY, asked as ANY — the header's FOUNDER FLAG 7, where
            # the earliest window governs the whole person.
            "  bool_or(d.accepted_at IS NOT NULL AND d.accepted_at "
            "          + make_interval(mins => CASE d.channel "
            "              WHEN 'sms' THEN %(sms)s "
            "              WHEN 'email' THEN %(email)s END) <= now()), "
            "  array_agg(DISTINCT coalesce(d.detail,'')) FILTER "
            "    (WHERE d.state = 'endpoint_suppressed'), "
            "  array_agg(DISTINCT d.channel) FILTER "
            "    (WHERE NOT d.channel = ANY(%(known)s)) "
            "FROM spine.delivery_projections d "
            "WHERE d.tenant_id = %(t)s "
            "  AND (%(n)s::uuid IS NULL OR d.notice_id = %(n)s::uuid) "
            "GROUP BY d.notice_id, d.recipient_ref "
            "ORDER BY d.notice_id, d.recipient_ref",
            {"reached": list(_REACHED), "known": list(_TIMEOUT_ROW),
             "sms": timeouts["sms"], "email": timeouts["email"],
             "t": tenant_id, "n": notice_id})
        rows = cur.fetchall()
    unreached = []
    for nid, member_ref, reached, timed_out, suppressions, unknown in rows:
        if reached:
            continue
        if unknown:
            # The person is NOT reached and one of their rows rides a
            # channel with no ratified timeout — so whether they are
            # unreached depends on a number nobody ruled. Loud, here,
            # rather than a silent "not yet" forever.
            raise ValueError(
                f"{member_ref} has a delivery on {sorted(unknown)}, which "
                "has no ratified channel-timeout — refusing to decide "
                "whether they are unreached on a clock nobody set "
                f"(ratified today: {sorted(_TIMEOUT_ROW)})")
        if timed_out:
            reason = "unreached_timeout"
        elif suppressions and _obligation_survives(suppressions, member_ref):
            reason = "endpoint_suppressed"
        else:
            continue
        unreached.append({"notice_id": str(nid), "member_ref": member_ref,
                          "reason": reason})
    return unreached


def _high_need(cur, tenant_id: str, notice_id: str,
               owed: set[str]) -> set[str]:
    """§5.5's most-at-risk class, recovered from the SIGNED snapshot.

    `high_need` is sealed per person inside `impact_snapshots.
    inclusion_traces` and the traces carry **no person** by design (the
    minimization shield) — so it is reached the way `run_send` reaches the
    audience itself: `reason_refs` → the guarded mirror → `member_ref`,
    both halves of it (a membership reason lives in `spine.memberships`, a
    DECLARATION reason in `spine.declared_dependencies`, and the
    declaration half is the one high-need people are on).

    `run_send` walks this join and then FLATTENS the traces into one set
    of refs (send.py:271), which is where the flag is lost today; this
    keeps the per-trace association it drops.

    A trace missing the key REFUSES: `criteria/people.py` writes it on
    every person it seals, so its absence is a shape this repo did not
    write, and defaulting it to false would silently downgrade exactly the
    person the founder's fourth clause is about.

    **AND A PERSON THE TRACES DO NOT CARRY AT ALL REFUSES FOR THE SAME
    REASON, by the same idiom, reached by a different road.** `owed` is
    the set this sweep is about to mark, every name in it derived from a
    delivery row of THIS notice — and `run_send` writes those rows only
    for people the sealed snapshot signed. So a name in `owed` that the
    traces do not resolve to is a shape this repo did not write either:
    the flag is not FALSE, it is UNREADABLE, and returning a set that
    merely omits them would record the most-at-risk class as ordinary in
    silence. (Measured, not feared: before this refusal existed such a
    person's task opened carrying `high_need = false` and no witness in
    the suite noticed — until
    `test_a_GHOST_recipient_REFUSES_rather_than_marking_them_ORDINARY`,
    which went RED against exactly that.)"""
    cur.execute(
        "SELECT m.member_ref, "
        "  bool_or(coalesce((t->>'high_need')::boolean, false)), "
        "  bool_and(t ? 'high_need') "
        "FROM spine.notices n "
        "JOIN spine.approvals a ON a.approval_id = n.approval_id "
        "JOIN spine.impact_snapshots s "
        "  ON s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
        "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
        "CROSS JOIN LATERAL jsonb_array_elements_text("
        "  coalesce(t->'reason_refs','[]'::jsonb)) r(ref) "
        "JOIN (SELECT membership_id AS ref_id, member_ref "
        "        FROM spine.memberships WHERE tenant_id = %(t)s "
        "      UNION ALL "
        "      SELECT dep_id, member_ref "
        "        FROM spine.declared_dependencies WHERE tenant_id = %(t)s"
        "     ) m ON m.ref_id = r.ref::uuid "
        "WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s::uuid "
        "GROUP BY m.member_ref",
        {"t": tenant_id, "n": notice_id})
    rows = cur.fetchall()
    blind = sorted(ref for ref, _, keyed in rows if not keyed)
    if blind:
        raise ValueError(
            f"notice {notice_id}'s sealed traces carry no `high_need` key "
            f"for {blind} — refusing to record the most-at-risk class as "
            "ordinary because a snapshot this repo did not write left the "
            "flag out")
    ghosts = sorted(owed - {ref for ref, _, _ in rows})
    if ghosts:
        raise ValueError(
            f"notice {notice_id}'s sealed traces do not resolve to "
            f"{ghosts}, who this sweep is about to task — refusing to "
            "record them as ordinary, which is what silence here would "
            "mean. Either a delivery row exists for someone the snapshot "
            "never signed, or the reason row a trace names is gone from "
            "the guarded mirror; both are shapes this repo did not write, "
            "and both downgrade exactly the person the founder's fourth "
            "clause is about")
    return {ref for ref, high, _ in rows if high}


def open_restore_reach_tasks(conn, *, tenant_id: str,
                             notice_id: str | None = None) -> list[dict]:
    """THE SWEEP. Worker-callable, `mark_ambiguous`'s shape — a cadence
    is the caller's, and no cron is invented here.

    **IDEMPOTENT BY SCHEMA, NOT BY MEMORY.** One OPEN task per person per
    notice is held by 0091's partial unique index, so a sweep that runs
    every five minutes adds nothing on the second pass and the worker has
    no state to get wrong. A RESOLVED task stops blocking: the same person
    unreached again on the same notice is a new fact.

    Returns one dict per unreached person — `notice_id`, `member_ref`,
    `reason`, `high_need`, `opened`, `task_id`. `opened=False` means a
    task was already standing, which is a normal sweep result and not a
    failure; reporting it is how a caller can tell a quiet sweep from a
    broken one."""
    unreached = derive_unreached(conn, tenant_id=tenant_id,
                                 notice_id=notice_id)
    if not unreached:
        return []
    # the people this sweep is about to mark, per notice — carried into
    # the read so a name the sealed traces cannot classify REFUSES
    # instead of arriving as ordinary.
    owed: dict[str, set[str]] = {}
    for u in unreached:
        owed.setdefault(u["notice_id"], set()).add(u["member_ref"])
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        high = {nid: _high_need(cur, tenant_id, nid, refs)
                for nid, refs in sorted(owed.items())}
    opened = []
    with conn.transaction(), conn.cursor() as cur:
        for u in unreached:
            mark = u["member_ref"] in high[u["notice_id"]]
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, "
                "notice_id, member_ref, reason, high_need) "
                "VALUES (%s,%s,%s,%s,%s) "
                "ON CONFLICT (tenant_id, notice_id, member_ref) "
                "WHERE resolved_at IS NULL DO NOTHING "
                "RETURNING task_id",
                (tenant_id, u["notice_id"], u["member_ref"], u["reason"],
                 mark))
            row = cur.fetchone()
            opened.append({**u, "high_need": mark, "opened": row is not None,
                           "task_id": str(row[0]) if row else None})
    return opened
