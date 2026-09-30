"""Apply ONE named sabotage to a scratch tree (maker 4718). Usage:
sigma.py <tree> <name>. Each edit's old text must occur exactly once."""
import sys
from pathlib import Path

RB = "packages/spine/ride_back.py"

SIGMA = {
    # E1: the attestation's refusal hunk removed.
    "E1": [("packages/spine/verification.py",
            "            if mapped == RIDE_BACK_CLASS:\n"
            "                from packages.spine import ride_back\n",
            "            if False:\n"
            "                from packages.spine import ride_back\n")],
    # E1 (ruling 136): the send asks without a named operator's approval.
    "E1-AUTO": [(RB,
                 "    report: dict = {}\n"
                 "    if not has_visible_character(getattr(adapter, \"wire\", None)):\n",
                 "    report: dict = {}\n"
                 "    with conn.cursor() as cur:  # SIGMA: the auto-asker\n"
                 "        cur.execute(\"SELECT card_id FROM spine.cards WHERE \"\n"
                 "                    \"tenant_id = %s AND base = 'active' AND \"\n"
                 "                    \"resolve = 'work_done'\", (tenant_id,))\n"
                 "        auto = [str(c) for (c,) in cur.fetchall()]\n"
                 "    for c in auto:\n"
                 "        try:\n"
                 "            approve(conn, tenant_id=tenant_id, card_id=c,\n"
                 "                    approver_ref='worker.auto', reason='auto')\n"
                 "        except Exception:  # noqa: BLE001\n"
                 "            pass\n"
                 "    if not has_visible_character(getattr(adapter, \"wire\", None)):\n")],
    # W-AT: the open-ask branch of the refusal removed.
    "W-AT": [(RB,
              "    if ask is not None and ask[\"state\"] in OPEN + (\"lapsed\",):\n",
              "    if False:\n")],
    # W-ENCL: the synthetic clause dropped from askable() and approve().
    "W-ENCL": [(RB,
                "    if not _fictional(cur, tenant_id):\n"
                "        return False, \"not_fictional\"\n",
                "    if False:\n"
                "        return False, \"not_fictional\"\n"),
               (RB,
                "            if not _fictional(cur, tenant_id):\n"
                "                raise ValueError(_refusal(\"not_fictional\"))\n",
                "            if False:\n"
                "                raise ValueError(_refusal(\"not_fictional\"))\n")],
    # W-FREEZE: the freeze read skipped at the send's T1.
    "W-FREEZE": [(RB, "            if any(send_frozen(cur, tenant_id)):\n",
                  "            if False:\n")],
    # W-HOLDS: the read omits the list — the key is missing.
    "W-HOLDS": [("packages/spine/console/holds.py",
                 "    ride_back: list[RideBackHold] = []\n", ""),
                ("packages/spine/console/holds.py",
                 "                     correction_holds=corrections, rest_holds=waits,\n"
                 "                     ride_back=asks)\n",
                 "                     correction_holds=corrections, rest_holds=waits)\n")],
    # W-LAPSE: the LAPSE pass skipped.
    "W-LAPSE": [(RB, "                       (\"lapse\", _lapse), ", "")],
    # W-MOVED: WITHDRAW's card_moved branch dropped from 4a and 4b.
    "W-MOVED": [(RB,
                 "            why = None if ok else _why(term)\n",
                 "            why = None if ok or term == \"not_work_done\" "
                 "else _why(term)\n"),
                (RB,
                 "            why = None if ok or term == \"not_live\" else _why(term)\n",
                 "            why = None if ok or term in (\"not_live\", "
                 "\"card_moved\") else _why(term)\n")],
    # N1 (W-NO): the NO seals but omits the edge.
    "W-NO": [(RB,
              "            commit_action(conn, tenant_id, card_id, action,\n",
              "            if action == \"resolve_reopen\":  # SIGMA\n"
              "                with conn.cursor() as cur:\n"
              "                    cur.execute(\n"
              "                        \"INSERT INTO spine.event_staging (tenant_id, \"\n"
              "                        \"card_id, literal, payload) VALUES (%s, %s, \"\n"
              "                        \"'verification.negative', %s)\",\n"
              "                        (tenant_id, card_id, json.dumps(\n"
              "                            {**payload, \"_actor\": _human(\n"
              "                                f\"reporter-of:{ask['report_id']}\")})))\n"
              "            else:\n"
              "              commit_action(conn, tenant_id, card_id, action,\n")],
    # N2 (W-REASK): the retired interim rule — refuse after answered/no.
    "W-REASK": [(RB,
                 "            if last is not None and last[\"state\"] == \"lapsed\":\n",
                 "            if last is not None and (last[\"state\"], last[\"answer\"]) "
                 "== (\"answered\", \"no\"):\n"
                 "                raise ValueError(_refusal(\"answered_no\"))\n"
                 "            if last is not None and last[\"state\"] == \"lapsed\":\n")],
    # N3 (W-ESCALATE): the count's >= made >.
    "W-ESCALATE": [(RB, "if n >= RIDE_BACK_NEGATIVES_BEFORE_ESCALATION:",
                    "if n > RIDE_BACK_NEGATIVES_BEFORE_ESCALATION:")],
    # N5 (W-REOPENED) σ1: the NO asks the full askable.
    "W-REOPENED": [(RB, "                if word == \"yes\" and not askable(",
                    "                if word in (\"yes\", \"no\") and not askable(")],
    # W-NW: the NOT_SENT pass removed.
    "W-NW": [(RB, "    for code, step in ((\"not_sent\", _not_sent), (\"recover\", _recover),\n",
              "    for code, step in ((\"recover\", _recover),\n")],
    # W-PRIV: `endpoint` added to the ride_back_sent payload.
    "W-PRIV": [(RB,
                "    never the number, the token or the words.\"\"\"\n"
                "    cur.execute(\n",
                "    never the number, the token or the words.\"\"\"\n"
                "    cur.execute(\"SELECT reporter_ref FROM spine.reports WHERE \"\n"
                "                \"tenant_id = %s AND report_id = %s\",\n"
                "                (tenant_id, ask[\"report_id\"]))\n"
                "    endpoint = cur.fetchone()[0]  # SIGMA\n"
                "    cur.execute(\n"),
               (RB, "            \"wire\": wire, \"outcome\": outcome,\n",
                "            \"wire\": wire, \"outcome\": outcome, "
                "\"endpoint\": endpoint,\n")],
    # W-QUIET leg 1: the send's quiet-window check skipped.
    "W-QUIET": [(RB, "            if _quiet(now, tz, quiet):\n"
                 "                return \"quiet_hours\"\n",
                 "            if False:\n"
                 "                return \"quiet_hours\"\n")],
    # W-RACE: the partial unique index dropped.
    "W-RACE": [("db/migrations/0128_the_reporter_is_asked.sql",
                "CREATE UNIQUE INDEX ride_back_asks_one_open\n"
                "    ON spine.ride_back_asks (tenant_id, card_id)\n"
                "    WHERE state IN ('approved', 'sending', 'sent', "
                "'outcome_ambiguous');\n", "")],
    # W-RECOVER: the comparison inverted.
    "W-RECOVER": [(RB, "\"AND sending_at < now() - make_interval(secs => %s) \"",
                   "\"AND sending_at > now() - make_interval(secs => %s) \"")],
    # W-STOP leg 1: consent skipped at the send's T1.
    "W-STOP": [(RB, "            ok, term = askable(cur, tenant_id, ask[\"card_id\"], at=\"send\")\n",
                "            ok, term = askable(cur, tenant_id, ask[\"card_id\"], at=\"answer\")\n")],
    # W-TOK: the window clause dropped from the answer's live-ask filter —
    # in this build the answer reads the window TWICE (the unlocked filter
    # and `receivable`), so the σ drops it from both.
    "W-TOK": [(RB, "    \"AND a.window_ends_at > now() AND t.synthetic\")",
               "    \"AND t.synthetic\")"),
              (RB, "        \"SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous') \"\n"
               "        \"AND a.window_ends_at > now(), c.base = 'active' \"\n",
               "        \"SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous') \"\n"
               "        \", c.base = 'active' \"\n")],
    # W-TOK, the single site the docstring names: the filter alone.
    "W-TOK-FILTER-ONLY": [(RB, "    \"AND a.window_ends_at > now() AND t.synthetic\")",
                           "    \"AND t.synthetic\")")],
    # W-UNSURE: `unsure` routed into the WHOLE yes branch.
    "W-UNSURE": [(RB, "    if word not in BUTTONS:\n        return False\n    try:\n",
                  "    if word not in BUTTONS:\n        return False\n"
                  "    word = \"yes\" if word == \"unsure\" else word  # SIGMA\n"
                  "    try:\n")],
    # W-WHO: the elevated clause dropped from askable().
    "W-WHO": [(RB, "    if any(shield != \"default\" for shield, *_rest in reports):\n",
               "    if False:\n")],
    # W-WITHDRAW leg 1: the WITHDRAW pass skipped.
    "W-WITHDRAW": [(RB, "                       (\"lapse\", _lapse), (\"withdraw\", _withdraw),\n",
                    "                       (\"lapse\", _lapse),\n")],
    # W-WORDS: one byte of a constant.
    "W-WORDS": [(RB, "\"follow-up about {place}", "\"follow up about {place}")],
    # W-WORDS-CHANGED: the send's words-hash re-check skipped.
    "W-WORDS-CHANGED": [(RB, "            if text is None or _hash(text) != bytes(cur.fetchone()[0]):\n",
                         "            cur.fetchone()\n"
                         "            if text is None:\n")],
    # N4: the guard drops its resolve clause (for resolve_reopen only).
    "N4": [("packages/spine/statespec/model.py",
            "            (lambda frm: lambda s: s.base is Base.ACTIVE and s.resolve is frm)(frm),\n",
            "            (lambda frm, n: lambda s: s.base is Base.ACTIVE and (\n"
            "                n == \"resolve_reopen\" or s.resolve is frm))(frm, name),\n")],
    # G-LS-1 (web): `ride_back.length` dropped from `clear`.
    "G-LS-1": [("web/src/console/Holds.tsx", "    && !data.ride_back?.length\n", "")],
}


def main() -> None:
    tree, name = Path(sys.argv[1]), sys.argv[2]
    for rel, old, new in SIGMA[name]:
        p = tree / rel
        text = p.read_text()
        n = text.count(old)
        if n != 1:
            sys.exit(f"{name}: {rel}: expected 1 match, found {n}")
        p.write_text(text.replace(old, new))
    print(f"applied {name}: {len(SIGMA[name])} edit(s)")


if __name__ == "__main__":
    main()
