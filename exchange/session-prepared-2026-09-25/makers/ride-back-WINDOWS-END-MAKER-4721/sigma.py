"""Maker 4721's sabotages: each is ONE hunk in product bytes, applied to the
scratch tree only (never WT), by exact replacement that must match once.

usage: python3 sigma.py <tree> <name>
"""
import pathlib
import sys

W = "packages/spine/worker.py"
R = "packages/spine/ride_back.py"

SIGMAS = {
    # C1: the close move removed from `_terminal`'s moves.
    "C1": (W,
           '                for card_id in reentering]\n'
           '             + [(card_id, "close_unverified",\n'
           '                 lambda _card, ask=ask: {"ask_id": ask},\n'
           '                 {"expect_base": "active", '
           '"expect_resolve": "work_done"})\n'
           '                for card_id, ask in closing.items()])\n',
           '                for card_id in reentering])\n'),
    # C2 (mandatory): closable also names a newest answered/no.
    "C2": (R,
           '"JOIN LATERAL (SELECT a.ask_id, a.state FROM '
           'spine.ride_back_asks a "\n'
           '        "WHERE a.tenant_id = c.tenant_id AND a.card_id = '
           'c.card_id"\n'
           '        + _NEWEST_ASK + ") n ON true WHERE c.tenant_id = %s "\n'
           '        "AND c.base = \'active\' AND c.resolve = \'work_done\' "\n'
           '        "AND c.protect = \'protect_complete\' AND '
           'n.state = \'lapsed\' "\n',
           '"JOIN LATERAL (SELECT a.ask_id, a.state, a.answer FROM '
           'spine.ride_back_asks a "\n'
           '        "WHERE a.tenant_id = c.tenant_id AND a.card_id = '
           'c.card_id"\n'
           '        + _NEWEST_ASK + ") n ON true WHERE c.tenant_id = %s "\n'
           '        "AND c.base = \'active\' AND c.resolve = \'work_done\' "\n'
           '        "AND c.protect = \'protect_complete\' AND '
           '(n.state = \'lapsed\' OR (n.state = \'answered\' AND '
           'n.answer = \'no\')) "\n'),
    # C3: closable's state set names `sent` as well as `lapsed`.
    "C3": (R,
           '"AND c.protect = \'protect_complete\' AND '
           'n.state = \'lapsed\' "\n',
           '"AND c.protect = \'protect_complete\' AND '
           'n.state IN (\'lapsed\', \'sent\') "\n'),
    # C4: closable drops its protect_complete clause.
    "C4": (R,
           '"AND c.protect = \'protect_complete\' AND '
           'n.state = \'lapsed\' "\n',
           '"AND n.state = \'lapsed\' "\n'),
    # EXTRA (U-RP's code, C1's approve leg): approve stops refusing on a
    # lapsed newest ask.
    "A7": (R,
           '            last = newest_ask(cur, tenant_id, card_id)\n'
           '            if last is not None and last["state"] == "lapsed":\n'
           '                raise ValueError(_refusal("lapsed"))\n',
           ''),
    # W-TOK's sigma AS ITS DOCSTRING WORDS IT: the window clause dropped
    # from the answer's live-ask filter (`_LIVE_TOKEN`).
    "TOK": (R,
            '    "AND a.window_ends_at > now() AND t.synthetic")\n',
            '    "AND t.synthetic")\n'),
    # W-TOK's second window site (applied ON TOP of "TOK", to confirm the
    # builder's reading): `receivable`'s own window clause dropped too.
    "TOK2": (R,
             '        "SELECT t.synthetic, a.state IN (\'sent\', '
             '\'outcome_ambiguous\') "\n'
             '        "AND a.window_ends_at > now(), c.base = \'active\' "\n',
             '        "SELECT t.synthetic, a.state IN (\'sent\', '
             '\'outcome_ambiguous\') "\n'
             '        ", c.base = \'active\' "\n'),
}


def main():
    tree, name = pathlib.Path(sys.argv[1]), sys.argv[2]
    rel, old, new = SIGMAS[name]
    path = tree / rel
    text = path.read_text(encoding="utf-8")
    n = text.count(old)
    if n != 1:
        sys.exit(f"sigma {name}: the hunk matches {n} times in {rel}")
    path.write_text(text.replace(old, new), encoding="utf-8")
    print(f"sigma {name}: applied to {rel}")


if __name__ == "__main__":
    main()
